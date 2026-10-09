# Go/No-Go

> Matter 기기에서 실제로 관측되는 제어 상호작용을 먼저 분석해, 명확한 경우는 Edge에서 처리하고 애매한 경우만 Local Small LLM에 전달하는 AI@Home 의사결정 중계 시스템

**지능형 홈(AI@Home) Matter AX Sprint 2026 본선 진출 프로젝트**

- 분야: Living Assist
- 저장소: <https://github.com/jinsan02/gonogo-aihome>
- 공개 범위: Private

---

## 1. 프로젝트 한눈에 보기

Go/No-Go는 Matter 기기에서 관측되는 **Matter Interaction**을 다음 네 요소로 기록합니다.

```text
Source + Command + State + Timing
```

이 기록으로 반복 위험과 확실성을 판단해 세 가지 결과를 냅니다.

| 판정 | 의미 | 처리 |
|---|---|---|
| Go | 반복 위험이 낮음 | 그대로 진행, 기록 저장, LLM 호출 없음 |
| No-Go | 반복 위험이 높고 신뢰도와 안전 조건이 충족됨 | 현재 Matter Command는 정상 처리하고, 연동 자동화의 다음 Command 생성만 잠시 중지 |
| Hold | 기기 수준 정보만으로 확정하기 어려움 | 구조화 근거와 허용된 선택지만 Local Small LLM에 전달 |

핵심은 모든 상황을 LLM에 보내는 것이 아닙니다. 기기와 Edge에서 명확한 상황을 먼저 처리해 홈 에이전트의 판단 부담을 줄입니다.

## 2. 대표 시나리오

### Controller A — 재실 자동화

```text
occupancy = true AND ambient_dark = true
Light OFF -> Matter ON
```

- ON 방향
- Go/No-Go와 연동 가능
- 안전 조건 충족 시 다음 Command 생성 일시 정지 가능

### Controller B — 수면 자동화

```text
sleep_mode = true
Light ON -> Matter OFF
```

- OFF 방향
- 외부 또는 비연동 제어기

### 사용자 직접 조작

```text
물리 버튼 OFF -> source_class = LOCAL
```

### 반복 Interaction

```text
LOCAL OFF -> A ON -> B OFF -> A ON -> ...
```

A와 B는 각각 자기 Context에서는 정상입니다. 하지만 서로 다른 Controller/Fabric이 상대 Rule을 모른 채 같은 기기를 제어하면서 Emergent Interaction이 발생합니다.

## 3. 기술 기준선

- 일반적인 발생 상황을 모두 Matter Event라고 부르지 않고 **Matter Interaction**을 우선 사용합니다.
- MVP는 **Multi-Admin / Multiple Fabrics**입니다.
- Joint Fabric은 Matter 1.6의 배경이며 MVP 구현 대상이 아닙니다.
- **Source Attribution** 목표는 Fabric context + authenticated CASE Peer Node ID입니다.
- Controller와 그 내부 Routine을 동일시하지 않습니다.
- Groupcast는 CASE-unicast와 별도로 다룹니다.
- Tiny AI는 `p_repeat`와 `confidence`를 출력합니다.
- Small LLM은 Hold만 처리하며 자유 행동을 생성하지 않습니다.
- No-Go는 현재 Matter Command를 차단하지 않습니다.
- 조명·플러그·스위치·팬 등 저위험 기기만 자동 조정 대상으로 검토합니다.
- 도어락·가스·화재 안전·중요 난방 등 고위험 장치는 자동 조정하지 않습니다.
- AI보다 Source Attribution Kill Test가 먼저입니다.

전체 기준은 [본선 프로젝트 기준선 v1.1](docs/PROJECT_BASELINE.md)을 따릅니다. 기존 v1.0은 변경 이력 확인을 위한 보관본입니다.

## 4. 아키텍처

