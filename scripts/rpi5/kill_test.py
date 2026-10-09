"""Source Attribution Kill Test (P0): A -> B -> A repeated, compare sent vs received Source.

    sudo systemctl stop gonogo-hub      # the test owns chip-tool and MQTT while it runs
    python scripts/rpi5/kill_test.py --config /etc/gonogo/hub.toml --cycles 30

For every Command a Controller sends, exactly one CASE Trace must arrive whose
``fabric_context`` + ``case_peer_node_id`` match *that* Controller. Pass =
misattributed 0 and missing 0 (baseline section 7). The JSON report keeps
every raw Trace so the result can be audited; it does not change any config.
Setting ``runtime.source_attribution = "p0_verified"`` stays a human decision
recorded in the experiment ledger.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[2]
for path in (ROOT / "src", ROOT):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from matter.automations import CommandIntent  # noqa: E402
from matter.controllers import CommandOutcome  # noqa: E402
from trace.ingest import TraceValidationError, parse_esp_trace  # noqa: E402

Send = Callable[[str, str], CommandOutcome]
Collect = Callable[[float], list[tuple[float, bytes]]]


@dataclass
class Step:
    index: int
    cycle: int
    controller: str
    command: str
    sent_at: float
    accepted: bool
    send_error: str | None
    traces: list[dict] = field(default_factory=list)
    verdict: str = "pending"


def _trace_view(arrived: float, payload: bytes) -> dict:
    view = {"arrived_s": round(arrived, 3), "hex": payload.hex()}
    try:
        trace = parse_esp_trace(payload)
    except TraceValidationError as exc:
        view["invalid"] = str(exc)
        return view
    f = trace.fields
    view.update(source_class=f["source_class"], fabric=f["fabric_context"],
                peer=f.get("case_peer_node_id"), command=f["command_kind"],
                device=trace.device_id, boot=trace.boot_id, seq=trace.seq)
    return view


def run_kill_test(
    *, send: Send, collect: Collect, expected: dict[str, tuple[str, str]], cycles: int,
    gap_s: float, clock: Callable[[], float] = time.monotonic,
    pattern: tuple[tuple[str, str], ...] = (("A", "ON"), ("B", "OFF"), ("A", "ON")),
    alias_to_controller: dict[str, str] | None = None,
) -> dict:
    """Send the pattern ``cycles`` times; assign Traces arriving in each gap to that Command."""

    names = alias_to_controller or {"A": "alpha", "B": "beta"}
    steps: list[Step] = []
    other: list[dict] = []
    seen_keys: set[tuple] = set()
    duplicates = 0
    index = 0
    for cycle in range(1, cycles + 1):
        for alias, command in pattern:
            controller = names[alias]
            started = clock()
            outcome = send(controller, command)
            step = Step(index, cycle, controller, command, started, outcome.accepted, outcome.error)
            index += 1
            for arrived, payload in collect(gap_s):
                view = _trace_view(arrived, payload)
                key = (view.get("device"), view.get("boot"), view.get("seq"))
                if None not in key and key in seen_keys:
                    duplicates += 1
                    continue
                seen_keys.add(key)
                if view.get("source_class") == "CASE":
                    step.traces.append(view)
                else:
                    other.append(view)
            fabric, peer = expected[controller]
            if not step.traces:
                step.verdict = "missing"
            elif len(step.traces) > 1:
                step.verdict = "extra"
            elif (step.traces[0]["fabric"], step.traces[0]["peer"]) != (fabric, peer):
                step.verdict = "misattributed"
            elif step.traces[0]["command"] != command:
                step.verdict = "wrong_command"
            else:
                step.verdict = "ok"
            steps.append(step)

    verdicts = {v: sum(s.verdict == v for s in steps) for v in
                ("ok", "missing", "misattributed", "extra", "wrong_command")}
    return {
        "passed": verdicts["misattributed"] == 0 and verdicts["missing"] == 0
                  and verdicts["extra"] == 0 and verdicts["wrong_command"] == 0
                  and all(s.accepted for s in steps),
        "commands": len(steps),
        "verdicts": verdicts,
        "send_failures": sum(not s.accepted for s in steps),
        "duplicates_ignored": duplicates,
        "non_case_traces": len(other),
        "steps": [asdict(s) for s in steps],
        "other_traces": other,
    }


def main(argv: list[str] | None = None) -> int:
    from matter.controllers import ChipToolSession, ControllerIdentity
    from rpi5.app.config import load_settings
    from rpi5.app.mqtt_input import MosquittoSubscriber, topic_matches

    parser = argparse.ArgumentParser(description="Source Attribution Kill Test (A->B->A)")
    parser.add_argument("--config", required=True)
    parser.add_argument("--cycles", type=int, default=30)
    parser.add_argument("--gap", type=float, default=2.0, help="seconds to wait after each Command")
    parser.add_argument("--out", help="report path (default: <state_dir>/p0/kill-test-<utc>.json)")
    args = parser.parse_args(argv)

    settings = load_settings(args.config)
    expected = {}
    for c in settings.controllers:
        if not c.fabric_context:
            print(f"controller {c.name}: fabric_context is empty; fill it from commissioning first")
            return 2
        expected[c.name] = (c.fabric_context.upper(), c.peer_node_hex)
    state = Path(settings.runtime.state_dir)
    sessions = {}
    for c in settings.controllers:
        identity = ControllerIdentity(c.name, c.controller_node_id, c.light_node_id, c.endpoint,
                                      str(state / c.storage_dir) if c.storage_dir else None)
        session = ChipToolSession(identity, binary=settings.matter.chip_tool,
                                  command_timeout_s=settings.matter.command_timeout_s)
        session.start()
        sessions[c.name] = session
    subscriber = MosquittoSubscriber(settings.mqtt, [settings.mqtt.trace_topic])
    subscriber.start()
    time.sleep(2.0)  # let sessions and the subscriber settle
    subscriber.drain()

    def send(controller: str, command: str) -> CommandOutcome:
        alias = next(c.alias for c in settings.controllers if c.name == controller)
        intent = CommandIntent(uuid4(), alias, controller, command, 0.0, time.monotonic())
        return sessions[controller].send(intent, time.monotonic())

    def collect(gap: float) -> list[tuple[float, bytes]]:
        time.sleep(gap)
        return [(time.monotonic(), m.payload) for m in subscriber.drain()
                if topic_matches(settings.mqtt.trace_topic, m.topic)]

    names = {c.alias: c.name for c in settings.controllers}
    try:
        result = run_kill_test(send=send, collect=collect, expected=expected, cycles=args.cycles,
                               gap_s=args.gap, alias_to_controller=names)
    finally:
        subscriber.stop()
        for session in sessions.values():
            session.stop()

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out = Path(args.out) if args.out else state / "p0" / f"kill-test-{stamp}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    result["meta"] = {
        "utc": stamp, "cycles": args.cycles, "gap_s": args.gap,
        "config_sha256": hashlib.sha256(Path(args.config).read_bytes()).hexdigest(),
        "expected": {k: {"fabric": v[0], "peer": v[1]} for k, v in expected.items()},
        "note": "Evidence candidate for the experiment ledger; does not change any config.",
    }
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{'PASS' if result['passed'] else 'FAIL'}  commands={result['commands']}  "
          f"verdicts={result['verdicts']}  send_failures={result['send_failures']}  report={out}")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
