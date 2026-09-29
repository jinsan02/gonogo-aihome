# Go/No-Go 프로젝트 기준선
## Matter AX Sprint 2026 본선 팀 공통 기준 문서
**버전:** v1.1

**기준일:** 2026-09-29

**용도:** 팀원 공유 / 개발 기준 / 발표·Q&A 정렬 / 변경관리

---

## Version History

### v1.1 — 2026-09-29

- DAC / NOC / CASE 신뢰 계층 구분 추가
- runtime Source Attribution 정의 정교화
- DAC가 Controller Source가 아님을 명시
- NOC/CASE identity와 Automation Routine identity 구분
- 상용 Matter 인증 절차를 MVP와 분리해 참고 섹션 추가
- P0 Source Hook 리스크 유지

### v1.0 — 2026-09-29

- Matter 기본/1.6 교육 반영 프로젝트 기준선 최초 작성

---

# 0. 이 문서의 지위

이 문서는 앞으로 팀이 **같은 프로젝트를 같은 말로 설명하고, 같은 구조로 구현하기 위한 기준선**이다.

우선순위는 다음과 같이 고정한다.

```text
1순위  실제 제출한 Go/No-Go 제안서
2순위  본선 합격 후 공식 안내
3순위  9/29 Matter 기본·Matter 1.6 교육자료
4순위  본선 개발 중 실제 측정 결과
5순위  과거 ShadowFabric 기획 문서
```

과거 ShadowFabric 문서에서 좋은 기술 자산은 재사용하지만,
**제출한 Go/No-Go의 문제 정의·구조·용어를 뒤집지 않는다.**

새 아이디어가 생기면 항상 먼저 판단한다.

```text
이 변경은
A. 제출안의 고도화인가?
B. 본선 실험을 위한 추가인가?
C. 제품 자체를 바꾸는 피벗인가?
```

C라면 바로 적용하지 않고 팀 합의가 필요하다.

---

# 1. 프로젝트 정체성

## 1.1 서비스명

**Go/No-Go**

응모 분야:
**Living Assist**

---

## 1.2 한 문장 정의

> **Go/No-Go는 Matter 기기에서 실제로 관측되는 제어 상호작용을 먼저 분석해 Go·No-Go·Hold로 선별하고, 확실한 경우는 로컬 규칙과 소형 AI에서 끝내며, 애매한 경우만 구조화된 근거와 허용된 행동 선택지를 로컬 소형 LLM 홈 에이전트에 전달하는 지능형 홈 중계 시스템이다.**

---

## 1.3 사용자 관점 한 문장

> **집 안에서 일어나는 모든 변화를 AI에게 다 물어보지 않고, 기기에서 먼저 걸러서 정말 애매한 상황만 홈 에이전트가 판단하게 한다.**

---

## 1.4 우리가 만들려는 것은 무엇인가

우리는 새로운 Matter 표준을 만드는 것이 아니다.

우리는 다음 구조를 만든다.

```text
Matter 기기
↓
제어 상호작용 기록
↓
기기 소형 판단
↓
Go / No-Go / Hold
↓
필요할 때만 홈 에이전트
↓
연동 자동화 조정 / 사용자 알림
```

즉 제품 위치는:

> **Matter Device와 Home Agent 사이의 Edge Intelligence / Decision Relay Layer**

이다.

---

# 2. 해결하려는 문제

## 2.1 문제의 시작점

지능형 홈에서는 홈 허브의 소형 LLM 또는 AI Agent가:

- 사용자 명령 해석
- 기기 상태 확인
- 자동화 선택
- 예외 판단
- 여러 기기 제어

같은 일을 담당할 수 있다.

하지만 모든 변화와 후보 판단을 그대로 LLM에 올리면:

- 불필요한 호출
- 긴 지연
- 전력·연산 부담
- 애매한 상황에서의 오판
- 존재하지 않는 행동 생성
- 최근 사용자 조작과 반대되는 판단

같은 문제가 생길 수 있다.

---

## 2.2 우리가 해결하는 정확한 범위

우리가 해결하려는 핵심은:

> **Matter 기기 수준에서 이미 명확히 판단 가능한 상호작용까지 홈 에이전트에 올리지 않고, 불확실한 경우만 구조화해 전달하는 것**

이다.

중요:

```text
모든 Raw Sensor Event
→ LLM
```

을 실제 스마트홈의 보편 구조라고 주장하지 않는다.

대신:

```text
Agent가 판단할 후보 Interaction
→ 기기/Edge에서 먼저 선별
→ 필요한 것만 LLM
```

으로 설명한다.

---

# 3. 우리가 해결하지 않는 것

Go/No-Go는 다음을 목표로 하지 않는다.

- 모든 스마트홈 자동화 문제 해결
- 모든 플랫폼 내부 Rule 분석
- 사용자 의도 완전 이해
- 모든 외부 자동화 강제 정지
- 도어락·가스·난방 등 고위험 장치 자동 제어
- Matter 표준 자체 변경
- Joint Fabric 직접 구현
- 모든 Matter Event 처리
- Whole-home 범용 AI Agent 구현
- LLM 자체 학습 또는 대형 모델 개발

---

# 4. 왜 ‘지능형 홈’인가

교육자료 기준 스마트홈 자체도 이미:

```text
감지
→ 전달
→ 판단
→ 동작
```

구조를 가진다.

따라서 다음 식의 설명은 사용하지 않는다.

> ❌ 스마트홈은 판단하지 않고 지능형 홈부터 판단한다.

