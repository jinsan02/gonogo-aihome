# Pi 애플리케이션 조립

2026-10-16 · Part 2. 외부 입력·도메인 모듈·비동기 작업을 조립한다.

| 파일 | 역할 |
|---|---|
| [serve.py](serve.py) | live/mock HTTP 서버 진입·종료 |
| [simulate.py](simulate.py) | 모의 방 A/B/C CLI |
| [config.py](config.py) | TOML 타입·허용 키·출처/보안 설정 검사 |
| [live.py](live.py) | MQTT·chip-tool·센서·Nordic·LLM 조립, 작업 스레드·오류 격리 |
| [hub.py](hub.py) | Trace → 원본/품질 → Rule/Safety → A 조정 → 추론 근거·Hold·감사 기록 |
| [trace_ingress.py](trace_ingress.py) | bytes·Pi 수신 UTC·receipt ID 원본 저장 |
| [mqtt_input.py](mqtt_input.py) | mosquitto_sub 프로세스·토픽·센서 payload 라우팅 |
| [esp_status.py](esp_status.py), [sensor_timeline.py](sensor_timeline.py) | 장치·센서 상태와 진단 |
| [nrf_link.py](nrf_link.py) | Nordic 링크 호환 확인·상태 갱신 |
| [runtime.py](runtime.py), [events.py](events.py), [journal.py](journal.py) | 허브 루프·이벤트·스냅숏·JSONL |

원본은 평가 전 commit한다. 현재 A pause는 Rule + Safety Gate가 먼저 적용하고 Nordic 결과는 별도 근거로 기록한다. 수신 시점에 5초를 넘게 지난 동기화 Trace는 이력으로 보관해 과거 기록이 live LLM/정지를 유발하지 않게 한다. 단조시계 간격과 UTC 전달 지연을 구분한다.

장면 구분은 episode·판정 창, A 수동 해제는 별도 조작이다. 원본·누적 호출 수·B를 임의 삭제하지 않는다. live는 모의 Source를 거부하고 P0 근거 없는 자동 정지를 허용하지 않는다.

`serve --mock`와 `serve --config` 중 하나를 선택한다. LAN 공개 시 운영 토큰이 필요하다. 실제 Source 검증은 parser 통과가 아니라 [P0 기록](../../experiments/registry.csv)에 근거한다.

검증: [test_live_assembly.py](../../tests/test_live_assembly.py), [test_hub_demo.py](../../tests/test_hub_demo.py), [test_hub_config.py](../../tests/test_hub_config.py), [test_smoke_faults.py](../../tests/test_smoke_faults.py). 실제 Command는 이미 전구가 처리한 뒤 관측하며 현재 Command를 취소하지 않는다.
