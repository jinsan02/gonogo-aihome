# Go/No-Go 본선 시연 이해 동기화 — 시나리오 v1.1

갱신: 2026-10-08 · Notion 공유용 · 문서 정렬만 수행

> 2026-10-09 후속 정렬: 아래는 10/08 시나리오 검토 기록입니다. 이후 GitHub PR #10과 [Part 3 댓글 동의](https://github.com/jinsan02/gonogo-aihome/pull/10#issuecomment-6073941694)로 Pi↔nRF 계약 내용은 **v1.0 USB 가상 시리얼 Part 2·3 합의**가 됐습니다. 아래의 '기존 v0.1 BLE 제안' 비교는 당시 기록이며 현재 기본 연결안이 아닙니다. 후속 문서 PR과 Pi 바이너리/AI 실물 검증은 남았습니다. 다음 RPi5 구현은 [최신 연동 설명서](../rpi5/integration.md)와 해당 handoff 계약을 먼저 확인합니다.

> 2026-10-11: 10/10 실측 지연을 반영한 초 단위 행동 지시는 [시연 큐시트](demo-cue-sheet-2026-10-11.md)에 있습니다(리허설 미검증).

프로젝트 Source of Truth는 [`PROJECT_BASELINE.md` v1.1](../PROJECT_BASELINE.md)입니다. 이 문서는 10/08 시연 시나리오 v1.1의 변경점과 확인할 항목을 정리합니다. 권장안·미측정값을 합의 완료나 구현 완료로 취급하지 않습니다. 변경 분류는 A(제출안 고도화)이며, 실물 검증 항목은 B(본선 실험 추가)로 관리합니다. 제품 피벗은 없습니다.

## 1. 이번에 맞출 이해

- 공식 배정은 팀당 10분: 발표 3분 / 시연·질의응답 5분 / 정리 2분입니다. 시연은 전환 포함 목표 115초, 상한 120초로 잡고 질의응답 약 3분을 확보합니다.
- 한 Pi에 독립된 Controller A/B와 별도 Fabric A/B를 구성하는 Multi-Admin / Multiple Fabrics 시연안입니다. 실제 서로 다른 상용 플랫폼을 연결했다고 설명하지 않습니다. Joint Fabric은 MVP 밖입니다.
- A는 재실·ON·연동·pause 가능, B는 수면·OFF·비연동입니다. 같은 Pi에서 동작해도 B는 정지 기능에 연결하지 않습니다. 물리 버튼 OFF는 LOCAL입니다.
- Go/No-Go 입력은 `Source + Command + State + Timing`의 Matter Interaction Trace입니다. 조도·압력·고정 재실 값은 자동화 A/B만 사용하며, 판정·모델 입력에 넘기지 않습니다.
- No-Go는 현재 Matter Command를 표준대로 처리한 뒤 A의 **다음 Command 생성**만 잠시 멈춥니다. Go와 No-Go는 LLM을 호출하지 않습니다.
- Hold만 Local Small LLM에 구조화 근거와 허용 선택지를 전달합니다. 이번 시연 권장 subset은 `wait` / `notify` / `ignore`입니다. `pause` 제외는 시연 범위의 제한이며, 기준선의 최대 행동 후보 네 가지를 바꾸는 것이 아닙니다.
- Tiny AI는 반복 위험도와 confidence를 출력합니다. 실제 실행 위치·연결 방식·측정 수치는 아직 V7/V9 확인 대상입니다.

여기서 v1.1은 **시연 문서 버전**입니다. 첨부 문서에는 Matter SDK의 새 버전이나 commit pin이 명시돼 있지 않습니다. SDK 업그레이드 완료로 해석하지 않으며, 기존 handoff의 SDK 버전 정합성 확인 항목은 유지합니다.

## 2. 장비·자동화 구성안

아래는 최신 시나리오의 구성안이며 실물·계약 검증 완료를 뜻하지 않습니다.

| 구성 | 역할과 경로 | 확인할 것 |
|---|---|---|
| ESP32-S3 #1 | Matter 조명, CASE 출처 기록, LOCAL, LED 구동 | 판정 위치는 기존 계약과 충돌: 7절에서 합의 |
| ESP32-S3 #2 + FSR406 | 압력 → MQTT/Wi-Fi → Pi의 B | 눕힘/일으킴 구분, B의 유지형 반복 |
| ESP32-S3 #3 + BH1750 | 조도 → Matter Illuminance/Fabric A → Pi의 A | 센서 Endpoint/Cluster 및 실제 수신 경로 |
| Pi 5 (8GB) | 독립 Controller A/B, 자동화, Safety Gate, Hold LLM, 화면 | A 정지 완료 지연, timeout, 장면 전환 |
| nRF54LM20 DK | 반복 위험도 + confidence | ESP 연결 또는 Pi 경유 BLE: V7 미확정 |
| 전용 2.4GHz 공유기 | ESP Wi-Fi, Pi LAN | 현장 네트워크·전원 안정성 |

