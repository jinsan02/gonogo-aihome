# 계약: Raspberry Pi 5 ↔ nRF54LM20B

- 버전: v0.1 (제안) · 2026-10-06
- 경계: Part 2 (Pi 5, 허브) ↔ Part 3 (nRF54LM20B, Tiny AI)
- 표기: `[기준선]` 이미 정해짐 · `[제안]` 합의 필요 · `[확인]` 실물·SDK 검증 필요

```text
Pi 5 (Part 2)                                           nRF54LM20B (Part 3)
 Recorder ─▶ Feature Builder ── ③ INFER_REQ (BLE NUS) ──▶ frame_codec ─▶ Neuton (CPU)
                 │                                                    └▶ LiteRT (Axon NPU)
 Gate ◀──────────┴──────────── ③ INFER_RESP ◀──────────── p_repeat · confidence · infer_us
  └ 150ms 안에 응답이 없으면 Pi fallback 모델 (같은 특징 벡터)
 데이터셋 export (Git 밖) ───────── 학습 ─────────▶ model.h / Neuton 모델 ─▶ 펌웨어
```

---

## 1. 역할 경계

| # | 항목 | 내용 | 구분 |
|---|---|---|---|
| 1.1 | Tiny AI 출력 | `p_repeat`(반복 위험)와 `confidence` | [기준선] |
| 1.2 | 판정 위치 | Go·No-Go·Hold 판정과 기준값은 **Pi(`src/gate`)**에 있습니다. nRF54는 숫자만 돌려줍니다 | [기준선] 판정 분리 · [제안] 위치 |
| 1.3 | 특징 계산 위치 | **Pi가 계산**하고 nRF54는 받은 벡터로 추론만 합니다. CPU 모델, NPU 모델, Pi fallback이 같은 입력을 받아야 비교가 공정하기 때문입니다 | [제안] |
| 1.4 | Matter 여부 | nRF54는 Matter 기기가 아닙니다. Thread 경로는 이번 범위 밖입니다 | [기준선] 분리 시연 허용 · [제안] 범위 |
| 1.5 | AI 전에 할 일 | Source Kill Test 통과 전에는 AI 작업을 우선하지 않습니다. 그 전에는 프로토콜과 mock만 준비합니다 | [기준선] |

## 2. ③ 전송: BLE Nordic UART Service

| # | 항목 | 내용 | 구분 |
|---|---|---|---|
| 2.1 | 역할 | nRF54 = Peripheral (GATT 서버), Pi = Central (`bleak`) | [제안] |
| 2.2 | 서비스 | NUS. Service `6E400001-B5A3-F393-E0A9-E50E24DCCA9E`, RX(Pi → nRF, Write Without Response) `6E400002-…`, TX(nRF → Pi, Notify) `6E400003-…`. NCS `peripheral_uart` 샘플 기반 | [제안] |
| 2.3 | 광고 이름 | `GoNoGo-AI-<BLE 주소 뒤 4자리>`. Pi는 `hub.toml`에 **주소를 고정**해 다른 기기에 붙지 않게 합니다 | [제안] |
| 2.4 | 연결 | 동시 연결 1개. 끊기면 nRF54가 즉시 다시 광고 (간격 100ms) | [제안] |
| 2.5 | 연결 파라미터 | nRF54가 요청: 간격 7.5~15ms, latency 0, supervision timeout 2s | [제안] [확인] |
| 2.6 | MTU | 247 요청 (Data Length 251). **프레임 하나가 알림 하나에 들어가야** 합니다 → 프레임 최대 244바이트 | [제안] [확인] |
| 2.7 | 보안 | 페어링 없음 (시연 한정). 특징 벡터만 오가며 개인정보는 없습니다. 근처의 다른 기기가 먼저 연결할 위험은 2.3의 주소 고정과 2.4의 단일 연결로 낮춥니다 | [제안] |
| 2.8 | 동작 조건 | **디버거를 연결하지 않고 USB 전원만으로** 동작해야 합니다 (DevZone에 반대 사례 보고). 시연 빌드는 RTT 로그를 끕니다 | [제안] [확인] |
| 2.9 | 표시 LED | DK LED1 = 연결됨, LED2 = 추론할 때 깜빡임 | [제안] |

## 3. 프레임 형식

모든 정수는 **리틀엔디언**입니다. `[제안]`

```text
+------+-----+------+--------+--------+-----------+--------+
| 0xA5 | ver | type | req_id |  len   |  payload  | crc16  |
|  1B  | 1B  |  1B  | u16    | u16    |  len B    | u16    |
+------+-----+------+--------+--------+-----------+--------+
ver = 0x01
crc16 = CRC-16/CCITT-FALSE (다항식 0x1021, 초기값 0xFFFF), ver부터 payload 끝까지 계산
최대 길이: 7 + len + 2 ≤ 244  →  len ≤ 235
```

