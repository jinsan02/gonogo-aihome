# Go/No-Go

같은 조명에 서로 반대 명령을 보내는 홈 자동화를 중재합니다.

## 1. 팀 소개

Go/No-Go · 3개 파트

| [ESP · composedly13](https://github.com/composedly13) | [Pi · jinsan02](https://github.com/jinsan02) | [Nordic · Ldg48](https://github.com/Ldg48) |
|---|---|---|
| 기기 처리와 출처 기록 | 허브·제어 정책·관리 화면 | 모델·특징 계약과 보드 추론 |

## 2. 프로젝트 개요

명령 하나만 보면 정상인 동작도 여러 자동화가 번갈아 실행하면 반복될 수 있습니다.  
조명 상태만으로는 누가 시작했는지 구별하기 어렵습니다.  
실제 기기가 받은 명령과 출처부터 기록했습니다.

**목표** 반복 원인을 추적하고 허용 조건에서만 다음 자동화에 개입합니다.

## 3. 기술 스택

![Python](https://img.shields.io/badge/Python-34465A?style=flat-square) ![SQLite](https://img.shields.io/badge/SQLite-34465A?style=flat-square) ![Matter](https://img.shields.io/badge/Matter-34465A?style=flat-square) ![MQTT](https://img.shields.io/badge/MQTT-34465A?style=flat-square)

## 4. WBS

| 작업 | 산출물 |
|---|---|
| Trace 계약 | [configs/interaction_trace.schema.json](https://github.com/jinsan02/gonogo-aihome/blob/82500a79f6d1671a0574ce35a178f64567b45286/configs/interaction_trace.schema.json) |
| 원본·판정 저장 | [configs/rpi5/internal-schema-v0.1.sql](https://github.com/jinsan02/gonogo-aihome/blob/82500a79f6d1671a0574ce35a178f64567b45286/configs/rpi5/internal-schema-v0.1.sql) |
| 본선 기록 | [docs/project-closeout-2026-10-16.md](https://github.com/jinsan02/gonogo-aihome/blob/82500a79f6d1671a0574ce35a178f64567b45286/docs/project-closeout-2026-10-16.md) |

## 5. 요구사항 명세

늦게 도착한 기록은 보존하되 현재 판정을 다시 일으키지 않아야 합니다.

[#28 [후속 검증] 본선 종료 후 재현 보존·기기 안정성·AI 비교 평가](https://github.com/jinsan02/gonogo-aihome/issues/28) · [#21 [본선 시나리오 v2.0] 심박·호흡(더미) 추가 — 깨어 있으면 켜 두고, 잠들면 끄고, 깨면 LLM 판단으로 다시 켜기 (검수 요청)](https://github.com/jinsan02/gonogo-aihome/issues/21)

## 6. ERD · SQLite 핵심 관계

```mermaid
erDiagram
    raw_receipts ||--o| interaction_traces : first_receipt_id
    raw_receipts ||--o| receipt_assessments : receipt_id
    interaction_traces ||--o{ inference_results : interaction_id
    interaction_traces ||--o{ gate_decisions : interaction_id
    gate_decisions ||--o| hold_requests : decision_id
```

[Wiki · 데이터 구조](https://github.com/jinsan02/gonogo-aihome/wiki/Portfolio-Guide#데이터-구조)

## 7. 주요 프로시저

![시스템 구성](https://raw.githubusercontent.com/jinsan02/gonogo-aihome/82500a79f6d1671a0574ce35a178f64567b45286/docs/architecture/readme/system-flow.svg)

[Wiki · 기능 하나의 데이터 흐름](https://github.com/jinsan02/gonogo-aihome/wiki/Portfolio-Guide#데이터-흐름)

## 8. 수행 결과

2026 Matter AX Sprint 우수상(한국AI스마트홈산업협회장상). 통합 시연 1회에서 Hold 응답 1.284초와 최종 OFF를 기록했습니다. 반복 운영 측정은 후속 과제입니다.

![늦게 도착한 Trace를 기록하면서 현재 판단에서 격리하는 순서입니다.](https://raw.githubusercontent.com/jinsan02/gonogo-aihome/82500a79f6d1671a0574ce35a178f64567b45286/docs/architecture/readme/replay-isolation.svg)

늦게 도착한 Trace를 기록하면서 현재 판단에서 격리하는 순서입니다.

[파트별 기여](https://github.com/jinsan02/gonogo-aihome/blob/82500a79f6d1671a0574ce35a178f64567b45286/docs/team/parts.md) · [기존 상세 문서](https://github.com/jinsan02/gonogo-aihome/blob/82500a79f6d1671a0574ce35a178f64567b45286/README.md)

## 9. 회고

늦게 도착한 조명 기록을 버리면 반복 제어의 원인을 추적하기 어렵고, 새 사건처럼 처리하면 이미 끝난 상황에 다시 개입할 수 있었습니다.  
제가 맡은 Pi 허브에서는 원본을 SQLite에 남긴 뒤 현재 제어에 쓸 수 있는 기록인지 따로 판정했습니다.  
덕분에 과거 동작을 설명하는 데 필요한 기록을 보존하면서도 다음 명령에 개입할 조건을 명확히 할 수 있었습니다.
