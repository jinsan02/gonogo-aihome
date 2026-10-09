# systemd 서비스 준비

다음 구현 세션에서 허브의 실제 진입점이 생긴 뒤 unit을 작성합니다. 지금은 서비스 파일이 없으며 설치·enable·start를 하지 않습니다.

결정할 항목:

- 비-root 전용 실행 계정, 작업 디렉토리, 설정 경로와 필요한 최소 권한.
- 정상 종료 시 로그 flush와 연결 정리, 강제 종료/재시작 후 상태 복구.
- 재시작 backoff, start-rate 제한, MQTT/장치 연결 지연 처리.
- Controller A/B의 독립 credential 저장 경로와 권한. 프로세스 재시작이 자동 재commissioning이나 credential 삭제를 유발하지 않음.
- stdout/stderr 로그의 secret 마스킹, 상태·오류 관측.

`ExecStart`는 실행 코드와 패키징 확정 후에만 씁니다. root 실행, 무한 재시작, 패키지 설치/모델 다운로드를 시작 명령에 넣지 않습니다.
