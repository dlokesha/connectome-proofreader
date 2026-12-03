import networkx as nx
import numpy as np

from proofreader.agent.tools import TOOL_SPECS
from proofreader.data import microns
from proofreader.detect.heuristics import abrupt_endpoints
from proofreader.eval.metrics import flag_recall
from proofreader.types import Action, ErrorType, FixProposal, Flag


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


def test_edit_history_returns_the_table_for_the_root(monkeypatch):
    table = object()

    class FakeClient:
        @property
        def chunkedgraph(self):
            return self

        def get_tabular_change_log(self, root_id):
            return {int(root_id): table}

    monkeypatch.setattr(microns, "client", FakeClient)
    assert microns.edit_history(864691135000000000) is table


def test_every_tool_action_fits_in_a_proposal():
    spec = next(t for t in TOOL_SPECS if t["name"] == "propose_fix")
    actions = spec["input_schema"]["properties"]["action"]["enum"]
    assert actions == ["split", "merge", "no_error"]
    flag = Flag(1, (0.0, 0.0, 0.0), ErrorType.SPLIT, score=0.5)
    assert FixProposal(flag, Action("no_error")).action is Action.NO_ERROR
