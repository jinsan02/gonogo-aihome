# Pi 운영 도구

| 파일 | 내용 |
|---|---|
| [`install.sh`](install.sh) | **기본은 dry-run**(변경할 내용만 출력). `--apply`로 실행, `--enable`로 부팅 시 실행 등록. 계정·디렉터리·코드 복사(`.git`·`tmp`·`configs/local` 제외)·venv(패키지 설치 없음)·설정(기존 파일은 덮어쓰지 않음)·systemd·Mosquitto 드롭인·(완성된 경우) udev 규칙. 패키지 설치·모델 다운로드·장치 등록·서비스 시작은 하지 않습니다 |
| [`preflight.py`](preflight.py) | 읽기 전용 점검: Python, 상태 디렉터리, `mosquitto_sub`, MQTT 비밀번호 파일 권한, chip-tool, Controller A/B 저장소, nRF 장치(AI 켠 경우), `llama-server` health(LLM 켠 경우), 운영 토큰, 화면 포트. 실패가 있으면 종료 코드 1 |
| [`calibrate_sensors.py`](calibrate_sensors.py) | 조도(전구 OFF/ON)·압력(빈 상태/눕힘)을 단계별로 모아 최소·p05·중앙값·p95·최대를 남기고 `--propose`로 `[automation]` 기준값을 제안합니다(`<state_dir>/calibration/sensors.json`). 허브 옆에서 읽기 전용으로 돌며 `hub.toml`은 바꾸지 않습니다 |
| [`provision_esp_mqtt.py`](provision_esp_mqtt.py) | ESP 계정 **추가 전용** 도구(기본: #1/#2, 2026-10-10 완료). `--user esp32s3-470cf8 --credentials ~/gonogo/config/esp-mqtt-credentials-470cf8.txt`로 #3만 추가합니다. 기존 계정·비밀 파일이 있으면 거부(교체 안 함), 브로커는 reload라 연결된 보드가 끊기지 않습니다. 비밀번호는 Git 밖의 Pi 비공개 파일(0600)에만 저장합니다. 정기 점검에 실행하지 않습니다 |
| [`check_mqtt_credentials.py`](check_mqtt_credentials.py) | Pi의 세 MQTT 계정 인증만 확인합니다. 비밀번호를 출력하거나 메시지를 발행하지 않습니다. Pi 비공개 파일이 있을 때만 사용합니다 |

필요 패키지(직접 검토 후 설치): `python3`(3.11 이상), `python3-venv`, `mosquitto`, `mosquitto-clients`, ESP와 같은 connectedhomeip 계열로 빌드한 `chip-tool`.

Pi 순서: 패키지 설치 → `sudo sh scripts/rpi5/install.sh`(검토) → `--apply` → `hub.toml`/`runtime.env`/MQTT 사용자 작성 → Controller A/B commissioning → `preflight.py` → `systemctl start gonogo-hub`. 저장소 검사(`scripts/check.ps1`)는 이 도구들을 실행하지 않고 테스트로 정적 검증만 합니다.

현재 Pi에는 #1/#2 계정이 이미 있습니다. 기본 옵션으로 `provision_esp_mqtt.py`를 다시 실행하거나 기존 password 파일을 `-c`로 만들지 마세요. ESP 실제 접속·CASE Source는 별도 검증입니다.
