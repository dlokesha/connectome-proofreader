"""Tools the agent can call. Each returns plain data the model can reason over.

Keep these small and deterministic. The agent's job is judgment, not plumbing.
"""

from __future__ import annotations

from proofreader.types import Action

TOOL_SPECS = [
    {
        "name": "get_local_skeleton",
        "description": "Skeleton nodes and edges within a radius of a point on a segment.",
        "input_schema": {
            "type": "object",
            "properties": {
                "segment_id": {"type": "integer"},
                "center_nm": {"type": "array", "items": {"type": "number"}},
                "radius_nm": {"type": "number"},
            },
            "required": ["segment_id", "center_nm"],
        },
    },
    {
        "name": "nearby_segments",
        "description": "Other segments whose meshes come within a distance of a point.",
        "input_schema": {
            "type": "object",
            "properties": {
                "center_nm": {"type": "array", "items": {"type": "number"}},
                "radius_nm": {"type": "number"},
            },
            "required": ["center_nm"],
        },
    },
    {
        "name": "render_views",
        "description": "Render orthogonal 2D views of the mesh near a point and return image paths.",
        "input_schema": {
            "type": "object",
            "properties": {
                "segment_id": {"type": "integer"},
                "center_nm": {"type": "array", "items": {"type": "number"}},
            },
            "required": ["segment_id", "center_nm"],
        },
    },
    {
        "name": "propose_fix",
        "description": "Submit a final split or merge proposal for human review.",
        "input_schema": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": [a.value for a in Action]},
                "merge_partner_id": {"type": "integer"},
                "sources_nm": {"type": "array"},
                "sinks_nm": {"type": "array"},
                "rationale": {"type": "string"},
                "confidence": {"type": "number"},
            },
            "required": ["action", "rationale", "confidence"],
        },
    },
]


def get_local_skeleton(segment_id: int, center_nm, radius_nm: float = 5000):
    raise NotImplementedError


def nearby_segments(center_nm, radius_nm: float = 2000):
    raise NotImplementedError


def render_views(segment_id: int, center_nm):
    raise NotImplementedError
