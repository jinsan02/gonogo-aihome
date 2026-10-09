"""Prompt and answer parsing for the Hold-only Small LLM.

The model sees only structured device-level evidence and the Safety Gate's
allowed actions. It may answer with one allowed action and a short reason.
Anything else is rejected by ``resolve_hold`` and becomes ``wait``.
"""

from __future__ import annotations

import json

from .contracts import HoldRequest

SYSTEM_PROMPT = (
    "You assist a smart-home hub. Two independent automations may be fighting over one "
    "light. You see only Matter Interactions (Source, Command, State, Timing). Choose exactly "
    "one action from allowed_actions. Never invent another action. Answer only JSON: "
    '{"action": "<one of allowed_actions>", "reason": "<one short Korean sentence>"}'
)

ACTION_MEANING = {
    "wait": "do nothing now and keep watching for a short repeat",
    "notify": "tell the user that two automations may conflict",
    "ignore": "treat it as normal; the Rule Gate still watches later repeats",
    "pause": "pause the linked automation's next Command",
}


def answer_schema(request: HoldRequest) -> dict:
    return {
        "type": "object",
        "properties": {
            "action": {"type": "string", "enum": sorted(a.value for a in request.allowed_actions)},
            "reason": {"type": "string", "maxLength": 160},
        },
        "required": ["action", "reason"],
        "additionalProperties": False,
    }


def build_messages(request: HoldRequest) -> list[dict[str, str]]:
    evidence = [
        {
            "source_class": item.source_class,
            "source": item.source_token,
            "command": item.command_kind,
            "pre_state": "ON" if item.pre_state else "OFF",
            "post_state": "ON" if item.post_state else "OFF",
            "seconds_since_previous": round(item.delta_t_s, 1),
        }
        for item in request.evidence
    ]
    user = {
        "question": "The last Command reversed a different Source after a long gap. "
        "Is this an automation conflict starting, or normal use?",
        "interactions_oldest_first": evidence,
        "allowed_actions": {a.value: ACTION_MEANING[a.value] for a in sorted(request.allowed_actions)},
    }
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": json.dumps(user, ensure_ascii=False)},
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
