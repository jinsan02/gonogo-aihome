# nRF USB 장치 이름 준비

최신 [Pi↔nRF 계약](../../../docs/handoff/pi5-nrf54-contract.md)은 USB 가상 시리얼 합의안이며 Part 3 승인 대기입니다. BLE는 확장안입니다.

실물 확인 후 결정:

- DK의 앱 UART가 연결된 가상 포트와 USB serial/인터페이스 식별자.
- 후보 고정 이름 `/dev/gonogo-nrf`, 비-root 서비스 계정의 그룹 접근 권한.
- 포트 열기/닫기가 reset을 일으키는지, 재연결 뒤 INFO/STATUS 재검증.
- 로그 포트와 프로토콜 포트의 분리.

임의 VID/PID/serial을 규칙으로 만들지 않습니다. 현재 udev 파일과 실물 검증 결과는 없습니다. 장치 식별자 전체가 공개 자료에 노출되지 않도록 배포 예시와 로컬 값을 분리합니다.
