"""MICrONS loaders. Requires a saved CAVE token (see docs/data.md).

Every position returned from this module is in nanometers.
"""

from __future__ import annotations

import json
import logging
from functools import lru_cache
from urllib.parse import quote

import numpy as np
import pandas as pd

from proofreader.types import ErrorType

DATASTACK = "minnie65_public"
VERSION = 1300  # long-term release (Jan 2025). Pinned so root IDs and results stay reproducible.
OPERATIONS_PER_REQUEST = 50


@lru_cache(maxsize=4)
def client(datastack: str = DATASTACK, version: int = VERSION):
    from caveclient import CAVEclient

    return CAVEclient(datastack, version=version)


def edit_history(root_id: int) -> pd.DataFrame:
    """Return a DataFrame of the merge and split edits that produced this root.

    This is the ground truth. CAVEclient returns a dict of DataFrames keyed by root ID.
    It has no coordinates; use edit_sites() for those.
    """
    return client().chunkedgraph.get_tabular_change_log(root_id)[int(root_id)]


def edit_sites(root_id: int) -> pd.DataFrame:
    """Return the edit history with a location and the error type each edit repaired.

    Adds x_nm, y_nm, z_nm (midpoint between the two sides of the edit) and error_type.
    The error is the opposite of the repair: a merge edit fixed a split error.
    """
    edits = edit_history(root_id).copy()
    if edits.empty:
        return edits.reindex(columns=[*edits.columns, "error_type", "x_nm", "y_nm", "z_nm"])

    cg = client().chunkedgraph
    ids = [int(i) for i in edits["operation_id"]]
    details = {}
    for start in range(0, len(ids), OPERATIONS_PER_REQUEST):
        details.update(cg.get_operation_details(ids[start : start + OPERATIONS_PER_REQUEST]))

    voxel_nm = np.asarray(cg.base_resolution, dtype=float)
    sites = np.array([_edit_center(details.get(str(i), {})) for i in ids]) * voxel_nm
    edits[["x_nm", "y_nm", "z_nm"]] = sites
    edits["error_type"] = [
        ErrorType.SPLIT.value if merged else ErrorType.MERGE.value for merged in edits["is_merge"]
    ]
    return edits


def _edit_center(detail: dict) -> np.ndarray:
    """Midpoint between the source and sink points of an edit, in voxels. NaN if unknown."""
    sides = [detail.get("source_coords"), detail.get("sink_coords")]
    centers = [np.mean(np.reshape(s, (-1, 3)), axis=0) for s in sides if s is not None and len(s)]
    return np.mean(centers, axis=0) if centers else np.full(3, np.nan)


def synapses(root_id: int) -> pd.DataFrame:
    """Return synapses onto ("input") and from ("output") this neuron, with x_nm, y_nm, z_nm."""
    mat = client().materialize
    frames = []
    for direction, key in (("input", "post_ids"), ("output", "pre_ids")):
        df = mat.synapse_query(
            **{key: int(root_id)}, desired_resolution=[1, 1, 1], split_positions=True
        )
        frames.append(df.assign(direction=direction))
    table = pd.concat(frames, ignore_index=True)
    return table.rename(columns={f"ctr_pt_position_{axis}": f"{axis}_nm" for axis in "xyz"})


def mesh(root_id: int):
    """Fetch the mesh for a segment as a cloudvolume Mesh (vertices in nm)."""
    # Mesh downloads open many connections at once; urllib3 warns about each one it drops.
    logging.getLogger("urllib3.connectionpool").setLevel(logging.ERROR)
    cv = client().info.segmentation_cloudvolume(progress=False)
    return cv.mesh.get(int(root_id))[int(root_id)]


def skeleton(root_id: int) -> dict:
    """Fetch a skeleton from the CAVE skeleton service.

    Returns a dict with "vertices" (N x 3, in nm) and "edges" (M x 2 vertex indices), plus
    per-vertex "radius" and "compartment".
    """
    return client().skeleton.get_skeleton(int(root_id), output_format="dict")


def viewer_url(root_id: int, center_nm, marks_nm=()) -> str:
    """Link that opens this neuron over the raw EM in Neuroglancer, centered on a point.

    marks_nm adds labeled points, such as edit sites. Opening the link asks you to sign in
    with the Google account you used for CAVE.
    """
    info = client().info
    voxel_nm = [float(r) for r in info.viewer_resolution()]

    def to_voxels(point_nm):
        return [round(float(c) / r, 1) for c, r in zip(point_nm, voxel_nm, strict=True)]

    layers = [
        {"type": "image", "name": "EM", "source": info.image_source()},
        {
            "type": "segmentation",
            "name": "neuron",
            "source": info.segmentation_source(format_for="spelunker"),
            "segments": [str(int(root_id))],
        },
    ]
    marks = [m for m in marks_nm if np.isfinite(m).all()]
    if marks:
        layers.append(
            {
                "type": "annotation",
                "name": "marks",
                "source": {"url": "local://annotations"},
                "annotationColor": "#ffa500",
                "annotations": [
                    {"type": "point", "id": str(i), "point": to_voxels(m)}
                    for i, m in enumerate(marks)
                ],
            }
        )
    state = {
        "dimensions": {a: [r * 1e-9, "m"] for a, r in zip("xyz", voxel_nm, strict=True)},
        "position": to_voxels(center_nm),
        "crossSectionScale": 1,
        "projectionScale": 30000,
        "layers": layers,
        "selectedLayer": {"layer": "neuron", "visible": True},
        "layout": "xy-3d",
    }
    site = info.get_datastack_info().get("viewer_site") or "https://spelunker.cave-explorer.org"
    return f"{site.rstrip('/')}/#!{quote(json.dumps(state, separators=(',', ':')), safe='')}"
