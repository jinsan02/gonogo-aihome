# 문서 안내

2026-10-16 기준. 본선 시연은 종료됐으며, 구현 완료·실측·후속 검증은 [본선 종료 정리](project-closeout-2026-10-16.md)에서 구분한다.

## 먼저 읽을 문서

1. [PROJECT_BASELINE.md v1.1](PROJECT_BASELINE.md): 프로젝트·용어·안전 Source of Truth.
2. [본선 종료 정리](project-closeout-2026-10-16.md): 완료 범위, 실물 근거, 이슈/PR와 후속 과제.
3. [RPi5 인계](rpi5/session-handoff.md): 다음 작업 시작점. 오래된 작업 브랜치 지시는 과거 기록이다.
4. [실제 시스템 설명](architecture/demo-system-presentation-guide-ko.md): 세 파트 역할·전송·판정 경계.
5. [README 그림 원본·검증 범위](architecture/readme/README.md): 세 통신 경로·Rule/LLM 권한·지연 Trace 격리. 수정 가능한 Mermaid와 정적 SVG.

## 경로

| 경로 | 내용 |
|---|---|
| `baseline/` | 변경하지 않는 v1.0 보관본. 현재 v1.1보다 우선하지 않음 |
| `architecture/` | Source Attribution·시스템 경계·설명·배선/구조 그림 |
| `data/`, `rpi5/normalized-schema.md` | Interaction Trace·Pi 정규화 스키마 |
| `safety/` | Safety Gate와 현재 Command 정상 처리 원칙 |
| `experiments/` | 평가 계획·[Nordic 모델 카드](experiments/nrf54-handoff68-n5-draft-v2-model-card.md). 결과 원장은 루트 `experiments/registry.csv` |
| `decisions/` | 연결 방식 등 ADR |
| `handoff/` | [ESP 적용 계약](handoff/pi5-esp32-contract.md), [Nordic USB 계약](handoff/pi5-nrf54-contract.md), 예시 |
| `rpi5/` | 내부 설계, 실물 점검·배포·보정·재현·인계 |
| `team/` | 파트 분담·발표/시연 대본·[Q&A 1·2·3차](team/GoNoGo_본선_QA_통합목차_2026-10-14.md) |
| `roadmap.md`, `demo-roadmap-2026-10-15.html` | 본선 이전 일정 보관. 현재 진행 상태로 사용하지 않음 |

10/08 동기화·10/10 개별 장면·10/13 대본은 당시 기록이다. 최신 종료 정리와 충돌하는 '미구현/제안/열린 PR' 표현은 해당 날짜의 상태로 읽는다. 합성 모델 성능·모의 입력·실물 결과를 합쳐 성과로 보고하지 않는다.

## 디렉토리별 코드 설명

2026-10-16 각 작업 디렉토리의 README를 실제 main 코드와 대조해 갱신했다. 아래 문서에서 구현 파일·설정·관련 테스트를 찾아간다.

| 대상 | 시작 문서 |
|---|---|
| ESP·Nordic 타깃 | [firmware](../firmware/README.md) |
| Pi 실행·관리자 화면·mock | [rpi5](../rpi5/README.md) |
| Matter·Trace·Gate·모델·LLM·학습/평가 경계 | [src](../src/README.md) |
| 설정·13개 DB 테이블 | [configs](../configs/README.md) |
| Pi·Vercel 배포 | [deploy](../deploy/README.md) |
| 검사·점검·집계·릴레이 | [scripts](../scripts/README.md), [tools](../tools/README.md) |
| 테스트·실물 원장 | [tests](../tests/README.md), [experiments](../experiments/README.md) |

예시 TOML의 subscription/Matter 조도 기본값과 본선의 Trace/MQTT 경로는 다르다. 릴레이 재시도·원본 신선도 보강도 현재 main에 포함되지 않았다. 하위 README의 구분을 확인하고 코드·설정을 바꾸지 않은 문서 갱신을 기능 구현 완료로 읽지 않는다.
