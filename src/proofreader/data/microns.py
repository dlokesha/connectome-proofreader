"""MICrONS loaders. Requires a saved CAVE token (see docs/data.md)."""

from __future__ import annotations

from functools import lru_cache

DATASTACK = "minnie65_public"


@lru_cache(maxsize=1)
def client(datastack: str = DATASTACK):
    from caveclient import CAVEclient

    return CAVEclient(datastack)


def edit_history(root_id: int):
    """Return a DataFrame of the merge and split edits that produced this root.

    This is the ground truth. CAVEclient returns a dict of DataFrames keyed by root ID.
    """
    return client().chunkedgraph.get_tabular_change_log(root_id)[int(root_id)]


def mesh(root_id: int):
    """Fetch the mesh for a segment as a cloudvolume Mesh."""
    from cloudvolume import CloudVolume

    seg_source = client().info.segmentation_source()
    cv = CloudVolume(seg_source, use_https=True, progress=False)
    return cv.mesh.get(root_id)[root_id]


def skeleton(root_id: int):
    """Fetch a precomputed skeleton via the CAVE skeleton service."""
    return client().skeleton.get_skeleton(root_id)
