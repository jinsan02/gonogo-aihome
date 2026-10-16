# 발표용 그림

2026-10-16 · 아래 그림은 제작 당시 데이터·배치의 보관본입니다. 이번 디렉토리 문서 갱신에서는 이미지·draw.io 원본·생성기를 다시 실행하지 않았습니다. 최신 구현은 [시스템 설명](../../architecture/demo-system-presentation-guide-ko.md), 현재 검증 범위는 [종료 정리](../../project-closeout-2026-10-16.md)를 봅니다. 과거 타임라인과 목표 큐를 최종 현장 성과로 사용하지 않습니다.

fig1·2·4는 `make_figures.py`가 SVG(1600×900)를 만들고 Edge 헤드리스로 2배 PNG를 렌더링했습니다. fig3는 draw.io에서 편집할 수 있도록 `make_fig3_drawio.py`가 `.drawio`를 만들고(drawio-skill 절차: `validate.py` 오류·경고 0, 선 경로 점검 통과), diagrams.net 뷰어로 렌더링해 내용 영역만 잘랐습니다. 값은 모두 실험 원장과 Pi 저널에서 가져왔습니다.

| 파일 | 쓰는 곳 | 데이터 |
|---|---|---|
| `fig1-scene-c-real-timeline` | P4 또는 P7, 질의응답 예비 | Pi 저널 `events-20261010.jsonl`, `EXP-2026-10-10-pi-scene-c-04` (간격 19.2초 회차) |
| `fig2-verification` | P6 | `pi-p0-01`, `pi-group-01`, `pi-reconnect-01/02`, `pi-live-01`, `pi-scene-b-01`, `pi-scene-c-01/03/04`, `pi-nrf-01` |
| `fig3-system-as-built` (`.drawio` 편집 원본) | P5 | 2026-10-10 실물 구성(계약 v1.0 USB 연결, 펌웨어 0.2.1) |
| `fig4-unified-demo-cue` | 리허설용(슬라이드 아님) | 통합 시연 초안 5절. **목표 시각**이며 리허설 전 |

다시 만들기: `python docs/team/figures/make_figures.py docs/team/figures`(fig1·2·4), `python docs/team/figures/make_fig3_drawio.py docs/team/figures/fig3-system-as-built.drawio`(fig3). fig3는 draw.io에서 직접 고쳐도 됩니다.
