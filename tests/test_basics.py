import networkx as nx
import numpy as np

from proofreader.detect.heuristics import abrupt_endpoints
from proofreader.eval.metrics import flag_recall
from proofreader.types import ErrorType


def test_flag_recall():
    truth = np.array([[0, 0, 0], [10000, 0, 0]])
    flags = np.array([[500, 0, 0]])
    assert flag_recall(flags, truth, tol_nm=1000) == 0.5


def test_short_stub_is_flagged():
    # Long chain 0..9 with a one node stub hanging off node 5.
    g = nx.path_graph(10)
    g.add_edge(5, 99)
    pos = {n: (float(n), 0.0, 0.0) for n in g.nodes}
    flags = abrupt_endpoints(g, segment_id=1, positions=pos, min_branch_len=3)
    assert any(f.position_nm == pos[99] for f in flags)
    assert all(f.error_type == ErrorType.SPLIT for f in flags)
