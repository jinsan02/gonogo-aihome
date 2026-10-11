"""Generate slide figures (SVG, 1600x900) from ledger / Pi journal values.

Usage: python figs.py <out_dir>
"""
import pathlib
import sys
from html import escape

OUT = pathlib.Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)

W, H = 1600, 900
FONT = "'Malgun Gothic','Segoe UI',system-ui,sans-serif"
SURF, INK, INK2, MUTED, GRID, BASE = "#fcfcfb", "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7"
A, B, LOCAL = "#2a78d6", "#eb6834", "#1baf7a"          # validated categorical slots 1-3
GO, HOLD, NOGO = "#0ca30c", "#fab219", "#d03b3b"       # status palette (always with a label)
SRC = {"LOCAL": LOCAL, "A": A, "B": B}


def t(x, y, s, size=18, weight=400, fill=INK, anchor="start", extra=""):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}" {extra}>{escape(s)}</text>')


def r(x, y, w, h, fill, rx=4, stroke="none", sw=0, extra=""):
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}" {extra}/>')


def ln(x1, y1, x2, y2, stroke=GRID, sw=1, dash="", marker=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    m = f' marker-end="url(#{marker})"' if marker else ""
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{sw}"{d}{m}/>'


def path(d, stroke, sw=2, dash="", marker="", fill="none"):
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    m = f' marker-end="url(#{marker})"' if marker else ""
    return f'<path d="{d}" stroke="{stroke}" stroke-width="{sw}" fill="{fill}"{ds}{m}/>'


def chip(cx, cy, label, color, w=78):
    # status chip: colored dot + label in ink (never color alone)
    return (r(cx - w / 2, cy - 16, w, 32, SURF, rx=16, stroke=color, sw=2)
            + f'<circle cx="{cx - w / 2 + 15:.1f}" cy="{cy:.1f}" r="5" fill="{color}"/>'
            + t(cx + 7, cy + 6, label, 16, 700, INK, "middle"))


def svg(body, defs=""):
    markers = "".join(
        f'<marker id="m{n}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        f'<path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
        for n, c in {"ink": INK2, "a": A, "b": B, "red": NOGO, "muted": MUTED}.items())
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'font-family="{FONT}"><defs>{markers}{defs}</defs>{r(0, 0, W, H, SURF, rx=0)}{body}</svg>')