| type | 이름 | 방향 | payload |
|---|---|---|---|
| `0x01` | INFER_REQ | Pi → nRF | `feature_spec u8` · `model_select u8` (0 기본, 1 Neuton, 2 Axon, 3 둘 다) · `n u8` · `features int8[n]` |
| `0x81` | INFER_RESP | nRF → Pi | `status u8` (0 정상) · `count u8` · `count`개의 기록 [`model_id u8` (1 Neuton, 2 Axon) · `p_repeat u8` · `confidence u8` · `reserved u8` · `infer_us u32`] |
| `0x02` | PING | Pi → nRF | 없음 |
| `0x82` | STATUS | nRF → Pi | `proto u8` · `feature_spec u8` · `n_features u8` · `models u8` (bit0 Neuton, bit1 Axon) · `uptime_s u32` · `infer_count u32` · `error_count u16` |
| `0x03` | GET_INFO | Pi → nRF | 없음 |
| `0x83` | INFO | nRF → Pi | `fw_build u32` · `neuton_model_id u32` · `axon_model_id u32` (학습 산출물의 해시 앞 4바이트) |
| `0xEE` | ERROR | nRF → Pi | `code u8` · `detail u8` |

**값 변환:** `p_repeat`와 `confidence`는 0~255 정수이며 실제 값은 `v / 255`입니다.

**ERROR 코드:** `1` CRC 오류 · `2` 지원하지 않는 버전 · `3` 길이 오류 · `4` 알 수 없는 type · `5` `feature_spec` 불일치 · `6` 요청한 모델 없음 · `7` 처리 중(동시 요청)

**예시 (CRC 계산 확인 완료):**

| 내용 | 바이트 |
|---|---|
| PING, req_id 1 | `A5 01 02 01 00 00 00 87 79` |
| STATUS (spec 1, 특징 68개, 두 모델, 가동 3600초, 추론 1200회, 오류 0) | `A5 01 82 01 00 0E 00 01 01 44 03 10 0E 00 00 B0 04 00 00 00 00 F5 DF` |
| INFER_REQ 시험용 (spec `0xFE`, Neuton, 특징 4개 `127 0 64 100`), req_id 42 | `A5 01 01 2A 00 07 00 FE 01 04 7F 00 40 64 35 11` |
| INFER_RESP (Neuton, p_repeat 217 ≈ 0.851, confidence 166 ≈ 0.651, 412µs) | `A5 01 81 2A 00 0A 00 00 01 01 D9 A6 00 9C 01 00 00 E2 B1` |
| ERROR (지원하지 않는 버전, type 0x01) | `A5 01 EE 2A 00 02 00 02 01 A7 74` |

`feature_spec = 0xFE`는 프로토콜 시험 전용입니다. nRF54는 이 값에 대해 고정 응답을 돌려줘도 됩니다.

## 4. 시간과 재시도

| # | 항목 | 내용 | 구분 |
|---|---|---|---|
| 4.1 | 동시 요청 | 한 번에 하나. 응답을 받거나 타임아웃이 나야 다음 요청을 보냅니다 | [제안] |
| 4.2 | Pi 타임아웃 | **150ms**. 넘으면 재시도하지 않고 Pi fallback으로 판단하며 Trace에 `ai_source = "fallback"`을 남깁니다 | [제안] |
| 4.3 | 늦은 응답 | `req_id`가 맞지 않거나 타임아웃 뒤 도착하면 버립니다 | [제안] |
| 4.4 | nRF 처리 시간 | 추론 1회는 20ms 이하를 목표로 합니다 (측정 후 조정) | [제안] [확인] |
| 4.5 | 측정 | nRF는 `infer_us`(추론만), Pi는 왕복 시간 `rtt_ms`를 기록합니다. 둘을 분리해야 NPU 이득과 BLE 지연을 따로 볼 수 있습니다 | [제안] |
| 4.6 | 상태 확인 | Pi는 5초마다 PING. 3번 연속 응답이 없으면 연결을 다시 맺습니다 | [제안] |
| 4.7 | AI 끄기 | `hub.toml`에서 AI 경로를 끄면 Rule만으로 동작합니다. 시연 중 문제가 생기면 이 스위치로 대응합니다 | [제안] |

## 5. 특징 벡터 `feature_spec = 1` (가장 중요)

