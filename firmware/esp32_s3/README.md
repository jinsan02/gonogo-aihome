# ESP32-S3 센서 파트 (Part 1)

2026-10-16 · 담당 @composedly13. 전구·압력·조도 세 노드의 실제 소스이며 PR #14의 firmware 0.2.1이 main에 병합됐습니다. 프로젝트 기준은 [PROJECT_BASELINE.md v1.1](../../docs/PROJECT_BASELINE.md), 실제 적용 경로는 [Pi↔ESP 계약 v1.0](../../docs/handoff/pi5-esp32-contract.md)과 [종료 정리](../../docs/project-closeout-2026-10-16.md)를 따릅니다. 노드는 현재 Matter Command를 처리·기록·전송하고 Go/No-Go/Hold 정책은 Pi가 결정합니다.

본선은 MQTT 조도/압력·Trace, Matter 전구 제어, GPIO4 출력/GPIO5 버튼을 사용했습니다. CASE 90/90·LOCAL 10/10·GROUP 5/5와 현장 Wi-Fi 이전 기록이 있습니다. SDK·로컬 비밀·빌드/flash 준비는 아래 설명을 따르며 이번 문서 갱신에서 장치를 실행하지 않습니다.

| 폴더 | 내용 |
|---|---|
| `bulb/` | 전구 노드(#1). Matter On/Off 전구, 벽 스위치, 명령 출처 기록(Interaction Trace)을 MQTT와 USB로 보냄 |
| `pressure_node/` | 압력 노드(#2). Matter 없는 ESP-IDF 앱. 센서 값을 MQTT로 보냄 |
| `lux_node/` | 조도 노드(#3). Matter 조도 센서(시나리오 기준)이면서, 같은 값을 MQTT로도 보냄(PR #11 S1) |
| `tools/gpio_smoke/` | Matter 없이 전구 노드 배선만 확인하는 GPIO 시험 앱 |

## 고정 환경

| 항목 | 값 |
|---|---|
| 보드 | ESP32-S3-DevKitC-1 호환, ESP32-S3-WROOM-1 N16R8 (플래시 16MB, Octal PSRAM 8MB) |
| ESP-IDF | v5.5.5 |
| esp-matter | release/v1.5, 커밋 `aeefd294b55a` |
| connectedhomeip | `9c2a63634e88` (esp-matter 서브모듈). Pi의 chip-tool도 같은 커밋으로 빌드 |

Windows에서는 WSL2(Ubuntu 24.04) 안에서 빌드합니다. esp-matter는 Windows를 WSL로만 지원합니다.

## 핀 (시나리오 4.2)

| 노드 | 신호 | 핀 | 동작 |
|---|---|---|---|
| 전구 #1 | 전구 구동 | GPIO4 출력 | HIGH = 켜짐 (`GONOGO_BULB_ACTIVE_HIGH`, 기본 y). 부팅 직후 꺼짐 레벨로 초기화 |
| 전구 #1 | 벽 스위치 | GPIO5 입력, 내부 풀업 | 누르면 LOW. 하강 에지 + 50ms 디바운스 |
| 압력 #2 | FSR406 + 10kΩ 분압 | GPIO1 (ADC1 채널 0) | 감쇠 12dB. 누르면 값이 커짐 (0~4095) |
| 조도 #3 | BH1750 SDA / SCL | GPIO8 / GPIO9 | I2C 100kHz. ADDR 연결 안 함 → 주소 `0x23` |

쓰지 않는 핀: GPIO0·3·45·46(부팅 설정), 19·20(USB), 35~37(Octal PSRAM).

## 기기 이름과 MQTT

- `device_id` = `esp32s3-<MAC 뒤 6자리 소문자 hex>`. Pi 쪽 코드가 이 형식만 받습니다.
- MQTT 사용자명은 `device_id`와 같아야 합니다. 브로커가 `gonogo/v1/<사용자명>/…`에만 쓰기를 허용해서, 다르면 오류 없이 메시지가 버려집니다. 비밀번호는 기기별로 Pi 쪽이 발급합니다.
- Client ID `gonogo-<device_id>`, keepalive 15초, 유언(Last Will)은 `status` 토픽에 `{"online":false}`.
- 브로커 주소, MQTT 비밀번호, SNTP 서버(조도 노드는 SNTP 없음)는 각 노드의 `main/secrets.local.h`에 둡니다. 이 파일은 Git이 무시하고, `secrets.local.h.example`만 올라갑니다.

| 토픽 | 보내는 노드 | QoS | 내용 |
|---|---|---|---|
| `gonogo/v1/<device_id>/trace` | 전구 | 1 | 기록 1건마다. 브로커 확인(PUBACK) 전에는 최근 256건을 보관하고, 끊겼다 붙으면 순서대로 다시 보냄 |
| `gonogo/v1/<device_id>/status` | 전구, 압력, 조도 | 1, retain | 10초마다와 접속 직후 |
| `gonogo/v1/<device_id>/pressure` | 압력 | 0 | 200ms마다. `value`(= `avg`), `raw`, `avg`, `seq`, `mono_ms`, `boot_id` |
| `gonogo/v1/<device_id>/lux` | 조도 | 0 | 센서를 읽을 때마다(200ms). `value`(lux, 소수 1자리), `seq`, `mono_ms`, `boot_id` |

`status`에는 공통 필드(`online`, `device_id`, `boot_id`, `uptime_s`, `rssi`, `free_heap`, `fw_version`)에 더해, 보드에 달린 장치의 상태가 들어갑니다(PR #11). 접속 직후의 `status`는 직렬 콘솔에도 `status {json}`으로 한 번 찍힙니다.

| 노드 | 필드 | 의미 |
|---|---|---|
| 전구 | `fabrics`, `last_seq`, `trace_dropped`, `pase_commands`, `source_unresolved` | 계약 5.4, E15 |
| 전구 | `fabric_ids` | 등록된 Fabric의 Compressed Fabric ID 목록(대문자 16자리). 기기의 Fabric 표에서 읽은 값 |
| 전구 | `button_presses` | 부팅 후 벽 스위치 눌림 횟수(디바운스 후). 한 번 누를 때마다 LOCAL 기록이 1건 생김 |
| 전구 | `output_on` | GPIO4 핀에서 되읽은 실제 출력이 켜짐 레벨인지. OnOff 속성 값이 아님 |
| 압력, 조도 | `sensor_ok`, `sensor_errors` | 마지막 센서 읽기의 성공 여부, 부팅 후 읽기 실패 횟수 |

공유기 정보를 읽지 못한 때에는 `rssi`를 0으로 채우지 않고 필드를 뺍니다. `pressure`·`lux` 메시지의 `boot_id`는 같은 부팅의 `status` 값과 같고, 재부팅으로 `seq`가 다시 시작됐음을 알립니다.

센서 읽기에 실패한 회차의 `pressure`·`lux` 메시지는 `value`가 `null`입니다. 직전 값을 다시 보내지 않습니다. 압력 센서 선이 빠진 경우는 ADC가 0을 읽을 뿐 읽기 실패가 아니어서 `sensor_ok`로는 드러나지 않습니다.

## 빌드와 실행

```bash
. ~/esp/esp-idf/export.sh && . ~/esp/esp-matter/export.sh
cd firmware/esp32_s3/bulb
cp main/secrets.local.h.example main/secrets.local.h   # 브로커 주소, MQTT 비밀번호, SNTP 서버를 채움
idf.py -B ~/gonogo-build/bulb build
idf.py -B ~/gonogo-build/bulb -p <PORT> flash monitor
```

업로드와 로그는 보드의 'COM'(CH343) 표기 USB-C를 씁니다. 직렬 콘솔 입력도 이 단자로만 받습니다.

전구 노드는 OnOff 명령과 벽 스위치 누름마다 직렬에 `TRACE {json}` 한 줄을 내고, 같은 JSON을 MQTT로 보냅니다(계약 5.2, 5.1.8). `timestamp`는 항상 UTC 문자열이고, SNTP로 시각을 맞추기 전에는 `time_synced`가 `false`입니다. 이 JSON을 만드는 코드는 PC에서 따로 시험할 수 있습니다.

```bash
cd firmware/esp32_s3/bulb
cc -std=gnu11 -Wall -Wextra -Imain -o /tmp/host_trace_format test/host_trace_format.c main/trace_format.c
/tmp/host_trace_format
```

압력 노드는 esp-matter 없이 ESP-IDF만으로 빌드합니다. Wi-Fi 정보도 `secrets.local.h`에 넣습니다.

```bash
. ~/esp/esp-idf/export.sh
cd firmware/esp32_s3/pressure_node
cp main/secrets.local.h.example main/secrets.local.h   # Wi-Fi, 브로커 주소, MQTT 비밀번호, SNTP 서버를 채움
idf.py -B ~/gonogo-build/pressure_node build
idf.py -B ~/gonogo-build/pressure_node -p <PORT> flash monitor
```

20Hz로 읽고 200ms마다 한 건을 보내며, 직렬에도 `PRESSURE {json}` 한 줄로 냅니다. 누움 판단 문턱값은 넣지 않습니다(Pi가 판단).

## 데이터 모델과 등록값

전구 노드:

- 엔드포인트 1 = On/Off Light (0x0100). 클러스터는 SDK의 `on_off_light`가 만드는 Identify, Groups, OnOff, Scenes Management입니다. Level Control과 Color Control은 없습니다.
- `StartUpOnOff = Off`. 재부팅하면 항상 꺼진 상태로 시작합니다.
- Discriminator `3840`, passcode `20202021`, VID/PID `0xFFF1`/`0x8000` (SDK 시험용 기본값).
- Wi-Fi 정보는 펌웨어에 넣지 않고 Matter 등록 때 받습니다.
- 출처는 관리 영역(Compressed Fabric ID)과 인증된 노드 번호로만 기록합니다. A/B 이름은 붙이지 않습니다.

조도 노드:

- 엔드포인트 1 = Light Sensor (0x0106). 클러스터는 Identify, Illuminance Measurement (0x0400).
- Discriminator `3842` (`main/matter_project_config.h`), passcode `20202021`. Matter 경로를 사용할 때 관리 영역 A 등록을 계획한 노드입니다. 본선 자동화 A는 MQTT lux를 사용했고 조도 Matter 구독 실측은 후속입니다.
- 200ms마다 읽고 `MeasuredValue = round(10000 × log10(lux) + 1)`, 1 lux 미만은 `0`. 직전 갱신값과 100 이상 차이 나거나 0과 0 아닌 값 사이를 넘을 때만 속성을 갱신합니다.
- 센서가 첫 값을 주기 전에는 `MeasuredValue`가 null입니다. 읽기에 실패해도 null로 돌아가고, 다시 읽히면 바로 값을 갱신합니다.
- 같은 측정값을 MQTT `lux`로도 보냅니다. Matter 값은 위 식으로 바꾼 값이고, MQTT `value`는 lux 그대로입니다. 빌드 전에 `main/secrets.local.h`(브로커 주소, MQTT 비밀번호)가 있어야 합니다. Wi-Fi는 Matter 등록 때 받은 것을 씁니다.

## 공장 초기화

BOOT 버튼은 쓰지 않습니다. 직렬 콘솔에서만 합니다.

```text
matter esp factoryreset
```
