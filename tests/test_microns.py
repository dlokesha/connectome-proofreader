"""Loader tests against a fake CAVE client, so they run without a token."""

from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from proofreader.data import microns
from proofreader.data.align import distance_to_nearest

ROOT = 864691135000000000


def fake_client(monkeypatch, log, details=None, synapse_query=None):
    calls = []

    def get_operation_details(ids):
        calls.append(list(ids))
        return {str(i): details[i] for i in ids if i in details}

    cg = SimpleNamespace(
        base_resolution=[8, 8, 40],
        get_tabular_change_log=lambda root: {int(root): log},
        get_operation_details=get_operation_details,
    )
    fake = SimpleNamespace(
        chunkedgraph=cg, materialize=SimpleNamespace(synapse_query=synapse_query)
    )
    monkeypatch.setattr(microns, "client", lambda: fake)
    return calls


def test_edit_sites_are_in_nm_and_error_is_opposite_of_repair(monkeypatch):
    log = pd.DataFrame({"operation_id": [1, 2], "is_merge": [True, False]})
    details = {
        1: {"source_coords": [[10, 10, 10]], "sink_coords": [[20, 20, 20]]},
        2: {"source_coords": [[0, 0, 0], [2, 2, 2]], "sink_coords": [[3, 3, 3]]},
    }
    fake_client(monkeypatch, log, details)
    sites = microns.edit_sites(ROOT)
    assert list(sites["error_type"]) == ["split", "merge"]
    np.testing.assert_allclose(
        sites[["x_nm", "y_nm", "z_nm"]], [[120, 120, 600], [16, 16, 80]]
    )


def test_edit_sites_batches_requests_and_keeps_unknown_locations_as_nan(monkeypatch):
    n = microns.OPERATIONS_PER_REQUEST + 1
    log = pd.DataFrame({"operation_id": range(n), "is_merge": [True] * n})
    point = {"source_coords": [[1, 1, 1]], "sink_coords": [[1, 1, 1]]}
    calls = fake_client(monkeypatch, log, {i: point for i in range(n - 1)})
    sites = microns.edit_sites(ROOT)
    assert [len(c) for c in calls] == [n - 1, 1]
    assert sites["x_nm"].isna().sum() == 1


def test_edit_sites_of_a_neuron_that_was_never_edited(monkeypatch):
    fake_client(monkeypatch, pd.DataFrame())
    sites = microns.edit_sites(ROOT)
    assert len(sites) == 0
    assert {"error_type", "x_nm", "y_nm", "z_nm"} <= set(sites.columns)


def test_synapses_are_labeled_by_direction_and_requested_in_nm(monkeypatch):
    def synapse_query(pre_ids=None, post_ids=None, desired_resolution=None, split_positions=None):
        assert desired_resolution == [1, 1, 1] and split_positions
        x = 1.0 if post_ids else 2.0
        cols = {f"ctr_pt_position_{a}": [x] for a in "xyz"}
        return pd.DataFrame(cols)

    fake_client(monkeypatch, pd.DataFrame(), synapse_query=synapse_query)
    syn = microns.synapses(ROOT)
    assert dict(zip(syn["direction"], syn["x_nm"], strict=True)) == {"input": 1.0, "output": 2.0}


def test_distance_to_nearest():
    reference = np.array([[0, 0, 0], [100, 0, 0]])
    points = np.array([[0, 3, 4], [100, 0, 0], [60, 0, 0]])
    np.testing.assert_allclose(distance_to_nearest(points, reference, chunk=2), [5, 0, 40])


def test_plot_neuron_draws_four_panels():
    matplotlib = pytest.importorskip("matplotlib")
    matplotlib.use("Agg")
    from proofreader.viz import plot_neuron

    line = np.c_[np.linspace(0, 1e5, 20), np.zeros(20), np.zeros(20)]
    skel = {"vertices": line, "edges": np.c_[np.arange(19), np.arange(1, 20)]}
    xyz = {"x_nm": [0.0, 1e4], "y_nm": [0.0, 1e3], "z_nm": [0.0, 0.0]}
    syn = pd.DataFrame({**xyz, "direction": ["input", "output"]})
    edits = pd.DataFrame({**xyz, "error_type": ["split", "merge"]})
    fig = plot_neuron(line, skel, syn, edits)
    assert [ax.get_title() for ax in fig.axes] == ["Mesh", "Skeleton", "Synapses", "Past edits"]


def test_viewer_url_centers_on_the_point_in_viewer_voxels(monkeypatch):
    import json
    from urllib.parse import unquote

    info = SimpleNamespace(
        viewer_resolution=lambda: [4, 4, 40],
        image_source=lambda: "precomputed://em",
        segmentation_source=lambda format_for: f"graphene://{format_for}",
        get_datastack_info=lambda: {"viewer_site": "https://viewer.example/"},
    )
    monkeypatch.setattr(microns, "client", lambda: SimpleNamespace(info=info))
    url = microns.viewer_url(ROOT, [400, 800, 4000], marks_nm=[[4, 4, 40], [np.nan, 0, 0]])
    assert url.startswith("https://viewer.example/#!")
    state = json.loads(unquote(url.split("#!", 1)[1]))
    assert state["position"] == [100, 200, 100]
    assert state["layers"][1]["segments"] == [str(ROOT)]
    assert [a["point"] for a in state["layers"][2]["annotations"]] == [[1, 1, 1]]
