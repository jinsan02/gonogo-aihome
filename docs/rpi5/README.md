# RPi5 개발 설명서 — Part 2

2026-10-10 상태 반영 · 담당 @jinsan02 · 브랜치 `codex/rpi5-recorder` (세션 시작 시 재확인)

이 문서는 RPi5 작업 안내입니다. R1~R8 코드·노트북 모의 시연이 있고, 2026-10-10에는 **Pi↔nRF 및 Pi의 모의 Interaction+실제 LLM**을 부분 실물 검증했습니다. **ESP↔Pi CASE/Multi-Admin/P0는 아직 미검증**입니다. Part 1의 최신 회신으로 조도 Matter 경로와 현재 Pi MQTT lux 코드의 차이가 드러났습니다. [세션 인계서](session-handoff.md)와 [PR #11 회신 검토표](pr11-part1-reply-2026-10-10.md)를 먼저 확인합니다.

## 읽는 순서

1. 루트 `AGENTS.md`, [프로젝트 기준선 v1.1](../PROJECT_BASELINE.md).
2. [세션 인계서](session-handoff.md): 현재 상태·남은 결정·다음 첫 작업.
3. [PR #11 Part 1 회신 검토](pr11-part1-reply-2026-10-10.md), [내부 코드 작업 분해](internal-code-work-packages.md)와 [R3 출처·품질 기준](source-quality-boundary.md): 최신 센서/출처 경계.
4. [호스트 환경 결정안](host-runtime.md): OS·네이티브 프레임워크·환경변수·Small LLM 용량.
5. [개발 전 설계 점검](pre-implementation-review.md): 빠진 계약과 노트북/Pi 검증 경계.
6. [연동 설명서](integration.md): Part 1/2/3 흐름과 실패 경계.
7. [Pi 내부 데이터 계약](internal-data-contract.md): 원본 수신·형식/순번 결과·판정/Hold 기록의 분리.
8. [3파트 정규화 스키마](normalized-schema.md): ESP·Pi·노르딕의 데이터 책임→Pi 내부 12개 테이블·흐름도.
9. [Small LLM 후보 조사](sllm-selection.md): Hold-only 모델 후보와 실측 전제.
10. [구현 계획](implementation-plan.md): 단계별 완료 기준과 실물 검증 경계.
11. [릴리즈 안내](release-guide.md): 나중에 세 프로그램을 묶는 방법.
12. [Pi↔ESP 계약](../handoff/pi5-esp32-contract.md), [Pi↔nRF 계약](../handoff/pi5-nrf54-contract.md), [시연 이해 동기화](../team/demo-sync-v1.1.md).

[PR #10 리뷰 반영 기록](pr10-review-followup.md)은 당시 과정의 기록입니다. 보완 [PR #13](https://github.com/jinsan02/gonogo-aihome/pull/13)은 2026-10-10 병합됐고, Pi↔nRF 실물 결과는 [호환성 점검](compatibility.md)과 원장을 봅니다.

[ESP↔Pi 계약 PR #11](https://github.com/jinsan02/gonogo-aihome/pull/11): 2026-10-10 Part 1 @composedly13의 E1~E15/S1~S14 회신이 도착했습니다. [최신 회신 검토표](pr11-part1-reply-2026-10-10.md)를 먼저 읽습니다. S1 조도는 Matter 센서 구현으로 수정됐지만 Pi live 코드는 아직 MQTT lux 경로입니다. 실제 CASE/P0는 미완료이고 PR은 OPEN입니다.

[Pi 내부 스키마 PR #12](https://github.com/jinsan02/gonogo-aihome/pull/12): Part 3 승인과 `model_id` 형식 보완 뒤 2026-10-09 병합됐습니다. [Pi↔nRF 보완 PR #13](https://github.com/jinsan02/gonogo-aihome/pull/13)도 2026-10-10 병합됐습니다. 이는 ESP Source P0 검증 완료를 뜻하지 않습니다.

시연 문서 v1.1과 프로젝트 기준선 v1.1은 서로 다른 문서의 버전입니다. Matter SDK 업그레이드를 의미하지 않습니다. 시연안이 기준선/계약과 다르면 합의가 필요합니다.

## 폴더 지도

```text
rpi5/                      Pi 실행 조립과 사용자 화면
  app/                     수명주기·설정·컴포넌트 연결
  dashboard/               관측 결과와 운영 조작 표시
  mocks/                   명시적 테스트 대역
  tests/                   Pi 통합·복구 시험
src/
  matter/controllers/      독립 Controller A/B
  matter/automations/      재실 ON / 수면 OFF, A pause
  matter/sensors/          자동화 전용 조도/압력 입력
  trace/ingest/            제안 Trace 형식 검증·순번 메모리 추적
  trace/recorder/          원본 SQLite 기록·평가 결과
  trace/source_review.py  R3 출처 주장·품질·A/B 후보 판별
  gate/                    Rule, Safety, Coordinator
  model/features/          Pi Feature Builder
  model/clients/           nRF 추론 호출 경계
  agent/                   Hold 전용 Small LLM
  eval/                    비교 평가
  train/                   오프라인 작업, 온라인 Pi 경로 밖
  utils/                   도메인 중립 도구
configs/rpi5/              안전한 설정 예시 (아직 parser 없음)
deploy/rpi5/
  systemd/                 서비스 설정 자리
  udev/                    nRF 장치 이름·권한 자리
  mqtt/                    브로커 설정 자리
scripts/rpi5/              운영·진단·패키징 도구 자리
docs/rpi5/                 이 설명서 묶음
```

각 폴더의 `README.md`가 책임과 제외 범위를 설명합니다. `src/trace/ingest`·`recorder`·`source_review.py`, `rpi5/app/trace_ingress.py`, `rpi5/mocks/trace_source.py`는 오프라인 구현·테스트가 있습니다. 나머지는 주로 설명 중심입니다. 루트 `pyproject.toml`의 의존성은 여전히 비어 있습니다. H0 설정 파일은 문서용이며 실행되지 않습니다.

## 유지할 경계

- `rpi5/app`은 모듈을 조립만 합니다. 도메인 구현은 기존 `src` 경계에 둡니다.
- ESP가 표준 Matter Command를 처리한 뒤 Trace를 보내며, Pi 분석 때문에 이를 막거나 지연하지 않습니다.
- A는 ON·연동·pause 가능, B는 OFF·비연동, 물리 버튼 OFF는 LOCAL.
- Tiny AI는 숫자만, Gate는 판정/안전, LLM은 Hold만 담당합니다.
- 고위험 기기 자동 조정, Routine identity 추정, 가짜 Source/모델 결과는 금지합니다.
- 실제 설치·Commissioning·장치 실행·실험·학습은 이번 준비 작업에 포함되지 않습니다.
