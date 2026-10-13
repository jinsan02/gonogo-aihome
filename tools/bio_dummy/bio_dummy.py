#!/usr/bin/env python3
"""시연용 심박·호흡 더미 — 생성, 수면 판정 확인, MQTT 재생.

실측 데이터가 아니다. 본선 시연 시나리오 v2.0(생체 추가)의 고정 시점에 맞춰
만든 재생용 값이며, 화면과 발표에서 반드시 "시연용 더미"로 표시한다.
실제 수면 진입은 수 분이 걸리므로 시연에서는 약 10초로 압축했다.

표준 라이브러리만 쓴다. MQTT 재생은 Pi에 이미 있는 mosquitto_pub을 부른다.

사용법
  python3 bio_dummy.py csv                      # main(A안)·toss(B안) CSV 두 개를 이 파일 옆에 생성 + 판정 시점 출력
  python3 bio_dummy.py check --variant main     # 1초 단위 값과 판정 상태 출력
  python3 bio_dummy.py replay --variant main --host 192.168.0.13 [--port 1883] [--dry-run]
      MQTT 계정이 필요하면 환경변수 MQTT_USER / MQTT_PASS 로 넘긴다(파일에 적지 않음).

MQTT 형식 (기존 압력·조도와 같은 규칙: 주제 하나에 값 하나)
  gonogo/v1/bio-dummy/hr  {"value": 59, "seq": 41, "boot_id": "dummy-main", "dummy": true}
  gonogo/v1/bio-dummy/rr  {"value": 12.1, "seq": 41, "boot_id": "dummy-main", "dummy": true}
  운영자가 시연 화면으로 전환하는 순간(D 0:00)에 replay를 시작한다. 1초마다 1건.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
import random
import subprocess
import sys
import time
from dataclasses import dataclass

DURATION_S = 116          # D 0:00 ~ D 1:55, 1초 간격
TOPIC_PREFIX = "gonogo/v1/bio-dummy"

# ---------------------------------------------------------------- 수면 판정
# 허브에 그대로 옮길 기준. 판정 규칙(Go/No-Go)은 여전히 전구 기록만 본다.
# 이 값은 자동화 B의 조건(누움 AND 수면)과 '생체 Hold' 질문에만 쓴다.
SLEEP_HR_AT_OR_BELOW = 62     # 심박(회/분)
SLEEP_RR_AT_OR_BELOW = 13.0   # 호흡(회/분)
AWAKE_HR_AT_OR_ABOVE = 68
AWAKE_RR_AT_OR_ABOVE = 15.0
SETTLE_S = 3                  # 같은 쪽 조건이 3초 이어져야 상태가 바뀜


@dataclass
class BioStateDetector:
    """깨어 ↔ 수면, 히스테리시스(사이 구간은 이전 상태 유지) + 3초 유지."""

    state: str = "awake"
    _candidate: str | None = None
    _since: int | None = None

    def update(self, t: int, hr: float, rr: float) -> str:
        if hr <= SLEEP_HR_AT_OR_BELOW and rr <= SLEEP_RR_AT_OR_BELOW:
            observed = "asleep"
        elif hr >= AWAKE_HR_AT_OR_ABOVE or rr >= AWAKE_RR_AT_OR_ABOVE:
            observed = "awake"
        else:
            observed = None
        if observed is None or observed == self.state:
            self._candidate, self._since = None, None
        elif observed != self._candidate:
            self._candidate, self._since = observed, t
        if self._candidate is not None and t - self._since >= SETTLE_S:
            self.state, self._candidate, self._since = self._candidate, None, None
        return self.state


@dataclass
class WakeCandidate:
    """A 정지 중에만 쓰는 '깨어남 후보' 신호 → 생체 Hold(LLM 질문) 1건.

    심박 또는 호흡이 깨어 쪽 값(68회 이상 / 15회 이상)을 2초 연속 보이면 신호를
    한 번 낸다. 값이 다시 수면 범위로 돌아와야 다음 신호를 낼 수 있다.
    해제할지(정지 풀기) 말지(정지 유지)는 규칙이 아니라 LLM이 고른다.
    """

    need_s: int = 2
    _run: int = 0
    _armed: bool = True

    def update(self, hr: float, rr: float) -> bool:
        if hr <= SLEEP_HR_AT_OR_BELOW and rr <= SLEEP_RR_AT_OR_BELOW:
            self._armed, self._run = True, 0
            return False
        if hr >= AWAKE_HR_AT_OR_ABOVE or rr >= AWAKE_RR_AT_OR_ABOVE:
            self._run += 1
        else:
            self._run = 0
        if self._armed and self._run >= self.need_s:
            self._armed = False
            return True
        return False


def llm_facts(rows: list[dict], t: int) -> dict:
    """생체 Hold 때 허브가 계산해 LLM에 넘길 사실(작은 모델이 계산하지 않게)."""

    base = [r for r in rows if t - 12 <= r["d_s"] < t - 2] or rows[:1]
    hr0 = sum(r["hr_bpm"] for r in base) / len(base)
    rr0 = sum(r["rr_bpm"] for r in base) / len(base)
    now = rows[t]
    return {
        "hr_rise": round(now["hr_bpm"] - hr0, 1),
        "rr_rise": round(now["rr_bpm"] - rr0, 1),
        "both_rising": now["hr_bpm"] - hr0 >= 8 and now["rr_bpm"] - rr0 >= 2,
        "lying": True,
    }


# ---------------------------------------------------------------- 곡선
def _smooth(x: float) -> float:
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _ramp(t: float, t0: float, t1: float, a: float, b: float) -> float:
    return a + (b - a) * _smooth((t - t0) / (t1 - t0))


# 구간: (시작, 끝, 이름). 끝은 포함하지 않음.
PHASES = {
    "main": [
        (0, 28, "깨어 있음"),
        (28, 36, "잠드는 중"),
        (36, 65, "수면"),
        (65, 70, "깨는 중"),
        (70, DURATION_S, "깨어 있음"),
    ],
    "toss": [
        (0, 28, "깨어 있음"),
        (28, 36, "잠드는 중"),
        (36, 58, "수면"),
        (58, 62, "뒤척임"),
        (62, 72, "수면"),
        (72, 77, "깨는 중"),
        (77, DURATION_S, "깨어 있음"),
    ],
}

AWAKE_HR, AWAKE_RR = 77.0, 16.6
SLEEP_HR, SLEEP_RR = 59.0, 12.1


def _phase(variant: str, t: int) -> str:
    for start, end, name in PHASES[variant]:
        if start <= t < end:
            return name
    return PHASES[variant][-1][2]


def build(variant: str, seed: int = 20261015) -> list[dict]:
    if variant not in PHASES:
        raise ValueError("variant는 main 또는 toss")
    rng = random.Random(f"{seed}-{variant}")
    wake_start = 65 if variant == "main" else 72
    wake_end = 70 if variant == "main" else 77
    rows, det, cand = [], BioStateDetector(), WakeCandidate()
    for t in range(DURATION_S):
        phase = _phase(variant, t)
        if t < 28:                                   # 깨어: 크게 흔들림
            hr = AWAKE_HR + 2.2 * math.sin(t / 3.1) + rng.uniform(-1.8, 1.8)
            rr = AWAKE_RR + 0.8 * math.sin(t / 4.3) + rng.uniform(-0.7, 0.7)
        elif t < 36:                                 # 잠드는 중: 내려가며 흔들림이 줄어듦
            k = 1 - _smooth((t - 28) / 8)
            hr = _ramp(t, 28, 36, AWAKE_HR, SLEEP_HR) + rng.uniform(-1.2, 1.2) * k
            rr = _ramp(t, 28, 36, AWAKE_RR, SLEEP_RR) + rng.uniform(-0.4, 0.4) * k
        elif t < wake_start:                         # 수면: 낮고 규칙적
            hr = SLEEP_HR + 0.8 * math.sin(t / 5.0) + rng.uniform(-0.6, 0.6)
            rr = SLEEP_RR + 0.15 * math.sin(t / 6.0) + rng.uniform(-0.15, 0.15)
            if phase == "뒤척임":                     # 심박만 잠깐 튐, 호흡은 그대로 규칙적
                hr = [66.0, 71.0, 72.0, 70.0][t - 58]
        elif t < wake_end:                           # 깨는 중: 심박·호흡 같이 오름, 호흡 불규칙
            hr = _ramp(t, wake_start, wake_end, SLEEP_HR, AWAKE_HR + 1) + rng.uniform(-1.0, 1.0)
            rr = _ramp(t, wake_start, wake_end, SLEEP_RR, AWAKE_RR + 0.6) + rng.uniform(-0.6, 0.6)
        else:                                        # 다시 깨어 있음
            hr = AWAKE_HR + 1 + 2.4 * math.sin(t / 2.9) + rng.uniform(-1.8, 1.8)
            rr = AWAKE_RR + 0.6 + 0.9 * math.sin(t / 3.7) + rng.uniform(-0.8, 0.8)
        hr_i = int(round(hr))
        rr_r = round(rr, 1)
        state = det.update(t, hr_i, rr_r)
        # 깨어남 후보는 잠든 뒤(A 정지가 걸린 구간)에만 의미가 있다.
        wake = cand.update(hr_i, rr_r) if t >= 45 else False
        rows.append({
            "d_s": t,
            "d_clock": f"{t // 60}:{t % 60:02d}",
            "hr_bpm": hr_i,
            "rr_bpm": rr_r,
            "phase": phase,
            "state_by_rule": "수면" if state == "asleep" else "깨어",
            "wake_candidate": wake,
            "dummy": True,
        })
    return rows


def candidates(rows: list[dict]) -> list[tuple[str, dict]]:
    return [(r["d_clock"], llm_facts(rows, r["d_s"])) for r in rows if r["wake_candidate"]]


def flips(rows: list[dict]) -> list[tuple[str, str, str]]:
    out, prev = [], rows[0]["state_by_rule"]
    for r in rows[1:]:
        if r["state_by_rule"] != prev:
            out.append((r["d_clock"], prev, r["state_by_rule"]))
            prev = r["state_by_rule"]
    return out


def write_csv(variant: str, path: str) -> list[dict]:
    rows = build(variant)
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    return rows


# ---------------------------------------------------------------- 재생
def replay(variant: str, host: str, port: int, dry_run: bool) -> int:
    rows = build(variant)
    base = ["mosquitto_pub", "-h", host, "-p", str(port), "-q", "1"]
    user, password = os.environ.get("MQTT_USER"), os.environ.get("MQTT_PASS")
    if user:
        base += ["-u", user]
    if password:
        base += ["-P", password]
    boot = f"dummy-{variant}"
    start = time.monotonic()
    for row in rows:
        wait = start + row["d_s"] - time.monotonic()
        if wait > 0:
            time.sleep(wait)
        for key, topic in (("hr_bpm", "hr"), ("rr_bpm", "rr")):
            payload = json.dumps({"value": row[key], "seq": row["d_s"], "boot_id": boot, "dummy": True})
            argv = base + ["-t", f"{TOPIC_PREFIX}/{topic}", "-m", payload]
            if dry_run:
                print(f"D {row['d_clock']}  {TOPIC_PREFIX}/{topic}  {payload}")
            else:
                result = subprocess.run(argv, capture_output=True, text=True)
                if result.returncode != 0:
                    print(f"[재생 실패] D {row['d_clock']} {topic}: {result.stderr.strip()}", file=sys.stderr)
                    return 1
        if not dry_run:
            print(f"D {row['d_clock']}  심박 {row['hr_bpm']:>3}  호흡 {row['rr_bpm']:>4}  {row['state_by_rule']}", flush=True)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="시연용 심박·호흡 더미")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("csv")
    c = sub.add_parser("check")
    c.add_argument("--variant", choices=PHASES, default="main")
    r = sub.add_parser("replay")
    r.add_argument("--variant", choices=PHASES, default="main")
    r.add_argument("--host", required=True)
    r.add_argument("--port", type=int, default=1883)
    r.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    if args.cmd == "csv":
        for v in PHASES:
            path = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"bio_dummy_{v}.csv")
            rows = write_csv(v, path)
            print(f"{path}: {len(rows)}행")
            for clock, a, b in flips(rows):
                print(f"   D {clock}  수면 판정 {a} → {b}")
            for clock, facts in candidates(rows):
                print(f"   D {clock}  깨어남 후보(생체 Hold) {facts}")
        return 0
    if args.cmd == "check":
        rows = build(args.variant)
        for row in rows:
            print(f"D {row['d_clock']}  심박 {row['hr_bpm']:>3}  호흡 {row['rr_bpm']:>4}  {row['phase']:<5} → {row['state_by_rule']}")
        print("상태 바뀌는 시점:", flips(rows))
        print("깨어남 후보:", candidates(rows))
        return 0
    return replay(args.variant, args.host, args.port, args.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())