Part 2와 Part 3가 **같은 정의**를 써야 합니다. Pi의 Feature Builder 구현이 기준이고, 학습 데이터도 이 구현으로 만듭니다. 아래 값은 첫 제안이며 실측 후 `feature_spec = 2`로 바꿀 수 있습니다. `[제안]`

**입력 범위:** 같은 `resolved_target`의 최근 **K = 8**개 Interaction (현재 것 포함, 오래된 것부터). 8개가 안 되면 앞쪽을 0으로 채웁니다.

**Interaction 하나당 8개 (i = 0..7)**

| 번호 | 이름 | 값 (0~1) |
|---|---|---|
| `8i+0` | `is_local` | LOCAL이면 1 |
| `8i+1` | `is_case` | CASE이면 1 |
| `8i+2` | `is_group` | GROUP이면 1 |
| `8i+3` | `same_source_as_prev` | 직전 Interaction과 `source_token`이 같으면 1 |
| `8i+4` | `dir_on` | 결과 방향이 ON이면 1 |
| `8i+5` | `dir_off` | 결과 방향이 OFF이면 1 |
| `8i+6` | `state_changed` | `pre_state ≠ post_state`이면 1 |
| `8i+7` | `log_dt` | `min(1, log2(1 + delta_t) / 6)` |

**창 전체 요약 4개**

| 번호 | 이름 | 값 (0~1) |
|---|---|---|
| 64 | `alternations` | 연속한 CASE Interaction 사이에 출처가 바뀐 횟수 / 7 |
| 65 | `distinct_case_sources` | 창 안 서로 다른 CASE 출처 수 / 4 (최대 1) |
| 66 | `since_last_local` | `min(1, log2(1 + 마지막 LOCAL 이후 초) / 8)`. 창 안에 LOCAL이 없으면 1 |
| 67 | `rate_30s` | 최근 30초 안 Interaction 수 / 16 (최대 1) |

**양자화:** 모든 값 `x ∈ [0, 1]`을 `round(x × 127)`로 int8에 넣습니다. 총 **N = 68**바이트입니다. 모델 입력의 양자화 파라미터는 scale `1/127`, zero point `0`입니다.

**넣지 않는 것:** A/B 라벨, Controller의 내부 Routine, 재실·어두움·수면 같은 숨겨진 자동화 정보. 출처는 "직전과 같은가"와 "몇 개인가"로만 표현해서, 특정 Controller 이름을 외우는 모델이 되지 않게 합니다. `[제안]`

## 6. 출력 의미

| # | 항목 | 내용 | 구분 |
|---|---|---|---|
| 6.1 | `p_repeat` | 현재 Interaction 이후 반복이 이어질 확률 | [기준선] 의미 · [제안] 정의 |
| 6.2 | 학습 라벨 | 현재 Interaction 뒤 **15초 안에 출처가 번갈아 바뀌는 CASE 명령이 2건 이상** 더 오면 1. Recorder 기록으로 `src/train`에서 계산합니다 | [제안] |
| 6.3 | `confidence` | v1은 `|2p − 1|`(결정 경계에서 떨어진 정도)로 정의합니다. 이 정의는 `p_repeat`에서 바로 계산되므로 독립 정보가 아닙니다. v2에서 보정이나 분포 이탈 점수로 바꿀지 결정합니다 | [제안] 결정 필요 |
| 6.4 | Gate 기준값 | Pi 설정 파일에 둡니다. nRF54는 기준값을 모릅니다 | [제안] |

## 7. 모델과 데이터 전달

| # | 항목 | 내용 | 구분 |
|---|---|---|---|
| 7.1 | 데이터셋 export | Pi Recorder → `features_v1.csv`. 열: `boot_id, seq, timestamp, session_id, f00..f67, label`. **Git에 올리지 않고** 팀 공유 드라이브로 전달합니다 | [기준선] 커밋 금지 · [제안] 형식 |
| 7.2 | 데이터 분할 | 행 단위가 아니라 **세션 단위**로 나눕니다. 같은 반복 구간이 학습과 평가에 동시에 들어가면 성능이 부풀려지기 때문입니다 | [제안] |
| 7.3 | Neuton | Edge AI Lab에서 학습하려면 데이터를 웹에 올려야 합니다. **팀 결정이 필요**합니다. 안 쓰면 Neuton은 제외하고 LiteRT만 씁니다 | [제안] 결정 필요 |
| 7.4 | LiteRT (Axon) | PC에서 TensorFlow로 학습 → int8 양자화 → Axon 컴파일러 → `model.h`와 `model_test_vectors.h` | [제안] |
| 7.5 | Axon 제약 | 모든 레이어 8비트 양자화, 노드당 입력 2개 이하, ReLU 계열만 NPU에서 실행 (Sigmoid·Tanh·Softmax는 CPU) | Nordic 자료 |
| 7.6 | 정합성 검사 | 같은 입력에 대해 PC의 TFLite 결과와 nRF54 결과의 `p_repeat` 차이가 **±2/255 이내**인지 확인합니다. 시험 입력은 Part 2가 `examples/`에 골든 벡터로 둡니다 | [제안] |
| 7.7 | 모델 식별 | 학습 산출물 해시를 `model_id`로 펌웨어에 넣고 INFO로 돌려줍니다. Recorder는 매 판정에 `model_id`를 같이 저장합니다 | [제안] |
| 7.8 | 가중치 보관 | 모델 파일은 Git에 올리지 않습니다. 펌웨어에 들어가는 `model.h`를 커밋할지는 크기와 라이선스를 보고 결정합니다 | [기준선] 가중치 커밋 금지 · [제안] 결정 필요 |
| 7.9 | Pi fallback | 같은 특징 벡터를 쓰는 Logistic 모델. 기준 모델 비교에도 씁니다 | [제안] |

