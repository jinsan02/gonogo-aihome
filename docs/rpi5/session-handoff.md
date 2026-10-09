# RPi5 다음 코드 세션 인계

2026-10-09 (2차) · Part 2 @jinsan02 · 노트북 오프라인 구현 상태

## 먼저 읽을 것

1. 루트 `AGENTS.md` → `docs/PROJECT_BASELINE.md` **v1.1** → `CLAUDE.md` → 이 문서. 기준선과 충돌하면 v1.1이 우선입니다.
2. [RPi5 내부 작업 분해](internal-code-work-packages.md), [R3 출처·품질 기준](source-quality-boundary.md), [Pi 내부 데이터 계약](internal-data-contract.md).
3. `git status --short --branch`와 `git log --oneline -8`을 먼저 확인합니다. 무관한 파일을 `git add .`로 묶지 않습니다.

## 작업 방식 (2026-10-09 사용자 결정)

- RPi5 내부 작업은 브랜치 **`codex/rpi5-recorder`**에 커밋하고 **바로 push**합니다. **PR은 다른 파트와 소통이 필요할 때만** 엽니다 (계약 변경, 다른 파트 확인 요청).
- 노트북에서 모의 실행까지 끝낸 뒤, 프로토타입이 되면 실물 Pi에 올립니다.
- PR #11(ESP↔Pi v0.2), #12(내부 스키마) 리뷰는 기다리지 않고 진행하고, 피드백이 오면 반영합니다.
- `docs/handoff/`, ADR 0002, `tests/test_handoff_examples.py`의 Pi↔nRF 보완은 **커밋하지 않은 작업 트리 변경**으로 남아 있습니다. 계약 문서라 별도 PR과 Part 3 승인으로 올립니다.

## 지금 구현된 범위 (모두 노트북 오프라인, 모의 입력)

| 단계 | 코드 | 상태 |
|---|---|---|
| R1 원본 기록 | `src/trace/recorder/` | SQLite 원본 선저장, 형식·순번 평가, 재시작 복구 |
| R2 수신 경계 | `rpi5/app/trace_ingress.py` | 원본 commit 후에만 저장 완료. 실제 MQTT/USB 어댑터 없음 |
| R3 출처·품질 | `src/trace/source_review.py` | 후보 표시만, `automatic_pause_eligible=false` |
| R4 자동화 A/B | `src/matter/sensors/`, `automations/`, `controllers/` | 조도 hysteresis·압력 debounce·stale→정지, 1.5초 재확인 후 생성, A 정지/연장/만료/해제, B는 정지 경로 없음, chip-tool 인자 생성(실행 미검증) |
| R5 특징·nRF | `src/model/features/`, `src/model/clients/` | `feature_spec=1` 골든 벡터, 계약 예시 프레임 재현, 150ms·늦은 응답 폐기·ERROR·분리, `ai_source=nrf/fallback/unavailable`, termios 시리얼(Linux CI pty 시험) |
| R6 Gate | `src/gate/rules.py`, `safety.py` | Rule: 짧은 출처·방향 교대(≤5초) No-Go, 긴 교대(≤120초) Hold. Safety: 기준선 13장 5조건 + 출처 조건(P0 확인 또는 mock 모드의 mock) |
| R7 Hold LLM | `src/agent/hold_service.py`, `backend.py`, `prompt.py` | 비동기, 2.5초 timeout→wait, No-Go가 대기 중 Hold를 대체, 장면 reset 후 답 폐기, loopback llama.cpp 백엔드(실서버 미검증, 모델 미다운로드) |
| R8 조립·모의 실행 | `rpi5/app/hub.py`, `rpi5/app/simulate.py`, `rpi5/mocks/` | 장면 A/B/C 전체를 모의 방으로 실행, 이벤트 로그(JSONL 선택) |

| 화면 | `rpi5/dashboard/` | 표준 라이브러리 HTTP + SSE. 발표 화면 `/`, 운영 화면 `/operator`(토큰). 장면 구분·A 정지 해제·AI 경로 스위치, 모의 모드에서만 LOCAL/압력 입력 |
| 설정·실물 조립 | `rpi5/app/config.py`, `mqtt_input.py`, `live.py` | `hub.toml` 엄격 검사(인라인 비밀·live의 mock 출처·근거 없는 P0 거부), `mosquitto_sub` 기반 MQTT 입력, chip-tool 작업 스레드, 판정·Hold·A 조치·운영 기록 DB 저장 |

