"""Baseline detector: geometric red flags on a skeleton graph.

Start here before training anything. A learned detector has to beat this.
"""

from __future__ import annotations

import networkx as nx

from proofreader.types import ErrorType, Flag


def abrupt_endpoints(
    graph: nx.Graph, segment_id: int, positions: dict, min_branch_len: int = 3
) -> list[Flag]:
    """Flag leaf nodes on short stubs. Short dangling branches often mark a split error."""
    flags = []
    for node in graph.nodes:
        if graph.degree(node) != 1:
            continue
        length, cur, prev = 0, node, None
        while graph.degree(cur) <= 2 and length < min_branch_len:
            nxt = [n for n in graph.neighbors(cur) if n != prev]
            if not nxt:
                break
            prev, cur = cur, nxt[0]
            length += 1
        if length < min_branch_len:
            flags.append(
                Flag(segment_id, tuple(positions[node]), ErrorType.SPLIT, score=1.0 / (1 + length))
            )
    return flags


def closest_gap(left_nm, right_nm):
    """Return the midpoint of the closest two L2 vertices from distinct candidate roots.

    Each argument is a local N x 3 point cloud in nanometres. The caller supplies
    the pair, not an edit coordinate. Abstain when either patch is empty.
    """
    import numpy as np

    a, b = (np.asarray(points, dtype=float) for points in (left_nm, right_nm))
    if not a.size or not b.size:
        return None
    for points in (a, b):
        if points.ndim != 2 or points.shape[1] != 3 or not np.isfinite(points).all():
            raise ValueError("Expected finite N x 3 coordinates")
    best = np.inf
    midpoint = None
    for point in a:
        distances = np.sum((b - point) ** 2, axis=1)
        j = distances.argmin()
        if distances[j] < best:
            best = distances[j]
            midpoint = (point + b[j]) / 2
    return midpoint
