# 3파트 작업 구성

작성 2026-10-06. 기준 문서는 `docs/PROJECT_BASELINE.md` v1.1이며, 기기 역할은 기준선 21장을 따릅니다.
파트 간 통신 방식과 계약은 `docs/handoff/`에서 문서별 승인 상태를 확인합니다. Pi↔ESP는 v0.1 제안, Pi↔nRF는 v1.0 합의안(Part 3 승인 대기)이며 승인·실물 확인 전 구현 완료로 취급하지 않습니다.

2026-10-08 시연 시나리오 v1.1의 [이해 동기화 문서](demo-sync-v1.1.md)에 Part 2 확인 목록과 공통 합의 목록을 추가했습니다. 판정 위치·GPIO·nRF 연결 차이는 아직 합의 대상입니다. 아래 담당/파트 경계 및 마일스톤을 완료된 것으로 바꾸지 않습니다.

전체 흐름도: [`docs/architecture/system-architecture.png`](../architecture/system-architecture.png)
(편집 원본 `system-architecture.drawio`)

## 파트 정의

| 파트 | 기기 | 한 줄 역할 | 담당 | 라벨 |
|---|---|---|---|---|
| Part 1 | ESP32-S3 | 실제 Matter 전구. 명령 처리, Source 기록, LOCAL 입력, Trace 전송 | @composedly13 | `part-1-esp32` |
| Part 2 | Raspberry Pi 5 (8GB) | 허브와 판단. Controller A/B, 자동화, Go·No-Go·Hold, Safety Gate, Hold 전용 Small LLM, 대시보드 | @jinsan02 | `part-2-hub` |
| Part 3 | nRF54LM20B (DK) | Tiny AI. `p_repeat`와 `confidence` 추론 (Neuton CPU, LiteRT Axon NPU) | @Ldg48 | `part-3-edge-ai` |

담당자가 바뀌면 이 표와 `.github/CODEOWNERS`를 함께 갱신합니다.

`src/model/`의 Feature Builder와 fallback은 Pi에서 실행되므로 Part 2와 Part 3가 함께 리뷰합니다. `docs/handoff/`는 세 파트 모두 리뷰합니다.

## 파트별 저장소 범위

| 파트 | 폴더 | 로드맵 항목 |
|---|---|---|
| Part 1 | `firmware/esp32_s3/` | P0 On/Off, P2 Source Logging (첫 Kill Test), P3 Trace Logger |
| Part 2 | `src/matter/`, `src/trace/`, `src/gate/`, `src/agent/`, `src/eval/`, `configs/` | P1 Multi-Admin, P4 반복 재현, P5 Rule Gate, P6 Recorder, P9 통합, P10 Small LLM 비교, P12 안정화 |
| Part 3 | `firmware/nrf54lm20_dk/`, `src/model/`, `src/train/` | P7 Baseline, P8 Tiny AI, P11 nRF54 적용 |

모듈 경계는 `AGENTS.md`의 Repository boundaries를 그대로 따릅니다.
2026-10-09 Pi 준비 폴더를 추가했습니다: 실행 조립 `rpi5/app/`, 화면 `rpi5/dashboard/`, 대역·통합 테스트 `rpi5/mocks/`·`rpi5/tests/`, 배포 설정 `deploy/rpi5/`, 설정 예시 `configs/rpi5/`, 운영 도구 `scripts/rpi5/`. 모두 README 골격이며 실제 코드/설정은 없습니다. 도메인 로직은 위 `src/` 경계에 유지합니다. 다음 코드는 [RPi5 개발 설명서](../rpi5/README.md)의 순서로 시작합니다.

## 파트 간 계약

| 계약 | 문서 | 관련 파트 |
|---|---|---|
| ① Matter 제어, ② Trace 전송, LOCAL 입력 | [`docs/handoff/pi5-esp32-contract.md`](../handoff/pi5-esp32-contract.md) | Part 1 ↔ Part 2 |
| ③ 추론 프로토콜, 특징 벡터, 모델 전달 | [`docs/handoff/pi5-nrf54-contract.md`](../handoff/pi5-nrf54-contract.md) | Part 2 ↔ Part 3 |

계약이 합의되기 전에는 각 파트가 mock으로 상대를 대신해 개발합니다.

## 마일스톤

| 마일스톤 | 기한 | 완료 기준 |
|---|---|---|
| M1 계약 합의 | 2026-10-07 | 두 handoff 문서의 결정 항목이 합의 상태 |
| M2 Source Kill Test | 2026-10-08 | A→B→A 30회, 출처 오분류 0, 기록 누락 0, Groupcast 구분 |
| M3 Rule 기반 End-to-End | 2026-10-08 | Go·No-Go·Hold 전체 경로 동작, No-Go가 현재 Command를 막지 않음 |
| M4 Evidence Gate | 2026-10-12 | Baseline 비교표, AI·LLM 포함 여부를 데이터로 결정 |
| M5 Demo Freeze | 2026-10-14 | 시나리오별 10회 연속 성공, 복구 절차 고정 |

기준선 원칙대로 Source Kill Test 통과 전에는 AI 작업을 우선하지 않습니다.

## 작업 규칙

- 브랜치: Part 1은 `firmware/esp32-<topic>`, Part 2는 `feature/hub-<topic>`, Part 3은 `firmware/nrf54-<topic>` 또는 `experiment/<id>-<topic>`.
- 이슈와 PR에는 파트 라벨을 붙이고, 계약을 바꾸는 변경에는 `contract` 라벨을 함께 붙입니다.
- 계약 변경은 관련 파트 담당자 모두의 리뷰를 받은 뒤 병합합니다.
- 나머지 규칙은 `CONTRIBUTING.md`를 따릅니다.
