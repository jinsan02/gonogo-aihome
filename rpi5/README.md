# Part 2 — Raspberry Pi 5 작업 시작점

2026-10-09 · 담당 @jinsan02 · 상태: R1~R3 노트북 오프라인 코드, 실제 Pi 실행 프로그램 없음

이 폴더는 Pi 허브의 **실행 조립·화면·통합 테스트**를 위한 자리입니다. Matter·Trace·Gate·모델·LLM 구현을 여기에 복제하지 않습니다. 프로젝트 기준선은 [v1.1](../docs/PROJECT_BASELINE.md)이며, 상세 작업 안내는 [RPi5 문서](../docs/rpi5/README.md)를 먼저 읽습니다.

| 폴더 | 다음에 구현할 것 | 두지 않는 것 |
|---|---|---|
| [app/](app/README.md) | 원본 저장 경계 구현됨; 설정 로드, 컴포넌트 조립, 시작/종료, 상태 전달은 이후 | transport·판정·추론 로직 |
| [dashboard/](dashboard/README.md) | 실제 Trace·판정·장치 상태를 표시하는 화면 | 별도 판정 엔진, 가짜 시연 결과 |
| [mocks/](mocks/README.md) | 정적 Trace 입력 대역 구현됨; nRF/LLM 대역은 이후 | 실제 Source 증명이나 성능 결과 |
| [tests/](tests/README.md) | 허브 통합·복구·장면 전환 시험 | 학습·실물 검증 자동 실행 |

공통 구현은 `src/`, 안전한 설정 예시는 `configs/rpi5/`, 설치·서비스 설정은 `deploy/rpi5/`, 향후 운영 도구는 `scripts/rpi5/`입니다. 현재 실행 명령·설치 스크립트·서비스 파일은 없습니다.

## 다음 세션

1. [세션 인계서](../docs/rpi5/session-handoff.md)를 읽고 미합의 인터페이스를 확인합니다.
2. [세부 작업 분해](../docs/rpi5/internal-code-work-packages.md)와 [R3 기준](../docs/rpi5/source-quality-boundary.md)을 확인한 뒤 다음 R4 자동화 골격부터 시작합니다.
3. Source Attribution Kill Test 통과 전에는 AI 구현·학습을 우선하지 않습니다.
4. 기능은 작은 PR로 나누며, 이번 골격은 런타임 동작이나 설치를 보장하지 않습니다.
