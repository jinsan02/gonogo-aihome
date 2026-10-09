# nRF USB 장치 이름

[`99-gonogo-nrf.rules.example`](99-gonogo-nrf.rules.example)은 DK의 앱 UART 가상 포트를 `/dev/gonogo-nrf`로 고정하는 규칙 예시입니다. SEGGER J-Link(VID `1366`) 기준이며 다음 두 자리는 **Pi에서 확인 후** 채웁니다.

- `__JLINK_SERIAL__`: DK의 J-Link 일련번호. 실제 값은 Git에 올리지 않습니다.
- `__APP_UART_IF__`: 앱 UART가 연결된 VCOM의 USB 인터페이스 번호(계약 2.3, Part 3 확인. Windows에서는 VCOM 1로 보고됨).

확인 명령: `udevadm info -a -n /dev/ttyACM0 | grep -E 'serial|bInterfaceNumber'`. 채운 파일은 `configs/local/99-gonogo-nrf.rules`(Git 무시)에 두면 설치 스크립트가 자리표시가 남아 있는지 검사한 뒤 설치합니다. 포트를 열 때 DK가 리셋되는지(2.4)는 여전히 Pi 실측 항목입니다.
