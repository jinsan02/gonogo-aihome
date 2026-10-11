"""Write fig3-system-as-built.drawio (editable draw.io source).

Usage: python make_fig3_drawio.py <out.drawio>
"""
import sys
from xml.sax.saxutils import quoteattr

cells = []

BLUE = "fillColor=#dae8fc;strokeColor=#6c8ebf;"
ORANGE = "fillColor=#ffe6cc;strokeColor=#d79b00;"
YELLOW = "fillColor=#fff2cc;strokeColor=#d6b656;"
PURPLE = "fillColor=#e1d5e7;strokeColor=#9673a6;"
GREY = "fillColor=#f5f5f5;strokeColor=#666666;"
WHITE = "fillColor=#ffffff;strokeColor=#666666;"
BOX = "rounded=1;whiteSpace=wrap;html=1;arcSize=8;align=left;verticalAlign=middle;spacingLeft=14;fontSize=14;fontColor=#1a1a1a;"
LANE = "swimlane;startSize=34;rounded=1;arcSize=3;html=1;fontStyle=1;fontSize=16;align=left;spacingLeft=14;pointerEvents=0;" + "fillColor=#f9f9f7;swimlaneFillColor=#fcfcfb;strokeColor=#9a9893;fontColor=#3d3c3a;"
EDGE = "edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;endArrow=block;endSize=8;fontSize=13;labelBackgroundColor=#fcfcfb;"


def label(title, *lines):
    body = "".join(f"<br>{ln}" for ln in lines)
    return f"<b style=\"font-size:16px\">{title}</b>{body}"


