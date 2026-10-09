# Pi 중심 3파트 연동 설명서

2026-10-09 · 구현 준비안. 최종 규격은 각 handoff 계약을 따릅니다.

## 1. 흐름과 책임

```text
조도/압력 ──> src/matter/sensors ──> 독립 Automation A/B
                                       │
                                       v
                               Controller A/B ──Matter──> ESP
                                                            │
                                          표준 Command 처리 │
                                                            v
ESP 실제 Trace ──> ingest ──> recorder/최근 이력 ──> Rule Gate
                                    │                 │
                                    v                 ├─ Go: 개입 없음
                              Feature Builder         ├─ No-Go: Safety → A 다음 생성 pause
                                    │                 └─ Hold: 허용 subset → Local LLM
                                    v                                      │
                              nRF client ──USB──> nRF                      v
                                    │                                Safety/Coordinator
                                    └─ risk + confidence ──> Gate          │
                                                                     기록/화면
```

AI 비활성 시 feature/nRF 경로를 생략하고 검증된 Rule 경로만 사용합니다. nRF timeout 시 실제 승인된 fallback이 있으면 사용하고, 없으면 Rule-only/장애 상태를 명시합니다. 어느 경로도 인증 Source를 만들어내지 않습니다.

## 2. 외부 연결 상태

