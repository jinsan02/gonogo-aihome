# 계약: Raspberry Pi 5 ↔ ESP32-S3

- 버전: **v0.2 (연결 방식 제안, Part 1·2 합의 대기)** · 최초 2026-10-06 / 연결 검토 2026-10-09
- 경계: Part 2 (Pi 5, 허브) ↔ Part 1 (ESP32-S3, Matter 전구)
- 표기: `[기준선]` 이미 정해짐 · `[제안]` 합의 필요 · `[확인]` 실물·SDK 검증 필요
- 연결 결정 근거: [ADR 0003](../decisions/0003-esp32-pi5-transport.md). 다른 프로젝트의 UDP 운영 기록은 손실·상태 감시의 **참고 사례**이며 Go/No-Go 실측값이 아니다.

```text
Pi 5                                             ESP32-S3
 Controller A (Fabric A) ══ ① Matter/CASE ══▶ On/Off Light (EP1) ──▶ 전구 (GPIO5 → MOSFET)
 Controller B (Fabric B) ══ ① Matter/CASE ══▶        ▲
                          ◀═ OnOff 속성 보고 ══      │ LOCAL (GPIO4 버튼)
 Mosquitto      ◀── ② Trace (MQTT QoS 1, Wi-Fi) ── Trace Emitter
 Kill Test 도구 ◀── ② Trace 대조 (USB 시리얼) ───── (같은 내용)
 chrony (NTP)   ──── 시각 기준 ─────────────────▶ SNTP
```

---

## 1. 네트워크와 공통 설정

| # | 항목 | 내용 | 구분 |
|---|---|---|---|
| 1.1 | 네트워크 | 시연 전용 공유기 하나. ESP32는 **2.4GHz**, Pi는 유선. 인터넷 불필요 | [제안] |
| 1.2 | 공유기 설정 | IPv6 켜기, 멀티캐스트(mDNS) 허용, AP(클라이언트) 격리 끄기 | [제안] |
| 1.3 | 주소 | 시연 공유기에서 Pi 주소를 DHCP 예약하거나 검증된 고정 주소로 관리. ESP32는 DHCP. **실측 전 주소를 펌웨어/공개 계약에 고정하지 않음** | [제안] [확인] |
| 1.4 | Wi-Fi 정보 전달 | Matter 등록 과정(BLE)에서 Controller A가 넘겨줍니다. **펌웨어에 SSID를 하드코딩하지 않습니다.** | [제안] |
| 1.5 | MQTT·NTP 주소 | **운영 목적지는 Pi 한 곳**. 펌웨어 설정값(`sdkconfig`의 로컬 전용 파일 또는 NVS)으로 넣고, 비밀번호는 Git에 올리지 않습니다. 노트북 동시 송신/다른 프로젝트 주소는 사용하지 않습니다 | [제안] |
| 1.6 | 시각 | Pi SNTP/chrony 사용 가능 여부는 실물 확인. Trace의 기기 내 순서·간격은 `boot_id`/`seq`/`mono_ms`를 기준으로 하고, UTC 미동기 시 `time_synced=false` 및 Pi 수신 시각을 별도 기록 | [제안] [확인] |

## 2. ① Matter 제어 경로

### 2.1 버전과 기기 정보

| # | 항목 | 내용 | 구분 |
|---|---|---|---|
| 2.1.1 | SDK 버전 맞춤 | ESP32의 esp-matter 릴리스에 들어 있는 connectedhomeip 버전과 **Pi에서 빌드하는 chip-tool의 connectedhomeip 버전을 같은 계열로 고정**합니다. 실제 커밋 값은 Part 1이 정해 이 문서에 적습니다 | [제안] [확인] |
| 2.1.2 | VID / PID | 개발용 테스트 값 `0xFFF1` / `0x8000`. 테스트 인증서를 쓰므로 등록 시 "미인증 기기" 경고가 정상입니다 | [제안] |
| 2.1.3 | Discriminator | 주 보드 `3840`, 예비 보드 `3841`. 두 보드가 동시에 등록 대기 상태여도 섞이지 않게 합니다 | [제안] |
| 2.1.4 | Passcode | 개발 기본값 `20202021`. 등록 QR과 수동 코드는 시리얼 로그로 확인합니다 | [제안] |
| 2.1.5 | 기기 Node ID | Fabric A에서 `0x1001`, Fabric B에서 `0x2001`로 등록합니다 (Pi가 지정) | [제안] |
| 2.1.6 | **Controller Node ID** | chip-tool은 이름이 달라도 Controller Node ID 기본값이 같을 수 있습니다. **A `0xA001`, B `0xB001`로 명시 지정**합니다 (`--commissioner-nodeid`). Fabric이 달라 구분은 되지만, 로그와 Kill Test 판독을 명확히 하기 위해서입니다 | [제안] [확인] |

