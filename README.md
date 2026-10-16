# Go/No-Go

> Matter 기기의 제어 상호작용을 먼저 살펴 명확한 경우는 로컬에서 처리하고, 애매한 Hold만 Local Small LLM에 전달하는 AI@Home 의사결정 중계 시스템

**지능형 홈(AI@Home) Matter AX Sprint 2026 · Living Assist · 2026-10-15 본선 시연 종료**

저장소: [jinsan02/gonogo-aihome](https://github.com/jinsan02/gonogo-aihome) · Private · 정리 기준일 2026-10-16

## 무엇을 해결하나요?

서로 다른 Controller/Fabric이 같은 조명을 각자의 정상적인 조건으로 제어하면 `LOCAL OFF → A ON → B OFF → A ON…`처럼 반복될 수 있습니다. Go/No-Go는 실제 **Matter Interaction**을 **Source + Command + State + Timing**으로 기록해 반복 위험을 판단합니다.

| 판정 | 의미 | 처리 |
|---|---|---|
| Go | 반복 위험이 낮음 | 계속 진행·기록, LLM 호출 없음 |
| Hold | 기록만으로 확정하기 어려움 | 구조화 근거와 Safety Gate가 허용한 선택지만 Local Small LLM에 전달 |
| No-Go | 반복 위험이 높고 안전 조건 충족 | 현재 Matter Command는 정상 처리, 연동 A의 다음 Command 생성만 잠시 정지 |

**A는 재실 자동화·ON 방향·연동/정지 가능**, **B는 수면 자동화·OFF 방향·외부 또는 비연동**입니다. 사용자 물리 버튼 OFF는 **LOCAL**입니다.

## 구현된 시스템

| 파트 | 구성 | 역할 |
|---|---|---|
| ESP | ESP32-S3 전구·FSR406 압력·BH1750 조도 | 전구 Matter 명령 처리·LOCAL·Trace, 센서값 MQTT 전송 |
| RPi5 | Raspberry Pi 5 8 GB, 네이티브 OS | 독립 A/B Controller, 자동화, SQLite 기록, Rule/Safety Gate, Hold LLM, 관리자 화면 |
| Nordic | nRF54LM20B DK, USB VCOM, Axon NPU | 최근 Interaction 특징 68개로 반복 위험과 confidence 반환 |

전구 제어는 **Matter**, ESP→Pi Trace·압력·조도는 **MQTT**, Pi↔Nordic은 **USB VCOM**입니다. 최종 정책은 Pi가 결정합니다. 재실은 시연에서 true로 고정했고 센서 조건은 자동화 입력에만 사용합니다.

- Tiny AI: MLP `68 → 8(ReLU) → 1`, 561 parameters, int8 2,576 bytes. 반복 위험과 confidence를 제공하며 직접 조명을 제어하지 않습니다.
- Small LLM: **LFM2.5-1.2B-Instruct, GGUF Q4_K_M**, 로컬 llama.cpp/llama-server. 본선 Hold 선택지는 `ignore / wait / notify`입니다.
- A 정지: 현재 구현은 Rule No-Go + Safety Gate가 먼저 결정하고 Nordic 결과는 별도 근거로 기록합니다. Tiny AI가 Rule보다 낫다는 실측 비교는 아직 없습니다.
- 관리자: Pi `/operator`의 실시간 상태·시연 시간 안내·인증된 운영 조작.
- 심사관: [gonogo-judge.vercel.app](https://gonogo-judge.vercel.app/) 읽기 전용 화면. Pi → 노트북 릴레이 → HTTPS → Vercel API/Redis 경로입니다. 실제 최신 상태를 보려면 Pi·터널·릴레이가 실행 중이어야 합니다.

[실제 시스템 설명](docs/architecture/demo-system-presentation-guide-ko.md) · [데이터 스키마](docs/rpi5/normalized-schema.md) · [모니터링 배포 설명](deploy/vercel-judge/README.md)

## 완료와 검증 결과

| 항목 | 확인한 결과 |
|---|---|
| Source Attribution P0 | A→B→A ×30, CASE **90/90**, 출처 오분류·기록 누락 **0**, LOCAL **10/10** |
| GROUP·재전송 | GROUP **5/5** 별도 분류, 재전송 **2/2** 및 지연 Trace의 live 판정 격리 |
| Pi↔Nordic | Axon 요청 **20/20**, 보드 추론 **118 μs**, USB 왕복 중앙값 **10.5 ms** |
| 10/13 실물 통합 | **1회**: Go 2/Hold 1/No-Go 2, Hold LLM wait **1회·1.284초**, 첫 A↔B 간격 **39.121초**, 최종 OFF |
| 10/15 현장 망 | ESP 3대 이전, Fabric 2개 유지, 새 boot seq 1~11 연속, A/B CASE·LOCAL·세 판정 확인 |
| 본선 | 10/15 시연 종료(사용자 확인). 현장 전체 시간·추가 반복 횟수는 별도 수치 기록 없음 |

근거: [실험 원장](experiments/registry.csv), [10/15 현장 점검](https://github.com/jinsan02/gonogo-aihome/issues/15#issuecomment-6183057732), [종료 정리](docs/project-closeout-2026-10-16.md).

P0는 USB mirror 대신 팀 합의한 장치 카운터와 Pi 수신을 대조했습니다. 합성 test **84.65%**는 실제 집 정확도가 아니며, PC↔Nordic **947/947**은 점수 일치입니다. [모델 카드](docs/experiments/nrf54-handoff68-n5-draft-v2-model-card.md)에 범위를 기록했습니다.

미검증 항목은 **[후속 검증 #28](https://github.com/jinsan02/gonogo-aihome/issues/28)**에서 추적합니다. 전체 시연 2분·3회 연속, 최종 백업/복원, Nordic 전원 직후 RESET 의존, 실물 구독 경로, Tiny AI 대 baseline 및 Hold LLM 추가 가치 평가가 남아 있습니다. 실패·압력 조사 회차도 원장에 보존했습니다.

## 기술·안전 기준

현재 Source of Truth는 [PROJECT_BASELINE.md v1.1](docs/PROJECT_BASELINE.md)입니다.

- MVP는 **Multi-Admin / Multiple Fabrics**입니다. **Joint Fabric**은 Matter 1.6 배경이며 구현 대상이 아닙니다.
- **Source Attribution**은 Fabric context + authenticated CASE Peer Node ID입니다. DAC·MQTT 계정·IP/MAC으로 Controller 출처를 대신하지 않습니다.
- Controller identity와 내부 Automation Routine identity를 동일시하지 않습니다. Groupcast는 CASE-unicast와 별도 처리합니다.
- No-Go는 현재 Matter Command를 차단하지 않습니다. 연동 A의 다음 Command 생성만 정지하며 B는 정지시키지 않습니다.
- LLM은 Hold에서 허용된 선택지만 고릅니다. 심박·호흡 애니메이션은 합성 시각화이며 실제 측정·제어·AI 입력이 아닙니다.
- 자동 조정은 조명·플러그·스위치·팬 등 저위험 기기로 제한합니다. 도어락·가스·화재 안전·중요 난방은 자동 조정하지 않습니다.

## 저장소 구조

```text
firmware/esp32_s3/    Part 1 펌웨어 소스·SDK pin·로컬 비밀 설정 예시
firmware/nrf54lm20_dk/ Part 3 경계·설명 (실제 모델/보드 바이너리는 별도 보관)
rpi5/                Part 2 실행 조립·관리자 화면·명시적 mock
src/matter/          Matter 어댑터·Controller·센서·자동화
src/trace/           원본 수신·품질·Source·SQLite 기록
src/gate/            Rule 판정·Safety Gate
src/model/           특징 68개·Nordic 추론 계약
src/agent/           Hold 전용 Local Small LLM
src/train/           오프라인 학습 경계
src/eval/            평가 경계
src/utils/           도메인 중립 도구
configs/             스키마·안전 정책·Pi 설정 예시
deploy/              Pi 서비스·MQTT·udev / Vercel 심사관 화면
scripts/rpi5/        설치·점검·실험 도구·심사관 릴레이
docs/                기준선·계약·설계·대본·Q&A·종료 기록
experiments/         실험 원장·계획 (원본 데이터/모델은 Git 밖)
tests/ tools/        계약 검사·표준 라이브러리 테스트
```

## 로컬 확인과 재현

작업 루트는 `C:\gonogo-aihome`입니다. Python 3.11 이상을 사용하며 기준 인터프리터는 `C:\gonogo-aihome\.conda\python.exe`입니다. 없으면 검사 스크립트가 기존 `python`을 사용합니다. 검사 과정에서 환경 생성·패키지 설치를 하지 않습니다.

```powershell
Set-Location C:\gonogo-aihome
.\scripts\check.ps1
```

노트북 모의 실행: `python -m rpi5.app.simulate`. 모의 화면: `python -m rpi5.app.serve --mock`. **모의 Source·고정 AI·스크립트 LLM 응답은 실물 성능 근거가 아닙니다.** 실제 Pi는 설치별 설정·자격증명·모델 파일·장치를 별도로 준비하고 [실물 점검 안내](docs/rpi5/pi-bringup.md)를 따릅니다.

## 문서와 협업

- [본선 종료 정리](docs/project-closeout-2026-10-16.md) → [다음 세션 인계](docs/rpi5/session-handoff.md) → [전체 문서 안내](docs/README.md)
- [ESP↔Pi 적용 계약](docs/handoff/pi5-esp32-contract.md) · [Pi↔Nordic USB 계약](docs/handoff/pi5-nrf54-contract.md)
- [발표 대본](docs/team/presentation-script-5slides-2026-10-13.md) · [통합 시연 대본](docs/team/demo-script-unified-2026-10-13.md) · [Q&A 1·2·3차](docs/team/GoNoGo_본선_QA_통합목차_2026-10-14.md)
- [협업 규칙](CONTRIBUTING.md) · [에이전트 규칙](AGENTS.md) · [Notion 공유 문서](docs/team/notion-share.md)

새 작업은 최신 main에서 짧은 브랜치로 시작하고, A/B/C 분류·검사·PR·CI·리뷰 후 병합합니다. 피벗(C)은 팀 합의가 필요합니다. 본선 이전 로드맵·대본은 당시 기록이며 현재 할 일은 #28을 따릅니다.

완료·대체 종료 브랜치는 `archive/2026-10-16/<기존 브랜치>` 태그로 보존합니다. `codex/demo-link-stability`의 미반영 안정화 작업과 로컬 추가 reset 수정은 별도 보존해 후속 검토합니다.

저장소는 Private를 유지합니다. Wi-Fi/MQTT 비밀번호, 토큰, Fabric credential, 모델 가중치, 생성 데이터셋, OS 이미지·원본 로그는 커밋하지 않습니다. 세 파트 프로그램의 새 Release 자산 발행과 배포 변경은 이번 정리 범위에 포함하지 않았습니다.
