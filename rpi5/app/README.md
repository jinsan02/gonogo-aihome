# Pi 애플리케이션 조립

허브의 얇은 시작점입니다. `trace_ingress.py`는 전송과 무관하게 원본 bytes·Pi 수신 UTC 시각·경로·새 `receipt_id`를 묶어 기록기에 넘깁니다. 원본 저장 성공 후에만 ID를 돌려주며 형식 검사나 Source 인증은 하지 않습니다. 전체 서비스의 설정 검증 → 컴포넌트 생성 → 연결 → 종료 정리는 아직 구현 전입니다. Python 진입점·패키징 방식은 확정하지 않았습니다.

- 사용할 모듈: `src/matter`, `trace`, `gate`, `model`, `agent`, `utils`.
- 서로 다른 Controller A/B의 저장소와 수명주기를 분리합니다.
- Matter 처리, Trace 수신, nRF 요청, LLM 요청은 서로를 장시간 대기시키지 않습니다.
- 종료 시 새 자동화 작업 생성을 멈추고, 이미 들어온 Matter Command를 차단하지 않습니다. 로그 flush·연결 종료를 명시합니다.
- AI/LLM 비활성, 장치 오프라인, 연결 실패 상태를 화면으로 전달합니다.

여기에는 Rule, Source 식별, MQTT parser, nRF frame codec을 넣지 않습니다. 해당 경계 모듈을 호출만 합니다. 지금 검증된 것은 하드웨어 없는 수신·원본 저장 경계이며, 전체 조립/종료 및 실제 동작은 별도 단계에서 검증합니다.

## 2026-10-09 추가

- `hub.py`: Trace 1건 → 원본 기록 → 형식·순번 → 출처 후보 → 장면 창 → Rule → Safety → A 정지 → Tiny AI 참고값 → Hold 요청 순서의 조립. 모든 단계를 `HubEvent`로 남깁니다. 운영 조작은 `scene_reset`(장면 구분)과 `release_a`(A 정지 해제, 판정 창 재시작)로 분리했습니다.
- `simulate.py`: 모의 방(`rpi5/mocks/demo_room.py`)으로 장면 A/B/C를 실행하는 CLI. 출력은 모의값입니다.
