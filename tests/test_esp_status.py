"""ESP status view for the dashboard (contract 5.4 / 8) and the hub's seq-gap count.

Status documents here are hand-written examples of the proposed format, not
messages from a real ESP32-S3.
"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

from rpi5.app import simulate  # noqa: E402
from rpi5.app.esp_status import STALE_S, EspStatusBoard, clean_status  # noqa: E402
from rpi5.mocks.demo_room import MockLight  # noqa: E402
from train.export import journal_breaks  # noqa: E402

STATUS = {"online": True, "device_id": "esp32s3-a1b2c3", "boot_id": "5e1f0a3c",
          "uptime_s": 812, "rssi": -58, "free_heap": 151232, "fabrics": 2,
          "last_seq": 41, "trace_dropped": 0, "pase_commands": 0, "fw_version": "0.3.1"}


class EspStatusBoardTests(unittest.TestCase):
    def test_contract_fields_reach_the_view(self) -> None:
        board = EspStatusBoard()
        self.assertEqual(board.update("esp32s3-a1b2c3", STATUS, 10.0), [("online", "")])
        view = board.view(12.0)["esp32s3-a1b2c3"]
        self.assertEqual((view["rssi"], view["last_seq"], view["trace_dropped"], view["fabrics"]),
                         (-58, 41, 0, 2))
        self.assertEqual((view["age_s"], view["stale"]), (2.0, False))

    def test_wrong_types_and_unknown_fields_are_dropped(self) -> None:
        cleaned = clean_status({"online": True, "rssi": "-58", "last_seq": True,
                                "trace_dropped": 1.5, "uptime_s": float("nan"),
                                "boot_id": "x" * 99, "evil": "<script>"})
        self.assertEqual(cleaned, {"online": True, "boot_id": "x" * 32})

    def test_last_will_keeps_the_last_known_counters(self) -> None:
        board = EspStatusBoard()
        board.update("d", STATUS, 0.0)
        self.assertEqual(board.update("d", {"online": False}, 5.0), [("offline", "")])
        view = board.view(5.0)["d"]
        self.assertEqual((view["online"], view["last_seq"], view["rssi"]), (False, 41, -58))
        self.assertFalse(view["stale"])  # offline is shown as offline, not as stale

    def test_rising_trace_dropped_is_noted_once_and_a_reboot_resets(self) -> None:
        board = EspStatusBoard()
        board.update("d", STATUS, 0.0)
        self.assertEqual(board.update("d", {**STATUS, "trace_dropped": 3}, 10.0),
                         [("trace_dropped", "3")])
        self.assertEqual(board.update("d", {**STATUS, "trace_dropped": 3}, 20.0), [])
        rebooted = {**STATUS, "boot_id": "77aa0011", "last_seq": 1, "trace_dropped": 0}
        self.assertEqual(board.update("d", rebooted, 30.0), [])
        self.assertEqual(board.view(30.0)["d"]["last_seq"], 1)

    def test_silent_but_online_device_turns_stale(self) -> None:
        board = EspStatusBoard()
        board.update("d", STATUS, 0.0)
        self.assertTrue(board.view(STALE_S + 1)["d"]["stale"])

    def test_trace_dropped_note_does_not_close_an_export_outage(self) -> None:
        def note(utc, state):
            return {"kind": "input_status", "utc": utc,
                    "data": {"source": "esp:d", "state": state, "detail": ""}}

        breaks = journal_breaks([note("2026-10-10T00:00:00Z", "offline"),
                                 note("2026-10-10T00:00:05Z", "trace_dropped"),
                                 note("2026-10-10T00:00:30Z", "online")])
        self.assertEqual(len(breaks), 1)
        self.assertEqual(breaks[0].end_s - breaks[0].start_s, 30.0)


class HubSequenceTests(unittest.TestCase):
    def test_snapshot_counts_seq_gaps_and_shows_the_mock_esp(self) -> None:
        scratch = ROOT / "tmp"
        scratch.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch) as tmp:
            clock, recorder, hub, room = simulate.build(str(Path(tmp) / "s.sqlite3"),
                                                        ai=False, llm=False)
            try:
                other = MockLight(clock, on=False, device_id="esp32s3-0f0f0f")
                payloads = [other.apply("LOCAL", c) for c in ("ON", "OFF", "ON", "OFF")]
                for payload in payloads[:2] + payloads[3:]:  # seq 3 never arrives
                    hub.on_trace(payload)
                    clock.advance(1.0)
                snap = hub.snapshot()
            finally:
                recorder.close()
        self.assertEqual(snap["sequence"].get("gap"), 1)
        esp = snap["devices"]["esp"]["esp32s3-a1b2c3"]
        self.assertEqual((esp["online"], esp["fw_version"], esp["trace_dropped"]),
                         (True, "mock", 0))
        self.assertNotIn("rssi", esp)  # a mock has no radio


if __name__ == "__main__":
    unittest.main()
