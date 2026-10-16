# 도메인 로직

2026-10-16 · Part 2/3 공통 코드. 실행 조립은 [rpi5/](../rpi5/README.md), 기준선은 [v1.1](../docs/PROJECT_BASELINE.md)이다.

| 폴더 | 현재 구현 | 주요 테스트 |
|---|---|---|
| [matter/](matter/README.md) | chip-tool Controller·자동화 A/B·센서 조건 | test_chip_tool_session, test_automations |
| [trace/](trace/README.md) | Trace 검증·순번·Source 후보·SQLite 원본/판정 저장 | test_trace_ingest, test_sqlite_trace_recorder |
| [gate/](gate/README.md) | Rule Go/No-Go/Hold·Safety Gate | test_gate_rules |
| [model/](model/README.md) | 특징 68개·Nordic USB 추론 클라이언트 | test_interfaces, test_nrf_client |
| [agent/](agent/README.md) | Hold 전용 llama-server 호출·응답 검증·상태 감시 | test_hold_service, test_llm_prefix_cache |
| [train/](train/README.md) | 오프라인 라벨·특징 export | test_train_labels, test_feature_export |
| [eval/](eval/README.md) | 비교 평가 경계와 계획, 실행기 미구현 | 비교 실험 후속 |
| [utils/](utils/README.md) | 공통 도구 예약 경계, 현재 실질 구현 없음 | 개별 도메인 테스트 |

테스트 파일은 루트 [tests/](../tests/README.md)에 있다. 순수 정책·기록 계약과 네트워크/프로세스 어댑터를 구분한다. 현재 Command를 차단하거나 Controller identity를 Routine identity로 해석하지 않는다. 실제 검증과 미완료는 [본선 종료 정리](../docs/project-closeout-2026-10-16.md)를 따른다.
