# nRF 추론 어댑터

현재 연결 기준은 USB 가상 시리얼 합의안(Part 3 승인 대기)입니다. BLE/UART 직결은 확장안이며 기본 경로로 함께 구현하지 않습니다.

PR #10 리뷰에서 Windows COM3/VCOM 1의 ASCII 진단 UART 성공만 보고됐습니다. Pi 포트, 바이너리 `0xA5` 프레임, 실제 AI 추론은 미검증입니다. 어댑터는 INFO/STATUS/INFER의 규격 검증 전 `ready`/AI 성공 상태를 표시하지 않습니다. [리뷰 후속 기록](../../../docs/rpi5/pr10-review-followup.md).

구현 예정:

- CRC-16/CCITT-FALSE·little-endian frame encode/decode와 재동기화.
- INFO/STATUS로 firmware/model/feature_spec 확인 후 요청 허용.
- 한 번에 요청 1개, req_id 응답 대조, 150ms timeout, 늦은 응답 폐기.
- CRC 오류 무응답, ERROR 처리, 연결 중단/재연결.
- `ai_source`, `engine`, 모델 식별자, infer_us/rtt_ms를 Gate/Recorder에 전달.

규격은 [계약 3~4장](../../../docs/handoff/pi5-nrf54-contract.md)과 기존 프레임 예시를 재사용합니다. 시리얼은 외부 라이브러리 없이 표준 `termios`로 엽니다(`serial_posix.py`, Linux pty로 시험). 유효한 fallback 모델이 없으면 fallback 결과를 꾸며내지 않고 검증된 Rule-only 경로/오프라인 상태로 처리합니다. 모델 선택·fallback 정책은 설정과 Gate 경계에서 명시합니다.