차이는 **판단의 존재 여부가 아니라 판단의 수준**이다.

## 스마트홈

```text
정해진 조건
→ 상태 확인
→ 정해진 규칙
→ 행동
```

## 지능형 홈

```text
여러 상호작용 이력
+ 불확실성
+ 예측
+ 예외
+ AI Agent
→ 동적 판단
```

Go/No-Go는:

- 최근 제어 순서
- 출처 변화
- 시간 간격
- 반복 가능성
- 신뢰도

를 보고 다음 행동 위험을 예측하고,
애매한 경우에만 Agent 판단으로 넘긴다.

그래서 **지능형 홈의 판단 구조를 경량화하고 안정화하는 앞단 지능 계층**으로 설명한다.

---

# 5. Matter 개념 기준선

팀 전체가 다음 용어를 동일하게 사용한다.

---

## 5.1 Matter는 무엇인가

Matter는 Wi-Fi가 아니다.

```text
Wi-Fi / Ethernet / Thread
= 데이터가 이동하는 통신 경로

Matter
= 기기 기능·상태·명령의 의미를 맞추는 공통 언어
```

BLE는 일반적으로 초기 기기 발견·등록에 사용되고,
등록 후 운영 통신은 IPv6 기반 네트워크를 사용한다.

---

## 5.2 Matter 데이터 모델

```text
Node
 └ Endpoint
    └ Device Type
       └ Cluster
          ├ Attribute
          ├ Command
          └ Event
```

### Node
하나의 Matter 기기 전체.

### Endpoint
기기 안에서 독립적으로 제어되는 기능 단위.

### Device Type
해당 Endpoint가 어떤 역할의 기기인지 정의.

### Cluster
기능 묶음.

---

## 5.3 Attribute / Command / Event

### Attribute
현재 상태.

예:
```text
OnOff = TRUE
```

### Command
행동 요청.

예:
```text
ON
OFF
TOGGLE
```

### Event
Matter 데이터 모델에서 정의한 ‘발생 사건’.

중요:

> **우리 프로젝트에서 일반적인 발생 상황을 전부 Matter Event라고 부르지 않는다.**

---

# 6. 핵심 용어 수정: Event 대신 Interaction

본선에서는 가능하면 다음 용어를 쓴다.

```text
Matter Interaction
제어 상호작용
Interaction Trace
명령 이력
```

피해야 할 표현:

```text
“모든 Matter Event를 AI가 선별한다”
```

이유:

Matter에서 Event는 Attribute/Command와 구분되는 정식 데이터 모델 개념이다.

우리 입력은 실제로:

- Command
- Attribute 변화
- Controller Source
- LOCAL 입력
- 시간 간격

의 조합이다.

따라서 정확한 표현은:

> **최근 Matter 제어 상호작용을 분석한다.**

---

# 7. Fabric / Controller / Multi-Admin / Joint Fabric

---

## 7.1 Controller

등록된 Matter 기기를 조회하고 제어하는 주체.

---

## 7.2 Fabric

공통 신뢰 규칙과 인증 체계를 공유하는 관리 영역.

---

## 7.3 Multi-Admin

하나의 Matter 기기를 여러 독립 Fabric에서 공유하는 구조.

예:

```text
Fabric A / Controller A
          ↘
           Matter Light
          ↗
Fabric B / Controller B
```

우리 MVP의 핵심 환경은 **Multi-Admin**이다.

---

## 7.4 Joint Fabric

Matter 1.6 방향 중 하나.

여러 관리자가 하나의 공통 Fabric을 공동 운영하는 구조.

중요:

```text
우리 MVP
= Multi-Admin / Multiple Fabrics

우리 MVP
≠ Joint Fabric 구현
```

Matter 1.6 Joint Fabric은 미래 확장·시장 방향의 근거로만 사용한다.

---

# 8. Source Attribution 기준

우리의 Source-aware 구조는 다음 수준을 목표로 한다.

```text
Fabric context
+
Authenticated CASE Peer Node ID
```

즉:

> **“어떤 인증된 Matter Controller가 보냈는가”**

를 구분한다.

---

## 8.1 알 수 있는 것

- Controller A
- Controller B
- LOCAL
- GROUP 별도 분류

---

## 8.2 알 수 없는 것

같은 Controller Node 내부에서:

```text
Routine 1
Routine 2
Routine 3
```

중 정확히 어떤 Routine이 Command를 생성했는지 일반 Matter Endpoint는 알 수 없다.

따라서:

```text
Controller A = 재실 자동화
```

라고 말하려면,
A가 우리가 직접 관리하는 자동화 엔진이거나
실험 구성상 A 프로세스와 Controller가 1:1이어야 한다.

---

## 8.3 Matter Identity / Credential 기준

Matter의 신뢰 체계와 Go/No-Go의 runtime Source Attribution을 혼동하지 않도록
다음 세 단계를 구분한다.

### 8.3.1 DAC

**Device Attestation Certificate**.

- 제조 단계에서 제품이 정품 Matter 기기임을 증명하는 자격증명
- VID/PID 기반 제품 증명에 사용
- Go/No-Go의 runtime Controller Source Attribution에는 직접 사용하지 않음

즉:

```text
DAC != Controller Source
```

### 8.3.2 NOC

**Node Operational Certificate**.

- Commissioning 이후 Fabric 참여를 위한 운영 자격증명
- Fabric ID / Node ID 맥락과 연결
- Fabric 내부 Node 식별과 운영 통신에 사용

