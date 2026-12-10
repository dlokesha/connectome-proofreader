"""Check that points from different sources share one coordinate system."""

from __future__ import annotations

import numpy as np


def nearest(points_nm, reference_nm, chunk: int = 256) -> tuple[np.ndarray, np.ndarray]:
    """Distance in nm from each point to its nearest reference point, and that point's index.

    Rows with NaN coordinates get distance NaN and index -1.
    """
    points = np.asarray(points_nm, dtype=float).reshape(-1, 3)
    reference = np.asarray(reference_nm, dtype=float).reshape(-1, 3)
    dist = np.full(len(points), np.nan)
    index = np.full(len(points), -1, dtype=int)
    if len(reference) == 0:
        return dist, index
    ok = np.flatnonzero(np.isfinite(points).all(axis=1))
    for start in range(0, len(ok), chunk):
        rows = ok[start : start + chunk]
        gaps = np.linalg.norm(points[rows, None, :] - reference[None, :, :], axis=-1)
        index[rows] = gaps.argmin(axis=1)
        dist[rows] = gaps[np.arange(len(rows)), index[rows]]
    return dist, index


def distance_to_nearest(points_nm, reference_nm, chunk: int = 256) -> np.ndarray:
    """Distance in nm from each point to its nearest reference point.

    Synapses and edit sites should sit close to the skeleton. Distances of tens of microns
    usually mean one source is still in voxels.
    """
    return nearest(points_nm, reference_nm, chunk)[0]
