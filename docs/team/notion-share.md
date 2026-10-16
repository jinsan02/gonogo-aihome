# Go/No-Go 팀 공유 문서

> Notion 공유용 요약본 — 2026-10-16 종료 안내 추가 · 프로젝트 기준선 v1.1 유지

## 본선 종료 후 현재 상태

10/15 본선 시연을 마쳤습니다. 최신 구현·실물 근거·PR 정리는 [본선 종료 정리](../project-closeout-2026-10-16.md), 남은 검증은 [이슈 #28](https://github.com/jinsan02/gonogo-aihome/issues/28)을 따릅니다. ESP 3대·Pi 허브·Nordic USB 추론·Hold 전용 LFM·관리자/심사관 화면이 구현됐으며 Source P0와 통합 1회 근거가 원장에 있습니다. 전체 2분·3회 연속·실제 집 정확도는 확인된 기록이 없어 미검증입니다.

아래 10/08~10/09 시나리오·저장소 준비 설명은 당시 기록으로 보존합니다. GPIO4 전구/GPIO5 버튼, MQTT 압력·조도, Pi 정책·USB Nordic이 실제 적용 경로이며, 최신 계약·인계가 오래된 제안보다 우선합니다.

## 최신 시연 이해 동기화

10/08 시연 시나리오 v1.1을 반영한 상세 확인표는 [본선 시연 이해 동기화](demo-sync-v1.1.md)에 있습니다. Part 2 확인 목록(V1~V10)과 공통 합의 목록(D1~D8)을 구분했습니다. 권장안과 미측정 결과를 확정된 것으로 취급하지 않습니다.

- 팀당 발표 3분 / 시연·질의응답 5분 / 정리 2분. 시연은 전환 포함 목표 115초, 상한 120초입니다.
- 같은 Pi의 독립 Controller A/B·별도 Fabric 구성안입니다. '실제 서로 다른 상용 플랫폼'이라고 설명하지 않습니다.
- 이번 시연 Hold 선택지는 `wait`, `notify`, `ignore` 세 가지로 제한하는 안입니다. 2.5초 내 응답이 없으면 규칙 기본값 `wait`이며, 이후 반복 No-Go는 LLM과 독립적으로 처리합니다.
- 장면 구분은 판정 창·episode만 비웁니다. 원본 Trace·누적 호출 수·A pause·B는 유지하고, A pause 해제는 별도 조작으로 공개합니다.
- 기존 계약과 다른 GPIO 배치·판정 위치·nRF 연결 방식은 합의가 필요합니다. V2의 LOCAL/A/B 총 30건은 기준선 A→B→A 30회 반복 Kill Test를 대체하지 않습니다.

시나리오 문서 v1.1은 Matter SDK 버전이 아닙니다. 이 갱신에서 SDK나 코드 변경은 하지 않았습니다.

2026-10-09 Part 2 작업 준비: [RPi5 개발 설명서](../rpi5/README.md)에 폴더별 책임, 연동 계약, 다음 코드 순서와 릴리즈 안내를 추가했습니다. 새 폴더는 설명서만 포함합니다. 최신 Pi↔nRF 계약은 USB 가상 시리얼 v1.0 합의안(Part 3 승인 대기)이며, BLE는 확장안입니다.

## 프로젝트

**Go/No-Go**

- 지능형 홈(AI@Home) Matter AX Sprint 2026 본선 진출 프로젝트
- 분야: Living Assist

GitHub Private 저장소: <https://github.com/jinsan02/gonogo-aihome>

저장소 접근 권한이 없는 팀원은 GitHub 사용자명을 저장소 관리자에게 전달해야 합니다. 링크가 열리지 않는 경우 공개 저장소가 아니라 권한 문제인지 먼저 확인합니다.

## 한 문장 정의

Go/No-Go는 Matter 기기에서 실제로 관측되는 `Source + Command + State + Timing` 기반 Matter Interaction을 분석해 Go / No-Go / Hold로 선별하고, 명확한 상황은 Edge에서 처리하며 애매한 Hold만 구조화해 Local Small LLM에 전달하는 시스템입니다.

## 왜 필요한가

서로 다른 Controller와 Fabric이 같은 기기를 각자의 정상적인 Rule로 제어하면, 상대 Rule을 알지 못한 채 반복 Interaction이 생길 수 있습니다.

```text
LOCAL OFF
-> A가 재실+어두움 조건으로 ON
-> B가 수면 조건으로 OFF
-> A가 다시 ON
-> 반복
```

- A: 재실 자동화, ON 방향, 연동 가능
- B: 수면 자동화, OFF 방향, 외부 또는 비연동
- LOCAL: 사용자 물리 버튼 OFF

## 판정

| 판정 | 처리 |
|---|---|
| Go | 반복 위험 낮음, 그대로 진행, LLM 호출 없음 |
| No-Go | 현재 Matter Command는 정상 처리하고 연동 자동화의 다음 Command 생성만 잠시 중지 |
| Hold | 구조화 근거와 Safety Gate가 허용한 선택지만 Local Small LLM에 전달 |

Small LLM의 최대 행동 후보는 `ignore`, `wait`, `pause`, `notify`이며, 매번 네 가지가 모두 허용되는 것은 아닙니다.

## 절대 바꾸지 않는 기준

- Matter Event보다 Matter Interaction이라는 표현을 우선합니다.
- MVP는 Multi-Admin / Multiple Fabrics입니다.
- Joint Fabric은 Matter 1.6 배경이며 MVP 구현 대상이 아닙니다.
- Source Attribution 목표는 Fabric context + authenticated CASE Peer Node ID입니다.
- Controller가 어떤 내부 Routine에서 Command를 만들었는지는 일반 Matter Endpoint가 알 수 없습니다.
- Groupcast는 CASE-unicast와 별도로 취급합니다.
- Tiny AI의 핵심 역할은 반복 위험도와 confidence입니다.
- Small LLM은 Hold의 제한된 정책 판단만 맡습니다.
- No-Go는 현재 Matter Command를 차단하지 않습니다.
- 자동 조정은 조명·플러그·스위치·팬 등 저위험 기기부터 시작합니다.
- 도어락·가스·화재 안전·중요 난방 등 고위험 기기는 자동 조정하지 않습니다.
- AI부터 만들지 않습니다. Source Attribution이 첫 Kill Test입니다.

## 지금 저장소에 있는 것

- 프로젝트 기준선과 용어집
- 아키텍처 및 Source Attribution 문서
- Interaction Trace Schema
- Safety Gate 정책 예시
- `src/matter`, `trace`, `gate`, `model`, `train`, `agent`, `eval`, `utils` 경계
- ESP32-S3와 nRF54LM20-DK 펌웨어 자리
- 실험 원장과 템플릿
- 저장소 검사기, 테스트, pre-commit 훅, GitHub Actions CI

이 문서 갱신에서는 Matter 실행, 데이터 생성, 모델 학습, LLM 호출, 펌웨어 빌드를 하지 않았습니다. 팀 전체의 진행 상태와 측정 결과는 별도 기록으로 확인해야 하며, 최신 시나리오 V1~V10의 빈칸은 완료 증거가 아닙니다.

## 팀원 시작 방법

### 1. 저장소 권한 확인

GitHub 계정을 저장소 관리자가 Collaborator 또는 조직 Team으로 추가합니다. 계정을 개인 메신저나 Notion 공개 페이지에 비밀번호·토큰과 함께 남기지 않습니다.

### 2. Clone

```powershell
git clone https://github.com/jinsan02/gonogo-aihome.git C:\gonogo-aihome
Set-Location C:\gonogo-aihome
```

### 3. 기준선 읽기

다음 순서로 확인합니다.

1. `README.md`
2. `AGENTS.md`
3. `docs/PROJECT_BASELINE.md` v1.1
4. `docs/team/demo-sync-v1.1.md` — 최신 시연안과 미확정 차이
5. 자기 작업 영역의 `docs/` 문서와 `docs/handoff/` 계약

### 4. 검사

기준 Python 경로:

```text
C:\gonogo-aihome\.conda\python.exe
```

```powershell
.\scripts\check.ps1
```

환경과 패키지는 저장소 검사 과정에서 자동으로 만들거나 업그레이드하지 않습니다.

## GitHub 작업 규칙

### 작업 흐름

```text
작업 합의 또는 Issue
-> 브랜치 생성
-> 작은 단위 구현
-> 로컬 검사
-> Pull Request
-> 리뷰 + CI
-> main 병합
```

### 브랜치 예시

```text
feature/interaction-trace
firmware/esp32-source-hook
experiment/e001-rule-baseline
docs/demo-scenario
fix/source-token-parsing
```

### 커밋 예시

```text
feat(trace): add CASE source fields
docs: clarify No-Go behavior
test(gate): protect current-command invariant
```

### Pull Request에 적을 것

- A/B/C 변경 분류
- 변경 목적과 영향 범위
- Source Attribution 영향
- 현재 Matter Command 처리 원칙 영향
- 저위험/고위험 기기 경계 영향
- 실행한 검사와 결과
- 실행하지 않은 검증과 이유

`main` 직접 Push보다 Pull Request를 사용합니다. CI가 실패한 변경은 병합하지 않습니다.

## Git에 올리면 안 되는 것

- GitHub token, API key, Fabric credential, 인증서, 개인키
- Wi-Fi 자격증명
- 사용자·기기 개인정보가 포함된 로그
- `.conda`, 가상환경, 캐시, 빌드 결과
- 생성 Dataset, 모델 Weight, Checkpoint, 실험 Run 출력
- 재배포 권한이 확인되지 않은 외부 문서·교육자료·모델

민감정보를 실수로 올렸다면 Git 기록에서 파일만 지우는 것으로 끝내지 않고, 즉시 팀에 알린 뒤 자격증명을 폐기하고 재발급합니다.

## 첫 기술 목표

Source Attribution Kill Test:

```text
A -> B -> A
30회 반복
출처 오분류 = 0
기록 누락 = 0
```

확인 대상:

- Fabric context
- authenticated CASE Peer Node ID
- LOCAL 입력
- Groupcast와 CASE-unicast 구분

이 시험이 통과하기 전에는 Tiny AI를 우선 개발하지 않습니다. Source 정보를 가져오지 못하면 가짜 label을 붙이지 않고, ESP-Matter 상위 callback에서 connectedhomeip lower-layer hook 순으로 검토합니다.

## 개발 순서

```text
P0  Matter On/Off
P1  Multi-Admin A/B
P2  A/B/LOCAL Source Logging
P3  Command + State + Timing Logger
P4  정상 A/B 자동화 반복 재현
P5  Rule Gate
P6  Dataset Recorder
P7  Rule / Markov / Logistic Baseline
P8  Tiny AI
P9  Go/No-Go/Hold
P10 Small LLM 비교
P11 nRF54LM20-DK
P12 Demo 안정화
```

## 회의와 결정 기록 권장 형식

결정을 남길 때 아래 네 항목을 사용합니다.

```text
결정:
근거:
기준선 분류: A / B / C
후속 작업:
```

C에 해당하는 제품 피벗은 바로 구현하지 않고 팀 합의와 ADR을 먼저 남깁니다.

## 관련 문서

- `docs/team/demo-sync-v1.1.md` — 10/08 시연 v1.1 이해 동기화, 내 파트/공통 확인표
- `README.md` — 전체 프로젝트 설명과 시작 방법
- `CONTRIBUTING.md` — GitHub 협업 규칙
- `AGENTS.md` — 저장소 전체 불변 규칙
- `docs/architecture/source-attribution.md` — 첫 Kill Test
- `docs/safety/gate-policy.md` — 안전 경계
- `experiments/templates/experiment.md` — 실험 계획 템플릿