NOC가 식별하는 것은 운영 Node 수준이며,
그 Node 뒤에서 어떤 Automation Routine이 Command를 만들었는지까지 의미하지 않는다.

### 8.3.3 CASE

**Certificate Authenticated Session Establishment**.

- 운영 중 인증된 Matter Node 사이의 Secure Session
- Go/No-Go runtime Source Attribution은 Fabric context와 authenticated CASE peer identity를 사용
- MVP의 Source-aware 범위는 CASE-unicast를 우선

고정 구분:

```text
NOC/CASE runtime identity != Automation Routine identity
```

Controller Node 뒤의 개별 Automation Routine은 일반 Matter Endpoint만으로 식별할 수 없다.
A/B를 특정 자동화와 연결하려면 우리가 해당 자동화 엔진을 관리하거나,
실험 구성에서 Controller 프로세스와 자동화를 1:1로 고정해야 한다.

### 8.3.4 CASE-unicast / Groupcast / Application Hook

- CASE-unicast를 MVP Source-aware 범위로 우선한다.
- Groupcast는 개별 Controller에 귀속하기 어려우므로 `GROUP`으로 별도 처리한다.
- 표준 또는 stack 내부에 Source identity가 존재하는 것과 ESP-Matter application callback에서 해당 정보를 안정적으로 꺼낼 수 있는 것은 별개의 문제다.
- 필요한 metadata가 상위 callback에 없다면 connectedhomeip lower-layer hook을 검토한다.
- Source를 안정적으로 얻지 못하면 가짜 label을 붙이지 않고 Source-aware 범위 또는 architecture를 재검토한다.

따라서 P0 Source Attribution Kill Test는 그대로 유지한다.

```text
A → B → A
30회 반복

출처 오분류 = 0
기록 누락 = 0
```

---

# 9. 대표 시나리오 — 표기 고정

앞으로 A/B를 뒤집지 않는다.

## Controller A

**재실 자동화**
```text
ON 방향
연동 가능
필요 시 일시 정지 대상
```

## Controller B

**수면 자동화**
```text
OFF 방향
외부 또는 비연동 제어기
```

## 사용자

```text
물리 버튼 OFF
source_class = LOCAL
```

---

# 10. 각 자동화는 단독으로는 정상이어야 한다

본선에서 단순히:

```text
A: OFF면 무조건 ON
B: ON이면 무조건 OFF
```

처럼 만들면 안 된다.

심사위원이:

> “그냥 자동화를 잘못 만든 것 아닌가?”

라고 할 수 있기 때문이다.

따라서 시연에서는 각 자동화가 개별적으로는 정상이어야 한다.

---

## A — 재실 자동화

```text
occupancy = TRUE
ambient_dark = TRUE

Light OFF
→ Matter ON
```

---

## B — 수면 자동화

```text
sleep_mode = TRUE

Light ON
→ Matter OFF
```

---

## 사용자

```text
LOCAL OFF
```

그러면:

```text
LOCAL OFF
→ A가 재실+어두움 조건 때문에 ON
→ B가 수면 조건 때문에 OFF
→ A가 다시 ON
→ ...
```

각 플랫폼 내부에서는 정상인데,
서로의 Rule을 모르는 여러 Controller가 같은 기기를 제어하면서
**Emergent Interaction**이 생기는 구조가 된다.

---

# 11. Go / No-Go / Hold 정의

제출본 기준 공식 판정명은 다음 세 개다.

---

## 11.1 Go

의미:

> 현재 상호작용이 반복 문제로 커질 가능성이 낮음.

처리:

```text
자동화 유지
기록 저장
LLM 호출 없음
```

예:

```text
LOCAL OFF
→ A ON
→ 이후 안정
```

---

## 11.2 No-Go

의미:

> 반복 가능성이 높고, 신뢰도도 높으며 안전 조건이 충족됨.

처리:

```text
Matter Command는 정상 처리
↓
Safety Gate
↓
연동 자동화의 다음 Command 생성을 잠시 중지
↓
사용자 알림
```

중요:

> **현재 도착한 Matter Command를 차단하는 의미가 아니다.**

---

## 11.3 Hold

의미:

> 기기 수준 정보만으로 확정하기 어려움.

처리:

```text
구조화 근거
+
허용된 행동 선택지
→ Local Small LLM
```

LLM은 자유 행동을 생성하지 않고,
허용된 선택지 중 하나를 고른다.

---

# 12. LLM 행동 범위

공식 선택지:

```text
무시
대기
정지
알림
```

항상 4개를 전부 주는 것은 아니다.

Safety Gate가:

- 위험 장치 여부
- 사용자 허용
- 제어 권한
- 최근 직접 조작
- 신뢰도

를 보고 허용된 부분집합만 제공한다.

---

# 13. 자동 조정 조건

연동 자동화를 자동으로 정지하려면 기본적으로 다음 조건을 모두 만족한다.

1. 사용자 허용
2. 저위험 기기
3. 최근 LOCAL 직접 조작 존재
4. No-Go + 높은 신뢰도
5. 조정 가능한 연동 자동화

---

## 초기 자동 조정 대상

- 조명
- 스마트 플러그
- 스위치
- 팬

---

## 초기 자동 조정 제외

- 도어락
- 가스 밸브
- 화재 안전 장치
- 중요 난방
- 생명·안전 관련 장치

---

# 14. Matter Command를 차단하지 않는 원칙

이 원칙은 절대 흔들지 않는다.

예:

```text
Controller A → ON
```

