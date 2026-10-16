# Go/No-Go 본선 종료 정리

기준일: **2026-10-16** · 분류 A/B(상태 정리·기록 보완). 프로젝트 기준선은 `docs/PROJECT_BASELINE.md` **v1.1**을 유지한다.

## 현재 단계

사용자 확인에 따라 **2026-10-15 본선 시연을 마쳤고**, 저장소는 본선 준비에서 결과 보존·후속 검증 단계로 전환한다. 현장 전체 소요 시간·추가 성공 횟수는 기록이 없어 기재하지 않는다. 이번 정리에서 Pi 연결·Matter 실행·학습·다운로드·패키지 설치·배포 변경은 하지 않았다.

### 수상 추가 확인

2026-10-16 사용자 확인: **우수상(한국AI스마트홈산업협회장상) 수상 확정**. 본선 발표·시연은 10/15, 결과 확인은 10/16, 시상식은 2026-11-03 예정이다. 상장과 공식 수상자 명단 원본은 아직 확보하지 않았다. [공식 대회 공고](https://www.kashi.or.kr/events/notice.html?admin_mode=read&no=8121)는 대회명·상격의 근거이며 개인 수상자 명단의 근거는 아니다. 수상 확정을 실물 시험 횟수·정확도·운영 성능의 추가 증거로 사용하지 않는다.

## 완료된 구현과 실물 근거

| 범위 | 기록과 한계 |
|---|---|
| Part 1 ESP | 전구·압력·조도 3대, firmware 0.2.1, #14 병합. 전구 Matter, 센서/Trace MQTT |
| Source Attribution | A→B→A 30회 CASE 90/90, 오분류·누락 0, LOCAL 10/10 (`pi-p0-01`) |
| GROUP·재전송 | GROUP 5/5 별도 분류 (`pi-group-01`), 재전송 2/2·지연 Trace live 판정 격리 (`pi-reconnect-02`) |
| Part 2 Pi | A/B 독립 Fabric, SQLite 원본·순번·판정 기록, Rule/Safety Gate, A 다음 Command pause, Hold 전용 LLM, 관리자 화면 |
| Part 3 Nordic | USB VCOM, 특징 68개·Axon 모델 `0x61F42F04`, Pi 추론 20/20, 보드 118 μs, RTT 중앙값 10.5 ms (`pi-nrf-01`) |
| 로컬 LLM | LFM2.5-1.2B-Instruct Q4_K_M, llama-server. 통합 1회 Hold wait 1.284초 |
| 실물 통합 | 10/13 `pi-unified-01`: Go 2/Hold 1/No-Go 2, LLM 1회, A ON↔첫 B OFF 39.121초, 최종 OFF |
| 현장 망 | #15 10/15 Part 1·2 회신: ESP 3대 이전·Fabric 2개 유지, 새 boot seq 1~11 연속, CASE A/B·LOCAL·Go/Hold/No-Go 확인 |
| 모니터링 | 관리자 Pi `/operator`, 심사관 Vercel 화면 #26/#27 적용. 실시간 상태에는 Pi·터널·릴레이가 필요 |

시험 ID는 특별한 설명이 없으면 `EXP-2026-10-10-` 접두어를 쓴다. 10/13은 `EXP-2026-10-13-pi-unified-01`. 전체 근거는 [실험 원장](../experiments/registry.csv), [현장 점검 댓글](https://github.com/jinsan02/gonogo-aihome/issues/15#issuecomment-6183057732)을 참조한다.

정식 P0는 USB mirror 대신 팀 합의한 장치 카운터와 Pi 수신을 대조했다. 10/13 종료 102.301초는 LOCAL OFF 기준이며 화면 전환부터 무대 전체 2분의 증거는 아니다. 기존 실패·압력 조사 회차는 원장에 그대로 보존한다.

## 정책과 모델 역할

- A = 재실 ON·연동/정지 가능, B = 수면 OFF·비연동, 물리 OFF = LOCAL.
- Source는 Fabric context + authenticated CASE Peer Node ID. Controller 내부 Routine을 식별하지 않는다. Groupcast는 별도다.
- 현재 Matter Command는 처리한다. No-Go는 연동 A의 **다음 Command 생성만** 60초 정지한다.
- 실제 A 정지는 Rule + Safety Gate가 결정한다. Nordic 추론값은 별도 근거이며 모델이 정지를 직접 지시하지 않는다.
- Hold만 Safety Gate가 허용한 선택지를 LLM에 전달한다. 본선 선택지는 ignore/wait/notify다.
- Nordic 모델의 합성 test 정확도 84.65%와 PC↔보드 947/947 점수 일치는 실제 집 정확도·Rule 대비 우월성의 증거가 아니다.
- 심박·호흡은 시연용 합성 애니메이션이다. 실제 생체 측정·제어·AI 입력이 아니다.

## 이슈·PR 정리 원칙

본선 구현/행사 범위가 끝난 #5/#6/#7/#8/#15/#19는 종료 정리와 연결한다. 기존 미체크 항목을 일괄 체크하지 않는다. 기술적으로 남은 항목은 **[후속 검증 #28](https://github.com/jinsan02/gonogo-aihome/issues/28)**으로 이관한다.

| 기존 PR | 통합 내용 |
|---|---|
| #11 | ESP 계약 v0.2 회신을 v1.0 본선 적용 기록·ADR 0003으로 정리. 배선·망·센서·P0 카운터 대조 반영 |
| #17 | Nordic 모델 카드. Pi 20/20 통신·추론 확인과 미검증 정확도를 분리 |
| #20 | 실제 세 파트 경계·통합 시연·검증/미검증 상태로 설명 갱신 |
| #24 | 본선 Q&A 1·2·3차 Markdown과 1차 인쇄용 Word 보관 |

위 문서 PR 내용은 종료 정리 PR에서 보완·통합하고 기존 PR에는 통합 경로를 남긴다. 기존 PR을 그대로 병합한 것으로 표시하지 않는다. #25는 #26으로 대체 종료, #26/#27은 이미 병합됐다.

## 브랜치·로컬 자료 보존

- 병합·대체 종료 브랜치는 `archive/2026-10-16/<기존 브랜치>` 태그로 원격 tip을 보존한 뒤 삭제한다. 예: `git switch -c restore/topic archive/2026-10-16/codex/rpi5-recorder`.
- 본선 종료 직전 main `b94b1b2478a49551c63f7109e5d1233b07e95121`은 정리 전 코드 기준이다. 실제 Pi 배포 SHA를 새로 조회한 값은 아니다.
- `codex/demo-link-stability`는 main 미반영 연결 안정화 작업으로 별도 보존한다. 이번 문서 정리에 섞어 자동 배포하지 않는다.
- 정리 시작 당시 `scripts/rpi5/judge_relay.py`, `tests/test_judge_relay.py`의 추가 reset 수정은 `pre-closeout 2026-10-16: preserve uncommitted judge relay reset`이라는 Git stash로 보존했다. 적용·폐기 전에 `git stash list`와 diff를 확인한다.
- `.claude/`, `docs/demo/`, `output/`, 기존 로컬 Q&A 통합본·추가 심화 질문지는 삭제·일괄 add하지 않았다. 팀 공유 문서와 별개 로컬 작업물이다.

## 남은 일과 검증 한계

[후속 검증 #28](https://github.com/jinsan02/gonogo-aihome/issues/28)에서 다음을 추적한다.

1. 최종 설정 비밀 제거본·코드 SHA·원본 일지·발표본·영상과 Pi NVMe 이미지 백업/복원 근거 확보.
2. Nordic 전원 직후 RESET 의존·재현 환경, Controller/Matter 센서 구독과 허브 중단 중 수신 보장 검증.
3. 실제 Trace와 합의 라벨의 Tiny AI 대 baseline·False Pause·Hold LLM 추가 가치 비교.
4. 전체 2분·3회 연속·최종 소품 압력 반복 측정은 근거가 없으면 계속 미검증.
5. 보존한 연결 안정화 브랜치는 별도 리뷰·실물 재접속 확인 후 채택 여부 결정.

Neuton·UART 직결·외부 학습 도구 도입은 본선 필수 범위에 포함하지 않는다. 필요하면 후속 작업으로 합의한다. Release 자산·배포 스냅숏을 새로 발행하거나 장치 설정을 바꾸지는 않았다.

## 저장소 검사

시연일 UTC를 고정한 모의 Trace와 실제 날짜를 사용한 freshness 검사가 섞여 본선 다음 날 테스트 4개가 실패했다. 해당 테스트의 허브 UTC를 모의 Trace와 같은 가상 시계로 맞췄다. 실제 지연 Trace 격리 정책·제어 코드는 바꾸지 않았다. 공식 검사와 CI 결과는 종료 정리 PR에 기록한다.