### 2.2 데이터 모델

| # | 항목 | 내용 | 구분 |
|---|---|---|---|
| 2.2.1 | 엔드포인트 | EP0 Root Node, **EP1 On/Off Light (device type 0x0100)** | [기준선] On/Off · [제안] device type |
| 2.2.2 | 클러스터 | EP1: Identify, Groups, OnOff. Level Control은 넣지 않습니다 | [제안] |
| 2.2.3 | Pi가 보내는 명령 | **On, Off, Toggle만** 보냅니다 | [제안] |
| 2.2.4 | 그 밖의 OnOff 명령 | On/Off Light는 OffWithEffect, OnWithTimedOff 등을 지원해야 합니다. 들어오면 처리하고 Trace는 결과 방향(ON/OFF)으로 기록하며, 원래 명령 이름을 `matter_command`에 남깁니다 | [제안] |
| 2.2.5 | 부팅 상태 | `StartUpOnOff = Off`. 재부팅 후 항상 OFF로 시작해 시연이 재현 가능하게 합니다 | [제안] |
| 2.2.6 | **명령은 항상 처리** | 기기는 어떤 명령도 거부하거나 지연하지 않습니다. No-Go가 나와도 현재 Command는 정상 처리합니다 | [기준선] |

### 2.3 등록 절차 (Multi-Admin)

| 단계 | 담당 | 내용 |
|---|---|---|
| 1 | Part 1 | 보드를 공장 초기화한 뒤 등록 대기 상태로 둡니다. 초기화 방법은 시리얼 콘솔 명령으로 하고, **LOCAL 버튼(GPIO4)과 겹치지 않게** 합니다 |
| 2 | Part 2 | Controller A로 BLE 등록 (`pairing ble-wifi`, Node ID `0x1001`) |
| 3 | Part 2 | A에서 등록 창 열기 (`pairing open-commissioning-window`) |
| 4 | Part 2 | Controller B로 등록 (`--commissioner-name beta`, Node ID `0x2001`) |
| 5 | Part 2 | A와 B 모두 OnOff 속성 구독. 최소 0초, 최대 10초 간격 제안 |
| 6 | Part 2 | **Source Registry**를 기록 (아래 2.4) |

### 2.4 Source Registry (Pi 쪽)

기기는 A/B를 모릅니다. Pi가 등록 직후 아래 대응표를 만들고, Trace의 `source_token`을 A/B로 바꿔 읽습니다. 경로는 `/etc/gonogo/sources.toml`이고 Git에는 예시만 둡니다. `[제안]`

```toml
[sources.A]
label = "Controller A (occupancy, ON, linked)"
fabric_context = "<compressed fabric id, 16 hex>"
controller_node_id = "0x000000000000A001"

[sources.B]
label = "Controller B (sleep, OFF, unlinked)"
fabric_context = "<compressed fabric id, 16 hex>"
controller_node_id = "0x000000000000B001"
```

Fabric Index는 기기 안에서 등록 순서로 붙는 번호라서, 다시 등록하면 바뀔 수 있습니다. 그래서 대응표의 기준은 **Compressed Fabric ID + Controller Node ID**로 합니다. `[제안]`

## 3. Source Attribution (기기 쪽)