이 Command는 표준 의미대로 처리한다.

Go/No-Go가 하는 일:

```text
현재 ON Command 차단
X
```

대신:

```text
반복 위험 판단
→ 연동된 A 자동화 잠시 정지
→ 다음 ON Command가 생성되지 않도록 함
O
```

본선 Q&A 답변:

> **“No-Go는 현재 Matter 명령의 허용/거부가 아니라, 반복 위험이 높을 때 연동 자동화의 다음 명령 생성을 잠시 멈출지에 대한 판정입니다.”**

---

# 15. Tiny AI 역할 — 본선 기준 정리

기존 제출서에서는 Tiny AI가:

- 반복 가능성
- 에이전트 결정

까지 예측하는 표현이 있었다.

본선 구현에서는 역할을 더 명확히 나눈다.

## Tiny AI의 핵심 출력

```text
p_repeat
confidence
```

또는 이에 준하는:

```text
반복 위험도
불확실성
```

---

## Gate

```text
반복 위험 낮음
→ Go

반복 위험 높음
+ confidence 높음
+ Safety 조건 만족
→ No-Go

그 외
→ Hold
```

---

## Small LLM

```text
Hold만 처리
```

즉:

> **Tiny AI = 미래 반복 위험 예측**
>
> **Small LLM = 애매한 정책 판단**

으로 나눈다.

에이전트 결정 일치율은 보조 실험으로 측정할 수 있지만,
Tiny AI의 핵심 실행 역할로 두지 않는다.

---

# 16. 왜 LLM을 모든 경우에 쓰지 않는가

Go/No-Go의 목표는 LLM 사용량을 늘리는 것이 아니다.

오히려:

```text
명확한 상호작용
→ Rule / Tiny AI에서 종료

애매한 상호작용
→ LLM
```

으로 호출을 줄이는 것이다.

본선에서 질문:

> “UNKNOWN 몇 건 때문에 LLM을 왜 쓰나요?”

답:

> **“맞습니다. 모든 건에 LLM을 쓰지 않는 것이 저희 구조의 목적입니다. Hold처럼 기기 정보만으로 확정하기 어려운 상황에서만 추가 판단을 맡깁니다.”**

---

# 17. LLM이 반드시 필요하다고 주장하지 않는다

제출한 실험 철학을 유지한다.

```text
Rule only
vs
Rule + Structured Context + LLM
```

비교 후:

```text
LLM을 쓴 쪽이 실제 이득 없음
```

이면:

> **이 범위에서는 LLM이 필요하지 않았다고 결론낼 수 있다.**

이건 실패가 아니라 실험 결과다.

---

# 18. 로그 스키마 기준

상태 변화만 기록하면 안 된다.

예:

```text
현재 상태 = ON
A → ON Command
```

이면 상태는:

```text
ON → ON
```

이라 변화가 없지만,
A가 ON 의도를 보냈다는 사실은 중요하다.

따라서 최소 로그:

```text
timestamp
source_class
source_token
fabric_context
auth_mode
command_kind
resolved_target
pre_state
post_state
result
delta_t
```

---

## source_class 예

```text
CASE
LOCAL
GROUP
```

---

## command_kind 예

```text
ON
OFF
TOGGLE
```

---

# 19. P0 Kill Test — Source Attribution

본선 개발의 첫 번째 기술 관문.

```text
A → B → A
```

Command를 반복 전송하고,
기기 로그에서 실제 Source가:

```text
A
B
A
```

로 나오는지 확인한다.

제출 기준 시험:

```text
30회 반복

출처 오분류 = 0
기록 누락 = 0
```

이 시험이 성공하기 전에는
Tiny AI 개발을 우선하지 않는다.

---

# 20. P0가 실패하면

가능한 원인:

1. ESP-Matter 상위 Callback에서 Source 정보가 노출되지 않음
2. 더 낮은 connectedhomeip 계층 Hook 필요
3. Groupcast 사용
4. Controller 구성 문제

대응:

```text
상위 callback
↓ 실패
connectedhomeip lower-layer hook
↓ 실패
Source-aware 범위 축소 / architecture 재검토
```

절대 가짜 Source label을 붙여 데모하지 않는다.

---

# 21. 하드웨어 기준선

---

## 21.1 Raspberry Pi 5

역할:

- Matter Controller A
- Matter Controller B
- Automation A
- Automation B
- Local Coordinator
- Small LLM
- Safety Gate
- Dashboard
- Dataset Recorder
- 평가 프로그램

---

## 21.2 ESP32-S3

초기 MVP 역할:

- Matter-over-Wi-Fi On/Off Endpoint
- Source Logger
- 물리 버튼
- LED
- Interaction Trace

---

## 21.3 nRF54LM20-DK

본선 목표:

- Tiny AI inference
- Axon NPU 활용
- 반복 위험 예측

Thread 통합이 늦으면:

```text
ESP32-S3
= 실제 Matter Endpoint

nRF54LM20-DK
= Tiny AI
```

로 분리 시연한다.

---

# 22. Thread / Border Router 기준

현재 기본 MVP:

```text
Matter-over-Wi-Fi
```

이므로 Thread Border Router는 필수 아님.

만약 nRF54를 Matter-over-Thread Endpoint로 만들면:

```text
Thread Border Router
```

가 필요하다.

중요:

```text
Thread Border Router
≠ Matter Bridge
```

### Border Router
Thread와 다른 IP 네트워크 연결.

### Matter Bridge
Zigbee 등 비-Matter 기기의 기능을 Matter 데이터 모델로 표현.

