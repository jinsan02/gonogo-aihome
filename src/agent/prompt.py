"""Prompt and answer parsing for the Hold-only Small LLM.

Design from the 2026-10-09 laptop tests with LFM2.5-1.2B-Instruct Q4_K_M
(docs/rpi5/sllm-selection.md):
* Every request re-processes the whole prompt (hybrid model, no prefix
  reuse), so the prompt is kept near 170 tokens.
* The hub pre-computes plain facts (reversal count, last gap, person input);
  the model names a pattern, then picks an allowed action.
* The model never writes free text. The screen shows a fixed Korean sentence
  for the pattern it chose.
Anything else is rejected by ``resolve_hold`` and becomes ``wait``.
"""

from __future__ import annotations

import json

from trace.interaction import resolve_direction

from .contracts import HoldRequest, InteractionEvidence

SYSTEM_PROMPT = (
    "Smart-home hub helper. S1 and S2 are two independent automations on one light; "
    "LOCAL is a person. Classify the pattern, then choose the action it implies: "
    "one_change (one reversal after a long gap) -> wait; "
    "back_and_forth (two or more reversals) -> notify; "
    "undoes_person (an automation reverses a person's LOCAL input) -> notify. "
    "Use ignore only if nothing suggests a conflict. Reply JSON only."
)

PATTERNS = ("one_change", "back_and_forth", "undoes_person")
# Describes the observed pattern only, never the action, so the sentence stays
# true whichever allowed action the model picks (wait / notify / ignore).
PATTERN_REASON_KO = {
    "one_change": "긴 간격 뒤 한 번 반대로 바뀌었습니다.",
    "back_and_forth": "두 자동화가 서로 되돌리는 반복으로 보입니다.",
    "undoes_person": "자동화가 사람의 직접 조작을 되돌렸습니다.",
}
ACTION_ORDER = ("wait", "notify", "ignore", "pause")


def answer_schema(request: HoldRequest) -> dict:
    allowed = [a for a in ACTION_ORDER if a in {x.value for x in request.allowed_actions}]
    return {
        "type": "object",
        "properties": {
            "pattern": {"type": "string", "enum": list(PATTERNS)},
            "action": {"type": "string", "enum": allowed},
        },
        "required": ["pattern", "action"],
        "additionalProperties": False,
    }


def _direction(item: InteractionEvidence) -> str:
    return resolve_direction(item.command_kind, item.post_state)


def evidence_facts(request: HoldRequest) -> dict[str, object]:
    """Device-level facts the hub computes so a small model need not count."""

    reversals = 0
    previous = None
    undoes_person = False
    last_local = None
    for item in request.evidence:
        if item.source_class == "LOCAL":
            previous = None
            last_local = item
            continue
        if item.source_class != "CASE" or item.pre_state == item.post_state:
            continue
        if last_local is not None and _direction(item) != _direction(last_local):
            undoes_person = True
        last_local = None
        if previous is not None and previous.source_token != item.source_token \
                and _direction(previous) != _direction(item):
            reversals += 1
        previous = item
    return {
        "reversals_between_S1_S2": reversals,
        "gap_s": round(request.evidence[-1].delta_t_s, 1),
        "person_input_before": "yes" if any(e.source_class == "LOCAL" for e in request.evidence) else "no",
        "undoes_person_input": "yes" if undoes_person else "no",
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
    events = []
    for item in request.evidence:
        who = labels.get(item.source_token) if item.source_class == "CASE" else item.source_class
        events.append(f"{who} {_direction(item)} +{item.delta_t_s:.1f}s")
    facts = ", ".join(f"{k}={v}" for k, v in evidence_facts(request).items())
    user = "Events oldest first: " + "; ".join(events) + f".\nFacts: {facts}."
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user},
    ]


def parse_answer(text: str) -> tuple[str, str] | None:
    """Return (action, reason) from a ``{"pattern", "action"}`` answer, or None.

    The reason is always the fixed Korean sentence for the pattern; model
    free text is never shown, so an answer without a known pattern is malformed.
    """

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
    action = document.get("action")
    if not isinstance(action, str):
        return None
    pattern = document.get("pattern")
    reason = PATTERN_REASON_KO.get(pattern) if isinstance(pattern, str) else None
    if reason is None:
        return None
    return action.strip().lower(), reason
