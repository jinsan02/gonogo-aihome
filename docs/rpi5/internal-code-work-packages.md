# RPi5 내부 코드 작업 분해

2026-10-09 · Part 2 노트북 구현 기준. 전체 시연 순서가 아니라 **RPi5 프로그램 내부 모듈의 책임과 연결 순서**를 미리 정한다. [프로젝트 기준선 v1.1](../PROJECT_BASELINE.md)과 [제안 DB 속성명](normalized-schema.md)을 따른다. Source hook과 파트 간 전송 계약은 팀 합의·실물 검증 전까지 확정으로 표현하지 않는다.

| 작업 | 내부 코드 요소 | 입력 → 출력 | 완료 경계 |
|---|---|---|---|
| **R1 원본 기록기 (로컬 코어 구현)** | `src/trace/recorder` | 수신 bytes·경로·Pi UTC 시각 → `raw_receipts`, 형식 검사 → `interaction_traces`·`receipt_assessments` | 원본 선저장, 오류·중복·충돌·gap 분리, 재시작 후 미평가 수신 복구. 네트워크 수신/Source 인증은 제외 |
| **R2 전송 수신 어댑터 (모의 입력 경계 구현)** | `rpi5/app/trace_ingress.py`, `rpi5/mocks/trace_source.py` | 수신 bytes·경로 → R1의 공통 `RawTraceReceipt` | 원본 DB commit 후에만 저장 완료 알림. 실제 MQTT/USB 연결 끊김·버퍼 초과·재접속 관측은 PR #11 피드백 이후 |
| **R3 출처 등록·품질 경계 (오프라인 후보 판별 구현)** | `src/trace/source_review.py`, `src/trace/recorder` | 기록된 Trace·검사 결과+등록표 → 기록 품질·A/B 후보/불명 표시 | CASE Fabric+Peer Node ID, LOCAL, GROUP 분리. 후보는 Source 인증이 아니며 자동 pause 불가. 실물 Source hook/P0는 미실시 |
| **R4 독립 A/B 자동화 (오프라인 구현)** | `src/matter/controllers`, `src/matter/automations`, `src/matter/sensors` | 재실·어두움·수면·조명 상태 → A ON 또는 B OFF 생성 | A는 연동·pause 가능, B는 외부/비연동. Command 생성 전 조건 재확인 |
| **R5 특징·추론 클라이언트 (모의 nRF로 구현)** | `src/model/features`, `src/model/clients` | Source+Command+State+Timing → 노르딕 요청/수치 응답 | 모델 수치와 정책 분리, timeout·stale·모델 식별 기록. 실물 연동은 P0 이후 |
| **R6 Rule Gate·Safety (오프라인 구현)** | `src/gate` | Trace/품질/추론·권한 → Go/No-Go/Hold 및 A 다음 생성 정지 요청 | 현재 Matter Command 비차단, B·고위험 기기 자동 정지 금지 |
| **R7 Hold 전용 Small LLM (스크립트 대역으로 구현)** | `src/agent` | 구조화 근거+Safety 허용 선택지 → 검증된 답 또는 timeout | Go/No-Go 호출 0, 자유 행동 불허, 늦은 답 적용 금지 |
| **R8 조립·운영·평가 (모의 실행까지)** | `rpi5/app`, `configs/rpi5`, `src/eval`, `deploy/rpi5` | 위 모듈 → 서비스·상태·기록·오프라인 평가 | 설정/비밀 분리, 재시작/디스크 부족/장면 reset 검증, 실측 후 운영 수치 기입 |

개발 검증 순서는 `R2 → R1 → R3 오프라인 경계 → R4의 독립 A/B → 실물 Source P0 → R6/R5 → R7`이다. R8 운영 조립은 필요한 단계마다 얇게 붙인다. R1은 수신기·Gate를 import하지 않고, R2가 원본 `receipt_id`를 만들어 R1에 넘긴다. R1의 `valid`는 형식 유효성일 뿐 CASE 인증이나 A/B Routine 신원 확인이 아니다. R6는 `conflict`·출처 미검증 수신을 자동 No-Go 근거로 사용하지 않는다.

R1 구현은 SQLite 표준 라이브러리의 단일 writer다. DB 파일 경로는 호출자가 지정하고, 운영 위치·권한·백업·보관 기간은 R8에서 확정한다. R2의 이번 범위는 모의 입력과 저장 경계까지만이다. 로컬 임시 DB 테스트만 수행하며 데이터셋 생성, Matter 통신, 모델 실행, Pi 설치를 하지 않는다. PR #11/#12 리뷰를 선행 조건으로 기다리지는 않되 계약 변경 피드백이 오면 R1/R2 매핑과 테스트도 함께 조정한다.

R3의 상세 입력·품질 판정·출처 신뢰 경계는 [출처·기록 품질 기준](source-quality-boundary.md)에 고정한다. DB의 후보 등록이나 `p0_verified` 문자열만으로 실제 인증 출처를 주장하지 않는다.


2026-10-09 2차: R4~R8이 노트북 오프라인 코드와 모의 장면 실행(`rpi5/app/simulate.py`)까지 구현됐습니다. 실제 MQTT·chip-tool·llama.cpp·nRF 실물과 Source P0는 남았습니다. 상세는 [세션 인계서](session-handoff.md).