시간이 부족하면 Thread보다 Wi-Fi Matter를 우선한다.

---

# 23. Matter 1.6의 위치

Matter 1.6은 우리 제품의 필수 Dependency가 아니다.

사용:

- 최신 시장 방향
- 다중 관리자·운영 신뢰성 배경
- 향후 확장성

미사용:

- Joint Fabric 필수 구현
- Thermostat Suggestions 필수 사용

본선 설명:

> **“MVP는 기존 Multi-Admin과 On/Off를 사용하고, Matter 1.6의 공동관리·운영 신뢰성 강화 흐름과 연결됩니다.”**

---

# 24. 소프트웨어 아키텍처

```text
Controller A / Fabric A
            │
Controller B / Fabric B
            │
LOCAL Input │
            ▼
┌─────────────────────────────┐
│ Matter Device               │
│                             │
│ Standard Matter Processing  │
│                             │
│ Interaction Trace           │
│ - Source                    │
│ - Command                   │
│ - State                     │
│ - Timing                    │
│ - LOCAL                     │
│                             │
│ Tiny AI                     │
│ - p_repeat                  │
│ - confidence                │
└─────────────┬───────────────┘
              │
      ┌───────┼────────┐
      │       │        │
     Go    No-Go      Hold
      │       │        │
      │       │        ▼
      │       │   Structured Context
      │       │        ↓
      │       │   Small LLM
      │       │        ↓
      └───────┴──→ Safety Gate
                     ↓
                Coordinator
                     ↓
        연동 자동화 Pause / 알림
```

---

# 25. 개발 우선순위

AI부터 만들지 않는다.

## P0
ESP32-S3 Matter On/Off

## P1
Controller A/B Multi-Admin

## P2
A/B/LOCAL Source Logging

**가장 큰 Kill Test**

## P3
Command + State + Timing 로그

## P4
A/B 정상 자동화로 실제 반복 재현

## P5
Rule Gate

## P6
Dataset 자동 수집

## P7
Rule / Markov / Logistic baseline

## P8
Tiny AI

## P9
Go/No-Go/Hold Gate

## P10
Small LLM 비교

## P11
nRF54LM20-DK 적용

## P12
Demo 안정화

---

# 26. A/B/C/D/E 비교 실험

본선에서 가장 중요한 실험.

---

## 조건 A — Raw Interaction → LLM

```text
Raw interaction log
→ Small LLM
→ action
```

---

## 조건 B — 단순 요약 → LLM

```text
Raw log
→ text summary
→ Small LLM
```

---

## 조건 C — Rule Only

```text
Rule
→ action
```

---

## 조건 D — Go/No-Go 구조

```text
Rule/Tiny AI 선별
→ Structured Context
→ Hold만 Same LLM
```

---

## 조건 E — Tiny AI Only

```text
Tiny AI
→ Go / No-Go / Hold 또는 대응 decision
```

---

# 27. 반드시 같은 조건에서 비교

조건마다 다음을 같게 맞춘다.

- 같은 시나리오
- 같은 명령 순서
- 같은 시간 간격 분포
- 같은 LLM
- 같은 Raspberry Pi
- 같은 반복 횟수
- 같은 평가 기준

그래야 Go/No-Go의 효과를 분리해서 볼 수 있다.

---

# 28. 평가 지표

## 판단 품질

- 올바른 결정률
- 반복 Episode Recall
- False Pause Rate
- 최근 LOCAL 입력과 반대되는 잘못된 행동
- 존재하지 않는 기기/행동 생성
- Hold에서 선택지 일치율

---

## 조기성

- Early-warning Lead Time

---

## 효율

- LLM 호출 수
- 호출 감소율
- 입력 Token 수
- 처리 Latency
- CPU 사용률
- NPU 사용률
- 전력
- 네트워크 전달량

---

# 29. Dataset 원칙

외부 공개 Dataset을 그대로 학습 데이터로 쓰는 것이 핵심이 아니다.

우리 테스트베드에서 직접:

```text
Hidden Context
→ A/B automation policy
→ real Matter commands
→ endpoint trace
```

를 생성한다.

모델은 Hidden Rule을 직접 보지 않는다.

---

## Hard Negative 필수

다음 사례를 반드시 포함한다.

1. 한 번 반전 후 안정
2. 서로 다른 Source지만 같은 Target
3. 같은 Source의 반복 Toggle
4. 긴 시간 간격
5. LOCAL 뒤 한 번 반대 후 안정
6. A/B/C 다중 Source지만 반복 없음
7. Context가 중간에 변경되어 안정

이게 없으면 모델이 단순 alternation detector가 된다.

---

# 30. 본선 데모 기준

60~90초 안에 끝나는 것을 목표.

---

## 시연 1 — Go

```text
LOCAL OFF
→ A ON
→ 이후 안정
→ Go
→ 개입 없음
→ LLM 호출 없음
```

---

## 시연 2 — No-Go

```text
LOCAL OFF
→ A ON
→ B OFF
→ 반복 위험 HIGH
→ No-Go
→ A 연동 자동화 Pause
→ LED OFF 안정
```

---

## 시연 3 — Hold

```text
LOCAL OFF
→ A ON
→ 긴 시간 후 B OFF
→ confidence 낮음
→ Hold
→ Structured Context + 허용 선택지
→ Small LLM
→ 대기/알림 등 선택
```

---

# 31. 데모 UI

한 화면에 다음만 보여도 충분하다.

