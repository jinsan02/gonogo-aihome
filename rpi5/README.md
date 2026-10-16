# Part 2 — Raspberry Pi 5 허브

2026-10-16 · 담당 @jinsan02. 실행 조립·관리자 화면·명시적 mock이 구현돼 있고 실물 통합 기록이 있다. 본선 시연은 종료됐으며 [현재 인계](../docs/rpi5/session-handoff.md)와 [종료 정리](../docs/project-closeout-2026-10-16.md)를 먼저 읽는다.

| 폴더 | 현재 내용 |
|---|---|
| [app/](app/README.md) | 설정 검증·live/mock 조립·수명주기·기록·상태 |
| [dashboard/](dashboard/README.md) | 표준 HTTP/SSE와 읽기 전용/관리자 화면 |
| [mocks/](mocks/README.md) | ESP·Controller·Nordic·LLM·가상 시계 대역 |
| [tests/](tests/README.md) | 테스트 위치 안내. 실제 발견 대상은 루트 tests |

순수 정책·계약·도메인 로직은 [src/](../src/README.md), 설정 예시는 [configs/rpi5/](../configs/rpi5/README.md), 서비스/브로커는 [deploy/rpi5/](../deploy/rpi5/README.md), 설치·점검·릴레이는 [scripts/rpi5/](../scripts/rpi5/README.md)에 있다.

노트북 모의 실행은 저장소 루트에서 `python -m rpi5.app.simulate`, 모의 화면은 `python -m rpi5.app.serve --mock`이다. live 진입점은 `python -m rpi5.app.serve --config <로컬 hub.toml>`이며 외부 장치·기존 모델·자격증명을 필요로 한다. 명령을 문서화한 것이 실행 승인을 뜻하지 않는다.

본선 기록: 실제 ESP 조명·압력·조도, Pi Rule/Safety Gate·Hold LLM, Nordic USB 20/20, 통합 1회. 모의 출력은 성능/Source 증거가 아니고 전체 2분·3회 연속과 비교 평가는 미검증이다. 현재 기기 가동 여부는 이 문서의 날짜만으로 판단하지 않는다.