| # | 항목 | 내용 | 구분 |
|---|---|---|---|
| 3.1 | 목표 | Fabric context + 인증된 CASE Peer Node ID | [기준선] |
| 3.2 | 획득 방법 | `DataModelCallbacks::PreCommandReceived(path, SubjectDescriptor)`에서 Fabric Index, 보낸 쪽 Node ID(subject), 인증 방식(authMode)을 읽습니다. ESP-Matter가 이미 인스턴스를 등록해 두었는지, 앱이 등록할 수 있는지 확인이 필요합니다 | [제안] [확인] |
| 3.3 | Fabric 식별자 | Fabric Index로 FabricTable에서 Compressed Fabric ID를 찾아 함께 기록합니다 | [제안] [확인] |
| 3.4 | 실패 시 | 상위 callback → connectedhomeip 하위 계층 hook → 범위 축소. **가짜 Source label 금지** | [기준선] |
| 3.5 | Groupcast | authMode가 Group이면 `source_class = GROUP`, subject는 Group ID입니다. CASE로 기록하지 않습니다 | [기준선] 분리 · [제안] 판별 방법 |
| 3.6 | PASE | 등록 중(PASE)에 들어오는 명령은 Trace에 넣지 않고 상태 메시지의 `pase_commands` 카운터만 올립니다. `source_class`에 PASE 값이 없기 때문입니다 | [제안] |

## 4. LOCAL 입력

| # | 항목 | 내용 | 구분 |
|---|---|---|---|
| 4.1 | 의미 | 물리 버튼 OFF = `LOCAL` | [기준선] |
| 4.2 | 하드웨어 | 모멘터리 버튼, GPIO4, 내부 풀업, 눌리면 LOW | [제안] |
| 4.3 | 디바운스 | 50ms. **누르는 순간**(떼는 순간이 아니라) 한 번만 처리합니다 | [제안] |
| 4.4 | 동작 | 토글. 켜져 있으면 OFF, 꺼져 있으면 ON. OnOff 속성을 직접 갱신해 A와 B 구독자 모두에게 보고됩니다 | [제안] |
| 4.5 | **`command_kind` 기록** | 스키마에 `TOGGLE`이 있지만, 기준선 시나리오가 "LOCAL OFF"이므로 **실제 결과 방향(ON/OFF)으로 기록**하고 `local_input = "button_press"`를 덧붙이는 것을 제안합니다. 대안은 `TOGGLE`로 기록하고 방향은 `pre_state`/`post_state`로 판단하는 것입니다 | [제안] 결정 필요 |
| 4.6 | 필드 | `source_token = "local:button0"`, `fabric_context = null`, `auth_mode = "LOCAL"`, `case_peer_node_id = null` | [제안] |
| 4.7 | Trace 위치 | 버튼 처리는 Matter 명령 경로를 거치지 않으므로 `PreCommandReceived`가 호출되지 않습니다. **버튼 처리 코드에서 LOCAL Trace를 직접 만듭니다** | [제안] |

## 5. ② Trace 전송

### 5.1 전송 방식

| # | 항목 | 내용 | 구분 |
|---|---|---|---|
| 5.1.1 | 프로토콜 | Matter 제어와 별도인 **ESP→Pi Trace**는 MQTT 3.1.1, QoS 1. 브로커는 시연 LAN의 Pi(기본 포트 1883, 실제 주소 로컬 설정), 사용자 인증/토픽 ACL, 익명·공개 인터넷 노출 금지. UDP는 주 Trace 경로로 사용하지 않음 | [제안] |
| 5.1.2 | Client ID | `gonogo-<device_id>` | [제안] |
| 5.1.3 | `device_id` | `esp32s3-<MAC 뒤 6자리 소문자 hex>` | [제안] |
| 5.1.4 | Trace 토픽 | `gonogo/v1/<device_id>/trace`, ESP Publish와 Pi Subscribe **모두 QoS 1**, retain 없음 | [제안] |
| 5.1.5 | 상태 토픽 | `gonogo/v1/<device_id>/status`, QoS 1, **retain**. 10초마다 갱신. Last Will로 `{"online": false}` | [제안] |
| 5.1.6 | 설정 토픽 (선택) | `gonogo/v1/<device_id>/config`, Pi → 기기, retain. 예: 출처 표시 LED 색. 판정에 영향을 주는 값은 넣지 않습니다 | [제안] 선택 |
| 5.1.7 | Keepalive | 15초 | [제안] |
| 5.1.8 | USB 대조 출력 | 같은 JSON을 USB 시리얼에 `TRACE ` 접두어를 붙여 한 줄로 출력합니다. Kill Test에서 MQTT 기록과 비교합니다. USB 포트/동시 출력 가능 여부는 Part 1 실물 확인 | [제안] [확인] |

