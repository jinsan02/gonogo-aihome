from __future__ import annotations

import unittest

from scripts.rpi5.judge_relay import Projection


class JudgeRelayTests(unittest.TestCase):
    def test_projection_removes_private_identifiers_and_keeps_explanation(self) -> None:
        p = Projection()
        p.apply({"type": "state", "state": {
            "scene": "C", "scene_started_at_s": 10.0, "now_mono_s": 52.0,
            "a_paused_until": 70.0, "light_on": False,
            "scene_decisions": {"Go": 1, "No-Go": 1, "Hold": 1},
            "devices": {"esp": [{"role": "pressure", "value": 800,
                                    "device_id": "must-not-leak"}]},
        }})
        p.apply({"type": "event", "event": {"kind": "trace", "at_mono_s": 50.0,
            "data": {"receipt_id": "private-receipt", "candidate": "A", "command": "ON",
                     "pre": False, "post": True, "delta_t_s": 4.0}}})
        p.apply({"type": "event", "event": {"kind": "decision", "at_mono_s": 50.1,
            "data": {"receipt_id": "private-receipt", "decision": "No-Go",
                     "reason": "alternate_reversal", "gap_s": 4.0,
                     "ai": {"p_repeat": 0.93, "confidence": 0.88, "ai_source": "nrf"}}}})
        p.apply({"type": "event", "event": {"kind": "a_paused", "at_mono_s": 50.2,
            "data": {"until_mono_s": 70.0}}})
        out = p.export()
        self.assertEqual(out["decision"]["label"], "No-Go")
        self.assertEqual(out["automation"]["pause_remaining_s"], 18.0)
        self.assertEqual(out["timeline"][0]["elapsed_s"], 40.0)
        self.assertEqual(out["devices"]["pressure"], 800)
        rendered = repr(out)
        self.assertNotIn("must-not-leak", rendered)
        self.assertNotIn("private-receipt", rendered)

    def test_unknown_source_is_not_published_verbatim(self) -> None:
        p = Projection()
        p.apply({"type": "event", "event": {"kind": "trace", "at_mono_s": 1.0,
            "data": {"receipt_id": "r", "candidate": "esp32s3-secret", "command": "OFF",
                     "pre": True, "post": False, "delta_t_s": 2.0}}})
        self.assertEqual(p.export()["interaction"]["source"], "UNKNOWN")


if __name__ == "__main__":
    unittest.main()