재실 센서는 따로 쓰지 않고 `occupancy=true`로 고정합니다. 실제 센서는 조도와 압력입니다. 센서 입력 경로가 다르다는 사실만으로 자동화 독립성이 보장되지는 않으므로, A/B가 서로의 센서·Routine 상태를 참조하지 않는지 구현에서도 확인합니다.

```text
A: occupancy=true AND ambient_dark=true AND Light OFF
   → 1.5초 뒤 조건 재확인 → Matter ON
B: sleep_mode=true AND Light ON
   → 1.5초 뒤 조건 재확인 → Matter OFF
```

둘 다 조건을 계속 감시하는 유지형입니다. B를 눕힘 순간에만 한 번 실행하면 반복 시나리오가 재현되지 않습니다. A pause 기본 60초와 반응 지연 1.5초는 시나리오 권장값으로, 팀 확정 및 실측이 필요합니다.

## 3. 세 장면과 시간

자동화 A/B와 **장면 A/B/C**는 다른 이름 공간입니다. 화면에서는 `장면 A(Go)`, `장면 B(No-Go)`, `장면 C(Hold)`로 구분합니다.

| 장면 | 실제 Interaction 흐름 | 기대 판정·행동 | LLM |
|---|---|---|---|
| 장면 A | LOCAL OFF → A ON → 안정 | Go, 개입 없음 | 0 |
| 장면 B | LOCAL OFF → A ON → B OFF | 위험·confidence·안전 조건 충족 시 No-Go, 다음 A 생성 pause | 0 |
| 장면 C | LOCAL OFF → A ON → 긴 간격 → B OFF → A ON → B OFF | 첫 B OFF에서 Hold, 짧은 반복 확인 후 규칙 No-Go | 목표 1 |

장면 C의 예시 시각은 장면 시작을 0초로 할 때 A ON 1.5초, 첫 B OFF 40초, 다음 A ON 41.5초, 다음 B OFF 43초입니다. A ON → 첫 B OFF의 실제 간격은 약 38.5초입니다. 이후 인접 Command 간격은 약 1.5초이며, 두 B OFF 사이 간격은 약 3초입니다. 단순히 '40초 간격'으로 로그 수치를 바꿔 쓰지 않습니다.

Hold 요청의 응답 제한은 2.5초입니다. 다음 B OFF는 Hold 뒤 약 3초에 오므로, timeout과 자동화는 비동기로 처리해야 합니다. LLM 대기가 Matter 처리나 Rule Gate를 막아서는 안 됩니다.

- 응답 없음/실패: 규칙 기본값 `wait`, 화면에 `시간 초과 → 규칙 기본값: 대기`.
- 응답이 `wait` / `notify` / `ignore` 중 무엇이든 이후 짧은 반복은 규칙이 독립적으로 판정합니다. `ignore`가 이후 반복 검출을 해제하지 않습니다.
- No-Go 후 늦은 답: 기록만 남기고 실행하지 않습니다. timeout·장면 reset 뒤의 오래된 답도 요청/episode를 대조해 적용하지 않도록 계약에 포함할 것을 권장합니다.
- 대본의 `LLM 답: 대기`는 예시입니다. 실제 답이 알림/무시이거나 timeout이면 그대로 보여 줍니다. V5의 답 고정 시험은 라이브 LLM 결과와 구분합니다.
- nRF 응답 제한 150ms는 기존 handoff의 별도 제안입니다. LLM 2.5초와 혼동하거나 이 문서로 확정하지 않습니다.

전체 배분안: 오프닝 12초 → Go 14초 → 전환 3초 → No-Go 18초 → 전환 8초 → Hold 50초 → 마무리 10초 = 115초.

## 4. 장면 초기화와 운영 조작

| 장면 구분 때 비움 | 반드시 유지 |
|---|---|
| 판정용 최근 기록 창, 진행 중 Hold/반복 episode 상태 | 원본 Interaction Trace, 누적 LLM 호출 수, A pause 상태, 자동화 B |

원본 로그에는 `장면 구분(시연 조작)` marker를 추가합니다. 장면별 LLM 호출 수와 누적 수를 따로 표시합니다. 장면 구분은 A pause를 풀지 않습니다.

