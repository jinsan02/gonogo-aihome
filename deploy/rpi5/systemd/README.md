# systemd 서비스

| 파일 | 내용 |
|---|---|
| [`gonogo-hub.service`](gonogo-hub.service) | 허브(`python -m rpi5.app.serve --config ${GONOGO_CONFIG}`). 비-root `gonogo` 계정, `dialout` 그룹(nRF 시리얼), 쓰기는 `/var/lib/gonogo`만 허용, `Restart=on-failure`(60초에 5회 제한). 종료 시 새 자동화 Command 생성만 멈추고 이미 보낸 Command는 회수하지 않습니다 |
| [`gonogo-llm.service`](gonogo-llm.service) | Hold 전용 `llama-server`, `127.0.0.1` 전용. **기본 비활성**. 선정 모델 `LFM2.5-1.2B-Instruct-Q4_K_M.gguf`(약 731MB)를 `/var/lib/gonogo/models/`에 둡니다. 실행 파일·모델은 별도 승인 후 준비합니다 |

설치는 [`scripts/rpi5/install.sh`](../../../scripts/rpi5/install.sh)가 복사·`daemon-reload`까지만 합니다. `--enable`을 줘야 부팅 시 실행이 켜지고, 시작(`systemctl start`)은 사람이 확인 후 합니다. 운영 토큰은 `/etc/gonogo/runtime.env`(0640 root:gonogo)에만 둡니다.
