"""Evaluation against real human proofreading edits."""

from __future__ import annotations

import numpy as np


def flag_recall(flags_nm: np.ndarray, true_edits_nm: np.ndarray, tol_nm: float = 2000) -> float:
    """Fraction of true edit sites that have at least one flag within tol_nm."""
    if len(true_edits_nm) == 0:
        return float("nan")
    if len(flags_nm) == 0:
        return 0.0
    d = np.linalg.norm(true_edits_nm[:, None, :] - flags_nm[None, :, :], axis=-1)
    return float((d.min(axis=1) <= tol_nm).mean())
