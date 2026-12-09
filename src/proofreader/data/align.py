"""Check that points from different sources share one coordinate system."""

from __future__ import annotations

import numpy as np


def distance_to_nearest(
    points_nm: np.ndarray, reference_nm: np.ndarray, chunk: int = 256
) -> np.ndarray:
    """Distance in nm from each point to its nearest reference point.

    Synapses and edit sites should sit close to the skeleton. Distances of tens of microns
    usually mean one source is still in voxels.
    """
    points = np.asarray(points_nm, dtype=float).reshape(-1, 3)
    reference = np.asarray(reference_nm, dtype=float).reshape(-1, 3)
    if len(reference) == 0:
        return np.full(len(points), np.nan)
    out = np.empty(len(points))
    for start in range(0, len(points), chunk):
        block = points[start : start + chunk]
        gaps = np.linalg.norm(block[:, None, :] - reference[None, :, :], axis=-1)
        out[start : start + chunk] = gaps.min(axis=1)
    return out
