# RPi5 다음 코드 세션 인계

2026-10-09 · Part 2 @jinsan02 · 노트북 오프라인 구현 상태

## 먼저 읽을 것

1. 루트 `AGENTS.md` → `docs/PROJECT_BASELINE.md` **v1.1** → `CLAUDE.md` → 이 문서 순서로 읽는다. 기준선과 충돌하면 v1.1을 우선한다.
2. [RPi5 내부 작업 분해](internal-code-work-packages.md), [R3 출처·품질 기준](source-quality-boundary.md), [정규화 DB 스키마](normalized-schema.md), [Pi 내부 데이터 계약](internal-data-contract.md)을 읽는다.
3. `git status --short --branch`와 `git log -1 --oneline`을 먼저 확인한다. 기존 변경을 덮거나 `git add .`로 무관한 파일을 묶지 않는다.

## Git과 공유 상태

- 작업 루트: `C:\gonogo-aihome`. 현재 로컬 브랜치: `codex/rpi5-recorder`. 시작 HEAD: `e244ca2 feat(rpi5): propose normalized data schema`. 실제 세션 시작 시 다시 확인한다.
- [PR #12](https://github.com/jinsan02/gonogo-aihome/pull/12)는 12개 Pi 내부 테이블/속성명 제안이다. 2026-10-09 확인 시 **OPEN**, CI 성공, 승인 없음. 현재 R1~R3 코드는 이 브랜치에 **로컬 변경으로만** 있으며 커밋·푸시되지 않았다. PR #12에 포함됐다고 설명하지 않는다.
- [PR #11](https://github.com/jinsan02/gonogo-aihome/pull/11)의 ESP↔Pi MQTT/USB·`trace/1` v0.2는 같은 시점 **OPEN**, 댓글·리뷰 없음. 사용자는 리뷰 결과를 기다리지 말고 RPi5 내부 오프라인 코드를 진행한 뒤 피드백을 반영하라고 했다. 제안 계약을 합의 완료로 표시하지 않는다.
- 저장소에는 이 작업 외의 수정·untracked 파일이 많다. 소유권을 추측해 삭제하거나 한꺼번에 커밋하지 않는다. 필요하면 파일 단위로 상태·차이를 확인한다.

## 지금 구현된 범위

| 단계 | 로컬 구현 | 남은 경계 |
|---|---|---|
| R1 원본 기록 | `src/trace/ingest/esp_trace.py`의 제안 프로필 parser, `src/trace/recorder/contracts.py` 및 `sqlite_store.py`의 원본 선저장·형식/순번 결과·중복/충돌/gap·재시작 복구 | 운영 DB 경로·권한·보관 기간·용량 경보·별도 quarantine 미정 |
| R2 모의 수신 | `rpi5/app/trace_ingress.py`, `rpi5/mocks/trace_source.py`. Pi 수신 ID/시각/경로를 묶고 원본 commit 후에만 저장 완료를 알림 | 실제 MQTT/USB 수신, 연결 끊김·버퍼 초과·재접속 미구현. PR #11 피드백 후 매핑 |
| R3 출처·품질 | `src/trace/source_review.py`와 DB 후보 등록/조회. CASE Fabric+Peer 일치 후보, LOCAL/GROUP 별도, 중복·충돌·품질 저하 분리 | 모든 Source는 여전히 `device_claim_only`; `automatic_pause_eligible=false`. 실제 인증 CASE hook/P0 미실시 |
| 기타 순수 계약 | `src/agent/contracts.py`의 Hold 응답 검증, 제안 SQLite DDL 및 테스트 | LLM 호출·Gate·자동화 실행·Nordic 추론 아님 |

오프라인 `.\scripts\check.ps1` 검사에서 저장소 계약과 **55개 테스트 통과**(2026-10-09). 정식 `.conda\python.exe`가 없어 기존 Anaconda Python으로 대체 실행되었다. 패키지를 설치·업그레이드하지 않았다. 테스트 DB는 무시되는 `tmp/` 아래의 임시 파일뿐이며 운영 DB나 Dataset를 만들지 않았다.

## 다음 내부 코드 작업

**R4 독립 A/B 자동화 골격**을 노트북 대역으로 만든다. A는 재실+어두움일 때 ON, 연동·정지 가능; B는 수면일 때 OFF, 외부/비연동; 물리 버튼 OFF는 LOCAL이다. Controller와 내부 Routine을 일반적으로 동일시하지 않는다. 조건 재확인, 독립 상태/저장소, A의 다음 Command 생성 정지·해제 경계, B 비정지와 현재 Matter Command 비차단을 순수 테스트로 고정한다. 실제 Matter 실행·실물 Pi 적용은 하지 않는다. R4가 P0 통과를 뜻하지 않는다.

그 뒤 실제 Source Attribution의 첫 Kill Test는 ESP/Controller/Pi 연결 가능 시 **A→B→A 30회, 출처 오분류 0·기록 누락 0**으로 별도 수행한다. 이 증거 전에는 Tiny AI·Small LLM을 우선하지 않는다. `source_bindings.evidence_status=p0_verified` 문자열이나 모의 테스트 성공만으로 인증 Source를 주장하지 않는다.

## 아직 정하지 않거나 하지 않은 것

- Pi SSH는 10-06 이후 연결 실패 상태. 09-17의 Debian 13 기반·8GB·NVMe 기록은 과거 스냅샷이다. Go/No-Go가 시연 시 약 7GB RAM을 쓸 수 있도록 SafeWave 중지는 가능하다고 사용자가 확인했지만, 실제 종료·Pi 실측은 하지 않았다. [호스트 결정안](host-runtime.md) 참조.
- MQTT QoS 1/USB 실제 전송, Source hook/CASE 인증 증거, ESP/Pi/nRF 실물 통합, Matter 실행, 운영 서비스·대시보드, Dataset/학습·모델 다운로드/실행은 미실시.
- Pi↔nRF v1.0 내용 합의와 [PR #10 후속 기록](pr10-review-followup.md)은 별도다. 보완 PR/실물 UART 검증 완료로 쓰지 않는다.
- Small LLM 후보는 Hold 전용 Qwen2.5-1.5B-Instruct Q4_K_M **잠정**이다. 모델 파일·Pi RAM/지연 측정은 없다. No-Go는 현재 Matter Command를 차단하지 않고, 안전 조건이 충족될 때 연동 A의 *다음* Command 생성만 멈춘다.

커밋 전에 `.\scripts\check.ps1`와 변경 파일의 diff/비밀정보를 확인한다. 원격 push·PR·Release는 별도 명시 요청이 있을 때만 한다.