MQTT QoS 1의 PUBACK은 **브로커가 Publish를 받았다는 전송 단계 확인**이지 Pi의 recorder가 영구 저장했다는 확인이 아닙니다. QoS 1은 중복 가능하므로 device/boot/seq 멱등 처리가 필요합니다. 다른 프로젝트의 UDP 패킷·포트·주소·Redis·Docker는 이 계약에 복사하지 않습니다. [OASIS MQTT 3.1.1](https://docs.oasis-open.org/mqtt/mqtt/v3.1.1/mqtt-v3.1.1.html)

### 5.2 메시지 형식

한 메시지에 Trace 하나, UTF-8 JSON 객체 하나입니다. 기존 스키마(`configs/interaction_trace.schema.json`)의 필수 필드는 **그대로 유지**하고, 아래 확장 필드를 추가합니다. 스키마가 추가 필드를 허용하므로 기존 계약은 깨지지 않습니다.

**필수 필드 형식** `[기준선]` 필드 · `[제안]` 형식

| 필드 | 형식 | 예 |
|---|---|---|
| `timestamp` | RFC 3339 UTC, 밀리초 | `"2026-10-08T05:12:33.120Z"` |
| `source_class` | `CASE` / `LOCAL` / `GROUP` | `"CASE"` |
| `source_token` | CASE: `case:<cfid>:<peer node id>` · LOCAL: `local:button0` · GROUP: `group:<cfid>:<group id>` | `"case:3A9F0C21B7D45E10:000000000000A001"` |
| `fabric_context` | Compressed Fabric ID 16자리 hex. LOCAL은 `null` | `"3A9F0C21B7D45E10"` |
| `auth_mode` | `CASE` / `GROUP` / `LOCAL` | `"CASE"` |
| `command_kind` | `ON` / `OFF` / `TOGGLE` (4.5 결정에 따름) | `"ON"` |
| `resolved_target` | `ep<번호>/OnOff` | `"ep1/OnOff"` |
| `pre_state`, `post_state` | boolean | `false`, `true` |
| `result` | `SUCCESS` 또는 `FAILURE:<IM status>` | `"SUCCESS"` |
| `delta_t` | 같은 `resolved_target`의 **직전 Interaction(출처 무관)**부터 지난 초. 기기 단조 시계로 계산. 부팅 후 첫 Interaction은 `0` | `1.502` |

**확장 필드** `[제안]`

| 필드 | 형식 | 용도 |
|---|---|---|
| `schema_version` | `"trace/1"` | 형식 버전 |
| `device_id` | 5.1.3 형식 | 기기 구분 |
| `seq` | 정수, 부팅마다 1부터 증가 | **누락 검출** (Kill Test "누락 0") |
| `boot_id` | 부팅마다 새로 만드는 8자리 hex | 재부팅 구분, 중복 제거 키 `(device_id, boot_id, seq)` |
| `mono_ms` | 부팅 후 경과 ms | 시각 동기화 전에도 순서 보장 |
| `time_synced` | boolean | SNTP 동기화 여부. `false`면 Pi는 수신 시각을 함께 씁니다 |
| `case_peer_node_id` | 16자리 hex 또는 `null` | 기존 스키마의 선택 필드를 형식만 고정 |
| `fabric_index` | 정수 또는 `null` | 디버깅용. Registry 기준으로는 쓰지 않음 |
| `group_id` | 4자리 hex 또는 `null` | GROUP일 때만 |
| `matter_command` | 예: `"On"`, `"OffWithEffect"` | 실제 받은 명령 이름 |
| `local_input` | `"button_press"` 또는 `null` | LOCAL일 때만 |

`p_repeat`, `confidence`, `decision`은 **기기가 채우지 않습니다.** Pi가 Recorder에 저장할 때 붙입니다. 기기 Trace에 A/B 라벨도 넣지 않습니다.

MQTT client 인증·IP·MAC은 **전송 기기 식별/접근 제한**에만 쓰며 인증된 CASE peer의 대체물이 아닙니다. Pi는 등록 근거(Source Registry)와 실제 `fabric_context` + `case_peer_node_id`를 대조하고 불명확한 Source를 A/B로 임의 보정하지 않습니다. 같은 상태를 유지한 Command도 새 Interaction 1건이며, 살아 있다는 표시를 위해 예전 Trace를 다시 생성하지 않습니다.

예시: [`examples/trace-case.json`](examples/trace-case.json), [`examples/trace-local.json`](examples/trace-local.json), [`examples/trace-group.json`](examples/trace-group.json), [`examples/esp32-status.json`](examples/esp32-status.json)

### 5.3 신뢰성

| # | 항목 | 내용 | 구분 |
|---|---|---|---|
| 5.3.1 | 생성 시점 | 속성 적용이 끝나 `post_state`가 정해진 뒤 만듭니다. Trace 생성과 전송은 **별도 태스크**에서 해서 Matter 처리를 늦추지 않습니다 | [제안] |
| 5.3.2 | Interaction 1건 = Trace 1건 | ON 상태에서 ON 명령이 와도 기록합니다. 상태 변화가 없어도 의도는 중요합니다 | [기준선] |
| 5.3.3 | 버퍼 | 최근 256건 링 버퍼 제안. 브로커와 끊기면 재연결 후 순서대로 다시 보냅니다. **PUBACK 전에는 폐기하지 않음**. 재부팅/전원 손실·버퍼 overflow 때는 보장하지 않고 `trace_dropped`/gap으로 드러냄 | [제안] [확인] |
| 5.3.4 | 중복 | QoS 1이라 중복이 올 수 있습니다. Pi가 `(device_id, boot_id, seq)`로 멱등 처리합니다. MQTT DUP 비트만으로 애플리케이션 중복을 판정하지 않음 | [제안] |
| 5.3.5 | 누락 판정 | 같은 `device_id`·`boot_id` 안에서 `seq`가 비면 누락입니다. 버퍼가 넘치면 상태 메시지의 `trace_dropped`를 올립니다. 단순 수신 `last_seen`은 유효한 새 Trace/Source 확인과 다름 | [제안] |
| 5.3.6 | 순서 | Pi는 `(boot_id, seq)` 순서를 기준으로 처리하고, 도착 순서는 참고만 합니다 | [제안] |

### 5.4 상태 메시지 (retain)

`online`, `device_id`, `boot_id`, `uptime_s`, `rssi`, `free_heap`, `fabrics`(등록된 Fabric 수), `last_seq`, `trace_dropped`, `pase_commands`, `fw_version`. 예시는 `examples/esp32-status.json`입니다. Source hook의 가용/오류 상태를 별도 status field 또는 진단 카운터로 추가할지 Part 1이 답합니다. `online=true`만으로 새 CASE Source 관측이 유효하다고 표시하지 않습니다. `[제안]`

## 6. Kill Test 공동 절차

| # | 항목 | 내용 | 구분 |
|---|---|---|---|
| 6.1 | 기준 | A→B→A 30회, 출처 오분류 0, 기록 누락 0, CASE와 Groupcast 구분, LOCAL 독립 기록 | [기준선] |
| 6.2 | 명령 송신 | Pi 스크립트가 A와 B로 명령을 번갈아 보내고, 보낸 Controller, 명령, 시각을 기록합니다. 간격은 2초 | [제안] |
| 6.3 | 판독 | 보낸 순서와 Trace의 `seq` 순서를 맞춰, `source_token`이 Registry의 해당 Controller와 일치하는지 봅니다 | [제안] |
| 6.4 | 대조 | Controller 송신 목록, ESP USB mirror, MQTT 수신/recorder의 `(device_id,boot_id,seq)`와 Source를 비교합니다. 둘 다 누락 0이어야 합니다. USB mirror가 불가능하면 대체 기기 측 원본 대조법을 Part 1·2가 먼저 합의 | [제안] |
| 6.5 | LOCAL | 버튼 10회를 눌러 LOCAL Trace 10건과 상태 변화를 확인합니다 | [제안] |
| 6.6 | Groupcast | 시험용 Group(예: Group ID `0x0101`)을 Fabric A에 설정하고 그룹 명령 5회를 보내 `GROUP`으로 기록되는지 확인합니다. 시연에서는 쓰지 않습니다 | [제안] |
| 6.7 | 결과 보관 | 결과 표는 `experiments/registry.csv`에 등록하고, 원본 로그는 Git 밖(`experiments/runs/`, 무시 경로)에 둡니다 | [기준선] 원장 · [제안] 방식 |

## 7. 예외 상황

| 상황 | 기기 동작 | Pi 동작 |
|---|---|---|
| Wi-Fi 끊김 | Matter 재연결, Trace는 버퍼에 보관 | 상태 토픽의 Last Will로 오프라인 표시 |
| 브로커 다운 | 버퍼에 보관, 넘치면 `trace_dropped` 증가 | 재시작 후 누락 구간 기록 |
| 기기 재부팅 | 새 `boot_id`, `seq` 1부터, 전구 OFF | 새 세션으로 처리, 반복 판단 창을 초기화 |
| 시각 미동기 | `time_synced = false` | 수신 시각을 함께 기록 |
| 명령 폭주 (1초 미만 간격) | 모두 처리하고 모두 기록 | 판단 대상 (Gate) |

## 8. 대시보드에 보낼 정보

시연 모니터링 화면은 Pi가 받은 Trace와 상태 메시지만으로 그립니다. 기기가 따로 보낼 것은 없습니다. `[제안]`

- Trace마다: 시각, 출처(Registry로 A/B/LOCAL 변환), 명령, 전구 상태, `seq` 누락 여부
- 상태 메시지: 온라인 여부, RSSI, `trace_dropped`, `last_seq`

## 9. 각 파트가 만들 mock

| 파트 | mock | 내용 |
|---|---|---|
| Part 2 | `mock_esp32` | 위 형식대로 Trace와 상태 메시지를 MQTT로 발행. A/B 반복과 LOCAL을 흉내 냄 |
| Part 1 | 브로커 확인 | Pi 없이도 PC의 Mosquitto와 `mosquitto_sub`로 메시지 형식을 확인 |

---

## 결정 항목 (v0.2, Part 1·2 회신 요청)

| ID | 결정할 것 | 제안 | 결정자 | 상태 |
|---|---|---|---|---|
| E1 | ② 전송 방식 | MQTT QoS 1 단일 Pi 목적지 + USB 시리얼 대조, UDP 주 경로 미채택 | Part 1·2 | 제안 · [ADR 0003](../decisions/0003-esp32-pi5-transport.md) |
| E2 | 토픽, `device_id`, Client ID 규칙 | 5.1 | Part 1·2 | 제안 |
| E3 | Trace 확장 필드 (`seq`, `boot_id`, `mono_ms` 등) | 5.2 | Part 1·2 | 제안 |
| E4 | `source_token`, `fabric_context` 형식 | Compressed Fabric ID + Peer Node ID | Part 1·2 | 제안 |
| E5 | LOCAL의 `command_kind` | 결과 방향(ON/OFF) + `local_input` | Part 1·2 | 제안 |
| E6 | `delta_t` 정의 | 같은 대상의 직전 Interaction부터, 출처 무관 | Part 1·2 | 제안 |
| E7 | SDK 버전 고정값 | esp-matter와 chip-tool의 connectedhomeip 같은 계열 | Part 1 | 확인 필요 |
| E8 | Controller와 기기 Node ID | A `0xA001`, B `0xB001`, 기기 `0x1001`/`0x2001` | Part 2 | 제안 |
| E9 | Discriminator, 초기화 방법 | 3840/3841, 시리얼 콘솔 | Part 1 | 제안 |
| E10 | `StartUpOnOff` | Off | Part 1 | 제안 |
| E11 | PASE 명령 처리 | Trace 제외, 카운터만 | Part 1·2 | 제안 |
| E12 | Groupcast 시험 방법 | Group `0x0101`, 5회 | Part 1·2 | 제안 |
| E13 | 네트워크 주소 계획 | 공유기 DHCP 예약/검증된 고정 주소, 실측 IP 로컬 설정 | Part 1·2 | 제안 |
| E14 | 스키마 반영 시점 | 합의 후 `configs/interaction_trace.schema.json`에 확장 필드를 선택 필드로 추가 | Part 1·2 | 제안 |
| E15 | status와 Source 신선도 | 단순 online과 유효 CASE Source 분리, hook 오류/overflow 노출 | Part 1·2 | 제안 |

**Part 1이 가장 먼저 확인할 것:** 3.2 (`PreCommandReceived`로 Fabric과 Peer Node ID가 나오는지). 이것이 막히면 Kill Test 전체가 막힙니다.