B → C는 다음 순서로 진행합니다.

1. 발표자가 인형을 일으켜 압력을 해제합니다.
2. 운영자가 A 정지를 해제합니다.
3. 약 1.5초 뒤 실제 A ON과 전구 켜짐을 확인합니다.
4. 그 뒤 장면 구분을 수행하고 `장면 C` 표시를 확인합니다.

A ON 확인 전에 장면을 reset하면 준비 과정의 A ON이 C 입력에 섞입니다. A 정지 해제도 별도 운영 조작이므로 화면·로그에 `A 정지 해제(시연 조작)`로 표시합니다. 시나리오 Q&A의 '장면 구분 하나만 조작'이라는 문구는 이 순서와 맞게 수정해야 합니다.

리허설 3회 연속 115초 이하가 D1 목표입니다. 120초를 넘기는 경우 C의 실제 실행 녹화 재생 전환안을 검토합니다. 판정 시간 기준을 줄이거나 Source를 꾸며 붙이지 않습니다. 녹화는 `녹화 재생 · ×배속 · 녹화 일시`를 표시하고 실시간으로 설명하지 않습니다.

## 5. Part 2 확인 목록 — 내 파트

담당 구분은 기존 [`parts.md`](parts.md)의 Part 2(@jinsan02)를 따릅니다. 아래는 작업 배분 제안이며, 원문이 V1~V9의 개별 담당을 지정했다는 뜻은 아닙니다.

| 원문 번호 | Part 2에서 확인·제출할 근거 | 협업 |
|---|---|---|
| V1 | A/B 별도 Controller/Fabric 설정과 인증 source registry 매핑 | Part 1 |
| V2 | 송신 목록 ↔ 수신 Trace 대조, 오분류·누락 계수. 기준선 Kill Test는 7절대로 유지 | Part 1 |
| V3 | A ON → Go 화면 표시, 10회 중앙값/최댓값. 약 5초 이내 권장 | Part 1·3 |
| V4 | B OFF → No-Go 표시, 10회 중앙값/최댓값 | Part 1·3 |
| V5 | C 첫 긴 간격 Hold → 두 번째 짧은 반복 No-Go 시각. LLM 세 답 각각 고정 시험과 실제 응답 시험을 구분 | Part 1·3 |
| V6 | B OFF → A pause 완료 **1.5초 미만**, 20회 연속 성공, 다음 A ON 생성 없음 | Part 1 |
| V7 | 실제 nRF 결과·Pi fallback을 화면/로그에서 구분, 연결 방식 합의 | Part 3, 경로에 따라 Part 1 |
| V8 | Pi Hold 응답 20회 중앙값/최댓값, 목표 최댓값 2.5초 미만. LLM 중지 시 fallback 표시 확인 | Part 2 |
| V9 | 장면별 5회 `p_repeat`와 `confidence`, 판정 근거와 함께 기록 | Part 3 |
| V10 | 같은 기록으로 원시 기록 LLM / 규칙만 / Hold-only LLM 비교: 호출 수·정확도·잘못된 정지 | **총괄 담당 미정**, Part 2·3 협의 |

V10에서 규칙만보다 이득이 확인되지 않으면 LLM 필요성을 주장하지 않습니다. 이 세 방식 비교는 시연 설명용 subset이며, 기존 `src/eval`의 A/B/C/D/E 평가 설계를 대체하지 않습니다. 모든 결과는 현재 **미측정**입니다.

## 6. 공통 확인 목록

| 번호 | 팀이 정할 사항 | 현재 상태 |
|---|---|---|
| D1 | 115초 목표/120초 상한, 리허설 통과와 녹화 전환 기준 | 권장안, 실측 전 |
| D2 | '같은 Pi의 독립 관리자 A/B·별도 Fabric' 표현 | 최신안 반영, 구현 확인 필요 |
| D3 | 시연 Hold 선택지 3개, timeout `wait`, 정지는 규칙만 | 시연 제한안, 계약 반영 합의 필요 |
| D4 | 장면 reset 범위, 원본/누적/정지 상태 보존 | 권장안, 동작 검증 전 |
| D5 | 발표자·운영자 이름, B→C 전환 순서 | 이름 미정, 리허설 전 |
| D6 | LLM 진행/실패/늦은 답, A pause/해제, 경과 시간 표시 | 화면 구현·검증 필요 |
| D7 | 10/14 동결 전 실제 성공 녹화, 방 모형+화면, 배속 외 편집 없음 | 준비 여부 미확인 |
| D8 | 실물 GPIO, MOSFET, 센서 구분, 전원 부하·부팅 검증 | Part 1 중심, 전원/AI 연결은 공동 |

