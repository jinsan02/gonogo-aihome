# RPi5 다음 코드 세션 인계

2026-10-10 19:30 갱신 · Part 2 @jinsan02 · 노트북 코드 + 일부 Pi 실물 검증. **ESP→Pi MQTT는 실물 확인, CASE/P0는 미완료**

## 먼저 읽을 것

1. 루트 `AGENTS.md` → `docs/PROJECT_BASELINE.md` **v1.1** → `CLAUDE.md` → 이 문서. 기준선과 충돌하면 v1.1이 우선입니다.
2. [PR #11 Part 1 최신 회신·요청](pr11-part1-reply-2026-10-10.md), [RPi5 내부 작업 분해](internal-code-work-packages.md), [R3 출처·품질 기준](source-quality-boundary.md), [Pi 내부 데이터 계약](internal-data-contract.md).
3. `git status --short --branch`와 `git log --oneline -8`을 먼저 확인합니다. 무관한 파일을 `git add .`로 묶지 않습니다.

## 작업 방식 (2026-10-09 사용자 결정)

- RPi5 내부 작업은 브랜치 **`codex/rpi5-recorder`**에 커밋하고 **바로 push**합니다. **PR은 다른 파트와 소통이 필요할 때만** 엽니다 (계약 변경, 다른 파트 확인 요청).
- 노트북에서 모의 실행까지 끝낸 뒤, 프로토타입이 되면 실물 Pi에 올립니다.
- PR #12(내부 스키마)와 #13(Pi↔nRF 보완)은 병합됐습니다. PR #11(ESP↔Pi v0.2)은 OPEN이고 **Part 1 회신 뒤 Part 2의 S1/S7/S13 후속 댓글도 게시**됐습니다([검토표](pr11-part1-reply-2026-10-10.md)). S7 Pi MQTT 계정 생성·3계정 인증은 완료했고, **비밀번호 비공개 전달은 사용자 보고상 완료**됐습니다. **실제 ESP #1·#2가 SEDB로 Pi 브로커에 접속해 메시지를 보내는 것을 확인**했습니다(`EXP-2026-10-10-pi-esp-01`). S1 조도 Matter 구독·Linux USB 대조는 남았습니다.
- Pi↔nRF 계약 보완은 PR #13으로 병합됐습니다. 후속 실물 이슈(전원 직후 RESET 전 무응답)는 별도로 확인합니다.

## 지금 구현된 범위 (로컬 코드와 실물 검증을 구분)

| 단계 | 코드 | 상태 |
|---|---|---|
| R1 원본 기록 | `src/trace/recorder/` | SQLite 원본 선저장, 형식·순번 평가, 재시작 복구 |
| R2 수신 경계 | `rpi5/app/trace_ingress.py`, `mqtt_input.py` | 원본 commit 후 저장 완료, MQTT 입력 코드. **실물 ESP #1 status·#2 pressure/status가 Pi 브로커에 도착, 허브 파서 통과**(`EXP-2026-10-10-pi-esp-01`). 실물 Trace는 아직 없음(Interaction 없음). Kill Test USB 대조(`--mirror`)는 코드만 있고 Linux DTR/RTS는 미확인 |
| R3 출처·품질 | `src/trace/source_review.py` | 후보 표시만, `automatic_pause_eligible=false` |
| R4 자동화 A/B | `src/matter/sensors/`, `automations/`, `controllers/` | 조도 hysteresis·압력 debounce·stale→정지, 1.5초 재확인 후 생성, A 정지/연장/만료/해제, B는 정지 경로 없음, chip-tool 인자 생성(실행 미검증) |
| R5 특징·nRF | `src/model/features/`, `src/model/clients/` | Pi↔nRF 실물 `EXP-2026-10-10-pi-nrf-01`: DK fw 0x402 Axon 20/20, RTT 중앙값 10.5ms·최대 12ms. 전원 직후 RESET 전 무응답은 Part 3 확인 대기 |
| R6 Gate | `src/gate/rules.py`, `safety.py` | Rule: 짧은 출처·방향 교대(≤5초) No-Go, 긴 교대(≤120초) Hold. Safety: 기준선 13장 5조건 + 출처 조건(P0 확인 또는 mock 모드의 mock) |
| R7 Hold LLM | `src/agent/hold_service.py`, `backend.py`, `prompt.py` | Pi에서 LFM2.5 서버·nRF와 함께 `serve --mock` 연동(`EXP-2026-10-10-pi-nrf-02`), Hold 답 약 1.2초. **Interaction/Source는 모의**이므로 Matter 통합 결과는 아님 |
| R8 조립·모의 실행 | `rpi5/app/hub.py`, `rpi5/app/simulate.py`, `rpi5/mocks/` | 장면 A/B/C 전체를 모의 방으로 실행, 이벤트 로그(JSONL 선택) |
| 화면 | `rpi5/dashboard/` | 표준 라이브러리 HTTP + SSE. 발표 화면 `/`, 운영 화면 `/operator`(토큰). 장면 구분·A 정지 해제·AI 경로 스위치, 모의 모드에서만 LOCAL/압력 입력. **ESP 3대 역할별 행**(`rpi5/app/esp_status.py`, `[esp]` 설정; #3은 `lux_via = "matter"`면 "Matter 전용"), nRF 링크, 허브 응답 없음 표시 |
| 설정·실물 조립 | `rpi5/app/config.py`, `mqtt_input.py`, `live.py` | `hub.toml` 엄격 검사(인라인 비밀·live의 mock 출처·근거 없는 P0 거부), `mosquitto_sub` 기반 MQTT 입력, chip-tool 작업 스레드, 판정·Hold·A 조치·운영 기록 DB 저장 |

모의 실행: `python -m rpi5.app.simulate` (옵션 `--no-ai`, `--no-llm`, `--llm-delay 2.0`, `--llm-answer notify`, `--journal tmp/run.jsonl`). 출력은 **모의 출처·고정 AI 값·스크립트 LLM 답**이며 측정값이 아닙니다.

검사: 저장소 계약 OK, 표준 라이브러리 테스트 통과(Windows에서 pty 1개 건너뜀, Linux CI에서 실행). uv Python 3.12 사용, 패키지 설치 없음.

## 모의 실행에서 확인한 시나리오 문제 (팀 공유 필요)

1. **B→C 전환의 거짓 Hold** — A 정지 해제 후의 A ON이 정지 전 B OFF와 비교돼 Hold가 되고 LLM을 1회 호출했습니다. **운영자 A 정지 해제를 개입으로 보고 판정 창을 새로 시작**하도록 고쳤습니다(에피소드·LLM 누적·원본은 유지). 장면 구분과 별개 조작입니다.
2. **장면 C의 LLM 응답 시간 여유는 2.5초가 아니라 약 1.5초**입니다. Hold(B OFF) 다음 A ON이 1.5초 뒤에 오고, 그 A ON이 No-Go라서 대기 중 Hold를 대체합니다. LLM이 1.5초 안에 답하지 못하면 화면에는 "LLM 답: 대기" 대신 "No-Go로 대체"가 나옵니다. V8 실측 목표를 1.5초 미만으로 잡거나, 시나리오 C 대사를 이 경우까지 포함하도록 맞춰야 합니다.
3. A 정지는 Rule 판정 직후 적용하고 nRF 추론(참고값)은 그 뒤에 호출합니다. nRF 150ms가 V6(1.5초 미만) 예산을 쓰지 않습니다.

화면 리허설: `python -m rpi5.app.serve --mock` → 출력된 `/operator#t=...` 링크. Pi 실물: `python -m rpi5.app.serve --config /etc/gonogo/hub.toml` (LAN 노출 시 `GONOGO_OPERATOR_TOKEN` 필수).

PR #12(내부 스키마)는 Part 3 승인 후 `model_id` 형식(`0x`+대문자 16진수 8자리) CHECK·테스트를 반영해 **병합**했고, 이 브랜치에 main을 병합했습니다.

## 다음 작업

2026-10-09까지 chip-tool interactive 세션(Controller별 OnOff 구독·명령), 배포 파일(systemd·udev·Mosquitto), 설치 스크립트, 사전 점검, 이벤트 저널, 측정 보고서(`report.py`), Source Kill Test 도구(`kill_test.py`)를 만들었습니다. **Part 1의 새 S1 회신으로 노트북 코드에도 Matter 조도 구독 경로를 추가할 일이 생겼습니다.** 실제 chip-tool 출력·MeasuredValue를 확인한 뒤 파서와 자동화 A 연결을 고정합니다.

다음 우선순위는 **(1) S1 Matter 조도 구독 경로(화면 정합성은 `lux_via`로 처리), (2) 실물 ESP 입력으로 live 허브 기동·LOCAL Trace 수신 확인(MQTT 접속은 확인됨), (3) ESP USB Linux DTR/RTS 확인, (4) SDK pin으로 chip-tool A/B 준비, (5) 실제 CASE Source Kill Test**입니다. [Pi 첫 실행 런북](pi-bringup.md)의 이미 완료한 단계는 다시 설치하지 말고 현재 상태를 검증해 이어갑니다. P0 뒤에만 V4·V6·V7·V8을 Matter 실물 지표로 측정합니다.

Part 1이 [PR #11](https://github.com/jinsan02/gonogo-aihome/pull/11)에 E1~E15/S1~S14를 항목별로 회신했습니다. E7 SDK pin과 세 ESP `device_id`가 나왔습니다. **S1은 Matter 조도 구현으로 수정**, S5/S9/S11/S12 및 CASE/P0 실물 검증은 미완료입니다. 현재 Pi live 코드의 MQTT lux 입력은 시연안 v1.1·Part 1 구현과 맞지 않으므로 [회신 검토표](pr11-part1-reply-2026-10-10.md)에 따라 별도 작업이 필요합니다. 조도 Matter 구독을 확인하기 전에는 실물 자동화 A가 준비됐다고 쓰지 않습니다.

## 2026-10-10 Claude 세션 추가분

- **Kill Test 계약 6.4:** `kill_test.py --mirror <ESP USB>`가 `TRACE` 줄과 MQTT를 `(device_id, boot_id, seq)`로 대조(USB에만/MQTT에만/출처 불일치/기기 seq 구멍 → FAIL). 없으면 보고서에 `mqtt_only`.
- **ESP 상태 화면(계약 8):** RSSI·`last_seq`·`trace_dropped`·`fabrics`·`source_unresolved`, 센서 값과 끊김, 미수신 기기도 행 유지. 허브는 Trace seq gap을 집계.
- **예외처리 점검(6c3d5c1):** 이상한 Trace 한 건이 이후 판정·재시작을 모두 막던 결함 수정(파서 정수 범위·중첩 거부, 비저장 오류는 그 건만 보류=`trace_deferred`), chip-tool·mosquitto_sub 수신 스레드 사망 시 재시작 경로로, 3초 넘게 밀린 명령 미전송(`stale_not_sent`), 대시보드 포트 실패 시 정리, LLM HTTP 깨짐 처리, 화면 "허브 응답 없음", 사전 점검에 디스크·시계 경고.
- **Pi 네트워크:** SEDB(2.4GHz ch7 WPA2) `192.168.0.13`(DHCP 임시, 예약 안 함 — 연습용 사용자 결정), Wi-Fi 절전 끔(프로파일 고정), 노트북 SSH 별칭 `gonogo-pi-wifi`. 유선 `gonogo-pi`는 비상용.

## 2026-10-09 점검 결과

- 노트북 스모크·장애 주입 테스트(`tests/test_smoke_faults.py`)로 찾은 빈틈을 고쳤습니다: MQTT 묶음 중 한 건 오류 시 나머지 유실, 명령 작업 스레드 사망, 저널 오류로 판정 중단, 시간 초과된 운영 명령의 늦은 실행, 대시보드의 비객체 JSON 처리 오류, 느린 화면 연결 방치, nRF 분리 후 재연결 불가, 이벤트·Hold 기록 무한 증가, 같은 DB 재실행 시 출처 후보 중복 등록.
- 모니터링 화면을 브라우저로 장면 A→B→전환→C 끝까지 조작해 확인했습니다. 새로고침 시 중복 없이 복원, 375px 폭에서 가로 스크롤 없음.
- Part 3: [PR #13](https://github.com/jinsan02/gonogo-aihome/pull/13)은 2026-10-10 병합됐습니다. Pi↔nRF 실물 확인은 위 원장 참조. 전원 직후 RESET 문제와 PC 골든 `p_q=157` 대조는 후속 확인입니다.
- Part 1: [PR #11](https://github.com/jinsan02/gonogo-aihome/pull/11) 회신 수신. 시연 네트워크는 공유기 `SEDB`/Pi Wi-Fi로 정정됐고 `192.168.0.13`은 **임시 주소**입니다. Pi에서 ESP #1/#2 MQTT 계정을 만들고 기존 허브 포함 3계정 인증을 확인했습니다. 비밀번호는 `~/gonogo/config/esp-mqtt-credentials.txt`(0600)에만 있으며, 사용자가 Part 1에 비공개 전달했다고 보고했습니다. 19:1x에 실물 ESP #1·#2의 Pi 브로커 접속과 메시지 수신을 확인했습니다(#2 pressure 5Hz, 두 보드 status). 계약 본문 1.1~1.3과 GPIO 그림은 아직 이전 값입니다.

## 아직 하지 않은 것

- Pi SSH는 2026-10-10 복구됐습니다. SafeWave를 멈추고 Pi에 Mosquitto·허브 및 LLM을 준비했으며 nRF 바이너리 프레임 실물 응답과 ESP→Pi MQTT 접속을 확인했습니다. **실물 Trace·USB 대조, live 허브로 실물 ESP 입력 처리, chip-tool CASE, Multi-Admin, P0는 아직 미실시**입니다.
- Part 1의 로컬 펌웨어 시험과 Pi의 nRF/LLM 시험은 서로 다른 경로입니다. 결합 시연 완료로 합쳐 적지 않습니다.
- Rule 임계값(5초/120초), A 정지 60초, 최근 LOCAL 120초, 센서 문턱값은 **미측정 기본값**입니다. 리허설 실측 후 로컬 설정에 둡니다.
