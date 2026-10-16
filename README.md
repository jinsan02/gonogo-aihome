# Go/No-Go

> Matter 기기의 제어 상호작용을 기록하고, 명확한 경우는 로컬에서 처리합니다. 판단이 애매한 Hold만 Local Small LLM에 전달하는 AI@Home 의사결정 중계 시스템입니다.

**지능형 홈(AI@Home) Matter AX Sprint 2026 · Living Assist · 2026-10-15 본선 시연 종료**

**우수상(한국AI스마트홈산업협회장상) 수상 확정 — 2026-10-16 결과 확인 · 2026-11-03 시상식 예정.** [수상 기록·확인 범위](docs/project-closeout-2026-10-16.md#수상-추가-확인)

[jinsan02/gonogo-aihome](https://github.com/jinsan02/gonogo-aihome) · Private · README 정리 2026-10-16

[실물 연결](#구현된-세-파트) · [검증 결과](#검증된-범위와-남은-일) · [판정 경계](#판정과-실행-권한) · [실행·재현](#로컬-확인과-실물-재현) · [문서 안내](docs/README.md)

## 문제와 판단 범위

각자 정상인 여러 자동화가 같은 조명을 반대로 제어하면 `LOCAL OFF → A ON → B OFF → A ON…`처럼 반복될 수 있습니다. Go/No-Go는 실제 **Matter Interaction**을 **Source + Command + State + Timing**으로 기록해 반복 위험과 개입 가능성을 판단합니다.

| 판정 | 의미 | 처리 |
|---|---|---|
| Go | 반복 위험이 낮게 판정됨 | 계속 관찰·기록, LLM 호출 없음 |
| Hold | 기기 기록만으로 확정하기 어려움 | 구조화 근거와 Safety Gate가 허용한 선택지만 Local Small LLM에 전달 |
| No-Go | 반복 위험이 높게 판정되고 안전 조건 충족 | 현재 Matter Command는 정상 처리, 연동 A의 다음 Command 생성만 잠시 정지 |

**A = 재실 자동화·ON·연동/정지 가능**, **B = 수면 자동화·OFF·외부 또는 비연동**, **LOCAL = 사용자 물리 버튼 OFF**입니다. 본선에서 재실은 true로 고정했고 센서값은 자동화 조건으로 사용했습니다.

## 구현된 세 파트

![Matter 제어·MQTT 기록·USB 추론의 세 경로. A/B Controller는 Pi에서 실행하고 Nordic 결과는 별도 기록한다.](docs/architecture/readme/system-flow.svg)

Matter는 전구 제어, MQTT는 Trace·센서 수신, USB VCOM은 Nordic 추론 연결입니다. 이 연결도의 A/B Controller와 허브는 같은 Pi에서 실행합니다. **판정 결과가 현재 Matter Command를 차단하는 구조가 아닙니다.**

<details>
<summary><b>세 파트 구성 · 모델 · 정책 설정</b></summary>

| 파트 | 구성 | 실제 역할·설명 |
|---|---|---|
| ESP | ESP32-S3 전구·FSR406 압력·BH1750 조도 | 전구 Matter 처리·LOCAL·Source Trace, 센서값 MQTT. [펌웨어](firmware/esp32_s3/README.md) |
| RPi5 | Raspberry Pi 5 8 GB, 네이티브 Python·systemd | 독립 A/B Controller·자동화·기록·특징·Gate·Hold LLM·관리자 화면. [Pi 실행](rpi5/README.md) |
| Nordic | nRF54LM20B DK, USB VCOM, Axon NPU | 특징 68개로 반복 위험·confidence 반환. [보드 범위](firmware/nrf54lm20_dk/README.md) |

전구 제어는 **Matter**, ESP→Pi Trace·압력·조도는 **MQTT**, Pi↔Nordic은 **USB VCOM**입니다. Nordic 빌드 프로젝트·모델 바이너리는 이 저장소에 포함하지 않습니다.

현재 Pi는 Trace 원본을 먼저 저장한 뒤 품질·출처 후보·Rule/Safety를 평가합니다. **A pause는 Rule + Safety Gate가 먼저 결정하고 Nordic 추론값은 별도 근거로 기록합니다.** 모델이 조명이나 pause를 직접 제어하지 않습니다.

- Tiny AI: MLP `68 → 8(ReLU) → 1`, 561 parameters, int8 2,576 bytes. [특징·추론 계약](src/model/README.md)
- Small LLM: **LFM2.5-1.2B-Instruct, GGUF Q4_K_M**, 로컬 llama.cpp llama-server. 본선 Hold 선택지는 `ignore / wait / notify`. [LLM 경계](src/agent/README.md)
- 정책: Rule 반전 간격 5/120초, 최근 LOCAL 120초, A pause 기본 60초. Nordic confidence는 현재 정책의 독립적인 정답 확률/정지 문턱값이 아닙니다. [Gate 구현](src/gate/README.md)

</details>

## 관측 화면

<details>
<summary><b>관리자·심사관 화면과 실제 Pi 연결 조건</b></summary>

| 화면 | 접속·전송 | 역할 |
|---|---|---|
| 관리자 | Pi `/operator`, 노트북 SSH 터널 | 실시간 상태·초 단위 시연 큐·토큰으로 보호된 운영 조작. [설명](rpi5/dashboard/README.md) |
| 심사관 | [gonogo-judge.vercel.app](https://gonogo-judge.vercel.app/) | 읽기 전용 판정·근거·타임라인. 노트북 릴레이 → HTTPS → Vercel API/Redis. [설명](deploy/vercel-judge/README.md) |

사이트 배포와 실제 Pi 연결은 별개입니다. live 표시에는 Pi 허브·터널·릴레이·인터넷이 필요합니다. 심사관은 Pi와 같은 LAN에 있을 필요가 없지만 릴레이 노트북은 Pi와 인터넷에 모두 접근해야 합니다.

현재 main 릴레이의 SSE 읽기는 재접속하지만 publish 실패 자동 복구·원본 신선도 보강은 미반영 안정화 브랜치에 있습니다. 발행 시각이 최신인 것만으로 Pi 데이터까지 최신이라고 보장하지 않습니다. 운영 토큰과 릴레이 토큰은 서로 다르며 QR·브라우저 코드·Git에 넣지 않습니다.

</details>

## 검증된 범위와 남은 일

| 항목 | 확인한 기록 |
|---|---|
| Source Attribution P0 | A→B→A ×30, CASE **90/90**, 출처 오분류·기록 누락 **0**, LOCAL **10/10** |
| GROUP·재전송 | GROUP **5/5** 별도 분류, 재전송 **2/2** 및 지연 Trace의 live 판정 격리 |
| Pi↔Nordic | Axon 요청 **20/20**, 보드 추론 **118 μs**, USB 왕복 중앙값 **10.5 ms** |
| 10/13 실물 통합 | **1회**: Go 2/Hold 1/No-Go 2, Hold LLM wait **1회·1.284초**, 첫 A↔B 간격 **39.121초**, 최종 OFF |
| 10/15 현장 망 | ESP 3대 이전·Fabric 2개 유지, 새 boot seq 1~11 연속, A/B CASE·LOCAL·세 판정 확인 |
| 본선 | 10/15 시연 종료(사용자 확인). 전체 무대 시간·추가 성공 횟수는 별도 수치 기록 없음 |

근거는 [실험 원장](experiments/registry.csv), [10/15 현장 점검](https://github.com/jinsan02/gonogo-aihome/issues/15#issuecomment-6183057732), [본선 종료 정리](docs/project-closeout-2026-10-16.md)에 있습니다. 정식 P0는 USB mirror 대신 팀 합의한 장치 카운터와 Pi 수신을 대조했습니다.

합성 test **84.65%**는 실제 집 정확도가 아니며 PC↔Nordic **947/947**은 점수 일치입니다. [모델 카드](docs/experiments/nrf54-handoff68-n5-draft-v2-model-card.md)에 한계를 기록했습니다.

전체 시연 2분·3회 연속, 최종 백업/복원, Nordic 전원 직후 RESET 의존, 실물 구독 경로, Tiny AI 대 baseline·Hold LLM 추가 가치 평가는 **[후속 이슈 #28](https://github.com/jinsan02/gonogo-aihome/issues/28)**에서 추적합니다. 실패·압력 조사 회차를 포함한 원장은 그대로 보존합니다.

## 판정과 실행 권한

![유효한 Interaction을 Rule로 판정한다. No-Go는 Safety Gate 허용 시 A의 다음 명령 생성만 정지하며 Hold만 제한된 LLM 선택지로 보낸다.](docs/architecture/readme/decision-boundary.svg)

**현재 Matter Command는 정상 처리하고 B는 정지시키지 않습니다.** 지연 Trace는 이 판정에서 제외합니다. 본선 Hold 선택지는 `ignore / wait / notify`입니다. Tiny AI는 반복 위험·confidence를 기록하며, 실제 A 정지는 Rule + Safety Gate가 결정합니다.

<details>
<summary><b>트러블슈팅: 통신 복구 뒤 지연 Trace가 새 제어를 만들지 않게 하기</b></summary>

문제: 통신 복구 뒤 도착한 과거 기록이 현재의 새 Interaction처럼 판정될 수 있습니다.

조치: 원본·수신·순번은 보존하되 `delayed_delivery` 기록은 현재 Rule 판정에서 제외합니다. 이 기록으로 Hold LLM이나 A 정지를 새로 시작하지 않습니다.

![지연 Trace를 수신한 Pi가 원본을 SQLite에 보존한 뒤 현재 판단에서 격리하는 순서](docs/architecture/readme/replay-isolation.svg)

확인: 실물 재전송 **2/2**를 보존하면서 현재 판정과 격리한 기록이 있습니다. 새로 수행한 시험이나 모든 재접속 상황의 보장은 아닙니다. [실험 원장](experiments/registry.csv) · [Pi Hub](rpi5/app/README.md) · [그림 원본·근거](docs/architecture/readme/README.md)

</details>

## 디렉토리별 작업 안내

<details>
<summary><b>구현 파일·설정·검사로 찾아가는 디렉토리 지도</b></summary>

하위 README 42개를 실제 코드·설정·테스트와 대조한 뒤 이 문서를 요약했습니다. 각 폴더의 세부 구현과 관련 검사는 아래에서 찾아갈 수 있습니다.

| 디렉토리 | 책임·현재 내용 |
|---|---|
| [firmware/](firmware/README.md) | ESP 실제 펌웨어·Nordic 타깃/별도 자산 안내 |
| [rpi5/](rpi5/README.md) | [앱 조립](rpi5/app/README.md)·[관리자 화면](rpi5/dashboard/README.md)·[mock](rpi5/mocks/README.md) |
| [src/matter/](src/matter/README.md) | Controller·센서 조건·독립 자동화 |
| [src/trace/](src/trace/README.md) | 검증·순번·Source 후보·SQLite 원본/파생 기록 |
| [src/gate/](src/gate/README.md) | 결정론적 Rule·Safety Gate |
| [src/model/](src/model/README.md) | 특징 68개·Nordic 프레임/추론 클라이언트 |
| [src/agent/](src/agent/README.md) | Hold 전용 제한된 Local Small LLM |
| [src/train/](src/train/README.md) | 오프라인 라벨·특징 export. 모델 학습 루프 미포함 |
| [src/eval/](src/eval/README.md), [src/utils/](src/utils/README.md) | 비교 평가·공통 도구 경계. 본격 실행기 미구현 |
| [configs/](configs/README.md) | 실행 예시·Trace 최소 계약·현재 SQL 13개 테이블 |
| [deploy/](deploy/README.md) | Pi systemd·MQTT·udev / Vercel 심사관 화면 |
| [scripts/](scripts/README.md), [tools/](tools/README.md) | 검사·설치·점검·보정·P0·집계·릴레이 |
| [tests/](tests/README.md), [experiments/](experiments/README.md) | mock/계약 테스트와 실물·실패 원장 |
| [docs/](docs/README.md) | 기준선·계약·설계·발표/시연 대본·Q&A·인계 |

초기 12개 DB 테이블 설계에 온라인 특징용 `feature_vectors`가 추가돼 현재 SQL은 13개입니다. wire 필드·DB 속성명과 기존 데이터 호환성은 문서 정리만으로 바꾸지 않습니다.

</details>

## 로컬 확인과 실물 재현

<details>
<summary><b>검사 명령 · 모의 실행 · 실물 재현의 조건</b></summary>

작업 루트는 `C:\gonogo-aihome`, Python은 3.11 이상입니다. 기준 인터프리터 `C:\gonogo-aihome\.conda\python.exe`가 없으면 공식 검사 스크립트는 기존 python을 사용합니다.

```powershell
Set-Location C:\gonogo-aihome
.\scripts\check.ps1
```

공식 검사·Git hook·CI는 저장소 계약과 루트 표준 라이브러리 테스트를 실행합니다. CI 대상은 Python 3.11·3.12·3.13이며 장치·모델·패키지 설치를 자동 수행하지 않습니다. 일부 POSIX 전송 테스트는 Windows에서 제외됩니다.

노트북 모의 흐름은 `python -m rpi5.app.simulate`, 모의 화면은 `python -m rpi5.app.serve --mock`으로 확인할 수 있습니다. **모의 Source·고정 AI·스크립트 LLM 답은 실물 성능 근거가 아닙니다.**

실물은 설치별 설정·기기 등록 저장소·실행 파일·모델·비밀 파일을 별도로 준비합니다. [설정 예시](configs/rpi5/README.md)의 subscription/Matter 조도 기본값과 본선의 명령별 chip-tool/Trace 조명 상태/MQTT 조도 경로는 다릅니다. [Pi 배포](deploy/rpi5/README.md)의 /opt 표준 경로와 ~/gonogo 홈 경로도 구분합니다. 소스 복제만으로 본선 장비가 자동 재현되는 것은 아닙니다.

</details>

## 유지할 기준과 다음 작업

Source of Truth는 [PROJECT_BASELINE.md v1.1](docs/PROJECT_BASELINE.md)입니다.

**자동 조정은 저위험 기기에 한정하며 도어락·가스·화재 안전·중요 난방은 자동 조정하지 않습니다.**

<details>
<summary><b>Source·안전 경계 · 협업 · 이전 자료 보존 기준</b></summary>

- MVP는 **Multi-Admin / Multiple Fabrics**. **Joint Fabric**은 Matter 1.6 배경이며 구현 대상이 아닙니다.
- **Source Attribution**은 Fabric context + authenticated CASE Peer Node ID. DAC·MQTT 계정·IP/MAC은 runtime Controller Source를 대신하지 않습니다.
- Controller identity와 내부 Routine identity를 동일시하지 않습니다. Groupcast와 CASE-unicast를 구분합니다.
- No-Go는 현재 Matter Command를 처리하고 연동 A의 다음 Command 생성만 정지합니다. B는 정지시키지 않습니다.
- Hold만 허용된 선택지를 LLM에 전달합니다. 실제 생체 신호 측정 경로는 없으며 심박·호흡 시각화 제안도 제어·AI 입력에 포함하지 않습니다.
- 자동 조정은 조명·플러그·스위치·팬 등 저위험 기기에 한정합니다. 도어락·가스·화재 안전·중요 난방은 자동 조정하지 않습니다.

다음 작업은 [현재 인계](docs/rpi5/session-handoff.md)와 [세 파트 역할](docs/team/parts.md)을 읽고 최신 main의 짧은 브랜치에서 시작합니다. [협업 규칙](CONTRIBUTING.md)에 따라 A/B/C 분류·검사·PR·CI·리뷰를 진행하며 C 피벗은 팀 합의가 필요합니다.

[발표 대본](docs/team/presentation-script-5slides-2026-10-13.md)·[시연 대본](docs/team/demo-script-unified-2026-10-13.md)·[Q&A 1·2·3차](docs/team/GoNoGo_본선_QA_통합목차_2026-10-14.md)는 당시 자료로 보관합니다. 완료 브랜치는 archive 태그로 복구할 수 있고 미반영 연결 안정화 브랜치·stash는 별도 검토 대상으로 보존했습니다.

</details>

비밀번호·운영/릴레이 토큰·Fabric credential·모델·생성 Dataset·OS 이미지·원본 로그는 Git에 넣지 않습니다. 저장소는 Private를 유지하며 이 문서 갱신에서 기기 실행·배포 변경·새 Release 발행은 하지 않았습니다.
