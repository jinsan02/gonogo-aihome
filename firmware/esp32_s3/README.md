# ESP32-S3 센서 파트 (Part 1)

전구 노드는 Matter-over-Wi-Fi On/Off 전구입니다. 벽 스위치(LOCAL)와 명령 출처 기록(Interaction Trace)은 단계별로 붙입니다.

| 폴더 | 내용 |
|---|---|
| `bulb/` | 전구 노드(#1) 펌웨어. esp-matter `examples/light`에서 시작 |
| `pressure_node/` | 압력 노드(#2) 펌웨어. Matter 없는 ESP-IDF 앱. 센서 값을 MQTT로 보냄 |
| `lux_node/` | 조도 노드(#3) 펌웨어. Matter 조도 센서. 전구 노드와 같은 방법으로 빌드 |
| `tools/gpio_smoke/` | Matter 없이 전구 노드 배선만 확인하는 GPIO 시험 앱 |

## 고정 환경

| 항목 | 값 |
|---|---|
| 보드 | ESP32-S3-DevKitC-1 호환, ESP32-S3-WROOM-1 N16R8 (플래시 16MB, Octal PSRAM 8MB) |
| ESP-IDF | v5.5.5 |
| esp-matter | release/v1.5, 커밋 `aeefd294b55a` |
| connectedhomeip | `9c2a63634e88` (esp-matter 서브모듈). Pi의 chip-tool도 같은 커밋으로 빌드 |

Windows에서는 WSL2(Ubuntu 24.04) 안에서 빌드합니다. esp-matter는 Windows를 WSL로만 지원합니다.

## 핀 (공통 계약 A.5)

| 노드 | 신호 | 핀 | 동작 |
|---|---|---|---|
| 전구 #1 | 전구 구동 | GPIO4 출력 | HIGH = 켜짐 (`GONOGO_BULB_ACTIVE_HIGH`, 기본 y). 부팅 직후 꺼짐 레벨로 초기화 |
| 전구 #1 | 벽 스위치 | GPIO5 입력, 내부 풀업 | 누르면 LOW. 하강 에지 + 50ms 디바운스 |
| 전구 #1 | nRF54 UART | GPIO17 TX / GPIO18 RX | 예약. 다른 용도로 쓰지 않음 |
| 압력 #2 | FSR406 + 10kΩ 분압 | GPIO1 (ADC1 채널 0) | 감쇠 12dB. 누르면 값이 커짐 (0~4095) |
| 조도 #3 | BH1750 SDA / SCL | GPIO8 / GPIO9 | I2C 100kHz. ADDR 연결 안 함 → 주소 `0x23` |

쓰지 않는 핀: GPIO0·3·45·46(부팅 설정), 19·20(USB), 35~37(Octal PSRAM).

## 빌드와 실행

```bash
. ~/esp/esp-idf/export.sh && . ~/esp/esp-matter/export.sh
cd firmware/esp32_s3/bulb
idf.py -B ~/gonogo-build/bulb build
idf.py -B ~/gonogo-build/bulb -p <PORT> flash monitor
```

업로드와 로그는 보드의 'COM'(CH343) 표기 USB-C를 씁니다. 직렬 콘솔 입력도 이 단자로만 받습니다.

전구 노드는 OnOff 명령과 벽 스위치 누름마다 직렬에 `TRACE {json}` 한 줄을 냅니다(공통 계약 A.7.1). 이 JSON을 만드는 코드는 PC에서 따로 시험할 수 있습니다.

```bash
cd firmware/esp32_s3/bulb
cc -std=c11 -Wall -Wextra -Imain -o /tmp/host_trace_format test/host_trace_format.c main/trace_format.c
/tmp/host_trace_format
```

압력 노드는 esp-matter 없이 ESP-IDF만으로 빌드합니다.

```bash
. ~/esp/esp-idf/export.sh
cd firmware/esp32_s3/pressure_node
cp main/secrets.local.h.example main/secrets.local.h   # Wi-Fi, MQTT 값을 채움. Git에 올라가지 않음
idf.py -B ~/gonogo-build/pressure_node build
idf.py -B ~/gonogo-build/pressure_node -p <PORT> flash monitor
```

20Hz로 읽고 200ms마다 `pressure/1` 메시지(공통 계약 A.7.6)를 `gonogo/v1/<device_id>/pressure`(QoS 0)로 보내고, 직렬에도 `PRESSURE {json}` 한 줄로 냅니다. `status`는 10초마다 retain으로 보내고 유언(Last Will)을 걸어 둡니다. 누움 판단 문턱값은 넣지 않습니다(Pi가 판단).

## 데이터 모델과 등록값

- 엔드포인트 1 = On/Off Light (0x0100). 클러스터는 SDK의 `on_off_light`가 만드는 Identify, Groups, OnOff, Scenes Management입니다. Level Control과 Color Control은 없습니다.
- `StartUpOnOff = Off`. 재부팅하면 항상 꺼진 상태로 시작합니다.
- Discriminator `3840`, passcode `20202021`, VID/PID `0xFFF1`/`0x8000` (SDK 시험용 기본값).
- Wi-Fi 정보는 펌웨어에 넣지 않고 BLE 등록 때 받습니다.

조도 노드:

- 엔드포인트 1 = Light Sensor (0x0106). 클러스터는 Identify, Illuminance Measurement (0x0400).
- Discriminator `3842` (`main/matter_project_config.h`), passcode `20202021`. 관리 영역 A에만 등록합니다.
- 200ms마다 읽고 `MeasuredValue = round(10000 × log10(lux) + 1)`, 1 lux 미만은 `0`. 직전 갱신값과 100 이상 차이 나거나 0과 0 아닌 값 사이를 넘을 때만 속성을 갱신합니다.
- 센서가 첫 값을 주기 전에는 `MeasuredValue`가 null입니다.

## 공장 초기화

BOOT 버튼은 쓰지 않습니다. 직렬 콘솔에서만 합니다.

```text
matter esp factoryreset
```
