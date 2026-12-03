"""Core data types shared across detect, agent, and review."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class ErrorType(str, Enum):
    MERGE = "merge"  # two neurons fused into one segment
    SPLIT = "split"  # one neuron cut into several segments


class Action(str, Enum):
    """What to do about a flag. NO_ERROR means the flag was a false alarm."""

    SPLIT = "split"
    MERGE = "merge"
    NO_ERROR = "no_error"


@dataclass
class Flag:
    """A location the detector thinks is suspicious."""

    segment_id: int
    position_nm: tuple[float, float, float]
    error_type: ErrorType
    score: float
    source: str = "heuristic"


@dataclass
class FixProposal:
    """What the agent wants to do about a flag."""

    flag: Flag
    action: Action
    # For a split: points on either side of the cut. For a merge: the partner segment.
    sources_nm: list[tuple[float, float, float]] = field(default_factory=list)
    sinks_nm: list[tuple[float, float, float]] = field(default_factory=list)
    merge_partner_id: int | None = None
    rationale: str = ""
    confidence: float = 0.0


class Decision(str, Enum):
    ACCEPT = "accept"
    REJECT = "reject"
    EDIT = "edit"


@dataclass
class Review:
    proposal: FixProposal
    decision: Decision
    reviewer: str
    seconds_spent: float
    note: str = ""
