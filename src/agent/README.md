# Hold 전용 Local Small LLM

2026-10-16 · Part 2. 실제 모델은 **LFM2.5-1.2B-Instruct Q4_K_M**, 로컬 llama.cpp llama-server다. LLM은 Matter Controller가 아니며 자유 행동을 만들지 않는다.

| 파일 | 구현 |
|---|---|
| [contracts.py](contracts.py) | request/episode/decision·허용 답·deadline 검증 |
| [prompt.py](prompt.py) | 관측 Interaction의 사실 요약·제한된 선택지·기준 답 |
| [backend.py](backend.py) | loopback HTTP, JSON schema 제약, 고정 prefix 상태 저장/복원 |
| [hold_service.py](hold_service.py) | 비동기 단일 요청·응답 상태·실제 called 집계 |
| [supervisor.py](supervisor.py) | health·예열·연속 실패 circuit/cooldown |

본선 subset은 ignore/wait/notify, 기본 timeout 2.5초·실패 시 wait다. Go/No-Go는 호출하지 않는다. 허용 외/잘못된 답·No-Go로 대체되거나 장면이 바뀐 오래된 답을 적용하지 않는다. notify는 로컬 화면 알림이며 wait/ignore는 조명 명령을 보내지 않는다.

LLM에는 구조화 Interaction 근거를 전달한다. 센서 원값·숨겨진 자동화 Rule·생체 신호를 넣지 않으며 Nordic 점수만으로 자유 정책을 생성하지 않는다. 현재 No-Go의 A pause는 [Rule/Safety Gate](../gate/README.md) 경로다.

실물 통합 10/13: Hold wait 1회, 1.284초. prefix 최적화 bench·모의 문항 결과는 [선정/실측 기록](../../docs/rpi5/sllm-selection.md)과 [원장](../../experiments/registry.csv)을 따르며 Rule-only 대비 추가 가치 검증은 후속이다.

검증: [test_hold_service.py](../../tests/test_hold_service.py), [test_llm_prefix_cache.py](../../tests/test_llm_prefix_cache.py), [test_llm_supervisor.py](../../tests/test_llm_supervisor.py), [test_llm_bench.py](../../tests/test_llm_bench.py). 기본 검사는 모의 HTTP 응답을 사용하며 모델을 다운로드·기동하지 않는다.
