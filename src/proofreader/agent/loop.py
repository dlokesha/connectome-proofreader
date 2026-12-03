"""Agent loop: Flag in, FixProposal out."""

from __future__ import annotations

from proofreader.types import FixProposal, Flag

SYSTEM_PROMPT = """You are a connectomics proofreader. You receive a flagged location on a
segmented neuron. Use the tools to inspect local morphology and neighboring segments, then
decide whether there is a merge error, a split error, or no error. Finish by calling
propose_fix with a short rationale grounded in what you observed."""


def run(flag: Flag, max_steps: int = 8) -> FixProposal:
    """Run the agent on one flag. Implement in Phase 3."""
    raise NotImplementedError
