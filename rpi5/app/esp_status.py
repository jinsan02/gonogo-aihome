"""The three ESP32-S3 boards on the dashboard (contract 5.4 status, contract 8 view).

Roles: ESP #1 light (Trace), ESP #2 pressure (automation B), ESP #3 lux
(automation A). A role's device comes from ``[esp]`` in ``hub.toml`` or, while
that is empty, from the topic the device publishes on. Every role keeps a row
even before anything is heard, so a silent board is visible.

Status is retained and refreshed every 10 s; the Last Will is ``{"online": false}``,
so fields missing from a message keep their last known value within one boot.
Only typed, known fields are kept. ``online`` is reachability only: it never
stands in for a new CASE Source observation.
"""

from __future__ import annotations

import math
from typing import Any

STALE_S = 30.0  # three missed 10 s status refreshes while still marked online
MAX_DEVICES = 16  # topic names are device-chosen; bound what the screen tracks

ROLES = ("light", "pressure", "lux")
TOPIC_ROLE = {"trace": "light", "pressure": "pressure", "lux": "lux"}

INT_FIELDS = ("rssi", "fabrics", "last_seq", "trace_dropped", "pase_commands", "free_heap",
              "source_unresolved")  # E15: commands seen whose Fabric the hook could not find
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
    """Latest status and last message per device; one screen row per role."""

    def __init__(self, expected: dict[str, str] | None = None, *,
                 sensor_stale_s: float = 10.0, matter_roles: tuple[str, ...] = ()) -> None:
        self._expected = {role: dev for role, dev in (expected or {}).items()
                          if role in ROLES and dev}
        self._matter_roles = frozenset(matter_roles)  # reported over Matter, not MQTT
        self._sensor_stale_s = sensor_stale_s
        self._devices: dict[str, dict[str, Any]] = {}
        self._seen: dict[str, dict[str, tuple[float, float | None]]] = {}

    def _room_for(self, device: str) -> bool:
        known = device in self._devices or device in self._seen
        return known or len(set(self._devices) | set(self._seen)) < MAX_DEVICES

    def update(self, device: str, status: dict, now: float) -> list[tuple[str, str]]:
        """Merge one status message; return ``(state, detail)`` notes.

        Notes: ``online``/``offline`` on every change (export reads these as
        input outages) and ``trace_dropped`` when the device's drop counter
        rises within one boot (contract 5.3.5: Traces lost on the device).
        """

        if not self._room_for(device):
            return []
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

    def observe(self, device: str, kind: str, now: float, value: float | None = None) -> None:
        """A trace / pressure / lux message from ``device`` (topic level 3)."""

        if kind in TOPIC_ROLE and self._room_for(device):
            self._seen.setdefault(device, {})[kind] = (now, value)

    def _device_for(self, role: str, taken: set[str]) -> str | None:
        if role in self._expected:
            return self._expected[role]
        kind = next(k for k, r in TOPIC_ROLE.items() if r == role)
        heard = [(seen[kind][0], dev) for dev, seen in self._seen.items()
                 if kind in seen and dev not in taken]
        return max(heard)[1] if heard else None

    def _row(self, role: str | None, device: str | None, now: float) -> dict[str, Any]:
        row: dict[str, Any] = {"role": role, "device_id": device,
                               "configured": device is not None and self._expected.get(role) == device}
        status = self._devices.get(device) if device else None
        seen = self._seen.get(device, {}) if device else {}
        if status:
            row.update({k: v for k, v in status.items() if k != "at_s"})
            row["status_age_s"] = round(now - status["at_s"], 1)
        if role is None:  # heard, but no demo role: listed so it is not silently ignored
            health = self._health(role, status, None, now) if status else "unassigned"
            row.update(topics=sorted(seen), health="unassigned" if health == "ok" else health)
            return row
        kind =next((k for k, r in TOPIC_ROLE.items() if r == role), None)
        if kind in seen:
            at, value = seen[kind]
            row["message_age_s"] = round(now - at, 1)
            if role != "light":
                row["value"] = value
        other = sorted(k for k in seen if TOPIC_ROLE[k] != role)
        if other:
            row["unexpected_topics"] = other  # e.g. the "lux" board publishing pressure
        row["health"] = self._health(role, status, seen.get(kind) if kind else None, now)
        return row

    def _health(self, role, status, message, now) -> str:
        if status is None and message is None:
            # Silence on MQTT is expected for a Matter-only board; the hub cannot see it here.
            return "matter_only" if role in self._matter_roles else "never_seen"
        if status is not None and not status["online"]:
            return "offline"
        if status is not None and now - status["at_s"] > STALE_S:
            return "status_stale"
        if role in ("pressure", "lux") and (
                message is None or now - message[0] > self._sensor_stale_s):
            return "value_stale"  # automations treat the sensor as stale too
        if status is None and role == "light":
            return "no_status"  # Traces are event-driven; only status shows the light is alive
        return "ok"

    def view(self, now: float) -> list[dict[str, Any]]:
        """One row per role (light, pressure, lux), then devices with no role."""

        rows, taken = [], set(self._expected.values())
        for role in ROLES:
            device = self._device_for(role, taken)
            if device:
                taken.add(device)
            rows.append(self._row(role, device, now))
        for device in sorted((set(self._devices) | set(self._seen)) - taken):
            rows.append(self._row(None, device, now))
        return rows
