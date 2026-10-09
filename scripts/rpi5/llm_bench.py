"""Benchmark a running llama-server with the real Hold prompt (V8, model choice).

    llama-server --host 127.0.0.1 --port 8080 -m LFM2.5-1.2B-Instruct-Q4_K_M.gguf -t 4 -c 2048
    python scripts/rpi5/llm_bench.py --model-id lfm2.5-1.2b-q4_k_m --runs 20

Uses the same prompt, JSON schema, and validation as the hub (``agent``).
Reports cold (first) and warm latency, the share answered within the scene-C
budget (1.5 s) and the Hold deadline (2.5 s), JSON validity, and the action
mix. Run it with the hub, Matter sessions, and MQTT up for realistic numbers.
Results are measurements only when produced on the Pi; record them in the
experiment ledger, never edit them by hand.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from collections import Counter
from pathlib import Path
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[2]
for path in (ROOT / "src", ROOT):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from agent import (  # noqa: E402
    BackendError,
    HoldRequest,
    HoldResolutionStatus,
    HoldResponse,
    InteractionEvidence,
    LlamaServerBackend,
    parse_answer,
    resolve_hold,
)
from gate import DEMO_HOLD_ACTIONS  # noqa: E402

A = "case:3A9F0C21B7D45E10:000000000000A001"
B = "case:7C11D0E4A2B39F05:000000000000B001"

# (name, [(source_class, token, command, pre, post, delta_t)]) - synthetic Hold situations
CASES = {
    "scene_c_first_b_off": [("LOCAL", "local:button0", "OFF", True, False, 0.0),
                            ("CASE", A, "ON", False, True, 1.5),
                            ("CASE", B, "OFF", True, False, 38.5)],
    "long_gap_no_local": [("CASE", A, "ON", False, True, 0.0),
                          ("CASE", B, "OFF", True, False, 61.0)],
    "second_long_reversal": [("CASE", A, "ON", False, True, 0.0),
                             ("CASE", B, "OFF", True, False, 45.0),
                             ("CASE", A, "ON", False, True, 50.0)],
}
# Design expectation per case (not ground truth): one reversal after a gap -> wait;
# two or more reversals -> notify.
EXPECTED = {"scene_c_first_b_off": "wait", "long_gap_no_local": "wait", "second_long_reversal": "notify"}
SCENE_C_BUDGET_S = 1.5
HOLD_DEADLINE_S = 2.5


def make_request(rows, now: float) -> HoldRequest:
    evidence = tuple(InteractionEvidence(uuid4(), c, t, cmd, pre, post, dt)
                     for c, t, cmd, pre, post, dt in rows)
    return HoldRequest(uuid4(), uuid4(), uuid4(), evidence, DEMO_HOLD_ACTIONS,
                       now, now + HOLD_DEADLINE_S, demo_scope=True)


def run_bench(backend, runs: int, clock=time.monotonic) -> dict:
    latencies: list[float] = []
    statuses = Counter()
    actions = Counter()
    matches = 0
    errors = Counter()
    samples: list[dict] = []
    names = list(CASES)
    for i in range(runs + 1):  # first call is the cold run
        name = names[i % len(names)]
        start = clock()
        request = make_request(CASES[name], start)
        try:
            answer = backend.complete(request, HOLD_DEADLINE_S + 5)
        except BackendError as exc:
            errors[str(exc)] += 1
            continue
        received = clock()
        elapsed = received - start
        parsed = parse_answer(answer.text)
        action, reason = parsed if parsed else ("<malformed>", "")
        resolution = resolve_hold(
            request, HoldResponse(request.request_id, request.episode_id, action, reason, received),
            current_episode_id=request.episode_id, now_mono_s=received, rule_no_go=False,
        )
        if i == 0:
            cold = elapsed
        else:
            latencies.append(elapsed)
            statuses[resolution.status.value] += 1
            if resolution.status is HoldResolutionStatus.ACCEPTED:
                actions[resolution.action.value] += 1
                matches += resolution.action.value == EXPECTED[name]
        if len(samples) < 6:
            samples.append({"case": name, "s": round(elapsed, 3), "raw": answer.text[:200],
                            "shown_reason": reason})
    warm = len(latencies)
    return {
        "model_id": getattr(backend, "model_id", None),
        "runs": runs,
        "cold_s": round(cold, 3) if "cold" in locals() else None,
        "warm_median_s": round(statistics.median(latencies), 3) if latencies else None,
        "warm_max_s": round(max(latencies), 3) if latencies else None,
        "within_scene_c_budget": f"{sum(t < SCENE_C_BUDGET_S for t in latencies)}/{warm}",
        "within_hold_deadline": f"{sum(t < HOLD_DEADLINE_S for t in latencies)}/{warm}",
        "statuses": dict(statuses),
        "actions": dict(actions),
        "matches_expected": f"{matches}/{warm}",
        "backend_errors": dict(errors),
        "samples": samples,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Benchmark llama-server with the Hold prompt")
    parser.add_argument("--endpoint", default="http://127.0.0.1:8080")
    parser.add_argument("--model-id", required=True, help="label stored with the result")
    parser.add_argument("--runs", type=int, default=20)
    parser.add_argument("--out", help="write the JSON result here")
    args = parser.parse_args(argv)
    result = run_bench(LlamaServerBackend(args.endpoint, model_id=args.model_id), args.runs)
    text = json.dumps(result, ensure_ascii=False, indent=2)
    print(text)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    ok = result["statuses"].get("accepted", 0) == args.runs and \
        result["within_hold_deadline"] == f"{args.runs}/{args.runs}"
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
