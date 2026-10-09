# RPi5 설정 예시

[`hub.example.toml`](hub.example.toml)과 [`runtime.env.example`](runtime.env.example)은 H0의 **문서용 안전 예시**입니다. 현재 parser·실행 코드가 없으므로 파일을 둔 것만으로 작동하지 않습니다. 실제 설정은 Pi의 `/etc/gonogo/hub.toml` 또는 Git 무시 경로 `configs/local/`에 두고, credential 자체는 별도 권한 제한 파일에 둡니다. 환경변수·설정 우선순위와 OS 기준은 [호스트 환경 결정안](../../docs/rpi5/host-runtime.md)을 따릅니다.

| 설정 영역 | 예정 내용 | 주의 |
|---|---|---|
| Matter | chip-tool 경로, A/B 독립 저장소, Endpoint/Cluster | SDK pin은 Part 1과 확인, credential 포함 금지 |
| Source Registry | 인증 Fabric context + CASE peer ↔ 관리 Controller 표시 | 예시는 placeholder, 실제 매핑은 등록 근거로 작성 |
| Automation | A/B 조건, 1.5초 재확인, A pause 60초 후보 | B는 pause 비연동, 센서는 판정 입력 아님 |
| Trace | MQTT/USB 경로, 저장·중복·누락 처리 | 계약 v0.1 승인과 확장 필드 검증 |
| Rule/Safety | 사용자 허용, 저위험 대상, 최근 LOCAL, 판정 기준 | 측정 없이 임계값을 정답으로 고정하지 않음 |
| nRF | USB 포트, feature spec 1, 150ms timeout | 계약 v1.0 승인 대기, 초기 AI 비활성 |
| LLM | 로컬 실행기 경로, 시연 subset, 2.5초 timeout | 초기 비활성, 모델 다운로드 없음 |
| Dashboard/Recorder | 표시 방식, 보관 경로·기간, 로그 마스킹 | 원본 로그·Dataset는 Git 밖 |

개발 초기에는 장치 연결과 AI/LLM을 명시적으로 비활성화할 수 있어야 합니다. 모드 전환은 mock/Rule-only/nRF/fallback 상태를 화면과 로그에 남깁니다. 실제 dependency와 설정을 적용하는 것은 별도 코드 작업입니다.
