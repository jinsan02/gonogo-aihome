# Go/No-Go 팀 공유 문서

> Notion 공유용 요약본 — 2026-09-29 기준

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

아직 Matter 실행, 데이터 생성, 모델 학습, LLM 호출, 펌웨어 빌드는 하지 않았습니다.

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
3. `docs/baseline/GoNoGo_본선_프로젝트_기준선_v1.0_2026-09-29.md`
4. 자기 작업 영역의 `docs/` 문서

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

- `README.md` — 전체 프로젝트 설명과 시작 방법
- `CONTRIBUTING.md` — GitHub 협업 규칙
- `AGENTS.md` — 저장소 전체 불변 규칙
- `docs/architecture/source-attribution.md` — 첫 Kill Test
- `docs/safety/gate-policy.md` — 안전 경계
- `experiments/templates/experiment.md` — 실험 계획 템플릿