```text
Controller A / Fabric A ----+
Controller B / Fabric B ----+--> Matter Device
LOCAL input ----------------+       |
                                   v
                           Standard Matter Processing
                                   |
                                   v
                           Interaction Trace
                    Source + Command + State + Timing
                                   |
                                   v
                     Rule / Tiny AI Assessment
                          p_repeat + confidence
                            /       |       \
                          Go     No-Go     Hold
                          |         |         |
                          |         |         v
                          |         |   Structured Context
                          |         |   + Allowed Choices
                          |         |         |
                          |         |   Local Small LLM
                          +---------+---------+
                                    |
                               Safety Gate
                                    |
                              Coordinator
                                    |
                    Linked Pause and/or Notification
```

세부 문서:

- [아키텍처 개요](docs/architecture/overview.md)
- [Source Attribution](docs/architecture/source-attribution.md)
- [Interaction Trace](docs/data/interaction-trace.md)
- [Safety Gate 정책](docs/safety/gate-policy.md)
- [평가 계획](docs/experiments/evaluation-plan.md)
- [10월 15일 시연 로드맵](docs/demo-roadmap-2026-10-15.html)
- [용어집](docs/glossary.md)
- [RPi5 개발 시작 설명서](docs/rpi5/README.md) — Part 2 폴더, 연동, 다음 코드 작업, 릴리즈 준비

## 5. 저장소 구조

```text
gonogo-aihome/
├─ rpi5/                 # Part 2 실행 조립·화면·대역·통합 테스트 자리
├─ deploy/rpi5/          # Pi 서비스·USB 장치·MQTT 배포 설명
├─ firmware/
│  ├─ esp32_s3/          # 초기 Matter-over-Wi-Fi Endpoint
│  └─ nrf54lm20_dk/      # 후속 Tiny AI inference 타깃
├─ src/
│  ├─ matter/            # Matter 어댑터와 Controller/Fabric 경계
│  ├─ trace/             # Interaction Trace 계약과 로깅
│  ├─ gate/              # 결정론적 Safety Gate와 Go/No-Go/Hold
│  ├─ model/             # Tiny AI inference 계약
│  ├─ train/             # 오프라인 baseline 및 학습 경계
│  ├─ agent/             # Hold 전용 Small LLM 연동
│  ├─ eval/              # A/B/C/D/E 비교 평가
│  └─ utils/             # 도메인 중립 공통 기능
├─ configs/              # Trace Schema와 안전 정책 예시
├─ docs/                 # 기준선, 아키텍처, 안전, 실험 문서
├─ experiments/          # 실험 원장과 템플릿
├─ tests/                # 의존성 없는 계약 테스트
├─ tools/                # 저장소 검사기
├─ scripts/              # 로컬 검사 진입점
└─ .github/              # CI와 Pull Request 템플릿
```

## 6. 현재 개발 상태

현재는 **저장소 및 규칙 골격 단계**입니다.

완료:

- 기준선 보관 및 용어 고정
- 소스·펌웨어·문서 경계 구성
- Interaction Trace JSON Schema 초안
- Safety Policy 예시
- 실험 원장과 템플릿
- 표준 라이브러리 테스트
- pre-commit 훅과 GitHub Actions CI 골격
- RPi5 폴더별 README와 구현/연동/배포/다음 세션 설명서 (2026-10-09, 실행 코드 없음)

아직 수행하지 않음:

- Matter 기기 실행 또는 커미셔닝
- Source Attribution 실기 검증
- 데이터셋 생성 또는 다운로드
- 모델 다운로드, 학습 또는 추론
- Small LLM 호출
- 펌웨어 빌드

## 7. 개발 우선순위

| 순서 | 작업 |
|---|---|
| P0 | ESP32-S3 Matter On/Off |
| P1 | Controller A/B Multi-Admin |
| P2 | A/B/LOCAL Source Logging — 첫 Kill Test |
| P3 | Command + State + Timing Logger |
| P4 | 정상 A/B 자동화 반복 재현 |
| P5 | Rule Gate |
| P6 | Dataset Recorder |
| P7 | Rule / Markov / Logistic Baseline |
| P8 | Tiny AI |
| P9 | Go/No-Go/Hold 통합 |
| P10 | Small LLM 비교 |
| P11 | nRF54LM20-DK 적용 |
| P12 | Demo 안정화 |