## 8. ④ UART 직결 (선택)

| # | 항목 | 내용 | 구분 |
|---|---|---|---|
| 8.1 | 프레임 | 3장과 **같은 프레임**. 0xA5와 길이, CRC로 동기를 다시 맞춥니다 | [제안] |
| 8.2 | 설정 | 115200bps 8N1로 시작 (안정되면 1Mbps 검토), 흐름 제어 없음 | [제안] |
| 8.3 | 전압 | nRF54LM20B GPIO 범위는 1.7~3.6V입니다. DK 입출력 전압을 3.3V로 맞출 수 있는지 확인하고, 안 되면 레벨 시프터를 씁니다 | [확인] |
| 8.4 | 시점 | M4(10/12) 이후 여유가 있을 때만 시도합니다 | [제안] |

## 9. 대시보드에 보낼 정보

시연 모니터링 화면이 각 파트의 상태를 보여 줄 수 있게, Pi는 nRF54에서 다음 값을 모아 대시보드로 넘깁니다. `[제안]`

- 연결 상태, 마지막 PING 응답 시각
- 요청별 `model_id`, `p_repeat`, `confidence`, `infer_us`, `rtt_ms`, `ai_source`(nrf/fallback)
- STATUS의 `infer_count`, `error_count`

## 10. 각 파트가 만들 mock

| 파트 | mock | 내용 |
|---|---|---|
| Part 2 | `mock_nrf54` | PC나 Pi에서 BLE 없이 같은 프레임을 주고받는 가짜 응답기 (고정값 또는 간단한 규칙) |
| Part 3 | 프레임 시험기 | Pi 없이 PC에서 3장의 예시 바이트를 NUS로 보내 응답을 확인하는 스크립트 |

---

## 결정 항목 (M1, 10/07까지)

| ID | 결정할 것 | 제안 | 결정자 | 상태 |
|---|---|---|---|---|
| N1 | ③ 전송 방식 | BLE NUS, 페어링 없음, 주소 고정 | Part 2·3 | 제안 |
| N2 | 프레임 형식과 type 목록 | 3장 | Part 2·3 | 제안 |
| N3 | 타임아웃과 fallback | 150ms, 재시도 없음 | Part 2·3 | 제안 |
| N4 | `feature_spec = 1` 정의 | 5장 (K=8, N=68) | Part 2·3 | 제안 |
| N5 | 학습 라벨 정의 | 15초 안 교대 CASE 명령 2건 이상 | Part 2·3 | 제안 |
| N6 | `confidence` 정의 | v1은 `|2p−1|` | Part 2·3 | 결정 필요 |
| N7 | Edge AI Lab 사용 여부 | 팀 결정 (데이터 외부 업로드) | 팀 | 결정 필요 |
| N8 | `model.h` 커밋 여부 | 크기·라이선스 확인 후 | Part 3 | 결정 필요 |
| N9 | 데이터셋 export 형식과 전달 방법 | CSV, 공유 드라이브 | Part 2·3 | 제안 |
| N10 | 정합성 허용 오차 | ±2/255 | Part 3 | 제안 |
| N11 | 연결 파라미터와 MTU | 7.5~15ms, MTU 247 | Part 3 | 확인 필요 |
| N12 | ④ UART 직결 시도 여부 | M4 이후 선택 | 팀 | 제안 |

**Part 3가 가장 먼저 확인할 것:** 2.8 (DK가 디버거 없이 NUS로 동작하는지)와 2.6 (MTU 247에서 프레임 하나가 알림 하나에 들어가는지).