def vertex(cid, value, style, x, y, w, h, parent="1"):
    cells.append(
        f'<mxCell id="{cid}" value={quoteattr(value)} style={quoteattr(style)} vertex="1" parent="{parent}">'
        f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')


def edge(cid, src, dst, style, value="", points=(), offset=None):
    pts = ""
    if points:
        pts = '<Array as="points">' + "".join(f'<mxPoint x="{x}" y="{y}"/>' for x, y in points) + "</Array>"
    off = f'<mxPoint x="{offset[0]}" y="{offset[1]}" as="offset"/>' if offset else ""
    cells.append(
        f'<mxCell id="{cid}" value={quoteattr(value)} style={quoteattr(style)} edge="1" parent="1" source="{src}" target="{dst}">'
        f'<mxGeometry relative="1" as="geometry">{pts}{off}</mxGeometry></mxCell>')


# Title
vertex("title", "<b>실물 구성: 전구 하나를 독립 관리자 두 개가 함께 관리 (Multi-Admin)</b>",
       "text;html=1;align=left;verticalAlign=middle;fontSize=26;fontColor=#0b0b0b;", 40, 14, 1300, 40)
vertex("subtitle", "판정은 전구가 받은 Matter Interaction(출처·명령·상태·시간)만 본다. 센서 값은 자동화 A·B만 쓴다.",
       "text;html=1;align=left;verticalAlign=middle;fontSize=16;fontColor=#52514e;", 40, 60, 1300, 30)

# ESP32-S3 (Part 1)
vertex("esp", "ESP32-S3 ×3 · Part 1", LANE, 40, 100, 380, 700)
vertex("bulb", label("Matter 전구 #1", "Fabric A·B 두 관리자에 등록", "벽 스위치 = LOCAL", "명령마다 출처·상태 기록(Trace)", "현재 명령은 항상 그대로 실행"),
       BOX + WHITE + "strokeWidth=2;strokeColor=#1a1a1a;", 20, 50, 340, 170, parent="esp")
vertex("press", label("압력 #2 · FSR406", "침대 '누움' → 자동화 B 입력 (MQTT)"), BOX + GREY, 20, 390, 340, 100, parent="esp")
vertex("lux", label("조도 #3 · BH1750", "방 '어두움' → 자동화 A 입력 (MQTT)"), BOX + GREY, 20, 520, 340, 100, parent="esp")
vertex("espnote", "센서 값은 판정에 들어가지 않음", "text;html=1;align=left;verticalAlign=middle;fontSize=13;fontColor=#898781;", 20, 640, 340, 30, parent="esp")

# Raspberry Pi 5 (Part 2)
vertex("pi", "Raspberry Pi 5 · Part 2", LANE, 500, 100, 760, 700)
vertex("ctrlA", label("Controller A", "alpha · Fabric A · Node A001"), BOX + BLUE + "strokeWidth=2;", 30, 50, 300, 80, parent="pi")
vertex("autoA", label("자동화 A · 재실 (연동)", "사람 있음(고정) + 어두움 → 켜기"), BOX + BLUE, 420, 50, 300, 80, parent="pi")
vertex("ctrlB", label("Controller B", "beta · Fabric B · Node B001"), BOX + ORANGE + "strokeWidth=2;", 30, 170, 300, 80, parent="pi")
vertex("autoB", label("자동화 B · 수면 (외부)", "누움 → 끄기 · 멈추지 않음"), BOX + ORANGE, 420, 170, 300, 80, parent="pi")
vertex("rec", label("기록기", "Trace 수신 · 순서·누락 검사"), BOX + WHITE, 30, 330, 300, 80, parent="pi")
vertex("judge", label("판정 (규칙 + Tiny AI)", "Go / No-Go / Hold"), BOX + YELLOW + "strokeWidth=2;", 420, 330, 300, 80, parent="pi")
vertex("llm", label("Small LLM · Hold만", "LFM2.5 1.2B · Pi 로컬", "허용 선택지 중 하나만 고름"), BOX + WHITE, 30, 480, 300, 90, parent="pi")
vertex("safety", label("안전 검사 (Safety Gate)", "저위험 · 최근 LOCAL · 확신도", "허용 선택지 결정"), BOX + PURPLE + "strokeWidth=2;", 420, 480, 300, 90, parent="pi")
vertex("screen", label("화면", "타임라인 · 판정 · LLM 호출 수 · 자동화 A/B 상태"), BOX + WHITE, 30, 610, 690, 70, parent="pi")

# nRF54 (Part 3)
vertex("nrf", "nRF54LM20 DK · Part 3", LANE, 1340, 380, 240, 200)
vertex("tiny", label("Tiny AI", "Axon NPU", "반복 위험 · 확신도", "추론 118µs"), BOX + WHITE + "strokeWidth=2;strokeColor=#1a1a1a;", 20, 50, 200, 120, parent="nrf")

# Legend (roles actually used)
vertex("legend", "범례", "rounded=1;arcSize=4;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#9a9893;verticalAlign=top;align=left;spacingLeft=12;fontStyle=1;fontSize=14;", 1320, 610, 280, 150)
rows = [("관리자 A 쪽", BLUE), ("관리자 B 쪽", ORANGE), ("판정", YELLOW), ("안전 검사", PURPLE)]
for i, (name, col) in enumerate(rows):
    vertex(f"leg{i}", "", "rounded=0;html=1;" + col, 12, 30 + 24 * i, 30, 16, parent="legend")
    vertex(f"leg{i}t", name, "text;html=1;align=left;verticalAlign=middle;fontSize=13;", 52, 28 + 24 * i, 210, 20, parent="legend")
vertex("leg4", "", "endArrow=none;html=1;strokeColor=#d03b3b;strokeWidth=3;shape=line;", 12, 30 + 24 * 4, 30, 16, parent="legend")
vertex("leg4t", "No-Go 정지 신호(A만)", "text;html=1;align=left;verticalAlign=middle;fontSize=13;", 52, 28 + 24 * 4, 210, 20, parent="legend")

# Disclosure
vertex("disc", "관리자 A·B는 같은 Pi 안의 독립 Controller(서로 다른 Fabric)입니다. 상용 플랫폼을 연결한 것은 아닙니다.",
       "text;html=1;align=right;verticalAlign=middle;fontSize=13;fontColor=#898781;", 600, 820, 1000, 30)

# Edges. Absolute frame: esp (40,100), pi (500,100), nrf (1340,380).
# bulb abs (60,150,340,170); ctrlA abs (530,150,300,80) cy 190; ctrlB abs (530,270,300,80) cy 310
edge("eA", "ctrlA", "bulb", EDGE + "strokeColor=#2a78d6;strokeWidth=2.5;exitX=0;exitY=0.5;exitDx=0;exitDy=0;entryX=1;entryY=0.2353;entryDx=0;entryDy=0;",
     "<b>ON</b>", offset=(0, -14))
edge("eB", "ctrlB", "bulb", EDGE + "strokeColor=#eb6834;strokeWidth=2.5;exitX=0;exitY=0.5;exitDx=0;exitDy=0;entryX=1;entryY=0.9412;entryDx=0;entryDy=0;",
     "<b>OFF</b>", offset=(0, -14))
vertex("caseNote", "Matter CASE", "text;html=1;align=center;verticalAlign=middle;fontSize=12;fontColor=#898781;", 420, 322, 80, 20)
edge("eAA", "autoA", "ctrlA", EDGE + "strokeColor=#6c8ebf;strokeWidth=2;exitX=0;exitY=0.5;exitDx=0;exitDy=0;entryX=1;entryY=0.5;entryDx=0;entryDy=0;")
edge("eBB", "autoB", "ctrlB", EDGE + "strokeColor=#d79b00;strokeWidth=2;exitX=0;exitY=0.5;exitDx=0;exitDy=0;entryX=1;entryY=0.5;entryDx=0;entryDy=0;")
# bulb bottom centre (230,320) -> down to y=470 -> recorder left centre (530,470)
edge("eTrace", "bulb", "rec", EDGE + "strokeColor=#52514e;strokeWidth=2;dashed=1;exitX=0.5;exitY=1;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;",
     "<b>Trace (MQTT)</b>", points=[(230, 470)], offset=(40, -14))
edge("eRJ", "rec", "judge", EDGE + "strokeColor=#52514e;strokeWidth=2;exitX=1;exitY=0.5;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;")
# judge abs (920,430,300,80); tiny abs (1360,430,200,120)
edge("eToAI", "judge", "tiny", EDGE + "strokeColor=#52514e;strokeWidth=2;exitX=1;exitY=0.25;exitDx=0;exitDy=0;entryX=0;entryY=0.1667;entryDx=0;entryDy=0;")
edge("eFromAI", "tiny", "judge", EDGE + "strokeColor=#52514e;strokeWidth=2;exitX=0;exitY=0.5;exitDx=0;exitDy=0;entryX=1;entryY=0.75;entryDx=0;entryDy=0;")
vertex("usbNote", "USB 가상 시리얼", "text;html=1;align=center;verticalAlign=middle;fontSize=12;fontColor=#898781;", 1360, 590, 200, 20)
edge("eJS", "judge", "safety", EDGE + "strokeColor=#52514e;strokeWidth=2;exitX=0.5;exitY=1;exitDx=0;exitDy=0;entryX=0.5;entryY=0;entryDx=0;entryDy=0;")
# safety abs (920,580,300,90) cy 625; llm abs (530,580,300,90)
edge("eHold", "safety", "llm", EDGE + "strokeColor=#9673a6;strokeWidth=2;exitX=0;exitY=0.5;exitDx=0;exitDy=0;entryX=1;entryY=0.5;entryDx=0;entryDy=0;",
     "<b>Hold</b>", offset=(0, -14))
# No-Go: safety right (1220,625) -> (1290,625) -> (1290,190) -> autoA right (1220,190); jumps over the AI edges
edge("eNoGo", "safety", "autoA", EDGE + "strokeColor=#d03b3b;strokeWidth=3;jumpStyle=arc;jumpSize=10;exitX=1;exitY=0.5;exitDx=0;exitDy=0;entryX=1;entryY=0.5;entryDx=0;entryDy=0;",
     "<b>No-Go:<br>A의 다음 명령만<br>잠시 정지</b>", points=[(1290, 625), (1290, 190)], offset=(70, -157))

xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<mxfile host="drawio" version="26.0.0">'
       '<diagram id="fig3" name="실물 구성"><mxGraphModel dx="1600" dy="900" grid="1" gridSize="10" guides="1" tooltips="1" '
       'connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1640" pageHeight="880" background="#fcfcfb" math="0" shadow="0">'
       '<root><mxCell id="0"/><mxCell id="1" parent="0"/>' + "".join(cells) + "</root></mxGraphModel></diagram></mxfile>\n")
open(sys.argv[1], "w", encoding="utf-8").write(xml)
print("wrote", sys.argv[1], len(cells), "cells")
