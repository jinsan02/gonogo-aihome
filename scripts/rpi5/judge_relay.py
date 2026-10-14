#!/usr/bin/env python3
"""Relay a sanitized judge view from the local Pi dashboard to HTTPS.

No command, credential, device id, IP address, raw payload, or operator token is copied.
The relay consumes the read-only SSE endpoint and publishes a short-lived projection.
"""

from __future__ import annotations

import argparse
import json
import os
import threading
import time
import urllib.error
import urllib.request
from collections import deque
from datetime import datetime, timezone
from typing import Any

ALLOWED_SOURCES = {"A", "B", "LOCAL", "GROUP", "UNKNOWN"}


class Projection:
    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.state: dict[str, Any] = {}
        self.decision: dict[str, Any] = {}
        self.interaction: dict[str, Any] = {}
        self.ai: dict[str, Any] = {"available": False}
        self.llm: dict[str, Any] = {"called": False}
        self.action = "현재 명령 처리"
        self.timeline: deque[dict[str, Any]] = deque(maxlen=8)
        self.by_receipt: dict[str, dict[str, Any]] = {}

    def apply(self, message: dict[str, Any]) -> None:
        with self.lock:
            if message.get("type") == "state":
                self.state = message.get("state") or {}
                return
            event = message.get("event") or {}
            kind, data = event.get("kind"), event.get("data") or {}
            if kind == "scene_reset":
                self.decision, self.interaction = {}, {}
                self.ai, self.llm = {"available": False}, {"called": False}
                self.action, self.timeline, self.by_receipt = "현재 명령 처리", deque(maxlen=8), {}
            elif kind == "trace":
                source = data.get("candidate") or data.get("source_class") or "UNKNOWN"
                source = source if source in ALLOWED_SOURCES else "UNKNOWN"
                item = {"receipt_id": data.get("receipt_id"), "source": source,
                        "command": data.get("command"), "pre": bool(data.get("pre")),
                        "post": bool(data.get("post")), "gap_s": data.get("delta_t_s"),
                        "at_mono_s": event.get("at_mono_s"), "decision": None}
                self.interaction = dict(item)
                self.timeline.appendleft(item)
                if item["receipt_id"]:
                    self.by_receipt[item["receipt_id"]] = item
            elif kind == "decision":
                self.decision = {"label": data.get("decision"), "reason": data.get("reason"),
                                 "reason_text": data.get("reason"), "gap_s": data.get("gap_s")}
                ai = data.get("ai") or {}
                self.ai = {"available": ai.get("p_repeat") is not None,
                           "p_repeat": ai.get("p_repeat"), "confidence": ai.get("confidence"),
                           "source": ai.get("ai_source")}
                item = self.by_receipt.get(data.get("receipt_id"))
                if item:
                    item["decision"] = data.get("decision")
            elif kind == "hold_requested":
                self.llm = {"called": bool(data.get("llm_called")), "status": "판단 요청 중"}
            elif kind == "hold_resolved":
                self.llm = {"called": bool(data.get("llm_called")), "status": data.get("status"),
                            "action": data.get("action")}
            elif kind == "a_paused":
                self.action = "A의 다음 Command 생성 정지"
            elif kind == "a_pause_expired":
                self.action = "A 정지 종료 · 자동화 복구"

    def export(self) -> dict[str, Any]:
        with self.lock:
            state = dict(self.state)
            devices = state.get("devices") or {}
            esp = devices.get("esp") or []
            values = {x.get("role"): x.get("value") for x in esp if isinstance(x, dict)}
            now = state.get("now_mono_s") or 0
            until = state.get("a_paused_until") or 0
            start = state.get("scene_started_at_s")
            timeline = []
            for item in self.timeline:
                timeline.append({k: v for k, v in {
                    "source": item.get("source"), "command": item.get("command"),
                    "pre": item.get("pre"), "post": item.get("post"),
                    "decision": item.get("decision"),
                    "elapsed_s": (item.get("at_mono_s") - start) if start and item.get("at_mono_s") else None,
                }.items() if v is not None})
            return {
                "schema_version": "1.0", "published_at": datetime.now(timezone.utc).isoformat(),
                "scene": {"name": state.get("scene")},
                "decision": dict(self.decision), "interaction": {k: v for k, v in self.interaction.items()
                    if k in {"source", "command", "pre", "post", "gap_s"}},
                "ai": dict(self.ai), "llm": dict(self.llm),
                "automation": {"pause_remaining_s": max(0, until - now), "action": self.action},
                "devices": {"light": "ON" if state.get("light_on") is True else "OFF" if state.get("light_on") is False else "—",
                            "pressure": values.get("pressure"), "lux": values.get("lux")},
                "counts": dict(state.get("scene_decisions") or {}), "timeline": timeline,
            }


def read_sse(source: str, projection: Projection, stop: threading.Event) -> None:
    url = source.rstrip("/") + "/events"
    while not stop.is_set():
        try:
            request = urllib.request.Request(url, headers={"Accept": "text/event-stream"})
            with urllib.request.urlopen(request, timeout=30) as response:
                for raw in response:
                    if stop.is_set():
                        return
                    line = raw.decode("utf-8").strip()
                    if line.startswith("data: "):
                        projection.apply(json.loads(line[6:]))
        except (OSError, ValueError, urllib.error.URLError):
            stop.wait(1)


def publish(target: str, token: str, payload: dict[str, Any]) -> None:
    body = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    request = urllib.request.Request(target, data=body, method="POST", headers={
        "Authorization": f"Bearer {token}", "Content-Type": "application/json",
        "User-Agent": "gonogo-judge-relay/1.0",
    })
    with urllib.request.urlopen(request, timeout=5) as response:
        if response.status != 202:
            raise OSError(f"publish status {response.status}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Relay the sanitized judge dashboard state")
    parser.add_argument("--source", default="http://127.0.0.1:18081")
    parser.add_argument("--target", required=True)
    parser.add_argument("--interval", type=float, default=1.0)
    parser.add_argument("--once", action="store_true")
    args = parser.parse_args()
    token = os.environ.get("GONOGO_JUDGE_INGEST_TOKEN", "")
    if len(token) < 24:
        raise SystemExit("set GONOGO_JUDGE_INGEST_TOKEN (at least 24 characters)")
    projection, stop = Projection(), threading.Event()
    reader = threading.Thread(target=read_sse, args=(args.source, projection, stop), daemon=True)
    reader.start()
    try:
        while True:
            time.sleep(max(0.25, args.interval))
            publish(args.target, token, projection.export())
            print("judge snapshot published", flush=True)
            if args.once:
                return 0
    except KeyboardInterrupt:
        return 0
    finally:
        stop.set()


if __name__ == "__main__":
    raise SystemExit(main())
