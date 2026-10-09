# Pi 운영 도구

| 파일 | 내용 |
|---|---|
| [`install.sh`](install.sh) | **기본은 dry-run**(변경할 내용만 출력). `--apply`로 실행, `--enable`로 부팅 시 실행 등록. 계정·디렉터리·코드 복사(`.git`·`tmp`·`configs/local` 제외)·venv(패키지 설치 없음)·설정(기존 파일은 덮어쓰지 않음)·systemd·Mosquitto 드롭인·(완성된 경우) udev 규칙. 패키지 설치·모델 다운로드·장치 등록·서비스 시작은 하지 않습니다 |
| [`preflight.py`](preflight.py) | 읽기 전용 점검: Python, 상태 디렉터리, `mosquitto_sub`, MQTT 비밀번호 파일 권한, chip-tool, Controller A/B 저장소, nRF 장치(AI 켠 경우), `llama-server` health(LLM 켠 경우), 운영 토큰, 화면 포트. 실패가 있으면 종료 코드 1 |

필요 패키지(직접 검토 후 설치): `python3`(3.11 이상), `python3-venv`, `mosquitto`, `mosquitto-clients`, ESP와 같은 connectedhomeip 계열로 빌드한 `chip-tool`.

Pi 순서: 패키지 설치 → `sudo sh scripts/rpi5/install.sh`(검토) → `--apply` → `hub.toml`/`runtime.env`/MQTT 사용자 작성 → Controller A/B commissioning → `preflight.py` → `systemctl start gonogo-hub`. 저장소 검사(`scripts/check.ps1`)는 이 도구들을 실행하지 않고 테스트로 정적 검증만 합니다.
