"""Phase 1: turn past proofreading edits into labeled examples.

Each row is one edit on one well-proofread neuron: where it happened, which error it fixed,
the root IDs before and after (the "before" state is what a model may see), and where on the
neuron it sits. Neurons are split into train, validation and test by 100 µm blocks of cortex.
"""

from __future__ import annotations

import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd

from proofreader.data import microns
from proofreader.data.align import nearest

log = logging.getLogger(__name__)

XYZ = ["x_nm", "y_nm", "z_nm"]
STRATEGIES = ("axon_fully_extended", "axon_interareal")
COMPARTMENTS = {1: "soma", 2: "axon", 3: "dendrite", 4: "apical_dendrite"}
SPLITS = ("train", "val", "test")


def select_neurons(strategies=STRATEGIES) -> pd.DataFrame:
    """Proofread neurons with their soma position, visual area and cell type."""
    mat = microns.client().materialize
    status = mat.query_table("proofreading_status_and_strategy")
    status = status[status["strategy_axon"].isin(strategies)]
    roots = [int(r) for r in status["pt_root_id"]]

    nuc = mat.query_table(
        "nucleus_detection_v0",
        filter_in_dict={"pt_root_id": roots},
        desired_resolution=[1, 1, 1],
        split_positions=True,
    ).drop_duplicates("pt_root_id", keep=False)  # skip roots with two nuclei (a merge)
    area = mat.query_table(
        "nucleus_functional_area_assignment", filter_in_dict={"target_id": nuc["id"].tolist()}
    )[["target_id", "tag"]]
    types = mat.query_table(
        "aibs_metamodel_celltypes_v661", filter_in_dict={"target_id": nuc["id"].tolist()}
    ).drop_duplicates("target_id", keep=False)[["target_id", "cell_type"]]
    # Both tables are keyed by nucleus ID; rename so the merge keeps one column for each.
    area = area.rename(columns={"target_id": "nucleus_id", "tag": "area"})
    types = types.rename(columns={"target_id": "nucleus_id"})

    soma = nuc.rename(
        columns={"id": "nucleus_id", **{f"pt_position_{a}": f"soma_{a}_nm" for a in "xyz"}}
    )
    neurons = (
        status[["pt_root_id", "strategy_axon", "strategy_dendrite"]]
        .merge(soma[["nucleus_id", "pt_root_id", "soma_x_nm", "soma_y_nm", "soma_z_nm"]],
               on="pt_root_id")
        .merge(area, on="nucleus_id", how="left")
        .merge(types, on="nucleus_id", how="left")
        .rename(columns={"pt_root_id": "root_id"})
    )
    neurons["root_id"] = neurons["root_id"].astype("int64")
    return neurons.reset_index(drop=True)


def assign_split(
    neurons: pd.DataFrame, block_um: float = 100, fractions=(0.7, 0.15, 0.15), seed: int = 0
) -> pd.Series:
    """Split neurons by blocks of cortex (soma x and z), so neighbors share a split.

    Blocks go largest first (ties shuffled with a fixed seed), each to the split furthest
    below its share of neurons. Depth (y) is ignored so every split keeps all cortical layers.
    """
    bx = np.floor(neurons["soma_x_nm"] / (block_um * 1000)).astype(int)
    bz = np.floor(neurons["soma_z_nm"] / (block_um * 1000)).astype(int)
    block = pd.Series(list(zip(bx, bz, strict=True)), index=neurons.index)
    sizes = block.value_counts().sort_index()
    shuffle = np.random.default_rng(seed).permutation(len(sizes))
    order = sorted(range(len(sizes)), key=lambda i: (-sizes.iloc[i], shuffle[i]))
    targets = np.asarray(fractions, dtype=float) * len(neurons)
    filled = np.zeros(len(SPLITS))
    assigned = {}
    for i in order:
        pick = int(np.argmax(targets - filled))
        assigned[sizes.index[i]] = SPLITS[pick]
        filled[pick] += sizes.iloc[i]
    return block.map(assigned).rename("split")


