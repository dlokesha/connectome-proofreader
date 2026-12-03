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
