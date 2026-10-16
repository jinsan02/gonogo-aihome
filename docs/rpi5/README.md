# RPi5 문서 안내 — Part 2

2026-10-16 · 담당 @jinsan02. Pi 허브는 구현·실물 통합 단계까지 진행했고 10/15 본선 시연은 종료됐다. 과거 '실행 코드 없음·미등록·C 미통과' 문구는 해당 날짜의 기록이며 현재 할 일은 [후속 #28](https://github.com/jinsan02/gonogo-aihome/issues/28)이다.

## 먼저 읽기

1. [기준선 v1.1](../PROJECT_BASELINE.md) → [현재 인계](session-handoff.md) → [종료 정리](../project-closeout-2026-10-16.md).
2. [실제 시스템 설명](../architecture/demo-system-presentation-guide-ko.md)과 [실험 원장](../../experiments/registry.csv).
3. 변경하려는 [실행 조립](../../rpi5/app/README.md)·[도메인 로직](../../src/README.md)·[설정](../../configs/rpi5/README.md)·[배포](../../deploy/rpi5/README.md) 설명.

## 설계·코드 찾기

| 문서 | 용도 |
|---|---|
| [internal-code-work-packages.md](internal-code-work-packages.md) | R1~R8 내부 작업 분해, 초기 계획과 현재 파일 대조 |
| [internal-data-contract.md](internal-data-contract.md), [normalized-schema.md](normalized-schema.md) | 원본/파생 계약·정규화 속성. 현재 SQL은 feature_vectors 포함 13개 테이블 |
| [source-quality-boundary.md](source-quality-boundary.md) | 기기 주장·형식/순번·Source 인증/정지 권한 구분 |
| [interfaces.md](interfaces.md), [integration.md](integration.md) | 파트 경계와 연동 설계, 날짜별 제안 구분 |
| [host-runtime.md](host-runtime.md), [compatibility.md](compatibility.md) | 네이티브 OS·실측 장치/도구 호환 |
| [pi-bringup.md](pi-bringup.md), [sensor-calibration.md](sensor-calibration.md) | 실물 사전 점검과 설치별 보정 |
| [sllm-selection.md](sllm-selection.md) | LFM 선정·prefix 최적화·모의/실물 bench 근거 |
| [release-guide.md](release-guide.md), [third-party-notices.md](third-party-notices.md) | 릴리즈 준비·외부 구성요소 범위 |

## 과거 계획·진행 기록

[implementation-plan.md](implementation-plan.md), [pre-implementation-review.md](pre-implementation-review.md), [integration-schedule.md](integration-schedule.md), [scene-abc-rehearsal-2026-10-10.md](scene-abc-rehearsal-2026-10-10.md), PR #10/#11 당시 회신 문서는 날짜별 과정을 보관한다. 최신 완료 판정은 종료 정리와 원장으로 확인하며 과거 작업 브랜치 지시를 다시 실행하지 않는다.

현행 ESP 적용 계약은 [pi5-esp32-contract.md](../handoff/pi5-esp32-contract.md), Nordic USB 계약은 [pi5-nrf54-contract.md](../handoff/pi5-nrf54-contract.md)다.
