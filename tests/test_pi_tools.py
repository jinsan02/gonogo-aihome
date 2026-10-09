"""Laptop tests for the Pi-side measurement tools (journal, report, Kill Test).

The Kill Test runs against a mock light that emits proposed trace/1 JSON; a
pass here proves the tool's bookkeeping, not Source Attribution on hardware.
"""

from __future__ import annotations

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts" / "rpi5"))

import kill_test  # noqa: E402
import report  # noqa: E402
from matter.controllers import CommandOutcome  # noqa: E402
from rpi5.app import simulate  # noqa: E402
from rpi5.app.journal import EventJournal, read_journal  # noqa: E402
from rpi5.mocks.clock import VirtualClock  # noqa: E402
from rpi5.mocks.demo_room import MOCK_FABRICS, MockLight  # noqa: E402

EXPECTED = {name: (fab, peer) for name, (fab, peer, _) in MOCK_FABRICS.items()}


class JournalAndReportTests(unittest.TestCase):
    def test_mock_demo_journal_summarizes_and_is_labelled_mock(self) -> None:
        scratch = ROOT / "tmp"
        scratch.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch) as tmp:
            clock, recorder, hub, room = simulate.build(str(Path(tmp) / "r.sqlite3"), ai=True, llm=True)
            journal = EventJournal(Path(tmp) / "journal")
            hub.subscribe(journal.write)
            simulate.run_demo(room)
            journal.close()
            recorder.close()
            events = read_journal(journal.path)
            self.assertEqual(len(events), len(hub.events))
            summary = report.summarize(events)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                report.main([str(journal.path)])
        self.assertEqual(summary["modes"], ["mock"])
        self.assertEqual(summary["decisions"]["C"], {"Go": 2, "Hold": 1, "No-Go": 2})
        self.assertEqual(summary["llm_calls"], {"C": 1})
        self.assertTrue(summary["V6_pause_latency_s"].startswith("n=2"))
        self.assertEqual(summary["V6_a_on_while_paused"], 0)
        self.assertEqual(summary["V8_hold_status"], {"accepted": 1})
        self.assertIn("MOCK journal", out.getvalue())

    def test_not_called_hold_is_not_counted_as_an_llm_call_or_timeout(self) -> None:
        events = [
            {"kind": "hold_requested", "scene": "C", "data": {"llm_called": False}},
            {"kind": "hold_resolved", "scene": "C",
             "data": {"status": "timeout", "llm_called": False, "error": "llm_down"}},
        ]
        summary = report.summarize(events)
        self.assertEqual(summary["llm_calls"], {})
        self.assertEqual(summary["V8_hold_status"], {"not_called:llm_down": 1})

    def test_torn_last_line_is_ignored(self) -> None:
        scratch = ROOT / "tmp"
        scratch.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch) as tmp:
            path = Path(tmp) / "e.jsonl"
            path.write_text('{"kind": "trace"}\n{"kind": "deci', encoding="utf-8")
            self.assertEqual(read_journal(path), [{"kind": "trace"}])


class KillTestHarness:
    """Mock light + scripted faults for the Kill Test bookkeeping."""

    def __init__(self, *, misattribute_at=None, drop_at=None, duplicate_at=None) -> None:
        self.clock = VirtualClock(0.0)
        self.light = MockLight(self.clock, on=False)
        self.pending: list[tuple[float, bytes]] = []
        self.n = 0
        self.misattribute_at = misattribute_at
        self.drop_at = drop_at
        self.duplicate_at = duplicate_at

    def send(self, controller: str, command: str) -> CommandOutcome:
        index = self.n
        self.n += 1
        source = controller
        if index == self.misattribute_at:
            source = "beta" if controller == "alpha" else "alpha"
        payload = self.light.apply(source, command)
        if index != self.drop_at:
            self.pending.append((self.clock(), payload))
            if index == self.duplicate_at:
                self.pending.append((self.clock(), payload))
        return CommandOutcome(uuid4(), controller, command, True, self.clock(), self.clock())

    def collect(self, gap: float):
        self.clock.advance(gap)
        out, self.pending = self.pending, []
        return out


class KillTestToolTests(unittest.TestCase):
    def run_tool(self, harness: KillTestHarness, cycles: int = 30) -> dict:
        return kill_test.run_kill_test(send=harness.send, collect=harness.collect,
                                       expected=EXPECTED, cycles=cycles, gap_s=2.0,
                                       clock=harness.clock)

    def test_clean_run_passes_with_90_commands(self) -> None:
        result = self.run_tool(KillTestHarness())
        self.assertTrue(result["passed"])
        self.assertEqual(result["commands"], 90)
        self.assertEqual(result["verdicts"]["ok"], 90)

    def test_one_misattribution_fails(self) -> None:
        result = self.run_tool(KillTestHarness(misattribute_at=41))
        self.assertFalse(result["passed"])
        self.assertEqual(result["verdicts"]["misattributed"], 1)
        self.assertEqual(result["steps"][41]["verdict"], "misattributed")

    def test_one_missing_trace_fails(self) -> None:
        result = self.run_tool(KillTestHarness(drop_at=7))
        self.assertFalse(result["passed"])
        self.assertEqual(result["verdicts"]["missing"], 1)

    def test_qos1_redelivery_is_ignored_not_counted_as_extra(self) -> None:
        result = self.run_tool(KillTestHarness(duplicate_at=3))
        self.assertTrue(result["passed"])
        self.assertEqual(result["duplicates_ignored"], 1)

    def test_local_traces_are_kept_apart(self) -> None:
        harness = KillTestHarness()
        original = harness.collect

        def collect(gap):
            out = original(gap)
            if harness.n == 2:
                out.append((harness.clock(), harness.light.apply("LOCAL", "OFF")))
            return out

        harness.collect = collect
        result = self.run_tool(harness, cycles=1)
        self.assertEqual(result["non_case_traces"], 1)
        self.assertTrue(result["passed"])


if __name__ == "__main__":
    unittest.main()