D8 최신 배선안은 MOSFET GPIO4 / LOCAL 버튼 GPIO5 / 압력 GPIO1 / 조도 SDA GPIO8·SCL GPIO9입니다. 보드별 사용 가능 핀 및 모듈 배선을 검증하기 전 확정하지 않습니다. 허브 부하 10분 동안 재부팅·Brownout 0회, 전체 연결 상태 전원 재인가 5회 정상 부팅, MOSFET 3.3V 신호 구동 여부를 확인합니다. 이 문서는 전원 용량이나 보드 호환성을 검증한 자료가 아닙니다.

## 7. 기준선·기존 계약과 다른 부분 — 구현 전 합의

| 항목 | 최신 시나리오 | 기존 기준/계약 | 정렬 방법 |
|---|---|---|---|
| 판정 위치 | ESP #1이 판정·기록 송신 | handoff v0.1은 Pi `src/gate` 판정 | Part 1·2·3가 Trace/추론/정책/Safety Gate의 실행 위치를 명시해 합의. 현 계약을 자동 변경하지 않음 |
| 조명 GPIO | MOSFET 4, 버튼 5 | ESP 계약 제안은 MOSFET 5, 버튼 4 | Part 1 실물 확인 후 계약·배선·펌웨어를 같은 pin map으로 맞춤. 이번에는 문서 경고만 추가 |
| V2 횟수 | LOCAL/A/B 각 10회, 총 30건 | 기준선은 **A→B→A 30회 반복**, 오분류 0·누락 0 | 기준선 시험을 유지. 매 반복 3 Command이면 총 90 CASE-unicast 건. LOCAL 혼합 30건은 보완 시험으로 분리 |
| nRF 연결 | ESP 직결 또는 Pi 경유 Bluetooth 미정 | nRF 계약 v0.1은 Pi ↔ BLE NUS 제안 | V7에서 실제 연결과 추론 위치를 확인한 뒤 계약 확정 |
| nRF 제거 시험 | 'AI 칩 줄 값이 멈춤' | 기존 제안에는 Pi fallback 존재 | nRF 결과 중단과 fallback 전환을 따로 확인. fallback 값은 nRF 결과로 표시하지 않음 |
| 출처 표기 | Fabric 번호·Node 번호 모두 다름 | 신원은 Fabric context + authenticated CASE Peer Node ID의 조합 | 시연 Node ID를 다르게 정할 수 있지만 Node ID 숫자 차이 자체를 일반적인 식별 조건으로 주장하지 않음 |
| Q&A 조작 설명 | '장면 구분 하나' | 실제 전환에는 A pause 해제도 필요 | 장면 구분과 A 정지 해제 둘 다 운영 조작으로 공개 |

DAC는 Controller Source가 아니며, NOC/CASE runtime identity는 Automation Routine identity가 아닙니다. 인증 identity를 stack이 가진다는 사실과 ESP-Matter application hook에서 안정적으로 얻는다는 사실은 별개입니다. 첫 Kill Test는 그대로 유지하고, Groupcast는 CASE-unicast와 별도 처리합니다. 낮은 위험도의 조명 시연만 다루며 고위험 자동 조정은 추가하지 않습니다.

## 8. 자료 출처와 갱신 범위

- 출처: 사용자 제공 `GoNoGo 본선시연 시나리오 v1.1 2026-10-08.md`, `GoNoGo_본선시연_시나리오_v1.1.md` (Downloads 원본, 2026-10-08).
- 두 원본은 SHA-256이 동일합니다: `96FB7EBED1BEB5209CDEA3699D1E91B6496A6BFAC6CB21CF590D63870DD0DDC9`.
- v1.1의 변경 목록인 멘트 축약, B 안내 화면 전용, Hold 2.5초 제한, 독립 관리자 표현, reset 범위, V/D 표를 이번 동기화의 기준으로 삼았습니다.
- 원본의 미측정/미확정 표기는 그대로 유지합니다. 위 오류 예방 권고와 충돌 정리는 검토 의견이며, 원본의 합의·실험 결과를 대신하지 않습니다.
- 이번 작업은 문서만 변경합니다. 기준선 버전·코드·SDK·패키지·원격 설정은 바꾸지 않습니다. 실제 Matter 실행, 학습, 데이터 생성/다운로드, 모델 다운로드는 하지 않습니다.

다음 개발 세션은 기준선 → 이 문서 → 자기 파트 handoff 순서로 읽고, 7절의 충돌을 먼저 합의한 뒤 구현에 반영합니다.
