"""Prompt and answer parsing for the Hold-only Small LLM.

The model sees only structured device-level evidence and the Safety Gate's
allowed actions. It may answer with one allowed action and a short reason.
Anything else is rejected by ``resolve_hold`` and becomes ``wait``.
"""

from __future__ import annotations

import json

from .contracts import HoldRequest

# Static, so llama-server can reuse its KV cache across Hold requests.
SYSTEM_PROMPT = (
    "You assist a smart-home hub. Two independent automations may be fighting over one light. "
    "You see only Matter Interactions: Source (S1, S2 = different remote controllers; LOCAL = "
    "physical button), Command, state change, and seconds since the previous Interaction. "
    "Choose exactly one action from the allowed list. Never invent another action. "
    'Answer only JSON: {"action": "...", "reason": "..."} with a reason of at most 40 Korean characters.'
)

ACTION_MEANING = {
    "wait": "keep watching for a short repeat",
    "notify": "tell the user two automations may conflict",
    "ignore": "treat as normal; later repeats are still checked",
    "pause": "pause the linked automation's next Command",
}
REASON_MAX_CHARS = 80


def answer_schema(request: HoldRequest) -> dict:
    return {
        "type": "object",
        "properties": {
            "action": {"type": "string", "enum": sorted(a.value for a in request.allowed_actions)},
            "reason": {"type": "string", "maxLength": REASON_MAX_CHARS},
        },
        "required": ["action", "reason"],
        "additionalProperties": False,
    }


def _source_labels(request: HoldRequest) -> dict[str, str]:
    """Map Source tokens to S1, S2, ... in order of appearance (identity stays out)."""

    labels: dict[str, str] = {}
    for item in request.evidence:
        if item.source_class == "CASE" and item.source_token not in labels:
            labels[item.source_token] = f"S{len(labels) + 1}"
    return labels


def build_messages(request: HoldRequest) -> list[dict[str, str]]:
    labels = _source_labels(request)
    lines = []
    for n, item in enumerate(request.evidence, 1):
        who = labels.get(item.source_token) if item.source_class == "CASE" else item.source_class
        state = f"{'ON' if item.pre_state else 'OFF'}->{'ON' if item.post_state else 'OFF'}"
        lines.append(f"{n}. {who} {item.command_kind} {state} +{item.delta_t_s:.1f}s")
    allowed = ", ".join(f"{a.value}={ACTION_MEANING[a.value]}" for a in sorted(request.allowed_actions))
    user = (
        "The last Command reversed a different Source after a long gap. "
        "Conflict starting, or normal use?\n"
        "Interactions (oldest first):\n" + "\n".join(lines) + f"\nAllowed: {allowed}"
    )
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user},
    ]


def parse_answer(text: str) -> tuple[str, str] | None:
    """Return (action, reason) from a JSON answer, or None when malformed."""

    if not isinstance(text, str) or len(text) > 2000:
        return None
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        return None
    try:
        document = json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        return None
    if not isinstance(document, dict):
        return None
    action, reason = document.get("action"), document.get("reason")
    if not isinstance(action, str) or not isinstance(reason, str):
        return None
    return action.strip().lower(), " ".join(reason.split())