def label_edits(edits: pd.DataFrame, skeleton: dict) -> pd.DataFrame:
    """Add where each edit sits on the neuron: compartment, distance to the skeleton, to the soma."""
    verts = np.asarray(skeleton["vertices"], dtype=float)
    comp = np.asarray(skeleton["compartment"])
    soma = verts[int(skeleton["root"])]
    points = edits[XYZ].to_numpy(float)
    dist, idx = nearest(points, verts)
    labels = np.where(idx >= 0, comp[np.clip(idx, 0, None)], 0)
    return edits.assign(
        compartment=[COMPARTMENTS.get(int(c), "unknown") for c in labels],
        off_skeleton_nm=dist,
        from_soma_nm=np.linalg.norm(points - soma, axis=1),
    )


def flag_near_duplicates(
    edits: pd.DataFrame, dist_nm: float = 1000, window_s: float = 600
) -> pd.Series:
    """True for an edit that repeats an earlier one on the same neuron: same error type,
    within dist_nm and window_s. Often an undo-and-redo or a fix done in several clicks."""
    flags = pd.Series(False, index=edits.index, name="near_duplicate")
    for _, group in edits.groupby(["neuron_root_id", "error_type"]):
        group = group.sort_values("timestamp")
        pts = group[XYZ].to_numpy(float)
        timestamps = group["timestamp"]
        t = (timestamps - timestamps.min()).dt.total_seconds().to_numpy()
        for i in range(1, len(group)):
            earlier = slice(0, i)
            close = np.linalg.norm(pts[earlier] - pts[i], axis=1) <= dist_nm
            recent = t[i] - t[earlier] <= window_s
            if (close & recent).any():
                flags[group.index[i]] = True
    return flags


def neuron_examples(root_id: int) -> pd.DataFrame:
    """All edits on one neuron, labeled. Drops proofreaders' names; keeps their numeric ID."""
    edits = microns.edit_sites(root_id)
    if edits.empty:
        return pd.DataFrame()
    edits = label_edits(edits, microns.skeleton(root_id))
    edits["timestamp"] = pd.to_datetime(edits["timestamp"], unit="ms", utc=True)
    edits["neuron_root_id"] = int(root_id)
    for col in ("before_root_ids", "after_root_ids"):
        edits[col] = edits[col].map(lambda ids: [int(i) for i in ids])
    edits["user_id"] = edits["user_id"].astype(str)
    return edits.drop(columns=["user_name", "user_affiliation"], errors="ignore")


def build(
    neurons: pd.DataFrame, cache_dir: Path, workers: int = 4, fetch=neuron_examples
) -> tuple[pd.DataFrame, list[tuple[int, str]]]:
    """Fetch every neuron's examples, caching one file per neuron so a rerun resumes.

    Returns the combined examples and a list of (root_id, error) for neurons that failed.
    """
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)

    def one(root_id: int) -> pd.DataFrame:
        path = cache_dir / f"{root_id}.parquet"
        if path.exists():
            return pd.read_parquet(path)
        df = fetch(root_id)
        df.to_parquet(path)
        return df

    frames, failed = [], []
    roots = [int(r) for r in neurons["root_id"]]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(one, r): r for r in roots}
        for n, future in enumerate(as_completed(futures), 1):
            root = futures[future]
            try:
                frames.append(future.result())
            except Exception as err:  # noqa: BLE001 - record and keep going
                failed.append((root, f"{type(err).__name__}: {err}"[:200]))
            if n % 10 == 0 or n == len(roots):
                log.info("%d/%d neurons, %d failed", n, len(roots), len(failed))

    frames = [f for f in frames if len(f)]
    if not frames:
        return pd.DataFrame(), failed
    examples = pd.concat(frames, ignore_index=True)
    examples = examples.merge(
        neurons[["root_id", "split", "area", "cell_type"]].rename(
            columns={"root_id": "neuron_root_id"}
        ),
        on="neuron_root_id",
        how="left",
    )
    examples["near_duplicate"] = flag_near_duplicates(examples)
    examples["n_neurons_sharing"] = examples.groupby("operation_id")["operation_id"].transform(
        "size"
    )
    return examples, failed
