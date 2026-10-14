# Pi 첫 실행 순서 (실물 단계 런북)

2026-10-10 상태 갱신 · Part 2. 이 문서는 원래의 첫 실행 **예시 절차**와 현재 완료/미완료 경계를 함께 기록합니다. 실제 Pi 운영 경로는 `~/gonogo`이며 아래 `/opt/gonogo`·`/etc/gonogo` 명령을 기존 Pi에 그대로 실행하지 않습니다. ESP 3대 MQTT, 전구 두 Fabric, CASE/LOCAL 정식 시험, GROUP 5/5, 브로커 재전송·오판 방지 재시험까지 완료했습니다. 사람 승인 뒤 **Pi 라이브 시험 설정은 `p0_verified`**이나, 실험 종료 후 **허브는 중지**했고 Mosquitto만 유지합니다. 장면 A/B는 각 1회 통과했고 C의 물리 압력 배치·40초 간격은 미통과입니다. [최신 인계](session-handoff.md)·[실물 진행표](integration-schedule.md)를 먼저 읽고 남은 단계만 수행합니다.

## 0. 시작 전

- Pi SSH·OS·Python·메모리·NVMe는 2026-10-10 확인했습니다([호환성 기록](compatibility.md)). 다음 접속 때 주소와 서비스 상태를 다시 확인합니다.
- SafeWave는 중지했고, PR 댓글 기준 자동 재시작도 껐습니다. 현재 상태를 확인하기 전 재설치·중지 명령을 반복하지 않습니다.
- Part 1은 E7 SDK 버전과 S1~S14에 회신했습니다. ESP 3대가 각자 Pi MQTT 계정으로 실물 접속했고 비밀번호 비공개 전달도 사용자 보고상 완료됐습니다. CASE/두 Fabric·GROUP·재전송은 실측 완료입니다. 남은 경계는 인형 압력 배치 고정 뒤 C 시간 재시험, A/B/C 연속 리허설과 허브 상시 구독입니다. Matter 조도 구독과 Linux USB DTR/RTS는 별도 후속입니다.

## 1. 설치 (변경 전 검토)

1. **새 Pi에만** 패키지·배포 절차를 적용합니다. 현재 Pi는 Python·Mosquitto·LLM·nRF 경로가 이미 준비됐고, `chip-tool`은 Part 1이 회신한 connectedhomeip `9c2a63634e880b92e29b25a49543b70a4baf1572`와 맞춰야 합니다. 버전·기존 서비스·경로를 확인하기 전 설치하지 않습니다.
2. `sudo sh scripts/rpi5/install.sh` → 출력 검토 → `sudo sh scripts/rpi5/install.sh --apply`는 **기존 Pi에 재실행하지 않습니다**. 현재 배포는 `~/gonogo` 경로입니다. 다른 경로의 예시 명령을 그대로 섞지 않습니다.
3. `/etc/gonogo/runtime.env`에 운영 토큰 생성, `/etc/gonogo/hub.toml` 편집.
4. 현재 Pi 브로커에는 `gonogo-hub`와 ESP #1 `esp32s3-457b3c`, #2 `esp32s3-4712d0`, #3 `esp32s3-470cf8` 계정이 있습니다. 세 ESP 모두 실물 접속했고 #3은 Matter Endpoint를 유지하면서 MQTT `lux`도 발행합니다. ESP 비밀번호는 `~/gonogo/config/esp-mqtt-credentials.txt`(0600)에만 있습니다. **계정을 재생성하거나 `mosquitto_passwd -c`로 기존 파일을 덮어쓰지 않습니다.**
   - **비밀번호 파일 소유자는 `mosquitto:root`, 권한 0600**으로 둡니다. Mosquitto 2.0.21은 그룹이 root가 아니면 경고하고, 이후 버전은 파일을 거부할 예정입니다.
   - 비밀번호는 명령줄에 쓰지 않습니다. `사용자:비밀번호` 평문 파일을 만든 뒤 `mosquitto_passwd -U`로 해시합니다.
   - **2026-10-10 실물 Pi(`~/gonogo` 구성)**: 익명 접속 거부와 ACL, 세 ESP 계정의 펌웨어→Pi MQTT 접속·메시지 수신을 확인했습니다. Part 1 비밀번호 전달은 사용자 보고입니다. 비밀번호 자체는 Git·이슈·PR에 기록하지 않습니다.

## 2. Controller A/B 등록 (계약 2.3)

`gonogo` 계정으로 실행해 저장소 권한을 서비스와 맞춥니다. Wi-Fi 비밀번호는 셸 기록에 남지 않게 `read -s`로 받습니다.

```bash
sudo -u gonogo chip-tool pairing ble-wifi 0x1001 "$SSID" "$PSK" 20202021 3840 --commissioner-name alpha --commissioner-nodeid 0xA001 --storage-directory /var/lib/gonogo/controller-a
sudo -u gonogo chip-tool pairing open-commissioning-window 0x1001 1 300 1000 3840 --commissioner-name alpha --commissioner-nodeid 0xA001 --storage-directory /var/lib/gonogo/controller-a
sudo -u gonogo chip-tool pairing code 0x2001 <출력된 manual code> --commissioner-name beta --commissioner-nodeid 0xB001 --storage-directory /var/lib/gonogo/controller-b
```

각 Controller로 한 번씩 `onoff toggle`을 보내고 `mosquitto_sub -t 'gonogo/v1/+/trace' -C 2 -u gonogo-hub -P ...`로 Trace의 `fabric_context`를 읽어 `hub.toml`의 `controllers.*.fabric_context`에 넣습니다. 이 값은 **등록 후보**이며 Source 증명이 아닙니다.

