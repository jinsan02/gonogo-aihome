# 배포 구성

2026-10-16. Pi 서비스·브로커·장치 규칙과 외부 읽기 전용 심사관 화면이 구현돼 있다.

| 경로 | 실행 위치와 역할 |
|---|---|
| [rpi5/](rpi5/README.md) | Pi 네이티브 Python 허브·llama-server·Mosquitto·USB udev |
| [vercel-judge/](vercel-judge/README.md) | Vercel 정적 HTML/JS·서버리스 API·Redis 상태 저장 |

관리자 화면은 Pi가 제공하며 노트북 SSH 터널로 관측한다. 심사관 화면은 노트북 릴레이가 비식별 상태만 HTTPS로 전송한다. Vercel에 Pi 제어 API나 운영 토큰을 올리지 않는다.

설치/빌드/모델/credential 준비와 서비스 실행은 별도 단계다. 코드만 복제했다고 실물 시스템이 자동 가동되지는 않는다. 비밀번호·인증서·Fabric 저장소·모델/OS 이미지·원본 로그를 배포 저장소에 포함하지 않는다.

현재 Pi 가동·배포 서비스 health는 이 문서 갱신에서 조회하지 않았다. [본선 기록](../docs/project-closeout-2026-10-16.md)과 [운영 스크립트](../scripts/rpi5/README.md)를 참고한다.