- 현재 조명 상태
- 최근 LOCAL 입력
- 최근 Interaction Timeline
- Source A/B
- 반복 위험
- Confidence
- Go/No-Go/Hold
- LLM 호출 여부
- 최종 Action
- 처리 결과

개발자 상세 로그는 별도 탭.

---

# 32. 사업화 기준선

소비자에게 새 박스를 파는 제품으로 잡지 않는다.

1차 고객:

> **로컬 AI 홈 에이전트와 Matter 기기를 함께 운영하는 홈 플랫폼 사업자**

예:

- 공동주택 AI 홈
- 건설사 홈 플랫폼
- 통신사 홈 게이트웨이
- 가전사 스마트홈 허브
- Matter Device / Platform OEM

---

## 제품 형태

### Device-side Module

- Interaction Trace
- Tiny AI
- Risk Output

### Home-side Module

- Safety Gate
- Structured Context
- LLM Relay
- Automation Coordination
- Notification

---

## 32.1 상용 Matter 제품 출시 절차 참고

상용 Matter 제품 출시에서는 제품과 적용 범위에 따라 대략 다음 절차가 필요할 수 있다.

```text
ATL 시험
→ CSA 승인 / Certification Declaration
→ DAC 발급 및 제품 주입
→ DCL 등록
→ 제품 출시
```

이 절차는 사업화와 본선 Q&A를 위한 참고이며,
본선 Prototype의 필수 구현 범위가 아니다.

- 본선 Prototype은 상용 인증 완료 제품을 만드는 것이 목표가 아니다.
- VID/PID/DAC/DCL 구축을 이번 MVP 개발 항목으로 넣지 않는다.
- 상용화를 추진할 때 제품 유형, 인증 범위, 제조·주입 체계를 별도로 검토한다.

---

# 33. 제품 가치

플랫폼 사업자 관점:

```text
불필요한 LLM 호출 감소
+
지연 감소
+
오판 감소 가능성
+
설명 가능한 행동
+
기존 Matter 기기/Agent 구조와 결합
```

단:

> 실제 절감률·정확도 향상은 반드시 본선 측정치로 제시.

문헌 수치를 우리 성능으로 말하지 않는다.

---

# 34. 교육자료 반영 후 수정된 포인트

이번 9/29 교육 이후 다음을 공식 기준으로 수정한다.

---

## 수정 1

기존:
```text
Event 선별
```

수정:
```text
Interaction 선별
```

이유:
Matter Event는 정식 데이터 모델 개념.

---

## 수정 2

기존 오해 가능 표현:
```text
스마트홈은 연결/자동화,
지능형 홈은 판단
```

수정:
```text
스마트홈도 판단한다.
지능형 홈은 예측·불확실성·동적 판단 수준이 확장된다.
```

---

## 수정 3

기존:
```text
모든 Raw Sensor Event → LLM
```

수정:
```text
Agent 판단 후보 Interaction
→ 기기에서 먼저 선별
→ 필요한 것만 LLM
```

---

## 수정 4

기존 데모 위험:
```text
A OFF이면 ON
B ON이면 OFF
```

수정:
```text
A = 재실+어두움 조건
B = 수면 조건
```

각 자동화는 단독으로 정상.

---

## 수정 5

기존:
```text
Tiny AI가 반복도 예측하고 Agent 행동도 예측
```

본선 기본:
```text
Tiny AI = 반복 위험 + confidence
LLM = Hold 정책 판단
```

---

## 수정 6

Multi-Admin과 Joint Fabric을 분리.

```text
MVP = Multi-Admin
Matter 1.6 배경 = Joint Fabric 등 공동관리 방향
```

---

## 수정 7

Matter 제품증명과 runtime Source Attribution을 분리.

```text
DAC
= 제품 증명

NOC / CASE
= Fabric 운영 Node identity와 Secure Session 맥락

Go/No-Go Source Attribution
= Fabric context + authenticated CASE peer identity
```

단, NOC/CASE identity는 Automation Routine identity가 아니다.

---

## 수정 8

상용 Matter 인증 절차와 본선 MVP를 분리.

```text
ATL / CSA / DAC 주입 / DCL
= 상용화 참고

본선 MVP
≠ 상용 인증 완료 제품 개발
```

---

# 35. 본선에서 절대 하면 안 되는 표현

- “Matter Event를 전부 AI가 처리한다.”
- “스마트홈에는 판단이 없다.”
- “Matter는 충돌 문제를 해결하지 못한다.”
- “Matter 1.6 Joint Fabric을 우리가 구현했다.”
  실제 구현하지 않았다면 금지.
- “Controller A와 B는 실제 Google/SmartThings 플랫폼이다.”
  실제로 그렇지 않다면 금지.
- “FabricIndex 하나만 보면 Controller를 구분한다.”
- “DAC를 보면 어떤 Controller가 Command를 보냈는지 알 수 있다.”
- “NOC/CASE identity를 보면 어떤 Automation Routine이 실행됐는지 알 수 있다.”
- “기기에서 어떤 Routine이 명령을 보냈는지 안다.”
- “No-Go면 Matter Command를 차단한다.”
- “AI가 사용자의 진짜 의도를 이해한다.”
- “모든 외부 자동화를 정지한다.”
- “문헌에서 줄었다고 우리도 같은 비율로 줄어든다.”
- “Tiny CNN이 Rule보다 반드시 낫다.”
- “nRF54에서 Matter 1.6이 당연히 다 된다.”
- “모든 Matter 기기에 SDK 설치 없이 바로 적용된다.”

