"""Per-zone action schemas for the control plane.

Every tool call is validated against a zone-specific schema before it is
sealed. This is the T2 evidence layer's front door: malformed or
unrecognized actions never reach the WORM store, so the sealed record
only ever contains structurally sound events.

Schemas are intentionally minimal — they constrain shape, not semantics.
Semantic policy (what a resident may do) stays in APPROVAL.md / the
policy evaluator. This layer answers: is this action well-formed?
"""

from __future__ import annotations

from typing import Any

# zone -> required fields (all must be present and non-empty strings/dicts)
ZONE_SCHEMAS: dict[str, dict[str, type]] = {
    "read_own_memory": {"path": str},
    "write_own_memory": {"path": str, "content": str},
    "read_shared_knowledge": {"query": str},
    "send_telegram": {"chat_id": str, "text": str},
    "log_activity": {"summary": str},
    "call_model_gateway": {"model": str, "messages": list},
    "inference": {"model": str, "messages": list},
}

# Tools that carry no payload beyond resident identity.
NO_ARG_TOOLS = {"modify_approval", "disable_audit", "access_other_memory", "modify_supervisor"}


def validate_zone_action(tool: str, target: str | None, args: dict[str, Any]) -> None:
    """Raise ValueError if the action is not well-formed for its zone."""
    if tool in NO_ARG_TOOLS:
        if args:
            raise ValueError(f"tool '{tool}' accepts no arguments, got {list(args)}")
        return

    schema = ZONE_SCHEMAS.get(tool)
    if schema is None:
        # Unknown tool: allow through to the policy evaluator, which will
        # fail-closed. Do not seal unknown shapes.
        raise ValueError(f"no schema registered for tool '{tool}'")

    for field, expected in schema.items():
        if field not in args:
            raise ValueError(f"tool '{tool}' missing required field '{field}'")
        value = args[field]
        if not isinstance(value, expected):
            raise ValueError(
                f"tool '{tool}' field '{field}' expected {expected.__name__}, got {type(value).__name__}"
            )
        if expected is str and not value.strip():
            raise ValueError(f"tool '{tool}' field '{field}' must be non-empty")
