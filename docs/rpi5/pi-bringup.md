# Pi 첫 실행 순서 (실물 단계 런북)

2026-10-09 · Part 2. 노트북에서 만든 코드·도구를 Pi에 올려 **실측과 실물 검증**을 하는 순서입니다. 아직 한 단계도 실행하지 않았습니다. 각 단계의 결과는 실험 원장에 기록하고, 통과 전에는 다음 단계를 완료로 쓰지 않습니다.

## 0. 시작 전

- Pi SSH 복구(10-06 이후 timeout). OS·Python·메모리·디스크를 확인합니다: `cat /etc/os-release; python3 --version; free -h; df -h /`.
- 시연 때 SafeWave를 멈출 수 있다는 결정은 있지만 **중지 절차를 먼저 확인**합니다([호스트 결정안](host-runtime.md) 1a).
- Part 1 답변이 필요한 항목: PR #11 E7(SDK 버전), S1~S6(센서 경로·payload·구독).

## 1. 설치 (변경 전 검토)

1. 패키지 설치(직접 검토 후): `python3`(3.11+), `python3-venv`, `mosquitto`, `mosquitto-clients`, ESP와 같은 connectedhomeip 계열 `chip-tool`.
2. `sudo sh scripts/rpi5/install.sh` → 출력 검토 → `sudo sh scripts/rpi5/install.sh --apply`.
3. `/etc/gonogo/runtime.env`에 운영 토큰 생성, `/etc/gonogo/hub.toml` 편집.
4. MQTT 사용자: `sudo mosquitto_passwd -c /etc/mosquitto/gonogo.passwd gonogo-hub`, 각 ESP `device_id` 사용자 추가. 허브 비밀번호는 `/etc/gonogo/mqtt-hub.pw`(0640 root:gonogo). `sudo systemctl restart mosquitto`.
   - **비밀번호 파일 소유자는 `mosquitto:root`, 권한 0600**으로 둡니다. Mosquitto 2.0.21은 그룹이 root가 아니면 경고하고, 이후 버전은 파일을 거부할 예정입니다.
   - 비밀번호는 명령줄에 쓰지 않습니다. `사용자:비밀번호` 평문 파일을 만든 뒤 `mosquitto_passwd -U`로 해시합니다.
   - **2026-10-10 실물 Pi(`~/gonogo` 구성)**: `gonogo-hub` 계정을 만들고 비밀번호를 `~/gonogo/config/mqtt-hub.pw`(0600)에 넣었습니다. 확인 결과: 익명 접속 거부, 허브 계정 접속 성공, ACL에 따라 허브가 기기 trace 토픽에 쓰는 것은 차단, 노트북에서 1883 접속 가능. ESP 계정은 PR #11 S7 답변을 받은 뒤 추가합니다.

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
   - 계약 6.4 대조: ESP USB를 Pi에 꽂고 `--mirror /dev/serial/by-id/usb-Espressif_…-if00`을 붙입니다. ESP가 USB로 찍은 `TRACE {json}` 줄과 MQTT로 받은 Trace를 `(device_id, boot_id, seq)`로 맞춰 **USB에만 있음 0·MQTT에만 있음 0·출처 불일치 0·기기 seq 구멍 0**이어야 PASS입니다. 빼면 보고서에 `contract_6_4 = "mqtt_only"`로 남고 P0 증거로는 부족합니다.
   - 포트를 여는 순간 ESP가 재부팅되는지 Part 1과 먼저 확인합니다(S13). 재부팅되면 `boot_id`가 바뀐 것이 보고서에 드러납니다.
3. PASS 보고서를 실험 원장에 기록한 뒤에만 `runtime.source_attribution = "p0_verified"`, `p0_evidence = "<원장 항목>"`으로 바꿉니다. 그 전에는 No-Go가 표시돼도 A가 자동 정지되지 않습니다.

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