모의 실행: `python -m rpi5.app.simulate` (옵션 `--no-ai`, `--no-llm`, `--llm-delay 2.0`, `--llm-answer notify`, `--journal tmp/run.jsonl`). 출력은 **모의 출처·고정 AI 값·스크립트 LLM 답**이며 측정값이 아닙니다.

검사: 저장소 계약 OK, 표준 라이브러리 테스트 통과(Windows에서 pty 1개 건너뜀, Linux CI에서 실행). uv Python 3.12 사용, 패키지 설치 없음.

## 모의 실행에서 확인한 시나리오 문제 (팀 공유 필요)

1. **B→C 전환의 거짓 Hold** — A 정지 해제 후의 A ON이 정지 전 B OFF와 비교돼 Hold가 되고 LLM을 1회 호출했습니다. **운영자 A 정지 해제를 개입으로 보고 판정 창을 새로 시작**하도록 고쳤습니다(에피소드·LLM 누적·원본은 유지). 장면 구분과 별개 조작입니다.
2. **장면 C의 LLM 응답 시간 여유는 2.5초가 아니라 약 1.5초**입니다. Hold(B OFF) 다음 A ON이 1.5초 뒤에 오고, 그 A ON이 No-Go라서 대기 중 Hold를 대체합니다. LLM이 1.5초 안에 답하지 못하면 화면에는 "LLM 답: 대기" 대신 "No-Go로 대체"가 나옵니다. V8 실측 목표를 1.5초 미만으로 잡거나, 시나리오 C 대사를 이 경우까지 포함하도록 맞춰야 합니다.
3. A 정지는 Rule 판정 직후 적용하고 nRF 추론(참고값)은 그 뒤에 호출합니다. nRF 150ms가 V6(1.5초 미만) 예산을 쓰지 않습니다.

화면 리허설: `python -m rpi5.app.serve --mock` → 출력된 `/operator#t=...` 링크. Pi 실물: `python -m rpi5.app.serve --config /etc/gonogo/hub.toml` (LAN 노출 시 `GONOGO_OPERATOR_TOKEN` 필수).

PR #12(내부 스키마)는 Part 3 승인 후 `model_id` 형식(`0x`+대문자 16진수 8자리) CHECK·테스트를 반영해 **병합**했고, 이 브랜치에 main을 병합했습니다.

## 다음 작업 (노트북)

1. **Controller 구독**: chip-tool interactive 모드로 Controller별 OnOff 구독·명령. 현재 자동화의 조명 상태는 임시로 최신 Trace `post_state`를 씁니다. 매번 프로세스를 띄우는 chip-tool은 CASE 세션 수립으로 수 초가 걸릴 수 있어 Pi 실측이 필요합니다.
2. **조도 경로 확정**: Matter Illuminance 또는 MQTT (Part 1 결정 대기). 압력·조도 MQTT payload `{"value": n}`도 제안 상태입니다.
3. **배포 파일**: systemd 서비스, udev(`/dev/gonogo-nrf`), Mosquitto 설정(Pi는 127.0.0.1 리스너, ESP는 인증된 LAN 리스너).
4. **Pi fallback 추정기**: 현재 없음(nRF가 없으면 `unavailable`, 규칙만). 필요하면 학습 결과로 별도 승인 후 추가.

그 뒤 실물: Pi SSH 복구 → Pi 구성 → Part 1과 **A→B→A 30회 Source Kill Test**(오분류 0·누락 0). 그 증거 전에는 `SourceAttribution.P0_VERIFIED`를 설정하지 않습니다. live 모드에서 mock 출처는 설정 단계에서 거부됩니다.

## 아직 하지 않은 것

- Pi SSH는 10-06 이후 접속 실패 상태. 실물 Pi·ESP·nRF·Matter 실행 없음.
- 실제 MQTT/USB 수신, chip-tool 실행, llama.cpp 서버·모델, nRF 바이너리 프레임 실물 응답은 미검증입니다.
- Rule 임계값(5초/120초), A 정지 60초, 최근 LOCAL 120초, 센서 문턱값은 **미측정 기본값**입니다. 리허설 실측 후 로컬 설정에 둡니다.