| 경계 | 현재 문서 상태 | 이번 폴더 준비 기준 | 구현 전에 확인 |
|---|---|---|---|
| Pi↔ESP Matter | 로컬 v0.1, [PR #11](https://github.com/jinsan02/gonogo-aihome/pull/11) v0.2 제안·답변 대기 | A/B 독립 Controller, Fabric, credential 저장소 | ESP/chip-tool SDK pin, Endpoint/Cluster, 등록 절차 |
| ESP→Pi Trace | PR #11 v0.2 제안·답변 대기 | MQTT QoS 1 + USB 대조 후보, 순수 `trace/1` parser 시험 | E1~E7 승인, seq/boot/device metadata, 실제 CASE Source hook |
| Pi↔nRF | v1.0 Part 2·3 내용 합의, 후속 PR 대기 | USB 가상 시리얼, 기존 프레임·feature spec 사용 | 앱 UART·reset·전원·로그 포트 실물 확인 |
| 센서→Pi | 10/08 시연안 | 조도 Matter → A, 압력 MQTT → B | 조도 Endpoint/Cluster, 압력 토픽/schema |
| Gate↔Local LLM | 시연 권장안 | Hold-only, wait/notify/ignore, 2.5초 timeout | 실행기·구조화 응답·허용 선택지 정책 |

USB/BLE/UART를 동시에 기본 경로로 만들지 않습니다. 최신 nRF 계약은 USB를 앞세우고 BLE는 시연 후, ESP UART 직결은 M4 이후 확장안입니다. Part 2·3의 **내용 합의**, GitHub 보완 반영, Pi 실물 검증은 각각 다른 상태입니다.

PR #10의 기존 Part 3 formal review는 **CHANGES_REQUESTED**이며, [보완안 댓글 동의](https://github.com/jinsan02/gonogo-aihome/pull/10#issuecomment-6073941694)를 확인했습니다. 보완 파일의 후속 PR 검토는 남았습니다. Windows COM3/VCOM 1의 ASCII 진단 성공 보고는 있지만 Pi 바이너리 통신·AI는 미검증입니다.

## 3. Pi 내부 인터페이스 준비

다음은 구현 위치와 책임을 정하는 표입니다. 클래스 이름/함수 signature는 아직 계약이 아닙니다.

| 전달 | 책임 위치 | 보존할 내용 |
|---|---|---|
| 설정 → 조립 | configs/rpi5 → rpi5/app | 모드·설정 버전·장치 경로, 비밀은 별도 |
| 센서 → Routine | src/matter/sensors → automations | freshness·offline·문턱값 상태. 판정 입력과 분리 |
| 기기 Trace → 이력 | src/trace/ingest → recorder | 원본 + 검증 상태 + device/boot/seq/target |
| 이력 → features | src/model/features | mono_ms 기준, K=8/N=68, rate_30s 별도 이력 |
| features → nRF 결과 | src/model/clients | req_id·feature_spec, 엔진/모델, p_repeat/confidence, 지연 |
| 관측/추론 → 판정 | src/gate | 근거·품질·episode·Go/No-Go/Hold |
| Hold → LLM → 검증 | src/agent ↔ src/gate | 허용 subset·request/episode·deadline·적용 여부 |
| 승인 → pause | src/gate → src/matter/automations | A만, 다음 생성만, 요청/완료 시각 |
| 상태 → 화면 | 각 모듈 → rpi5/dashboard | 실제 출처·모드·장애·판정·운영 조작 |

먼저 동기적인 단위 함수와 명시적 상태로 계약 테스트를 만들고, 실제 I/O를 붙일 때 async/queue 방식과 backpressure를 선택합니다. 라이브러리 선택과 설치는 별도 작업이며 이번에는 하지 않습니다.

현재 `src/trace/ingest/esp_trace.py`는 메시지 형식과 device/boot/seq 상태만 검증합니다. 그 결과는 기기가 보낸 값의 구조적 유효성일 뿐, CASE 인증이나 A/B 귀속 증거는 아닙니다. MQTT 전송 및 Pi 서비스 구현은 PR #11 답변 뒤 진행합니다.

## 4. 출처·시간·실패 경계

- Source key는 Fabric context + authenticated CASE Peer Node ID입니다. Fabric Index만, A가 송신했다는 예상만, Node ID 숫자 차이만으로 식별하지 않습니다.
- Controller와 Routine을 동일시하지 않습니다. 이 시험의 A/B는 직접 관리하는 Controller/Routine 1:1 구성임을 기록합니다. Groupcast는 별도 GROUP입니다.
- raw Interaction 시각/간격은 기기 단조 시계, 수신 지연은 Pi 시계로 따로 보관합니다.
- MQTT 중복은 device/boot/seq scope로 처리합니다. seq gap/재부팅/역순 수신과 불명확한 Source는 품질 상태로 남기며 pause를 승인하는 근거로 임의 보정하지 않습니다.
- 기존 handoff의 online feature에 필요한 metadata가 빠졌다면 해당 AI 입력을 만들지 않고 상태를 보고합니다.
- LLM 대기 중에도 Trace 수신·Rule Gate는 계속 동작합니다. Rule No-Go가 발생하면 늦은 답은 실행하지 않습니다.
- 장면 구분은 판단 창·episode만 reset합니다. A pause는 별도 해제, 원본 로그와 누적 호출 수는 유지합니다.
- `notify`도 임의 클라우드·메시지 발송을 의미하지 않으며 시연 사용자 화면 범위로 제한합니다.
- 미래 15초 label은 오프라인 학습/평가용입니다. 관측 부족·개입 sample의 null 제외는 온라인 Hold와 다른 개념이며, 미래 정보·label·pause 이후 결과를 feature에 누출하지 않습니다.

## 5. 먼저 합의할 충돌

1. 시나리오 ESP 판정 표기 vs 현재 Pi Gate 계약안: 당장은 Pi 경계대로 준비하되 팀 합의 전 최종 위치로 주장하지 않습니다.
2. ESP GPIO4/5 배치가 시연안과 계약 제안에서 반대입니다. Part 1이 실물 확인 후 계약을 맞춥니다. Pi 문서로 펌웨어 pin을 변경하지 않습니다.
3. V2 LOCAL/A/B 혼합 총 30건은 기준선 A→B→A 30회 반복을 대체하지 않습니다. 각 반복이 3 CASE Command면 90건을 대조합니다.
4. nRF 승인·앱 UART 확인 전에는 USB 실물 연결 성공을 주장하지 않습니다.
5. Gate 임계값, 센서 schema, UI 상태 형식, Python packaging은 아직 결정하지 않았습니다.
