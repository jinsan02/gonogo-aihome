# Nordic USB 앱 UART 이름

2026-10-16. [99-gonogo-nrf.rules.example](99-gonogo-nrf.rules.example)은 SEGGER J-Link DK의 앱 UART를 /dev/gonogo-nrf로 연결하는 규칙 예시다.

- __JLINK_SERIAL__: 대상 DK의 실제 J-Link 일련번호.
- __APP_UART_IF__: 앱 UART VCOM USB 인터페이스 번호.
- 실제 값은 장비에서 식별하고 Git 무시 설정으로 보관한다. /dev/ttyACM0 번호가 항상 같다고 가정하지 않는다.

본선 Pi 실측은 앱 UART if02의 /dev/ttyACM1 → /dev/gonogo-nrf, 115200 8N1이었다. 다른 장비/설치에도 같은 번호가 적용된다는 뜻은 아니다. 실제 규칙은 local 파일로 완성한 뒤 검토/설치한다.

원장 pi-nrf-01에서 포트 재열기 시 reset 없음과 handshake·추론을 확인했다. **전원 투입 직후 RESET 전 무응답은 별개 미해결 사항**이다. udev 별칭만으로 펌웨어 동작을 보장하지 않는다.

[USB 클라이언트](../../../src/model/clients/README.md) · [Pi↔Nordic 계약](../../../docs/handoff/pi5-nrf54-contract.md) · [실물 원장](../../../experiments/registry.csv).
