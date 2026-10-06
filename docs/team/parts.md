# 3파트 작업 구성

작성 2026-10-06. 기준 문서는 `docs/PROJECT_BASELINE.md` v1.1이며, 기기 역할은 기준선 21장을 따릅니다.
파트 간 통신 방식과 계약은 `docs/handoff/`의 제안이며 팀 합의 전까지 확정이 아닙니다.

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
Pi 배포 파일(systemd, 브로커 설정 등)의 위치와 대시보드 모듈 위치는 아직 정하지 않았습니다.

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