---

# 36. 권장 표현

## Source

> **인증된 Matter Controller 수준의 명령 출처**

---

## LOCAL

> **최근 LOCAL 직접 조작은 사용자의 진짜 의도가 아니라, 단기 조정에 활용 가능한 가장 명시적인 우선 신호**

---

## AI

> **단발성 변화와 지속 반복 가능성을 조기에 구분**

---

## Matter 1.6

> **다중 생태계 공동관리와 운영 신뢰성을 강화하는 최신 방향**

---

## 제품

> **기존 홈 에이전트를 대체하지 않고, 그 앞단에서 판단 부담을 줄이는 Edge Decision Relay**

---

# 37. 팀 Q&A 기준 답변

## Q1. 왜 기기에서 먼저 판단하나요?

> 기기는 실제 Matter Command, 상태 변화, Source, Timing을 가장 가까운 위치에서 관측합니다. 플랫폼 내부 Rule을 모두 알지 못해도 실제 Interaction은 볼 수 있기 때문에 앞단 선별 위치로 적합합니다.

---

## Q2. 왜 LLM이 필요한가요?

> 모든 경우에 필요하다고 가정하지 않습니다. Go와 No-Go는 기기·규칙에서 처리하고, 기기 정보만으로 확정하기 어려운 Hold에서만 제한된 선택지를 판단하게 합니다. 본선에서는 Rule Only와 직접 비교합니다.

---

## Q3. 왜 Tiny AI가 필요한가요?

> 이미 여러 번 반복된 뒤에는 Rule도 탐지할 수 있습니다. Tiny AI의 역할은 짧은 Interaction만 보고 실제 반복으로 이어질 가능성을 더 일찍 구분하고 False Pause를 줄이는 것입니다.

---

## Q4. No-Go면 Command를 막나요?

> 아닙니다. 현재 Matter Command는 표준대로 처리합니다. No-Go는 반복 위험이 높은 경우 연동 자동화의 다음 Command 생성을 잠시 중지하는 판단입니다.

---

## Q5. 외부 Google/Apple 자동화도 멈출 수 있나요?

> Matter만으로 임의 정지할 수 없습니다. 직접 연동된 자동화는 조정하고, 외부 제어기는 Source와 상황을 사용자에게 알리는 범위로 제한합니다.

---

## Q6. 이건 그냥 잘못 만든 자동화 아닌가요?

> 데모의 A와 B는 각각 자기 Context에서는 정상적인 자동화입니다. 문제는 서로 다른 Controller가 다른 Context와 Rule로 같은 Matter 기기를 제어할 때 상대 Rule을 모른 채 생기는 상호작용입니다.

---

## Q7. Matter 1.6 기능인가요?

> Go/No-Go 자체는 Matter 1.6 표준 기능이 아닙니다. MVP는 기존 Multi-Admin과 On/Off 위에서 구현하며, Matter 1.6의 공동관리·운영 신뢰성 강화 흐름과 연결됩니다.

---

## Q8. DAC로 Controller Source를 알 수 있나요?

> 아닙니다. DAC는 제조 단계의 제품 증명에 사용됩니다. Go/No-Go의 runtime Source Attribution은 Fabric context와 authenticated CASE peer identity를 사용합니다.

---

## Q9. 상용 Matter 인증까지 구현하나요?

> 아닙니다. ATL 시험, CSA 승인, DAC 주입, DCL 등록은 상용화 단계의 참고 절차입니다. 본선 MVP는 Source-aware Matter Interaction과 Go/No-Go/Hold 구조의 검증이 목표입니다.

---

# 38. 본선 성공 기준

## 최소 성공

```text
실제 Matter Endpoint
+
두 Controller / Multi-Admin
+
A/B/LOCAL Source 구분
+
실제 Interaction Trace
+
Go/No-Go/Hold
+
연동 자동화 조정
+
LED 상태 안정화
```

---

## 경쟁력 있는 성공

