# Pi 네이티브 배포

2026-10-16. 본선 Pi에서 허브·로컬 LLM·MQTT·USB 경로를 실행한 기록이 있다. Python 표준 라이브러리 애플리케이션을 systemd로 운영하며 Docker를 사용한 배포 구성이 아니다.

| 하위 경로 | 내용 |
|---|---|
| [systemd/](systemd/README.md) | gonogo-hub·gonogo-llm 서비스 |
| [mqtt/](mqtt/README.md) | Mosquitto 인증·계정별 ACL |
| [udev/](udev/README.md) | Nordic 앱 UART의 안정된 장치 이름 |

## 두 가지 설치 경로

| 방식 | 프로그램·환경 | 설정·상태 | 도구 |
|---|---|---|---|
| 표준 템플릿 | /opt/gonogo/current·venv | /etc/gonogo, /var/lib/gonogo | [install.sh](../../scripts/rpi5/install.sh) |
| 본선 홈 경로 | ~/gonogo/repo·venv·llama.cpp | ~/gonogo/config·state·models | [install_home.sh](../../scripts/rpi5/install_home.sh) |

템플릿은 비-root gonogo 계정이고 홈 설치 도구는 실제 소유 계정/경로에 맞춰 unit을 렌더링한다. 두 레이아웃 경로를 섞지 않는다. 실제 unit과 로컬 설정이 현재 실행 기준이며 이 저장소 예시는 배포 스냅숏이 아니다.

두 설치 도구는 기본 dry-run이다. --apply·부팅 enable·서비스 start를 구분하고 패키지/SDK/모델은 별도 준비한다. install_home --render는 로컬 파일·없는 운영 토큰을 생성하므로 읽기 전용이 아니다. 재설치·등록·자격증명 변경은 일상 점검에 포함하지 않는다.

[Pi 설정 안내](../../configs/rpi5/README.md)의 예시 기본값과 실물 적용 경로 차이, [사전 점검](../../scripts/rpi5/preflight.py), [실물 호환 기록](../../docs/rpi5/compatibility.md)을 먼저 확인한다. OS/원본 로그 백업·복원은 [후속 #28](https://github.com/jinsan02/gonogo-aihome/issues/28)에서 확인한다.
