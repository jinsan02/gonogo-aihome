# Controller A/B 어댑터

2026-10-16 · Part 2. 정책이 만든 명령 의도를 chip-tool로 보내고 실행 결과·속성 보고를 읽는다.

| 파일 | 역할 |
|---|---|
| [base.py](base.py) | ControllerIdentity·명령 결과 계약 |
| [chip_tool.py](chip_tool.py) | 명령별 chip-tool 프로세스 실행 |
| [chip_tool_interactive.py](chip_tool_interactive.py) | Controller별 장기 세션, 명령·OnOff 구독, 출력 해석 |

A는 재실 ON·연동 가능, B는 수면 OFF·비연동이다. Fabric·credential 저장소·Controller Node ID를 분리한다. 본선 pin은 connectedhomeip `9c2a636` 계열이며 [ESP 계약](../../../docs/handoff/pi5-esp32-contract.md)에 기록돼 있다.

명령 송신 성공은 기기가 보고한 인증 Source를 대신하지 않는다. A/B 매핑은 기기 Trace와 Source Registry를 대조한다. 본선에는 명령별 실행·Trace 기반 상태 경로를 사용한 기록이 있으며, interactive/구독 경로의 모의 검증을 실물 완료로 확대하지 않는다.

검증: [test_chip_tool_session.py](../../../tests/test_chip_tool_session.py), [test_automations.py](../../../tests/test_automations.py), [test_live_assembly.py](../../../tests/test_live_assembly.py). 기기 등록·실제 송신은 이 문서 갱신에서 실행하지 않는다.
