# RPi5 배포 골격

Part 2 운영 설정의 자리입니다. 아래 하위 폴더는 설명서만 포함하며 Pi 상태를 바꾸지 않습니다.

| 폴더 | 용도 |
|---|---|
| [systemd/](systemd/README.md) | 허브 서비스 수명주기, 실행 계정, 재시작 정책 |
| [udev/](udev/README.md) | nRF USB 가상 포트의 안정된 이름과 접근 권한 |
| [mqtt/](mqtt/README.md) | ESP Trace/압력 수신 브로커의 인증·ACL·운영 설정 |

배포 경로 제안: 프로그램 `/opt/gonogo/current`, Python venv `/opt/gonogo/venv`, 설정 `/etc/gonogo/hub.toml`, 런타임 상태·Controller 자격증명 `/var/lib/gonogo`, 운영 로그는 우선 journald입니다. 이는 구현 전 제안이며 디렉토리를 Pi에 만들지 않았습니다. 예시 설정은 `configs/rpi5/`, 로컬 비밀은 Git 무시 경로 `configs/local/`에 둡니다. [호스트 환경 결정안](../../docs/rpi5/host-runtime.md)에 환경변수와 OS 검증을 정리했습니다.

서비스 등록 전에 OS/아키텍처, Python, chip-tool/ESP SDK 정합성, USB 앱 UART, 의존성과 라이선스를 확인합니다. 전체 릴리즈 구성은 [릴리즈 설명서](../../docs/rpi5/release-guide.md)를 따릅니다.
