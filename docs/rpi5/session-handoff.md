# RPi5 다음 코드 세션 인계

## 2026-10-16 현재 인계 — 아래 날짜별 기록보다 우선

- **10/15 본선 시연 종료**(사용자 확인). 현재 단계는 결과 보존·후속 검증이다. 최신 상태는 [본선 종료 정리](../project-closeout-2026-10-16.md), 미완료는 [후속 검증 #28](https://github.com/jinsan02/gonogo-aihome/issues/28)을 따른다.
- Go/No-Go 프로젝트의 현재 Source of Truth는 `docs/PROJECT_BASELINE.md` **v1.1**이다. 과거 ShadowFabric 문서 또는 이전 대화 내용이 충돌하면 v1.1 기준선을 우선한다.
- 다음 세션은 작업 전에 기준선과 이 인계를 먼저 읽고, `AGENTS.md`, 종료 정리, Git 상태·최근 PR/이슈를 확인한다.
- 작업 루트는 **C:\gonogo-aihome**. 새 작업은 최신 main의 짧은 브랜치에서 시작한다. 아래 `codex/rpi5-recorder` 직접 작업/push 지시는 과거 세션 규칙이며 현재 작업 지시가 아니다.
- 10/13 통합 1회, 10/15 현장 망 CASE A/B·LOCAL·세 판정은 근거가 있다. 전체 2분·3회 연속·실제 집 정확도는 미검증이다.
- 관리자 Pi `/operator`와 심사관 Vercel 화면이 운영 경로다. 사이트 배포만으로 Pi 실시간 수신이 보장되지 않으며 재개 시 Pi·터널·릴레이 상태부터 확인한다. 현재 장치/서비스 가동 상태는 이번 정리에서 조회하지 않았다.
- `codex/demo-link-stability`와 이름 있는 `pre-closeout 2026-10-16` stash에 미반영 릴레이 작업을 보존했다. 후속 리뷰 없이 main에 섞거나 폐기하지 않는다. 로컬 미추적 발표자료도 보존한다.

## 이전 세션 기록 (해당 날짜 당시 상태)

2026-10-13 통합 시연 1회까지 갱신 · Part 2 @jinsan02 · **Pi 시험 설정 `p0_verified`, 허브는 안전하게 종료됨; 통합 C 실물 1회 통과, 전체 2분·3회 연속 미검증**

## 2026-10-13 최신 상태 (아래 10/10 기록보다 우선)

- 실물 통합 C 한 회차(`EXP-2026-10-13-pi-unified-01`)에서 LOCAL OFF→A ON→B OFF→A ON→B OFF, **Go 2·Hold 1·No-Go 2**, Hold LLM `wait` 1회(1.284초), A ON↔첫 B OFF **39.121초**, 최종 전구 OFF를 확인했습니다. 현재 Matter Command는 모두 처리하고 A의 다음 Command 생성만 정지했습니다. 압력은 2154(최고 2371)까지 올라간 뒤 0으로 돌아왔습니다. 종료는 LOCAL OFF 후 102.301초였으나 화면 전환부터의 전체 2분은 재지 않았습니다.
- 가벼운 인형 대신 무게 있는 물체로 압력 기준 590을 넘겼습니다. 본선 소품·위치의 3회 반복, 통합 흐름 3회 연속, 발표 3분과 시연 2분의 실제 타이머 검증은 남았습니다. 사전 압력 확인은 **허브를 멈춘 상태**에서 하고, 허브 실행 중 확인해 생긴 B/A 명령을 본 시연 기록과 섞지 않습니다.
- 최신 발표·시연 대본은 [`docs/team/presentation-script-5slides-2026-10-13.md`](../team/presentation-script-5slides-2026-10-13.md), [`docs/team/demo-script-unified-2026-10-13.md`](../team/demo-script-unified-2026-10-13.md)입니다. 아래의 C 미통과·PR #14 OPEN 표기는 10/10 당시 기록이며 **현재 상태가 아닙니다**. PR #14는 병합됐고, #11·#17은 여전히 열려 있습니다.

## 먼저 읽을 것

1. 루트 `AGENTS.md` → `docs/PROJECT_BASELINE.md` **v1.1** → `CLAUDE.md` → 이 문서. 기준선과 충돌하면 v1.1이 우선입니다.
2. [실물 통합 진행표](integration-schedule.md), [PR #11/#14·이슈 #15 상태](pr11-part1-reply-2026-10-10.md), [실험 원장](../../experiments/registry.csv)을 먼저 읽습니다. 다음으로 [내부 코드 작업 분해](internal-code-work-packages.md), [출처·품질 기준](source-quality-boundary.md), [Pi 내부 데이터 계약](internal-data-contract.md)을 봅니다.
3. `git status --short --branch`와 `git log --oneline -8`을 먼저 확인합니다. 무관한 파일을 `git add .`로 묶지 않습니다.

## 작업 방식 (2026-10-09 사용자 결정)

- RPi5 내부 작업은 브랜치 **`codex/rpi5-recorder`**에 커밋하고 **바로 push**합니다. **PR은 다른 파트와 소통이 필요할 때만** 엽니다 (계약 변경, 다른 파트 확인 요청).
- 노트북에서 모의 실행까지 끝낸 뒤, 프로토타입이 되면 실물 Pi에 올립니다.
- PR #12/#13은 병합됐습니다. 계약 [PR #11](https://github.com/jinsan02/gonogo-aihome/pull/11)과 Part 1 펌웨어 [PR #14](https://github.com/jinsan02/gonogo-aihome/pull/14)는 **OPEN**, 공동 통합 [이슈 #15](https://github.com/jinsan02/gonogo-aihome/issues/15)도 OPEN입니다. ESP 3대의 Pi MQTT 접속, 전구 Fabric A/B 등록과 실제 CASE Source, CASE/LOCAL 정식 시험 결과는 아래 최신 상태를 봅니다.
- Pi↔nRF 계약 보완은 PR #13으로 병합됐습니다. 후속 실물 이슈(전원 직후 RESET 전 무응답)는 별도로 확인합니다.

## 지금 구현된 범위 (로컬 코드와 실물 검증을 구분)

| 단계 | 코드 | 상태 |
|---|---|---|
| R1 원본 기록 | `src/trace/recorder/` | SQLite 원본 선저장, 형식·순번 평가, 재시작 복구 |
| R2 수신 경계 | `rpi5/app/trace_ingress.py`, `mqtt_input.py` | ESP 3대의 Pi MQTT 데이터와 전구 LOCAL/CASE Trace 실물 수신. 정식 시험에서 CASE 90건·LOCAL 10건을 장치 카운터와 대조(`EXP-2026-10-10-pi-p0-01`). USB 미러는 쓰지 않았고, 계약 6.4는 팀 합의한 카운터 대체안으로 검증 |
| R3 출처·품질 | `src/trace/source_review.py` | Fabric A/B와 실제 CASE peer의 90건 출처 일치 확인. GROUP 5/5 및 브로커 재전송·오판 방지 재시험 후 사람 확인을 받아 **Pi 라이브 시험 설정만** `p0_verified`로 승격. 코드의 후보 표시와 인증 근거는 여전히 별개 |
| R4 자동화 A/B | `src/matter/sensors/`, `automations/`, `controllers/` | A는 현재 **MQTT `lux` 한 경로**, B는 MQTT 압력. 상자 안 실측으로 조도 270/520 lux·압력 590/300 적용. A/B chip-tool 실제 등록·명령 시험은 했으나 허브의 상시 구독 출력 해석·전체 장면 시연은 남음 |
| R5 특징·nRF | `src/model/features/`, `src/model/clients/` | Pi↔nRF 실물 `EXP-2026-10-10-pi-nrf-01`: DK fw 0x402 Axon 20/20, RTT 중앙값 10.5ms·최대 12ms. 전원 직후 RESET 전 무응답은 Part 3 확인 대기 |
| R6 Gate | `src/gate/rules.py`, `safety.py` | Rule: 짧은 출처·방향 교대(≤5초) No-Go, 긴 교대(≤120초) Hold. Safety: 기준선 13장 5조건 + 출처 조건(P0 확인 또는 mock 모드의 mock) |
| R7 Hold LLM | `src/agent/hold_service.py`, `backend.py`, `prompt.py` | Pi에서 LFM2.5 서버·nRF와 함께 `serve --mock` 연동(`EXP-2026-10-10-pi-nrf-02`), Hold 답 약 1.2초. **Interaction/Source는 모의**이므로 Matter 통합 결과는 아님 |
| R8 조립·모의 실행 | `rpi5/app/hub.py`, `rpi5/app/simulate.py`, `rpi5/mocks/` | 장면 A/B/C 전체를 모의 방으로 실행, 이벤트 로그(JSONL 선택) |
| 화면 | `rpi5/dashboard/` | 표준 라이브러리 HTTP + SSE. 발표 화면 `/`, 운영 화면 `/operator`(토큰). ESP 3대의 MQTT 상태·말단 장치 상태 필드, nRF 링크, 허브 응답 없음 표시. #3의 현재 자동화 입력은 `lux_via = "mqtt"`; Matter Endpoint는 유지하되 구독 실측은 선택 후속 |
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

**(1) GROUP 5/5 완료:** 초기에는 [Part 1 콘솔](https://github.com/jinsan02/gonogo-aihome/issues/15#issuecomment-6097872157)에서 메시지 도착 후 복호화 실패가 보였지만, [키 세트 정렬 후](https://github.com/jinsan02/gonogo-aihome/issues/15#issuecomment-6097896122) seq 304·306을 얻었습니다. 추가 실측 seq 311·313·314까지 모두 `group:D7366913E3278B01:0101`로 분리됐고 중간 A CASE 명령도 별도였습니다(`EXP-2026-10-10-pi-group-01`). GROUP은 CASE A/B에 귀속하지 않습니다.

**(2) 재전송의 live 안전 경계 재시험 완료:** 과거 결함은 `EXP-2026-10-10-pi-reconnect-01`로 남깁니다. 수정본 `3a7ad1c`를 Pi에 배포한 뒤 브로커 중단 중 B OFF·A ON이 성공했고, 재연결 시 CASE seq317·318이 원본으로 저장되면서 live 판정·LLM·A 정지·조도 오류는 0이었습니다(`EXP-2026-10-10-pi-reconnect-02`). 사람 승인을 받아 Pi의 비공개 `hub-check.toml`만 `p0_verified`와 원장 근거로 승격했습니다. **(3) 실물 장면:** A와 B는 각 1회 성공(`pi-scene-a-01`, `pi-scene-b-01`). C는 Hold→LLM `wait`→No-Go·A 정지의 기능 경로는 확인했지만, 첫 배치 압력 0으로 A→B 91.35초, 두 번째 목표 시각도 압력 1이었습니다(`pi-scene-c-01/02`). 이후 사용자가 압력 0 원인을 보려고 직접 하중/위치를 바꾸자 1714로 센서가 반응했습니다. 그러나 마지막 LOCAL 후 120초가 지난 상태여서 A/B CASE 16건의 No-Go가 `no_recent_local`로 A 정지를 못 했습니다(`pi-pressure-probe-01`). 압력 0·전구 ON 확인 후 **허브 PID 35752만 종료**, Mosquitto는 유지했습니다. 압력 보드 재부팅 1회 원인은 미확인입니다. **(4) 다음 우선순위:** 사용자가 제안한 무게감 있는 물체로 허브 중지 상태에서 압력 590 이상 3회 연속 확인 → 새 LOCAL부터 120초 안에 C 35~45초 간격 재시험 → A/B/C 연속 3회와 115초 리허설. 오래된 LOCAL에 의존해 No-Go 자동 정지를 기대하지 않습니다. chip-tool 상시 세션·구독, ESP #3 Matter `MeasuredValue`, Wi-Fi 전환은 별도 후속입니다. [장면 시험 순서·결과](scene-abc-rehearsal-2026-10-10.md)를 따릅니다.

PR #11 본문은 연습망/최종망, GPIO4 전구·GPIO5 LOCAL, ESP #3의 Matter+MQTT 이중 출력, USB 대신 장치 카운터 대체 대조를 반영해야 합니다. PR #14의 `0.2.1`은 세 보드에 올라갔지만 PR 자체는 아직 OPEN입니다. PR 병합과 실물 검증을 같은 상태로 쓰지 않습니다.

## 2026-10-10 이전 Claude 세션 기록 (아래의 당시 상태보다 위 최신 상태 우선)

- **Kill Test 계약 6.4:** `kill_test.py --mirror <ESP USB>`가 `TRACE` 줄과 MQTT를 `(device_id, boot_id, seq)`로 대조(USB에만/MQTT에만/출처 불일치/기기 seq 구멍 → FAIL). 없으면 보고서에 `mqtt_only`.
- **ESP 상태 화면(계약 8):** RSSI·`last_seq`·`trace_dropped`·`fabrics`·`source_unresolved`, 센서 값과 끊김, 미수신 기기도 행 유지. 허브는 Trace seq gap을 집계.
- **예외처리 점검(6c3d5c1):** 이상한 Trace 한 건이 이후 판정·재시작을 모두 막던 결함 수정(파서 정수 범위·중첩 거부, 비저장 오류는 그 건만 보류=`trace_deferred`), chip-tool·mosquitto_sub 수신 스레드 사망 시 재시작 경로로, 3초 넘게 밀린 명령 미전송(`stale_not_sent`), 대시보드 포트 실패 시 정리, LLM HTTP 깨짐 처리, 화면 "허브 응답 없음", 사전 점검에 디스크·시계 경고.
- **Pi 네트워크:** SEDB(2.4GHz ch7 WPA2) `192.168.0.13`(DHCP 임시, 예약 안 함 — 연습용 사용자 결정), Wi-Fi 절전 끔(프로파일 고정), 노트북 SSH 별칭 `gonogo-pi-wifi`. 유선 `gonogo-pi`는 비상용.

## 2026-10-09 점검 결과

- 노트북 스모크·장애 주입 테스트(`tests/test_smoke_faults.py`)로 찾은 빈틈을 고쳤습니다: MQTT 묶음 중 한 건 오류 시 나머지 유실, 명령 작업 스레드 사망, 저널 오류로 판정 중단, 시간 초과된 운영 명령의 늦은 실행, 대시보드의 비객체 JSON 처리 오류, 느린 화면 연결 방치, nRF 분리 후 재연결 불가, 이벤트·Hold 기록 무한 증가, 같은 DB 재실행 시 출처 후보 중복 등록.
- 모니터링 화면을 브라우저로 장면 A→B→전환→C 끝까지 조작해 확인했습니다. 새로고침 시 중복 없이 복원, 375px 폭에서 가로 스크롤 없음.
- Part 3: [PR #13](https://github.com/jinsan02/gonogo-aihome/pull/13)은 2026-10-10 병합됐습니다. Pi↔nRF 실물 확인은 위 원장 참조. 전원 직후 RESET 문제와 PC 골든 `p_q=157` 대조는 후속 확인입니다.
- Part 1: [PR #11](https://github.com/jinsan02/gonogo-aihome/pull/11) 회신 수신. 시연 연습망은 공유기 `SEDB`/Pi Wi-Fi이고 `192.168.0.13`은 임시 주소입니다. ESP 3대 MQTT 계정은 Pi 비공개 설정에만 있으며 Part 1에 별도 전달됐습니다. 그 뒤 세 보드 실물 접속과 CASE/LOCAL 시험은 위 최신 상태·원장을 참조합니다.

## 아직 하지 않은 것

- Pi SSH, Mosquitto, nRF, ESP MQTT, 전구 Fabric A/B, CASE 90/90·LOCAL 10/10 정식 시험, GROUP 5/5와 브로커 재연결 시 CASE 버퍼 재전송 2/2·과거 Trace 오판 방지 재시험까지 관측했습니다. 사람 승인 뒤 **Pi 시험 설정은 `p0_verified`**입니다. USB 대조는 실제로 하지 않았고 계약 6.4 대체 카운터 대조를 사용했습니다. C의 물리 압력 배치·40초 간격과 A/B/C 3회 연속 재현은 아직 미실시/미통과입니다.
- Part 1의 로컬 펌웨어 시험과 Pi의 nRF/LLM 시험은 서로 다른 경로입니다. 결합 시연 완료로 합쳐 적지 않습니다.
- Rule 임계값(5초/120초), A 정지 60초, 최근 LOCAL 120초는 아직 데모 실측으로 확정하지 않았습니다. 센서 문턱값은 상자 안 S11 실측으로 조도 270/520 lux·압력 590/300에 업데이트됐고 물리 입력 한 차례가 통과했습니다. 인형을 센서 밖에 둔 3회차 0은 의도된 음성 대조였습니다.
