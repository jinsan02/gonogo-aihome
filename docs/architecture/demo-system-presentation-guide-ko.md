# ESP32-S3 · Raspberry Pi 5 · nRF54 시스템 설명

2026-10-16 본선 종료 후 정리. PR #20의 발표 안내를 실제 구현과 원장에 맞춰 갱신했다. 기획·안전 기준은 [기준선 v1.1](../PROJECT_BASELINE.md), 최신 진행 상태는 [종료 정리](../project-closeout-2026-10-16.md)를 따른다.

## 세 파트의 역할

| 파트 | 장치·연결 | 실제 역할 |
|---|---|---|
| Part 1 ESP | 전구·압력·조도 ESP32-S3, Wi-Fi | 전구는 Matter 명령 처리·LOCAL 입력·Interaction Trace 생성, 센서는 MQTT 값 전송 |
| Part 2 RPi5 | Pi 5 8 GB, 네이티브 OS | A/B Controller·자동화, SQLite 기록, 특징 68개 생성, Rule/Safety Gate, Hold LLM, 관리자 화면 |
| Part 3 Nordic | nRF54LM20B DK, Pi USB VCOM | Axon NPU 추론으로 반복 위험과 confidence 반환. 조명·정책 직접 제어 없음 |
| 심사관 화면 | Vercel 정적 HTML/JS + API + Redis | 노트북 릴레이가 보낸 비식별 상태 표시. 제어 권한 없음 |

Pi의 A는 재실(시연에서는 true 고정)+어두움에서 ON, B는 압력으로 수면 조건이 충족되면 OFF를 보낸다. A/B는 독립 Fabric·Controller이나 같은 Pi에 구성한 시험용 자동화다. 상용 플랫폼 두 개를 연동했다는 뜻이 아니다.

## 실제 데이터 흐름

1. 조도·압력 → ESP 센서 → MQTT → 각 자동화 조건.
2. Pi Controller A/B → Matter CASE-unicast → 전구. 물리 버튼 OFF는 LOCAL.
3. 전구 → Source + Command + State + Timing → MQTT → Pi 원본 선저장·품질 평가.
4. Pi 특징 68개 → USB VCOM → Nordic 반복 위험·confidence.
5. Pi Rule Gate와 Safety Gate가 최종 판정·허용 조치를 결정.
6. Hold만 구조화 근거와 허용 선택지를 Local Small LLM에 전달.
7. 관리자 화면은 Pi HTTP/SSE, 심사관 화면은 노트북 릴레이 → HTTPS → Vercel로 표시.

압력·조도는 현재 모두 MQTT다. Matter 조도 Endpoint는 유지하지만 구독 실측은 후속이다. Source는 Fabric context + authenticated CASE Peer Node ID이며 MQTT·IP·MAC은 그 대체물이 아니다. Controller 내부 Routine까지 식별하지 않는다. CASE-unicast와 Groupcast를 분리한다.

## Go → Hold → No-Go 통합 시연

| 순서 | 관측·판정 | 처리 |
|---|---|---|
| LOCAL OFF → A ON | Go | 계속 관찰, LLM 0회 |
| 긴 간격 뒤 압력에 따른 B OFF | Hold | LLM에 구조화 Interaction 근거·허용된 ignore/wait/notify 전달 |
| 뒤따른 짧은 A/B 반전 | No-Go | Rule + Safety Gate가 연동 A의 다음 Command 생성만 60초 정지 |
| 정지 중 | B OFF 이후 OFF 안정 | 이미 도착한 Matter Command는 계속 정상 처리 |

Nordic 점수가 정지 명령을 직접 결정하지 않는다. 현재 Rule No-Go와 Safety Gate가 A 정지를 먼저 처리하고 nRF 추론 결과는 별도 근거로 기록한다. 이 구현에서 Tiny AI가 Rule보다 낫다는 비교 결과는 없다.

LFM은 **LFM2.5-1.2B-Instruct, GGUF Q4_K_M**, llama.cpp의 로컬 llama-server로 실행했다. 시연에서는 Hold의 제한된 선택지만 판단하며 생체 신호·재실·수면 내부 Rule은 LLM 입력이 아니다. No-Go/Go는 LLM을 호출하지 않는다. 심박·호흡 표시는 시연용 합성 애니메이션이며 실제 측정·Nordic 입력·Pi Gate·B 제어에 사용하지 않는다.

## 검증된 기록

- Source P0: CASE A→B→A 30회, 90/90, 출처 오분류·누락 0. LOCAL 10/10.
- GROUP 별도 분류 5/5. 재전송 2/2와 지연 기록의 live 판정 격리 확인.
- P0의 USB mirror 대조는 수행하지 않았다. #15에서 합의한 장치 카운터 전후 대조를 사용했다.
- Pi↔Nordic: USB handshake·골든 특징·Axon 20/20, 보드 118 μs, 왕복 중앙값 10.5 ms.
- 10/13 실물 통합 1회: Go 2/Hold 1/No-Go 2, LLM wait 1회·1.284초, A ON↔첫 B OFF 39.121초, 최종 OFF.
- 10/15 #15: 회의실 망에서 ESP 3대·Fabric 2개 유지, Trace seq 1~11 연속, A/B CASE·LOCAL·세 판정 확인.
- 10/15 본선 시연 종료는 사용자 확인이다. 전체 무대 시간·3회 연속 재현·수상 결과는 기록이 없어 추가 성과로 주장하지 않는다.

## 모델 수치와 한계

Nordic 모델은 MLP 68→8(ReLU)→1, 561 parameters, int8 2,576 bytes, 모델 ID `0x61F42F04`, fw `0x402`다. [모델 카드](../experiments/nrf54-handoff68-n5-draft-v2-model-card.md)에 데이터 분할과 학습 기록이 있다.

합성 test 762행의 int8 정확도 84.65%와 Windows PC↔Nordic 점수 947/947 일치는 서로 다른 지표다. 실제 집 정확도나 Pi에서의 947개 전수 재검증으로 해석하지 않는다. confidence 역시 보정된 정답 확률이 아니다.

미해결: 전원 직후 Nordic RESET 의존, 장치별 실물 구독 시험, OS 이미지/원본 로그 백업 확인, Tiny AI 대 baseline 및 Hold LLM 추가 가치 비교. 이번 정리에서 하드웨어 재실행이나 학습은 하지 않았다.

## 발표·재현 자료

당시 구성은 발표 3분·통합 시연 2분·Q&A 약 3분·정리 2분이다. 실제 명령에는 약 3.6~4.0초가 걸린 기록이 있으며, 초기 1.5초는 자동화 대기 설정과 구분한다. 35~45초의 첫 반전 간격 목표와 전체 2분 목표도 실측 기록과 구분한다.

- [발표 대본](../team/presentation-script-5slides-2026-10-13.md)
- [시연 대본](../team/demo-script-unified-2026-10-13.md)
- [Q&A 통합 목차](../team/GoNoGo_본선_QA_통합목차_2026-10-14.md)
- [실험 원장](../../experiments/registry.csv)
- [ESP 계약](../handoff/pi5-esp32-contract.md), [Nordic 계약](../handoff/pi5-nrf54-contract.md)
