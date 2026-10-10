# Pi 중심 3파트 연동 설명서

2026-10-09 작성한 구현 준비안. **현재 상태는 [2026-10-10 세션 인계](session-handoff.md)와 [PR #11 회신 검토](pr11-part1-reply-2026-10-10.md)가 우선**이다. 아래 "답변 대기/실물 미검증" 일부는 당시 상태다. 최종 규격은 반영된 handoff 계약을 따른다.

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
| Pi↔ESP Matter | [PR #11](https://github.com/jinsan02/gonogo-aihome/pull/11) OPEN, Part 1 E/S 회신 도착 | A/B 독립 Controller/Fabric 코드와 E7 SDK pin 회신 | chip-tool 실제 A/B CASE·동시 구독/P0 미실시 |
| ESP→Pi Trace | Part 1 로컬 펌웨어 MQTT QoS 1+USB 구현·LOCAL 대조 보고 | Pi MQTT 수신·USB Kill Test 코드 | ESP→Pi 실망 송신/USB Linux DTR·RTS/CASE 출처 검증 |
| Pi↔nRF | PR #13 병합, Pi 실물 원장 `EXP-2026-10-10-pi-nrf-01/02` | 앱 UART if02·Axon 응답 20/20 | 전원 직후 RESET 전 무응답 원인 |
| 센서→Pi | 시연안 v1.1·Part 1 S1 수정 | 조도 **Matter** → A, 압력 MQTT → B | Pi live는 아직 MQTT lux 코드; Matter 조도 구독/환산·stale 시험 필요 |
| Gate↔Local LLM | 시연 권장안 | Hold-only, wait/notify/ignore, 2.5초 timeout | 실행기·구조화 응답·허용 선택지 정책 |

USB/BLE/UART를 동시에 기본 경로로 만들지 않습니다. 최신 nRF 계약은 USB를 앞세우고 BLE는 시연 후, ESP UART 직결은 M4 이후 확장안입니다. Part 2·3의 **내용 합의**, GitHub 보완 반영, Pi 실물 검증은 각각 다른 상태입니다.

PR #10의 당시 변경 요청과 [보완안 댓글 동의](https://github.com/jinsan02/gonogo-aihome/pull/10#issuecomment-6073941694)는 후속 [PR #13](https://github.com/jinsan02/gonogo-aihome/pull/13) 병합으로 정리됐습니다. Pi↔nRF 바이너리 프레임과 모의 Interaction+실제 Hold LLM은 2026-10-10 원장 `EXP-2026-10-10-pi-nrf-01/02`에서 부분 실물 검증했습니다. Matter/ESP 통합 검증은 아닙니다.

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

`src/trace/ingest/esp_trace.py`의 형식·순번 검증은 기기 주장 값의 구조적 유효성일 뿐 CASE 인증이나 A/B 귀속 증거가 아닙니다. Pi MQTT 입력·서비스 코드는 생겼지만 **실제 ESP→Pi CASE Trace 수신은 아직 시험하지 않았습니다.** PR #11 회신의 S1 Matter 조도는 현재 Pi MQTT lux 입력과 다르며, 실물 구독 확인 전에는 완료로 표시하지 않습니다.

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

1. 판정 위치: Part 1은 PR #11 회신에서 ESP는 기록·전송만, Pi Coordinator/Gate가 최종 판정한다고 확인했습니다. 이는 실제 CASE/P0 시험 완료와 별개입니다.
2. GPIO4/5: Part 1 보고 실물은 전구 GPIO4·LOCAL 스위치 GPIO5이고 PR #11 계약 머리 그림은 반대입니다. 계약·시연안 D8·배선 사진을 대조해 고정해야 합니다. Pi 문서만으로 펌웨어 배선을 바꾸지 않습니다.
3. V2 LOCAL/A/B 혼합 총 30건은 기준선 A→B→A 30회 반복을 대체하지 않습니다. 각 반복이 3 CASE Command면 90건을 대조합니다.
4. nRF 앱 UART와 Pi 계약 프레임은 원장 `EXP-2026-10-10-pi-nrf-01`에서 확인했지만, ESP USB 미러 및 Matter P0는 별도입니다.
5. Gate 임계값, 센서 schema, UI 상태 형식, Python packaging은 아직 결정하지 않았습니다.