# ---------------------------------------------------------------- Figure 1: real scene C timeline
def fig_scene_c() -> str:
    # Pi journal events-20261010.jsonl, episode f9c4857a (EXP-2026-10-10-pi-scene-c-04); t = LOCAL press
    t0 = 35979.536
    tr = [(35979.536 - t0, "LOCAL", "OFF", "Go"), (35983.473 - t0, "A", "ON", "Go"),
          (36002.623 - t0, "B", "OFF", "Hold"), (36006.426 - t0, "A", "ON", "No-Go"),
          (36010.064 - t0, "B", "OFF", "No-Go")]
    llm = (36002.639 - t0, 36003.960 - t0)
    pause_from = 36006.441 - t0
    press = (35999.054 - t0, 36024.441 - t0)
    dark = [(35979.903 - t0, 35983.690 - t0), (36002.891 - t0, 36006.492 - t0), (36010.286 - t0, 48.0)]
    X0, X1, TMAX = 330, 1540, 48.0
    sx = lambda s: X0 + (X1 - X0) * s / TMAX
    o = []
    o.append(t(60, 62, "실물 장면 C: 한 흐름에서 Go → Hold → No-Go, LLM은 1회", 30, 700))
    o.append(t(60, 96, "10/10 Pi 실측(C 4회차). 이번 회차는 인형을 일찍 올려 A ON↔B OFF 간격이 19.2초(시연 목표 35~45초)", 18, 400, INK2))
    lanes = [("전구", 150, 230), ("Matter Interaction", 250, 345), ("판정", 360, 420), ("Small LLM (Hold만)", 440, 490),
             ("자동화 A (연동)", 510, 560), ("자동화 B (외부)", 580, 620), ("자동화 입력", 640, 740)]
    for name, y0, y1 in lanes:
        o.append(ln(60, y1 + 8, X1, y1 + 8, GRID))
        o.append(t(60, (y0 + y1) / 2 + 6, name, 18, 700, INK))
    o.append(t(60, 718, "판정에는 쓰지 않음", 14, 400, MUTED))
    # vertical guides at each Interaction
    for s, *_ in tr:
        o.append(ln(sx(s), 145, sx(s), 568, BASE, 1, "3 4"))
    # lane 1: light step
    yon, yoff = 168, 212
    pts = [(X0 - 20, yon), (sx(0), yon)]
    state = yon
    for s, src, cmd, _ in tr:
        ny = yon if cmd == "ON" else yoff
        pts += [(sx(s), state), (sx(s), ny)]
        state = ny
    pts.append((X1, state))
    o.append(path("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts), INK, 2.5))
    o.append(t(X0 - 30, yon + 6, "ON", 15, 700, INK2, "end"))
    o.append(t(X0 - 30, yoff + 6, "OFF", 15, 700, INK2, "end"))
    # lane 2: interactions with source + gaps
    for i, (s, src, cmd, _) in enumerate(tr):
        x = sx(s)
        o.append(f'<circle cx="{x:.1f}" cy="300" r="10" fill="{SRC[src]}" stroke="{SURF}" stroke-width="2"/>')
        o.append(t(x, 336, f"{src} {cmd}", 16, 700, INK, "middle"))
    gaps = [(1, 2, "19.2초 → Hold(5~120초)"), (2, 3, "3.8초"), (3, 4, "3.6초")]
    for a, b, label in gaps:
        xa, xb = sx(tr[a][0]) + 14, sx(tr[b][0]) - 14
        o.append(ln(xa, 270, xb, 270, INK2, 1.5))
        o.append(ln(xa, 264, xa, 276, INK2, 1.5))
        o.append(ln(xb, 264, xb, 276, INK2, 1.5))
        o.append(t((xa + xb) / 2, 262, label, 14, 400, INK2, "middle"))
    o.append(t(sx(tr[3][0]) + 52, 360 - 4, "", 1))
    # lane 3: decisions
    colors = {"Go": GO, "Hold": HOLD, "No-Go": NOGO}
    for s, _, _, d in tr:
        o.append(chip(sx(s), 390, d, colors[d], 76 if d != "No-Go" else 84))
    # lane 4: LLM
    o.append(r(sx(llm[0]), 452, max(sx(llm[1]) - sx(llm[0]), 6), 26, INK2, rx=4))
    o.append(t(sx(llm[1]) + 10, 471, "'대기' · 1.29초 · 허용 선택지 대기/알림/무시 · 장면 호출 1회", 15, 400, INK))
    # lane 5: A pause
    o.append(r(sx(pause_from), 522, X1 - sx(pause_from), 26, NOGO, rx=4, extra='fill-opacity="0.18"'))
    o.append(ln(sx(pause_from), 522, sx(pause_from), 548, NOGO, 3))
    o.append(t(sx(pause_from) + 12, 541, "다음 명령 60초 정지 (No-Go 뒤 0.003초 만에 적용, t=86.9초까지 →)", 15, 700, INK))
    o.append(t(X0 + 4, 541, "동작 중", 15, 400, INK2))
    # lane 6: B
    o.append(t(X0 + 4, 607, "정지하지 않음. B의 OFF는 매번 그대로 실행", 15, 400, INK2))
    # lane 7: automation inputs (muted)
    o.append(r(sx(press[0]), 652, sx(TMAX) - sx(press[0]), 22, MUTED, rx=4, extra='fill-opacity="0.35"'))
    o.append(t(sx(press[0]) + 8, 668, "압력 '누움' (인형, 최고 2246 ≥ 590) → 자동화 B", 14, 400, INK))
    for a, b in dark:
        o.append(r(sx(a), 690, sx(b) - sx(a), 22, A, rx=4, extra='fill-opacity="0.22"'))
    o.append(t(sx(dark[0][0]) + 4, 734, "조도 '어두움' (≤ 270 lux) → 자동화 A", 14, 400, INK))
    # axis
    for s in range(0, 49, 5):
        o.append(ln(sx(s), 752, sx(s), 760, BASE, 1))
        o.append(t(sx(s), 780, f"{s}", 14, 400, MUTED, "middle"))
    o.append(ln(X0, 752, X1, 752, BASE, 1))
    o.append(t(X1, 804, "벽 스위치(LOCAL)부터 시간(초)", 14, 400, MUTED, "end"))
    # legend
    lx = 60
    for name, c in [("LOCAL (벽 스위치)", LOCAL), ("관리자 A · Fabric A", A), ("관리자 B · Fabric B", B)]:
        o.append(f'<circle cx="{lx + 8}" cy="836" r="8" fill="{c}"/>')
        o.append(t(lx + 24, 842, name, 15, 400, INK))
        lx += 230
    o.append(t(W - 60, 842, "출처: Pi 저널 events-20261010.jsonl · EXP-2026-10-10-pi-scene-c-04", 13, 400, MUTED, "end"))
    o.append(t(W - 60, 864, "판정은 전구가 받은 Matter Interaction(출처·명령·상태·시간)만 사용", 13, 400, MUTED, "end"))
    return svg("".join(o))


# ---------------------------------------------------------------- Figure 2: verification scorecard
def fig_verify() -> str:
    o = []
    o.append(t(60, 62, "검증 결과: 출처부터, 실물로", 30, 700))
    o.append(t(60, 96, "Pi 5 + ESP32-S3 ×3 + nRF54LM20 DK, 2026-10-10 실험 원장 값", 18, 400, INK2))
    tiles = [("90/90", "출처 Kill Test", "A→B→A ×30 · 오분류 0 · 누락 0"),
             ("10/10", "벽 스위치 LOCAL", "CASE와 구분해 기록"),
             ("5/5", "그룹 명령 GROUP", "CASE와 따로 기록"),
             ("2/2", "브로커 끊김 뒤 재전송", "지난 기록은 판정에 안 섞임")]
    tw, gap = 350, 26
    for i, (big, title, sub) in enumerate(tiles):
        x = 60 + i * (tw + gap)
        o.append(r(x, 130, tw, 170, "#ffffff", rx=8, stroke=GRID, sw=1))
        o.append(t(x + 24, 218, big, 64, 700, INK))
        o.append(t(x + 24, 254, title, 19, 700, INK))
        o.append(t(x + 24, 282, sub, 15, 400, INK2))
    o.append(t(60, 334, "EXP-2026-10-10-pi-p0-01 · pi-group-01 · pi-reconnect-01/02", 13, 400, MUTED))

    rows = [
        ("Hold → LLM 답", "초 · 상한 2.5초(합의)", [1.277, 1.279, 1.287, 1.311, 1.577], 3.0, 2.5, "상한 2.5초",
         "1.28~1.31초 (1.58초 = 정지 만료 뒤 복구 Hold)", lambda v: f"{v:.2f}"),
        ("No-Go → A 정지 적용", "초 · 목표 1.5초 미만", [0.00317, 0.00334, 0.00988, 0.01018], 1.6, 1.5, "목표 1.5초",
         "최대 0.010초", lambda v: f"{v:.3f}"),
        ("nRF54 추론 왕복", "ms · 20회", [10.5, 12.0], 15.0, None, None,
         "중앙값 10.5ms · 최대 12ms · NPU 추론 118µs", lambda v: f"{v:g}"),
    ]
    X0, X1 = 420, 1500
    for i, (title, unit, vals, vmax, target, tlabel, summary, fmt) in enumerate(rows):
        y = 420 + i * 150
        sx = lambda v: X0 + (X1 - X0) * v / vmax
        o.append(t(60, y + 4, title, 20, 700, INK))
        o.append(t(60, y + 32, unit, 15, 400, INK2))
        o.append(ln(X0, y + 10, X1, y + 10, BASE, 1))
        steps = 6 if vmax != 1.6 else 8
        for k in range(steps + 1):
            v = vmax * k / steps
            o.append(ln(sx(v), y + 10, sx(v), y + 16, BASE, 1))
            o.append(t(sx(v), y + 36, fmt(v) if vmax != 15 else f"{v:g}", 13, 400, MUTED, "middle"))
        if target is not None:
            o.append(ln(sx(target), y - 34, sx(target), y + 16, NOGO, 2, "6 4"))
            o.append(t(sx(target) + 8, y - 22, tlabel, 14, 700, INK))
        for v in vals:
            o.append(f'<circle cx="{sx(v):.1f}" cy="{y + 10}" r="8" fill="{A}" stroke="{SURF}" stroke-width="2" fill-opacity="0.85"/>')
        o.append(t(X0, y - 22, summary, 15, 400, INK))
    o.append(t(60, 864, "원장: pi-live-01, pi-scene-b-01, pi-scene-c-01/03/04 (LLM·A 정지) · pi-nrf-01 (nRF). 점 하나가 실물 1회", 13, 400, MUTED))
    return svg("".join(o))


# ---------------------------------------------------------------- Figure 3: system as built
def fig_system() -> str:
    o = []
    o.append(t(60, 62, "실물 구성: 전구 하나를 독립 관리자 두 개가 함께 관리 (Multi-Admin)", 30, 700))
    o.append(t(60, 96, "판정은 전구가 받은 Matter Interaction만 본다. 센서 값은 자동화 A·B만 쓴다", 18, 400, INK2))

    def group(x, y, w, h, title):
        return (r(x, y, w, h, "#f9f9f7", rx=10, stroke=BASE, sw=1.5)
                + t(x + 18, y + 30, title, 18, 700, INK2))

    def box(x, y, w, h, title, lines, accent=None):
        s = r(x, y, w, h, "#ffffff", rx=8, stroke=accent or BASE, sw=2 if accent else 1.5)
        s += t(x + 16, y + 30, title, 18, 700, INK)
        for k, line in enumerate(lines):
            s += t(x + 16, y + 56 + k * 22, line, 15, 400, INK2)
        return s

    # ESP column
    o.append(group(50, 130, 380, 690, "ESP32-S3 ×3 · Part 1"))
    o.append(box(70, 175, 340, 190, "Matter 전구 #1", ["Fabric A·B 두 관리자에 등록", "벽 스위치 = LOCAL", "명령마다 출처·상태 기록(Trace)", "현재 명령은 항상 그대로 실행"], INK))
    o.append(box(70, 470, 340, 110, "압력 #2 · FSR406", ["침대 '누움' → 자동화 B 입력", "MQTT"]))
    o.append(box(70, 610, 340, 110, "조도 #3 · BH1750", ["방 '어두움' → 자동화 A 입력", "MQTT"]))
    o.append(t(70, 790, "센서 값은 판정에 들어가지 않음", 14, 400, MUTED))
    # Pi column
    o.append(group(520, 130, 690, 690, "Raspberry Pi 5 · Part 2"))
    C1, C2, BW = 540, 880, 310
    o.append(box(C1, 175, BW, 85, "Controller A", ["alpha · Fabric A · Node A001"], A))
    o.append(box(C2, 175, BW, 85, "자동화 A · 재실", ["사람 있음(고정) + 어두움 → 켜기", ] , A))
    o.append(box(C1, 280, BW, 85, "Controller B", ["beta · Fabric B · Node B001"], B))
    o.append(box(C2, 280, BW, 85, "자동화 B · 수면", ["누움 → 끄기 · 외부, 멈추지 않음"], B))
    o.append(box(C1, 430, BW, 85, "기록기", ["Trace 수신 · 순서·누락 검사"]))
    o.append(box(C2, 430, BW, 85, "판정 (규칙 + Tiny AI)", ["Go / No-Go / Hold"], INK))
    o.append(box(C1, 580, BW, 95, "Small LLM · Hold만", ["LFM2.5 1.2B · Pi 로컬", "← Hold: 허용 선택지 중 하나만"]))
    o.append(box(C2, 580, BW, 95, "안전 검사 (Safety Gate)", ["저위험 · 최근 LOCAL · 확신도", "허용 선택지 결정"]))
    o.append(box(C1, 705, 650, 80, "화면", ["타임라인 · 판정 · LLM 호출 수 · 자동화 A/B 상태"]))
    # nRF
    o.append(group(1290, 380, 260, 220, "nRF54LM20 DK · Part 3"))
    o.append(box(1305, 425, 230, 150, "Tiny AI", ["Axon NPU", "반복 위험 · 확신도", "추론 118µs"], INK))
    # arrows
    o.append(path(f"M{C1},{217} L{410 + 8},{217}", A, 2.5, marker="ma"))
    o.append(t(475, 207, "ON", 14, 700, INK, "middle"))
    o.append(path(f"M{C1},{322} L{410 + 8},{322}", B, 2.5, marker="mb"))
    o.append(t(475, 312, "OFF", 14, 700, INK, "middle"))
    o.append(t(475, 345, "Matter CASE", 13, 400, MUTED, "middle"))
    o.append(path(f"M{C2},{217} L{C1 + BW + 8},{217}", A, 2, marker="ma"))
    o.append(path(f"M{C2},{322} L{C1 + BW + 8},{322}", B, 2, marker="mb"))
    o.append(path(f"M240,365 L240,400 L470,400 L470,472 L{C1 - 6},472", INK2, 2, "6 4", marker="mink"))
    o.append(t(255, 392, "Trace (MQTT)", 14, 700, INK))
    o.append(path(f"M{C1 + BW},{472} L{C2 - 6},{472}", INK2, 2, marker="mink"))
    o.append(path(f"M{C2 + BW},{465} L1297,465", INK2, 2, marker="mink"))
    o.append(path(f"M1305,485 L{C2 + BW + 8},485", INK2, 2, marker="mink"))
    o.append(t(1420, 593, "Pi ↔ nRF: USB 가상 시리얼", 13, 400, MUTED, "middle"))
    o.append(path(f"M{C2 + BW / 2},{515} L{C2 + BW / 2},{574}", INK2, 2, marker="mink"))
    o.append(path(f"M{C2},{627} L{C1 + BW + 8},{627}", INK2, 2, marker="mink"))
    # No-Go pause: from safety gate right side up to automation A
    o.append(path(f"M{C2 + BW},{612} L1240,612 L1240,235 L{C2 + BW + 8},235", SURF, 9))
    o.append(path(f"M{C2 + BW},{612} L1240,612 L1240,235 L{C2 + BW + 8},235", NOGO, 3, marker="mred"))
    o.append(t(1252, 300, "No-Go:", 15, 700, INK))
    o.append(t(1252, 322, "A의 다음 명령만", 15, 700, INK))
    o.append(t(1252, 344, "잠시 정지", 15, 700, INK))
    o.append(t(W - 50, 864, "관리자 A·B는 같은 Pi 안의 독립 Controller(서로 다른 Fabric)입니다. 상용 플랫폼을 연결한 것은 아닙니다.", 13, 400, MUTED, "end"))
    return svg("".join(o))


# ---------------------------------------------------------------- Figure 4: unified demo cue (target)
def fig_cue() -> str:
    X0, X1, DMAX = 250, 1540, 120.0
    sx = lambda s: X0 + (X1 - X0) * s / DMAX
    o = []
    o.append(t(60, 62, "통합 시연 2분: 역할별 큐 (목표)", 30, 700))
    o.append(t(60, 96, "10/10 실측 지연으로 계산한 목표 시각. 리허설 전. D = 시연 시계, 벽 스위치 D 0:03", 18, 400, INK2))
    lanes = [("발표자 (말)", 140), ("시연자 (손)", 250), ("운영자", 340), ("전구", 440), ("판정", 530), ("LLM · A 정지", 620)]
    for name, y in lanes:
        o.append(t(60, y + 32, name, 18, 700, INK))
        o.append(ln(60, y + 70, X1, y + 70, GRID))

    def bar(s0, s1, y, label, fill=GRID, ink=INK, size=14, op=""):
        out = r(sx(s0), y + 12, max(sx(s1) - sx(s0), 4), 34, fill, rx=4, extra=op)
        out += t((sx(s0) + sx(s1)) / 2, y + 34, label, size, 700, ink, "middle") if label else ""
        return out

    def mark(s, y, label, color=INK2, dy=0):
        return (f'<path d="M{sx(s):.1f},{y + 14} l9,15 l-9,15 l-9,-15 z" fill="{color}"/>'
                + t(sx(s), y + 64 + dy, label, 13, 400, INK, "middle"))

    y = 140
    o.append(bar(0, 3, y, ""))
    o.append(t(sx(1.5), y + 64, "불을 끕니다", 13, 400, INK, "middle"))
    o.append(bar(8, 37, y, "① 타임라인·Go·반복 위험"))
    o.append(bar(40, 42, y, ""))
    o.append(bar(46, 49, y, ""))
    o.append(bar(50, 55, y, ""))
    o.append(t(sx(47.5), y + 64, "② ③ 짧은 콜아웃", 13, 400, INK, "middle"))
    o.append(bar(56, 96, y, "④ 결과 카드 가리키기"))
    o.append(bar(97, 107, y, "⑤ 맺음"))
    o.append(t(sx(113.5), y + 34, "질의응답", 14, 400, INK2, "middle"))
    y = 250
    o.append(mark(3, y, "스위치"))
    o.append(bar(40, 42, y, "", INK2))
    o.append(t(sx(41), y + 64, "인형 눕힘 (t≈39)", 13, 700, INK, "middle"))
    o.append(mark(94, y, "인형 치움"))
    y = 340
    o.append(bar(0, 3, y, "", GRID))
    o.append(t(sx(1.5), y + 64, "화면 전환", 13, 400, INK, "middle"))
    o.append(bar(37, 40, y, "3·2·1", GRID))
    o.append(t(sx(38.5), y + 64, "손 신호", 13, 400, INK, "middle"))
    o.append(mark(97, y, "슬라이드로", INK2, -0))
    o.append(mark(100, y, "", NOGO))
    o.append(t(sx(100) + 14, y + 34, "허브 정지 D 1:40", 13, 700, INK, "start"))
    y = 440
    segs = [(0, 3, True), (3, 7, False), (7, 46, True), (46, 50, False), (50, 53.5, True), (53.5, 120, False)]
    for s0, s1, on in segs:
        if on:
            o.append(r(sx(s0), y + 12, sx(s1) - sx(s0), 34, "#eda100", rx=4, extra='fill-opacity="0.45"'))
        else:
            o.append(r(sx(s0), y + 12, sx(s1) - sx(s0), 34, INK, rx=4, extra='fill-opacity="0.10"'))
    o.append(t(sx(26.5), y + 35, "ON", 14, 700, INK, "middle"))
    o.append(t(sx(86), y + 35, "OFF 안정", 14, 700, INK, "middle"))
    o.append(ln(sx(7), y + 62, sx(46), y + 62, INK2, 1.5))
    o.append(t(sx(26.5), y + 80, "A ON ↔ B OFF 약 39초 → Hold", 13, 400, INK2, "middle"))
    y = 530
    colors = {"Go": GO, "Hold": HOLD, "No-Go": NOGO}
    for s_, d, row in [(3, "Go", 0), (7, "Go", 0), (46, "Hold", 0), (50, "No-Go", 1), (53.5, "No-Go", 0)]:
        o.append(f'<circle cx="{sx(s_):.1f}" cy="{y + 60}" r="8" fill="{colors[d]}" stroke="{SURF}" stroke-width="2"/>')
        ly = y + 20 + row * 22
        o.append(ln(sx(s_), ly + 4, sx(s_), y + 52, BASE, 1))
        o.append(t(sx(s_), ly, d, 15, 700, INK, "middle"))
    o.append(t(sx(60), y + 66, "LOCAL · A ON → Go 2 / B OFF → Hold / A ON · B OFF → No-Go 2", 13, 400, INK2, "start"))
    y = 620
    o.append(r(sx(46), y + 12, sx(47.3) - sx(46), 34, INK2, rx=4))
    o.append(t(sx(47.3) - 4, y + 64, "LLM '대기' 약 1.3초", 13, 400, INK, "end"))
    o.append(r(sx(50), y + 12, sx(110) - sx(50), 34, NOGO, rx=4, extra='fill-opacity="0.18"'))
    o.append(t(sx(80), y + 35, "A 다음 명령 정지 60초 (만료 D 1:50 전에 허브 정지)", 14, 700, INK, "middle"))
    for s in range(0, 121, 10):
        o.append(ln(sx(s), 720, sx(s), 728, BASE, 1))
        o.append(t(sx(s), 748, f"{s // 60}:{s % 60:02d}", 14, 400, MUTED, "middle"))
    o.append(ln(X0, 720, X1, 720, BASE, 1))
    o.append(t(X1, 772, "시연 시계 D", 14, 400, MUTED, "end"))
    o.append(t(60, 830, "지연 실측: 스위치→A ON 3.7~4.0초 · 압력→B OFF 3.6초 · B OFF→A ON 3.8~3.9초 · LLM 1.28~1.31초", 14, 400, INK2))
    o.append(t(60, 856, "근거: docs/team/demo-scenario-unified-draft-2026-10-11.md 5절 · EXP-2026-10-10-pi-scene-c-03/04", 13, 400, MUTED))
    return svg("".join(o))


for name, fn in [("fig1-scene-c-real-timeline", fig_scene_c), ("fig2-verification", fig_verify),
                 ("fig3-system-as-built", fig_system), ("fig4-unified-demo-cue", fig_cue)]:
    (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8")
    print(name)
