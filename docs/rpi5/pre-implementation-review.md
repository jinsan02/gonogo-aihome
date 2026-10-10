# RPi5 개발 전 설계 점검 — 노트북 우선, Pi 실물 검증 분리

2026-10-09 작성 · Part 2 브리핑 · 작업 분류 A(제출안 고도화) / B(본선 실험 준비). **당시 설계 점검 기록**이다. 2026-10-10의 Pi/nRF 실물 진행과 PR #11 Part 1 회신은 [현재 인계](session-handoff.md)와 [회신 검토](pr11-part1-reply-2026-10-10.md)를 우선한다. 아래의 "SSH 미접속/답변 대기"는 현재 상태가 아니다.

## 고정된 것

- Source of Truth는 `docs/PROJECT_BASELINE.md` v1.1. A=재실 ON·연동·pause 대상, B=수면 OFF·비연동, 물리 버튼 OFF=LOCAL. 현재 Matter Command는 차단하지 않는다.
- Source key는 Fabric context + authenticated CASE Peer Node ID. Controller와 내부 Routine은 동일하지 않으며 GROUP은 별도다. **첫 Kill Test는 A→B→A 30회, 오분류 0·누락 0.**
- Pi↔nRF v1.0의 USB 가상 시리얼, Pi 특징 계산/판정, nRF 추론, N1~N6/N13은 [Part 3 댓글](https://github.com/jinsan02/gonogo-aihome/pull/10#issuecomment-6073941694)로 **Part 2·3 내용 합의**. 기존 `CHANGES_REQUESTED` 리뷰 표시와 보완 문서의 미게시 상태는 별도이며, Pi 바이너리 통신·AI 실행은 미검증이다.
- 시연 때 기존 SafeWave 서비스를 중지하고 Pi의 자원을 Go/No-Go에 쓸 수 있다. 총 **약 7GB RAM은 계획 예산**이고 현재 실측 여유량이나 2.5초 성능 보장은 아니다. 기존 프로젝트 파일·이미지·볼륨은 보존한다.
- Go/No-Go 배포는 기존 Debian 13 기반 헤드리스 Pi의 **네이티브 서비스**로 계획한다. 노트북에서 Windows 가상환경/바이너리를 Pi로 복사하지 않는다.
- ESP↔Pi 연결은 [PR #11](https://github.com/jinsan02/gonogo-aihome/pull/11)의 v0.2 **제안·답변 대기** 상태다. MQTT QoS 1/USB 대조 방향의 노트북 순수 검증은 시작했지만 Part 1 합의, transport 실행, Source hook 실증은 아직 없다.

## 개발 전 반드시 명확히 할 설계 누락

| 우선 | 결정/검증 항목 | 현재 상태와 왜 중요한가 | 노트북에서 할 일 / Pi에서만 할 일 |
|---|---|---|---|
| P0 | **Part 1 Source hook·ESP 계약 E1~E6/E7** | ESP의 authenticated CASE peer/Fabric을 앱 callback에서 안정적으로 얻는지 미검증. PR #11의 Trace transport·`seq`/`boot_id`·LOCAL 형식도 제안 상태. 실패하면 Source-aware 핵심이 막힌다. | 노트북: 제안 JSON parser·순번 검사, R1 영속 원본/평가 분리, R2 모의 수신, R3 출처 후보/품질 분류 구현. Pi+ESP: SDK pin·실제 Source hook·30회 대조. **가짜 Source label 금지.** |
| P0 | **판정 위치 한 곳으로 정렬** | 10/08 시연안의 ESP 판정 표기와 현재 Pi `src/gate` 계약이 충돌한다. 이 문서의 작업 가정은 **Pi Gate가 최종 Go/No-Go/Hold·Safety 결정을 소유**, ESP는 Command 표준 처리와 Trace 방출이다. 팀 합의 전 배포 계약으로 고정하지 않는다. | 노트북: transport/trace/gate 인터페이스 분리. Part 1·2·3가 한 문장 책임표 승인. |
| P1 | **A/B Controller·Routine·Source Registry** | A/B 독립 Fabric/credential, 직접 관리 Routine 1:1, 실제 peer 매핑 등록·재등록/재부팅 후 복구 절차가 필요하다. Controller ID만으로 Routine을 추정하면 안 된다. | 노트북: 저장소 분리·registry schema·실패 시 unknown 처리 테스트. Pi: commissioning/credential 생성과 실제 peer 대조. |
| P1 | **상태기계·시계·Safety 수치** | 수신 순서와 `mono_ms`, gap/duplicate/reboot, 장면 reset, 1.5초 재확인, 최근 LOCAL 창, confidence/위험 임계값, A pause 만료·해제는 아직 일부 권장값이다. pause는 반드시 **다음 A Command 생성 지점**에 적용해야 한다. | 노트북: 가상 시계로 경합·늦은 응답·현재 Command 비차단 테스트. 수치/소유자 합의 후 설정으로 고정. Pi: 1.5초 내 실제 pause 완료 측정. |
| P1 | **시연 화면·네트워크 경로** | Pi 화면이 없는 상태에서 현재 dashboard 초안은 `127.0.0.1` 바인딩·SSH 터널 후보지만, SSH가 10-06 이후 timeout이다. 기존 DHCP 주소와 시연 전용 공유기 고정 주소 제안도 다르다. 화면 접근을 SSH만 믿으면 시연 위험이다. | 노트북: 표시 항목/장면 reset·녹화 표기/로컬 대역 화면 구현. Pi/현장: 전용 LAN 주소·브라우저 접근·인증/ACL·포트 충돌·SSH 복구 경로 확정. 공개 인터넷 노출 금지. |
| P2 | **nRF fallback과 Hold LLM 경계** | nRF 150ms 초과 때 Pi Logistic fallback은 아직 모델 미준비. 존재하지 않는 점수를 만들지 말고 Rule-only/장애로 표시해야 한다. Hold는 `wait/notify/ignore` subset과 2.5초 deadline, stale 답 폐기가 필요하다. | 노트북: 프레임 codec/CRC·timeout·Rule-only 경로와 LLM 계약 테스트만. Source Kill Test 전 모델 학습·다운로드·실행 우선 금지. Pi: 실제 USB 앱 UART/모델 정합성·LLM 지연 측정. |
| P2 | **배포/복구·7GB 예산** | 실제 OS/Python/ARM64 의존성, 서비스 계정/권한, SafeWave 중지·재개, peak RAM/swap/온도, 지연은 SSH 미접속이라 확인 불가. | 노트북: 설정 parser, mock 서비스, 배포 manifest/롤백 절차 초안. Pi: exact 서비스 목록을 확인한 후 계획된 중지, 별도 venv 설치, 부팅·재시작·복구·메모리 실측. |

Part 1의 GPIO 배선 충돌(시연안 MOSFET 4/LOCAL 5 vs ESP 계약 제안 MOSFET 5/LOCAL 4), 조도 Matter Endpoint/Cluster, 압력 MQTT 토픽/schema도 Part 1·2 공동 확인 항목이다. 이는 노트북의 순수 코어 개발을 멈추지는 않지만 실제 센서/기기 어댑터를 고정하기 전에는 해결해야 한다.

## 노트북에서 먼저 끝낼 범위

1. **H0/H1:** 설정·Trace 입력 스키마, CASE/LOCAL/GROUP 검증, source unknown/gap/duplicate/reboot/역순 처리. 현재 ESP 계약의 미승인 부분은 버전·adapter 경계에 가두고 raw 기록을 보존한다.
2. **H2/H3:** 하드웨어 없는 허브 조립, 명시적 mock, A/B 유지형 자동화, 가상 시계·A pause 경합 테스트. mock 통과를 실제 Source 증명으로 표시하지 않는다.
3. **H5의 순수 로직:** Safety/Rule Gate, 현 Command 비차단, A만 다음 생성 pause, 장면 상태 보존·해제, dashboard 상태 계약. 실물 지연·출처 정확도는 채우지 않는다.
4. **H6/H7의 인터페이스 시험만:** 승인된 nRF 프레임/feature spec의 순수 codec과 Hold 응답 schema/timeout/stale 테스트. 학습·모델 다운로드·실제 AI 결과 생성은 별도 단계다.
5. **패키징 초안:** Linux 경로와 설정 예시, ARM64 의존성 목록·버전 pin 계획, 안전한 배포/롤백 문서. Windows venv, `COM3`, 기존 SafeWave credential/model을 포함하지 않는다.

## Pi 연결 후에만 통과시킬 관문

1. **호스트 회복:** 실제 OS ID/아키텍처/Python/디스크/메모리/포트·전원/온도 확인. DHCP 변경 가능성을 점검한다. 이 관문 전에는 설치를 시작하지 않는다.
2. **Source Kill Test 우선:** Part 1 실물 callback, A/B Multi-Admin, LOCAL/GROUP 구분, A→B→A 30회 오분류 0·누락 0. 이것이 통과하기 전 AI 성능/시연 성공을 주장하지 않는다.
3. **Rule-only 통합:** 실제 Matter Command가 처리된 뒤 Trace가 오고, A의 다음 Command 생성만 pause되는지 확인한다. 재시작/장면 전환/사용자 직접 조작 경합을 재현한다.
4. **그 다음 nRF·LLM:** USB 바이너리 프레임/150ms, 실제 모델 식별과 결과, Hold 20회 최악 2.5초, 총 RAM 약 7GB 계획 예산·swap·온도, 네트워크 화면을 실측한다. 미달하면 검증된 Rule-only 범위로 축소한다.
5. **시연 리허설/동결:** 10/12 Evidence Gate, 10/14 동결, 10/15 본선의 계획을 실제 결과와 비교한다. 115초 목표/120초 상한 및 3회 연속 리허설은 아직 달성값이 아니다. Pi 접속 지연이 계속되면 녹화·축소 시연 여부를 팀에 조기에 결정받고 실시간 동작처럼 꾸미지 않는다.

요약하면 **노트북에서 프로그램의 대부분은 만들 수 있지만, 실물 Source Attribution·Matter 제어·Pi ARM64 의존성·nRF 연결·LLM 지연·7GB 예산은 노트북 시험으로 대체할 수 없다.** Pi 접속을 개발 마지막 날의 단일 단계로 몰지 않는 것이 일정상 안전하다.
