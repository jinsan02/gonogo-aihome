# RPi5 다음 코드 작업 순서

2026-10-09 · 완료/측정 결과가 아닌 계획입니다. 작업 분류는 A(기존 제출안 고도화), 실물 검증 준비는 B입니다.

## 작은 PR 단위

| 단계 | 구현 범위 | 완료 기준 | 실제 장치/AI |
|---|---|---|---|
| H0 | 계약 상태·환경·입력 metadata 확인, 설정 schema 설계 | [호스트 결정안](host-runtime.md)과 안전한 TOML 예시 작성; SSH 실물 OS·Python, SDK pin 담당/앱 UART 확인은 남음 | 확인만, 설치 없음 |
| H1 | src/trace parser·검증·device/boot/target scope | 기존 예시 수용, 잘못된 입력 거부, duplicate/gap/reboot/역순 테스트 | 대역만 |
| H2 | rpi5/app 최소 조립, 시계/상태·Recorder 인터페이스 | AI/LLM 비활성으로 시작/종료, 비밀 출력 없음, import/테스트 발견 방식 명시 | 대역만 |
| H3 | 승인된 Controller/센서 어댑터와 A/B Routine | 독립 상태/저장소, 조건 재확인, B 유지형, A pause 경쟁 상태 테스트 | 실물 연결은 별도 승인 |
| H4 | Part 1과 Source Attribution Kill Test | A→B→A 30회 오분류 0·누락 0, LOCAL/GROUP 구분 증거 | 승인 후 실제 Matter |
| H5 | Rule Gate·Safety·A pause + 최소 화면 | Command 비차단, 고위험/B pause 거부, 장면 A/B/C Rule 경로, V6 지연 검증 | Rule-only |
| H6 | Part 2·3 내용 합의 계약으로 feature/frame client 통합 | K=8/N=68 골든 벡터, CRC·req_id·150ms·stale응답·모드 표시 | H4 이후 실물 연결, 모델 작업 별도 승인 |
| H7 | Hold-only LLM | 허용 답/실패/2.5초 timeout, No-Go/reset 후 stale 답 폐기, A/B 호출 0 | H4 이후, 모델/실행기 별도 승인 |
| H8 | 배포·복구·동결·릴리즈 패키징 | 설정/서비스 설치·복구 안내, 연속 성공, manifest/체크섬/호환표 | 검증 결과 기반 |

H1/H2는 Source hook을 기다리는 동안 대역으로 준비할 수 있습니다. 대역 통과를 H4 통과로 간주하지 않습니다. AI·LLM 구현/학습을 Source Kill Test보다 우선하지 않으며, H6/H7이 없어도 검증된 Rule-only 프로그램 상태를 명시할 수 있어야 합니다.

진행 기록(2026-10-09): H1 parser·순번 메모리 추적기에 더해, R1의 SQLite 원본 선저장·평가·재시작 복구, R2의 모의 수신 저장 경계, R3의 출처 주장·기록 품질 분류가 **로컬 코드**로 구현되었습니다. 저장소 계약과 55개 오프라인 테스트가 통과했습니다. 실제 MQTT/USB, 별도 quarantine, Source 인증과 H4 Kill Test는 아직 아닙니다. ESP v0.2 [PR #11](https://github.com/jinsan02/gonogo-aihome/pull/11)과 스키마 [PR #12](https://github.com/jinsan02/gonogo-aihome/pull/12)는 피드백 대기 중이며, 리뷰를 선행 조건으로 멈추지 않고 후속 반영합니다. 다음 노트북 내부 작업은 R4 독립 A/B 자동화 골격입니다. H2 전체 서비스 조립이 완료됐다는 뜻은 아닙니다.

**2026-10-10 최신 상태:** 위 문단은 10-09 당시 기록이다. R4~R8 코드는 이후 구현·push됐고 PR #12/#13은 병합됐다. Pi에서 nRF 계약 프레임과 모의 Interaction+실제 Hold LLM을 부분 검증했다(원장 `EXP-2026-10-10-pi-nrf-01/02`). Part 1이 PR #11에 E1~E15/S1~S14를 회신했으며 [검토표](pr11-part1-reply-2026-10-10.md)에 남은 결정을 분리했다. **S1 Matter 조도 미연결, 실제 ESP→Pi Trace/CASE·P0 미실시**가 현재 H3/H4의 핵심 공백이다. 위 55개는 과거 테스트 수이며 현재 전체 테스트 수로 쓰지 않는다.

## 우선 작성할 테스트

- **Trace**: 필수 필드, CASE/LOCAL/GROUP 구분, 같은 Source의 상태 변화 없는 Command, 잘못된 인증 metadata, gap/duplicate/reboot.
- **Routine**: A 재실+어두움 ON, B 수면 OFF, 조건 재확인, pause/만료/수동 해제, B 비연동.
- **Gate**: 현재 Command 비차단, 사용자 허용·최근 LOCAL·저위험·연동 조건, 불명확한 입력 처리, LLM 호출 경계.
- **상태**: 장면 reset 보존, B→C pressure 해제 → A pause 해제 → A ON 확인 → reset.
- **nRF**: 실제 계약 프레임, feature_spec/model 검증, 연결 중단·CRC·ERROR·늦은 응답·fallback 출처.
- **오프라인 라벨(승인 후)**: 미래 15초 완전 관측과 중단·누락·pause의 1/0/null 경계, LOCAL/GROUP 경계, 상태 미변경 CASE 비교, 개입 후 입력 제외. 온라인 feature에 미래 정보 누출 없음.
- **LLM**: 세 시연 답 모두 이후 Rule No-Go 유지, timeout fallback wait, 허용 외 답·stale 답 거부.

## 실측을 넣는 단계

Source 검증은 H4, Go/No-Go 표시 지연과 A pause 지연은 H5, 실제 nRF 실행 위치·지연은 H6, LLM 20회 최댓값 2.5초 목표는 H7에서 기록합니다. 결과가 나오기 전에는 성공·성능 숫자를 채우지 않습니다. V1~V10/D1~D8의 원문 번호는 [시연 동기화](../team/demo-sync-v1.1.md)로 연결합니다.

시연 전체는 전환 포함 목표 115초, 상한 120초입니다. 3회 연속 목표 통과를 리허설에서 확인합니다. 10/12 Evidence Gate, 10/14 동결, 10/15 시연은 기존 계획이며 이 골격 작성으로 완료되지 않습니다. 일정이 밀리면 실제 검증된 범위와 녹화 여부를 정직하게 공개합니다.

## 작업 중 금지

패키지 자동 설치·업그레이드, SDK/모델/데이터 임의 다운로드, 외부 데이터 업로드, 학습·실물 자동 실행, 현재 Matter Command 차단, B pause, Source/측정값 조작. 실제 실행 범위가 확대되면 사용자 승인·팀 계약·실험 원장을 먼저 확인합니다.