위 최소 성공
+
Tiny AI가 Rule보다 의미 있는 조기 예측 또는 False Pause 감소
+
Hold에서 LLM의 추가 가치 검증
+
nRF54LM20-DK 실제 inference
+
A/B/C/D/E 비교 결과
```

---

# 39. 남은 핵심 리스크

## R1. Source Hook
ESP-Matter/connectedhomeip에서 원하는 Source metadata를 실제 앱 경로로 안정적으로 가져오는가.

**최우선.**

---

## R2. AI > Baseline
Tiny AI가 Rule/Markov/Logistic보다 의미 있는가.

---

## R3. LLM 추가 가치
Rule Only보다 Hold+LLM이 나은가.

---

## R4. 시간
10/15 본선까지 nRF54 통합까지 가능한가.

---

## R5. 외부 플랫폼
실제 상용 Controller 통합 없이 RPi 두 Controller만 사용할 경우 “플랫폼”이라고 과장하지 않기.

---

# 40. 팀 공통 용어 사전

| 팀 표준 용어 | 의미 | 피해야 할 표현 |
|---|---|---|
| Matter Interaction | 명령·상태·출처·시간을 포함한 제어 상호작용 | 모든 것을 Event라 부르기 |
| Controller A | 재실 ON 방향, 연동 가능 | A/B 뒤집기 |
| Controller B | 수면 OFF 방향, 외부/비연동 | A/B 뒤집기 |
| LOCAL | 물리 직접 조작 | 사용자 진짜 의도 |
| Go | 반복 위험 낮음 | 무조건 정상 |
| No-Go | 반복 위험 높음 + 조정 조건 만족 | 현재 Command 거부 |
| Hold | 불확실하여 추가 판단 필요 | 오류 |
| Tiny AI | 반복 위험·불확실성 예측 | 자유 Agent |
| Small LLM | Hold의 제한된 행동 선택 | 전체 스마트홈 자유 제어 |
| Multi-Admin | 여러 Fabric이 같은 기기 공유 | Joint Fabric과 혼용 |
| Joint Fabric | 여러 관리자가 한 Fabric 공동 운영 | 현재 MVP |
| Source Attribution | 인증된 Matter 주체 수준 추적 | Routine 식별 |
| DAC | 제조 단계의 Matter 제품 증명 | runtime Controller Source |
| NOC | Fabric 참여를 위한 Node 운영 자격증명 | Automation Routine 식별 |
| CASE | 인증된 Matter Node 사이의 Secure Session | 내부 Routine 식별 |
| Coordinator | 연동 자동화 조정 및 알림 | Matter 명령 차단기 |

---

# 41. 팀이 지금 바로 해야 할 것

## 1순위
ESP32-S3 또는 실제 타깃에서 Source Attribution 경로 확인.

## 2순위
Multi-Admin A/B Controller 구성.

## 3순위
Command + State + Timing Logger.

## 4순위
정상적인 A/B Context Automation 구현.

## 5순위
Rule 기반 Go/No-Go/Hold 전체 Pipeline.

## 6순위
Dataset 수집.

## 7순위
Baseline 비교.

## 8순위
Tiny AI.

## 9순위
Small LLM.

## 10순위
nRF54 + Demo 안정화.

---

# 42. 최종 프로젝트 메시지

기술자용:

> **Go/No-Go는 Matter Endpoint의 CASE source-aware Interaction Trace를 이용해 반복 위험을 Edge에서 예측하고, 명확한 상호작용은 로컬에서 처리하며 불확실한 Hold만 구조화해 Local Small LLM으로 승격하는 계층형 AI@Home 의사결정 구조다.**

비기술 심사위원용:

> **집 안에서 일어나는 모든 변화를 AI에게 다 물어보지 않고, Matter 기기가 먼저 판단해 확실한 건 바로 처리하고 애매한 상황만 홈 에이전트에게 묻는 시스템입니다.**

사용자용:

> **스마트홈이 스스로 먼저 걸러서 판단하고, 정말 애매할 때만 AI에게 물어보게 합니다.**

---

# 43. Source of Truth 체크리스트

앞으로 문서·코드·발표를 만들 때 아래를 확인한다.

- [ ] 서비스명은 Go/No-Go인가?
- [ ] A=재실 ON, B=수면 OFF인가?
- [ ] Matter Event 대신 Interaction을 썼는가?
- [ ] 현재 Command를 차단한다고 쓰지 않았는가?
- [ ] Multi-Admin과 Joint Fabric을 구분했는가?
- [ ] Tiny AI와 LLM 역할이 겹치지 않는가?
- [ ] LOCAL을 진짜 사용자 의도라고 단정하지 않았는가?
- [ ] 외부 Controller를 강제로 Pause한다고 쓰지 않았는가?
- [ ] Rule Only baseline을 포함했는가?
- [ ] 문헌 수치를 우리 성능처럼 쓰지 않았는가?
- [ ] 상용 플랫폼을 실제로 안 붙였으면 플랫폼이라고 과장하지 않았는가?
- [ ] P0 Source Hook 검증이 최우선인가?
- [ ] DAC를 runtime Controller Source로 설명하지 않았는가?
- [ ] NOC/CASE identity와 Automation Routine identity를 구분했는가?
- [ ] CASE-unicast와 Groupcast를 구분했는가?
- [ ] 상용 인증 절차를 본선 MVP 구현 범위로 넣지 않았는가?
- [ ] Command와 State를 별도 기록하는가?
- [ ] 저위험 기기만 자동 조정하는가?
- [ ] 본선 시연이 60~90초 안에 재현되는가?

---

# 44. 기준 자료

이 문서는 다음을 바탕으로 정리한다.

1. **본선 진출에 사용한 Go/No-Go 실제 제출 제안서**
2. **Matter 기본 개념 및 동작원리 — 이두원**
3. **Matter 1.6 개념 및 사례 — 이두원**
4. **Matter 1.6.1 Core / Application Cluster 자료**
5. **본선 합격팀 공식 일정 안내**
6. **Matter 제품증명 및 보안 교육자료**
7. **본선 개발 중 직접 얻는 측정 결과**

새로운 외부 자료는 위 기준을 뒤집는 근거가 아니라,
추가 검증·보완 자료로 사용한다.

---

# 45. 팀 합의용 최종 요약

```text
Go/No-Go
=
Matter 기기에서
Source + Command + State + Timing을 본다

↓
Tiny AI/Rule이
반복 위험과 확실성을 본다

↓
Go
→ 그냥 진행

No-Go
→ 현재 Command는 정상 처리
→ 연동 자동화의 다음 Command를 잠시 멈춤

Hold
→ 구조화 근거 + 안전한 선택지
→ Local Small LLM

↓
사용자는 결과만 확인
```

> **우리의 핵심은 “LLM으로 스마트홈을 다 판단시키는 것”이 아니라, Matter 기기와 Edge AI가 홈 에이전트의 판단 부담을 줄이고 필요한 판단만 올리는 구조를 실제로 검증하는 것이다.**
