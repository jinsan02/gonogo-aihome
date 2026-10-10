"""ESP32-S3 status messages (contract 5.4) kept as the dashboard view (contract 8).

Status is retained and refreshed every 10 s; the Last Will is ``{"online": false}``,
so fields missing from a message keep their last known value within one boot.
Only typed, known fields are kept. ``online`` is reachability only: it never
stands in for a new CASE Source observation.
"""

from __future__ import annotations

import math
from typing import Any

STALE_S = 30.0  # three missed 10 s refreshes while still marked online

INT_FIELDS = ("rssi", "fabrics", "last_seq", "trace_dropped", "pase_commands", "free_heap")
STR_FIELDS = ("boot_id", "fw_version")


def clean_status(status: dict) -> dict[str, Any]:
    """Keep ``online`` plus the contract fields whose type is right; drop the rest."""

    out: dict[str, Any] = {"online": bool(status["online"])}
    for key in INT_FIELDS:
        if type(status.get(key)) is int:
            out[key] = status[key]
    uptime = status.get("uptime_s")
    if type(uptime) in (int, float) and math.isfinite(uptime) and uptime >= 0:
        out["uptime_s"] = uptime
    for key in STR_FIELDS:
        if isinstance(status.get(key), str):
            out[key] = status[key][:32]
    return out


class EspStatusBoard:
    """Latest status per ``device_id``; reports changes worth journaling."""

    def __init__(self) -> None:
        self._devices: dict[str, dict[str, Any]] = {}

    def update(self, device: str, status: dict, now: float) -> list[tuple[str, str]]:
        """Merge one status message; return ``(state, detail)`` notes.

        Notes: ``online``/``offline`` on every change (export reads these as
        input outages) and ``trace_dropped`` when the device's drop counter
        rises within one boot (contract 5.3.5: Traces lost on the device).
        """

        fresh = clean_status(status)
        prev = self._devices.get(device, {})
        new_boot = "boot_id" in fresh and fresh["boot_id"] != prev.get("boot_id")
        base = {} if new_boot else dict(prev)  # a reboot restarts seq and counters
        notes: list[tuple[str, str]] = []
        if prev.get("online") != fresh["online"]:
            notes.append(("online" if fresh["online"] else "offline", ""))
        dropped_before = base.get("trace_dropped", 0)
        merged = {**base, **fresh, "at_s": now}
        if merged.get("trace_dropped", 0) > dropped_before:
            notes.append(("trace_dropped", str(merged["trace_dropped"])))
        self._devices[device] = merged
        return notes

    def view(self, now: float) -> dict[str, dict[str, Any]]:
        out = {}
        for device, s in self._devices.items():
            age = now - s["at_s"]
            view = {k: v for k, v in s.items() if k != "at_s"}
            view.update(age_s=round(age, 1), stale=bool(s["online"] and age > STALE_S))
            out[device] = view
        return out
