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
from rpi5.app.esp_status import MAX_DEVICES, STALE_S, EspStatusBoard, clean_status  # noqa: E402
from rpi5.mocks.demo_room import MockLight  # noqa: E402
from train.export import journal_breaks  # noqa: E402

STATUS = {"online": True, "device_id": "esp32s3-a1b2c3", "boot_id": "5e1f0a3c",
          "uptime_s": 812, "rssi": -58, "free_heap": 151232, "fabrics": 2,
          "last_seq": 41, "trace_dropped": 0, "pase_commands": 0, "fw_version": "0.3.1"}


LIGHT, PRESSURE, LUX = "esp32s3-a1b2c3", "esp32s3-b2b2b2", "esp32s3-c3c3c3"
EXPECTED = {"light": LIGHT, "pressure": PRESSURE, "lux": LUX}


def rows(board: EspStatusBoard, now: float) -> dict:
    return {row["role"] or row["device_id"]: row for row in board.view(now)}


class EspStatusBoardTests(unittest.TestCase):
    def test_contract_fields_reach_the_light_row(self) -> None:
        board = EspStatusBoard(EXPECTED)
        self.assertEqual(board.update(LIGHT, STATUS, 10.0), [("online", "")])
        light = rows(board, 12.0)["light"]
        self.assertEqual((light["rssi"], light["last_seq"], light["trace_dropped"], light["fabrics"]),
                         (-58, 41, 0, 2))
        self.assertEqual((light["status_age_s"], light["health"], light["configured"]),
                         (2.0, "ok", True))

    def test_three_roles_have_rows_before_anything_is_heard(self) -> None:
        view = EspStatusBoard(EXPECTED).view(0.0)
        self.assertEqual([(r["role"], r["device_id"], r["health"]) for r in view],
                         [("light", LIGHT, "never_seen"), ("pressure", PRESSURE, "never_seen"),
                          ("lux", LUX, "never_seen")])
        unknown = EspStatusBoard().view(0.0)
        self.assertEqual([(r["role"], r["device_id"]) for r in unknown],
                         [("light", None), ("pressure", None), ("lux", None)])

    def test_roles_are_learned_from_topics_when_not_configured(self) -> None:
        board = EspStatusBoard(sensor_stale_s=10.0)
        board.observe(PRESSURE, "pressure", 1.0, 2410.0)
        board.observe(LUX, "lux", 1.0, 12.0)
        board.observe(LIGHT, "trace", 1.0)
        view = rows(board, 3.0)
        self.assertEqual((view["pressure"]["device_id"], view["pressure"]["value"],
                          view["pressure"]["configured"]), (PRESSURE, 2410.0, False))
        self.assertEqual(view["lux"]["health"], "ok")  # fresh values, no status needed
        self.assertEqual(view["light"]["health"], "no_status")  # Trace is not a heartbeat

    def test_sensor_values_going_quiet_is_shown(self) -> None:
        board = EspStatusBoard(EXPECTED, sensor_stale_s=10.0)
        board.update(PRESSURE, {"online": True}, 0.0)
        board.observe(PRESSURE, "pressure", 0.0, 2410.0)
        self.assertEqual(rows(board, 5.0)["pressure"]["health"], "ok")
        self.assertEqual(rows(board, 11.0)["pressure"]["health"], "value_stale")

    def test_wrong_topic_and_unknown_boards_are_listed(self) -> None:
        board = EspStatusBoard(EXPECTED)
        board.observe(LUX, "pressure", 0.0, 1.0)            # lux board publishing pressure
        board.observe("esp32s3-dddddd", "lux", 0.0, 3.0)    # a fourth board
        view = rows(board, 1.0)
        self.assertEqual(view["lux"]["unexpected_topics"], ["pressure"])
        self.assertEqual(view["esp32s3-dddddd"]["health"], "unassigned")

    def test_wrong_types_and_unknown_fields_are_dropped(self) -> None:
        cleaned = clean_status({"online": True, "rssi": "-58", "last_seq": True,
                                "trace_dropped": 1.5, "uptime_s": float("nan"),
                                "boot_id": "x" * 99, "evil": "<script>"})
        self.assertEqual(cleaned, {"online": True, "boot_id": "x" * 32})

    def test_last_will_keeps_the_last_known_counters(self) -> None:
        board = EspStatusBoard(EXPECTED)
        board.update(LIGHT, STATUS, 0.0)
        self.assertEqual(board.update(LIGHT, {"online": False}, 5.0), [("offline", "")])
        light = rows(board, 5.0)["light"]
        self.assertEqual((light["online"], light["last_seq"], light["rssi"], light["health"]),
                         (False, 41, -58, "offline"))

    def test_rising_trace_dropped_is_noted_once_and_a_reboot_resets(self) -> None:
        board = EspStatusBoard(EXPECTED)
        board.update(LIGHT, STATUS, 0.0)
        self.assertEqual(board.update(LIGHT, {**STATUS, "trace_dropped": 3}, 10.0),
                         [("trace_dropped", "3")])
        self.assertEqual(board.update(LIGHT, {**STATUS, "trace_dropped": 3}, 20.0), [])
        rebooted = {**STATUS, "boot_id": "77aa0011", "last_seq": 1, "trace_dropped": 0}
        self.assertEqual(board.update(LIGHT, rebooted, 30.0), [])
        self.assertEqual(rows(board, 30.0)["light"]["last_seq"], 1)

    def test_silent_but_online_board_turns_stale(self) -> None:
        board = EspStatusBoard(EXPECTED)
        board.update(LIGHT, STATUS, 0.0)
        self.assertEqual(rows(board, STALE_S + 1)["light"]["health"], "status_stale")

    def test_matter_only_board_is_not_shown_as_silent(self) -> None:
        board = EspStatusBoard(EXPECTED, matter_roles=("lux",))
        self.assertEqual(rows(board, 0.0)["lux"]["health"], "matter_only")
        board.observe(LUX, "lux", 0.0, 500.0)  # if it ever does publish lux, judge the values
        self.assertEqual(rows(board, 1.0)["lux"]["health"], "ok")

    def test_unresolved_source_counter_reaches_the_light_row(self) -> None:
        board = EspStatusBoard(EXPECTED)
        board.update(LIGHT, {**STATUS, "source_unresolved": 2}, 0.0)
        self.assertEqual(rows(board, 0.0)["light"]["source_unresolved"], 2)

    def test_tracked_boards_are_bounded(self) -> None:
        board = EspStatusBoard()
        for i in range(40):
            board.observe(f"esp32s3-{i:06x}", "lux", 0.0, 1.0)
        self.assertEqual(len(board.view(0.0)), 3 + MAX_DEVICES - 1)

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
        esp = {row["role"]: row for row in snap["devices"]["esp"]}
        self.assertEqual(sorted(esp), ["light", "lux", "pressure"])
        self.assertEqual((esp["light"]["online"], esp["light"]["fw_version"],
                          esp["light"]["trace_dropped"]), (True, "mock", 0))
        self.assertNotIn("rssi", esp["light"])  # a mock has no radio
        self.assertEqual({row["health"] for row in esp.values()}, {"ok"})


if __name__ == "__main__":
    unittest.main()