**확인할 것(로그 형식):** `chip-tool interactive start`에서 `OnOff: TRUE/FALSE` 보고와 `Received Command Response Status ... Status=0x0` 줄이 실제로 나오는지 확인합니다. 다르면 `src/matter/controllers/chip_tool_interactive.py`의 정규식을 실제 출력에 맞춥니다.

## 3. 점검과 Source Kill Test (H4, 첫 Kill Test)

1. `sudo -u gonogo /opt/gonogo/venv/bin/python /opt/gonogo/current/scripts/rpi5/preflight.py --config /etc/gonogo/hub.toml` → 실패 0.
2. 허브 서비스는 멈춘 상태로 `scripts/rpi5/kill_test.py --config ... --cycles 30` 실행. **오분류 0·누락 0·중복 아닌 추가 0·전송 실패 0**이면 PASS. 보고서는 `/var/lib/gonogo/p0/`에 원본 Trace hex와 함께 남습니다.
   - 계약 6.4 원안은 ESP USB `--mirror`로 `(device_id, boot_id, seq)`를 맞추는 것입니다. **2026-10-10 정식 시험은 USB 대신 이슈 #15에서 합의한 장치 status 카운터 대조**(`last_seq +100`, `trace_dropped +0`, `button_presses +10`, boot 불변)를 사용해 CASE 90/90·LOCAL 10/10 PASS를 기록했습니다. USB 미러 시험을 했다고 쓰지 않습니다.
   - Part 1은 Windows에서 DTR/RTS를 낮춰 열면 리셋이 없었다고 보고했지만 **Pi Linux는 미확인**입니다. 현재 `PosixSerialTransport`가 제어선을 명시적으로 낮추지 않으므로 `--mirror` 사용 전 동작을 확인·보완합니다. `boot_id` 변화도 함께 기록합니다(S13).
3. CASE/LOCAL PASS만으로 `runtime.source_attribution = "p0_verified"`로 바꾸지 않습니다. GROUP 5회 정식 대조와 브로커 재연결 재전송·과거 Trace 오판 방지 재시험을 원장에 기록하고 사람이 검토한 뒤 `p0_evidence`를 정합니다. **현재 Pi는 이 절차를 완료해 사람이 승격을 승인했고**, 장면 B에서 실제 A 정지를 확인했습니다. 다른 설치본이 자동으로 승격되는 것은 아닙니다.

## 4. 허브 실행과 실측

`sudo systemctl start gonogo-hub` → 노트북 브라우저로 `http://<pi>:8081/`(발표), `/operator#t=<토큰>`(운영). 이벤트는 `/var/lib/gonogo/journal/events-YYYYMMDD.jsonl`에 쌓이고 `scripts/rpi5/report.py`로 요약합니다.

| 항목 | 방법 | 도구 출력 |
|---|---|---|
| V2 Source | 3절 Kill Test | `kill_test.py` verdicts |
| V4 B OFF → No-Go | 장면 B 10회 | `decisions` (표시 지연은 화면 녹화로 따로) |
| V6 A 정지 < 1.5초, 다음 A ON 없음 | 장면 B 20회 | `V6_pause_latency_s`, `V6_a_on_while_paused = 0` |
| V7 nRF/대체 구분 | AI 켜고 USB 분리·재연결 | `V7_ai_sources`, `V7_nrf_rtt_ms` |
| V8 Hold 응답 | 장면 C 20회 (LLM 1.5초 여유 주의) | `V8_hold_elapsed_s`, `V8_hold_status` |
| 명령 지연 | 전체 | `command_latency_s` (chip-tool interactive 기준) |

LLM(선택): llama.cpp **b11172**를 Pi에서 소스 빌드(`git clone --branch b11172 --depth 1 https://github.com/ggml-org/llama.cpp && cmake -B build -DGGML_NATIVE=ON -DLLAMA_CURL=OFF && cmake --build build -j4 --target llama-server`), 실행 파일을 `/opt/gonogo/llama/`에, 모델을 `/var/lib/gonogo/models/`에 두고 preflight로 SHA256 확인 → `llama-bench -m <모델> -p 512 -n 128 -t 4 -fa 1`로 입력 처리·생성 속도를 실측(추정 약 100/10 tok/s를 실측값으로 교체) → `systemctl start gonogo-llm` → 메모리 고정 확인 `grep VmLck /proc/$(pidof llama-server)/status`(0 kB가 아니어야 함) → `llm_bench.py --model-id <id> --passes 3`(정확도 0.90 이상·2.5초 미만이면 통과). 상세는 [호환성 점검](compatibility.md).

학습 데이터(Part 3 전달): Kill Test PASS 뒤 수집 세션을 돌리고 허브를 멈춘 다음 `scripts/rpi5/export_features.py`로 `features_v1.csv`·`excluded.csv`·`manifest.json`을 만듭니다(`--journal`, `--p0-evidence` 필요). 결과는 Git이 아니라 팀 공유 드라이브로 전달합니다. 상세는 [학습 경계 README](../../src/train/README.md).

nRF는 udev 규칙을 채운 뒤(`configs/local/99-gonogo-nrf.rules`) `ai_enabled = true`, LLM은 실행 파일·모델 승인 후 `gonogo-llm.service`와 `llm_enabled = true`로 켭니다. 실측 결과가 나오기 전에는 문서에 숫자를 채우지 않습니다.
