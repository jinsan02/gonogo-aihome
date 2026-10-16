# RPi5 개발 설명서 — Part 2

> **2026-10-16:** 본선 시연 종료. 최신 상태는 [종료 정리](../project-closeout-2026-10-16.md)와 [인계](session-handoff.md), 미완료는 [#28](https://github.com/jinsan02/gonogo-aihome/issues/28)을 따른다. 아래 10/10의 C 미통과·OPEN PR·작업 브랜치 표기는 당시 기록이다. 10/13 통합 1회·10/15 현장 망 점검이 후속으로 기록됐다.

2026-10-10 상태 반영 · 담당 @jinsan02 · 브랜치 `codex/rpi5-recorder` (세션 시작 시 재확인)

이 문서는 RPi5 작업 안내입니다. 2026-10-10에 ESP 3대의 Pi MQTT 접속, 전구 Fabric A/B Multi-Admin, 실제 CASE A→B→A 30회 **90/90**, LOCAL **10/10**, GROUP **5/5**를 확인했습니다. 브로커 재전송 2/2와 과거 Trace 오판 방지 재시험을 통과해, 사람 확인 후 Pi 라이브 시험 설정을 `p0_verified`로 승격했습니다. 실물 장면 A(Go)·B(No-Go)는 각 1회 통과했습니다. C의 Hold→LLM `wait`(약 1.3초)→No-Go→A 정지 흐름은 3·4회차에 연속으로 나왔지만, 간격이 52.6초/19.2초로 35~45초 창을 벗어났습니다(인형 놓는 시각). **C 시간 목표와 연속 리허설은 미통과**입니다. 10/10 수동 압력 확인에서는 마지막 LOCAL 후 120초가 지나 No-Go가 `no_recent_local`로 A를 멈추지 못했습니다. 초 단위 행동 지시는 [시연 큐시트](../team/demo-cue-sheet-2026-10-11.md)에 있습니다. [세션 인계서](session-handoff.md), [장면 시험 순서·결과](scene-abc-rehearsal-2026-10-10.md), [진행표](integration-schedule.md), [실험 원장](../../experiments/registry.csv)을 먼저 확인합니다.

## 읽는 순서

1. 루트 `AGENTS.md`, [프로젝트 기준선 v1.1](../PROJECT_BASELINE.md).
2. [세션 인계서](session-handoff.md): 현재 상태·남은 결정·다음 첫 작업.
3. [실물 통합 진행표](integration-schedule.md), [PR #11/#14·이슈 #15 상태](pr11-part1-reply-2026-10-10.md), [실험 원장](../../experiments/registry.csv).
4. [내부 코드 작업 분해](internal-code-work-packages.md)와 [R3 출처·품질 기준](source-quality-boundary.md): 구현·출처 경계.
5. [호스트 환경 결정안](host-runtime.md): OS·네이티브 프레임워크·환경변수·Small LLM 용량.
6. [개발 전 설계 점검](pre-implementation-review.md): 빠진 계약과 노트북/Pi 검증 경계.
7. [연동 설명서](integration.md): Part 1/2/3 흐름과 실패 경계.
8. [Pi 내부 데이터 계약](internal-data-contract.md): 원본 수신·형식/순번 결과·판정/Hold 기록의 분리.
9. [3파트 정규화 스키마](normalized-schema.md): ESP·Pi·노르딕의 데이터 책임→Pi 내부 12개 테이블·흐름도.
10. [Small LLM 후보 조사](sllm-selection.md): Hold-only 모델 후보와 실측 전제.
11. [구현 계획](implementation-plan.md): 단계별 완료 기준과 실물 검증 경계.
12. [릴리즈 안내](release-guide.md): 나중에 세 프로그램을 묶는 방법.
13. [Pi↔ESP 계약](../handoff/pi5-esp32-contract.md), [Pi↔nRF 계약](../handoff/pi5-nrf54-contract.md), [시연 이해 동기화](../team/demo-sync-v1.1.md).

[PR #10 리뷰 반영 기록](pr10-review-followup.md)은 당시 과정의 기록입니다. 보완 [PR #13](https://github.com/jinsan02/gonogo-aihome/pull/13)은 2026-10-10 병합됐고, Pi↔nRF 실물 결과는 [호환성 점검](compatibility.md)과 원장을 봅니다.

[ESP↔Pi 계약 PR #11](https://github.com/jinsan02/gonogo-aihome/pull/11)은 OPEN이고, [펌웨어 PR #14](https://github.com/jinsan02/gonogo-aihome/pull/14)의 `0.2.1`은 실물 세 보드에 적용됐지만 PR 자체는 OPEN입니다. [이슈 #15](https://github.com/jinsan02/gonogo-aihome/issues/15)의 공동 결과와 [원장](../../experiments/registry.csv)의 추가 실측은 별개로 확인합니다.

[Pi 내부 스키마 PR #12](https://github.com/jinsan02/gonogo-aihome/pull/12)와 [Pi↔nRF 보완 PR #13](https://github.com/jinsan02/gonogo-aihome/pull/13)은 병합됐습니다. 이는 GROUP·재전송 검증 완료를 뜻하지 않습니다.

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
