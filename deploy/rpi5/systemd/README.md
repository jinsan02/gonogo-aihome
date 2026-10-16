# systemd 서비스 템플릿

2026-10-16. 파일은 /opt·/etc·/var/lib 기반 템플릿이다. 본선 홈 설치는 install_home.sh가 사용자·경로를 바꿔 unit을 만든다.

| 파일 | 주요 설정 |
|---|---|
| [gonogo-hub.service](gonogo-hub.service) | Python serve --config, gonogo 비-root·dialout, Mosquitto 의존, SIGINT 종료, Restart=on-failure·2초 간격 |
| [gonogo-llm.service](gonogo-llm.service) | loopback 8080 llama-server, LFM2.5 Q4_K_M, 4스레드·context 1024·parallel 1·출력 32토큰, Restart=on-failure·5초 간격 |

LLM은 mmap+mlock·flash-attn·고정 prefix 저장용 /run/gonogo-llm을 사용한다. 서버 실행 파일과 모델은 포함되지 않는다. 유효한 경로·실행 권한·메모리와 기존 파일을 확인한다.

[install.sh](../../../scripts/rpi5/install.sh)는 복사/daemon-reload, --enable은 부팅 등록이며 즉시 시작과 다르다. [install_home.sh](../../../scripts/rpi5/install_home.sh)는 --enable-hub/--enable-llm을 구분한다. 기존 설정·비밀을 무조건 덮어쓰지 않는다.

운영 토큰은 설치별 runtime.env에 보관하고 브라우저/QR/Git에 공개하지 않는다. 허브 종료는 새 자동화 생성 중단·기록 정리를 수행하며 이미 보낸 Matter Command를 회수하지 않는다.

unit의 재시작 설정은 존재하지만 전체 장치·Fabric·인터넷·릴레이 자동 복구를 보장한다는 뜻은 아니다. 실제 배포 unit·가동 상태는 별도 점검한다. [test_deploy_files.py](../../../tests/test_deploy_files.py)는 정적 계약과 렌더링을 검증한다.