첫 Kill Test는 `A -> B -> A`를 30회 반복해 출처 오분류와 기록 누락이 모두 0인지 확인하는 것입니다. 이 시험 전에 AI 개발을 우선하지 않습니다.

## 8. 로컬 시작 방법

### 저장소 복제

Private 저장소 접근 권한이 있는 팀원만 복제할 수 있습니다.

```powershell
git clone https://github.com/jinsan02/gonogo-aihome.git C:\gonogo-aihome
Set-Location C:\gonogo-aihome
```

### Python 기준 경로

```text
C:\gonogo-aihome\.conda\python.exe
```

현재 저장소는 가상환경을 자동 생성하거나 패키지를 설치하지 않습니다. 기준 인터프리터가 준비된 뒤 검사는 다음처럼 실행합니다.

```powershell
.\scripts\check.ps1
```

직접 실행하려면:

```powershell
& C:\gonogo-aihome\.conda\python.exe .\tools\check_repo.py
& C:\gonogo-aihome\.conda\python.exe -m unittest discover -s .\tests -p "test_*.py"
```

## 9. GitHub 협업 규칙

상세 규칙은 [CONTRIBUTING.md](CONTRIBUTING.md)를 따릅니다.

기본 흐름:

```text
Issue 또는 작업 합의
-> 짧은 작업 브랜치
-> 로컬 검사
-> Pull Request
-> 리뷰와 CI 통과
-> main 병합
```

### 브랜치

- `main`: 항상 공유 가능한 기준선
- `feature/<topic>`: 기능
- `fix/<topic>`: 수정
- `docs/<topic>`: 문서
- `experiment/<id>-<topic>`: 실험 준비 또는 평가 코드
- `firmware/<target>-<topic>`: 펌웨어

`main`에 직접 작업하기보다 브랜치와 Pull Request를 사용합니다.

### 커밋

```text
docs: add Notion sharing guide
feat(trace): add Interaction record contract
test(gate): cover current-command invariant
chore: update repository checks
```

한 커밋에는 하나의 논리적 변경만 담습니다. 생성 데이터, 모델 가중치, 환경 폴더, 자격증명은 커밋하지 않습니다.

### Pull Request

- 변경을 A/B/C 중 하나로 분류합니다.
- Source Attribution, 안전 경계, 현재 Command 정상 처리 원칙의 영향을 적습니다.
- 실행한 검사와 결과를 적습니다.
- C에 해당하는 제품 피벗은 팀 합의와 ADR 없이 병합하지 않습니다.
- CI가 실패한 상태로 병합하지 않습니다.

## 10. 실험 기록 규칙

- `experiments/registry.csv`에 실험을 등록합니다.
- `experiments/templates/experiment.md`에서 계획서를 복사합니다.
- 동일한 시나리오·Command 순서·시간 간격·하드웨어·평가 기준으로 비교합니다.
- 생성 결과는 무시된 `experiments/runs/` 또는 `experiments/results/`에 둡니다.
- 외부 Dataset이나 모델을 임의로 다운로드하지 않습니다.
- 문헌 수치를 프로젝트의 실제 성능처럼 표현하지 않습니다.

## 11. 보안과 저장소 공개 범위

이 저장소는 본선 개발 중 **Private**로 유지합니다.

다음을 올리지 않습니다.

- Fabric credential, 인증서, 키, 토큰
- Wi-Fi 정보와 기기 식별 정보
- `.env`, 로컬 설정, 개인 경로가 포함된 로그
- 생성 Dataset과 모델 Weight
- 공개 권한을 확인하지 않은 교육자료 또는 제안서 원문

외부 공개 또는 저장소 공개 전에는 제출 자료, 교육자료, SDK 라이선스, 개인정보, 보안정보를 별도로 검토합니다.

## 12. 팀 공유

Notion에 바로 붙여 넣을 수 있는 팀 공유 문서는 [docs/team/notion-share.md](docs/team/notion-share.md)에 있습니다.

저장소 규칙을 변경할 때는 `AGENTS.md`, `CLAUDE.md`, README, Notion 공유 문서가 서로 어긋나지 않는지 확인합니다.
