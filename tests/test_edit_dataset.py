"""Phase 1 dataset tests on small hand-made data."""

import numpy as np
import pandas as pd
import pytest

from proofreader.data import edit_dataset as ed
from proofreader.data.align import nearest


def neurons_at(xs_um, zs_um):
    return pd.DataFrame(
        {"soma_x_nm": np.array(xs_um) * 1000.0, "soma_z_nm": np.array(zs_um) * 1000.0}
    )


def test_assign_split_keeps_each_block_together_and_is_repeatable():
    rng = np.random.default_rng(1)
    neurons = neurons_at(rng.uniform(0, 1000, 400), rng.uniform(0, 500, 400))
    split = ed.assign_split(neurons, block_um=100)
    blocks = list(zip(neurons["soma_x_nm"] // 1e5, neurons["soma_z_nm"] // 1e5, strict=True))
    assert pd.Series(split.values, index=blocks).groupby(level=0).nunique().max() == 1
    shares = split.value_counts(normalize=True)
    assert set(shares.index) == {"train", "val", "test"}
    assert 0.55 < shares["train"] < 0.85
    assert split.equals(ed.assign_split(neurons, block_um=100))


def test_label_edits_finds_compartment_and_distances():
    skeleton = {
        "vertices": np.array([[0, 0, 0], [1000, 0, 0], [0, 1000, 0]], dtype=float),
        "compartment": np.array([1, 2, 3]),
        "root": 0,
    }
    edits = pd.DataFrame({"x_nm": [1000.0, 0, np.nan], "y_nm": [30.0, 900, 0], "z_nm": [0.0, 0, 0]})
    out = ed.label_edits(edits, skeleton)
    assert list(out["compartment"]) == ["axon", "dendrite", "unknown"]
    np.testing.assert_allclose(out["off_skeleton_nm"][:2], [30, 100])
    assert out["off_skeleton_nm"].isna().iloc[2]
    np.testing.assert_allclose(out["from_soma_nm"][1], 900)


@pytest.mark.parametrize("unit", ["ns", "us", "ms"])
def test_near_duplicates_need_same_neuron_type_place_and_time(unit):
    times = ["00:00", "00:02", "01:00", "00:03", "00:01"]
    edits = pd.DataFrame(
        {
            "neuron_root_id": [1, 1, 1, 1, 2],
            "error_type": ["split", "split", "split", "merge", "split"],
            "timestamp": pd.to_datetime([f"2024-01-01 {t}" for t in times], utc=True).as_unit(unit),
            "x_nm": [0.0, 500, 0, 0, 0], "y_nm": [0.0] * 5, "z_nm": [0.0] * 5,
        }
    )
    assert list(ed.flag_near_duplicates(edits)) == [False, True, False, False, False]


def test_nearest_skips_rows_with_missing_coordinates():
    dist, idx = nearest([[0, 0, 5], [np.nan, 0, 0]], [[0, 0, 0], [9, 9, 9]])
    assert idx.tolist() == [0, -1]
    assert dist[0] == 5 and np.isnan(dist[1])


def test_build_caches_each_neuron_and_reports_failures(tmp_path):
    pytest.importorskip("pyarrow")
    calls = []

    def fetch(root):
        calls.append(root)
        if root == 3:
            raise RuntimeError("server timeout")
        return pd.DataFrame(
            {
                "operation_id": [10, root * 100], "neuron_root_id": [root, root],
                "error_type": ["split", "merge"],
                "timestamp": pd.to_datetime([0, 10**12], unit="ms", utc=True),
                "x_nm": [0.0, 5e6], "y_nm": [0.0, 0], "z_nm": [0.0, 0],
            }
        )

    neurons = pd.DataFrame({"root_id": [1, 2, 3], "split": ["train", "test", "val"],
                            "area": ["V1"] * 3, "cell_type": ["23P"] * 3})
    examples, failed = ed.build(neurons, tmp_path, workers=2, fetch=fetch)
    assert [r for r, _ in failed] == [3]
    assert len(examples) == 4 and set(examples["split"]) == {"train", "test"}
    assert examples.loc[examples["operation_id"] == 10, "n_neurons_sharing"].tolist() == [2, 2]

    calls.clear()
    ed.build(neurons, tmp_path, workers=2, fetch=fetch)
    assert calls == [3]  # neurons 1 and 2 came from the cache
