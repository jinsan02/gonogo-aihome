# 발표용 그림

`make_figures.py`가 SVG(1600×900)를 만들고, PNG는 Edge 헤드리스로 2배 해상도로 렌더링했습니다. 값은 모두 실험 원장과 Pi 저널에서 가져왔습니다.

| 파일 | 쓰는 곳 | 데이터 |
|---|---|---|
| `fig1-scene-c-real-timeline` | P4 또는 P7, 질의응답 예비 | Pi 저널 `events-20261010.jsonl`, `EXP-2026-10-10-pi-scene-c-04` (간격 19.2초 회차) |
| `fig2-verification` | P6 | `pi-p0-01`, `pi-group-01`, `pi-reconnect-01/02`, `pi-live-01`, `pi-scene-b-01`, `pi-scene-c-01/03/04`, `pi-nrf-01` |
| `fig3-system-as-built` | P5 | 2026-10-10 실물 구성(계약 v1.0 USB 연결, 펌웨어 0.2.1) |
| `fig4-unified-demo-cue` | 리허설용(슬라이드 아님) | 통합 시연 초안 5절. **목표 시각**이며 리허설 전 |

다시 만들기: `python docs/team/figures/make_figures.py docs/team/figures`, 이어서 SVG를 브라우저로 1600×900 PNG 렌더링.
