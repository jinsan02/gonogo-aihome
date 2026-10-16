# Nordic USB 추론 클라이언트

2026-10-16 · Part 2/3. 실제 연결은 USB VCOM이며 BLE NUS·UART 직결은 기본 경로가 아니다.

| 파일 | 구현 |
|---|---|
| [frame.py](frame.py) | little-endian 프레임, CRC-16/CCITT-FALSE, decode·재동기화 |
| [nrf.py](nrf.py) | INFO/STATUS 호환 확인, req_id·기한 검증, 추론 결과·출처 |
| [serial_posix.py](serial_posix.py) | Linux termios 시리얼 어댑터, 외부 Python 패키지 없음 |

한 번에 1개 요청, 기본 150 ms 기한, 추론 요청 자동 재시도 없음. 늦거나 맞지 않는 응답은 적용하지 않는다. 유효한 Pi estimator를 별도로 제공했을 때만 fallback이고, 없으면 unavailable/Rule-only다. 모델/feature spec이 맞지 않으면 ready로 표시하지 않는다. 링크 감시·재개 조립은 [nrf_link.py](../../../rpi5/app/nrf_link.py)에 있다.

실물 원장 `EXP-2026-10-10-pi-nrf-01`: fw 0x402, Axon 20/20, infer 118 μs, RTT 중앙값 10.5 ms·최대 12 ms. 전원 직후 RESET 전 무응답은 해결 기록이 없는 후속 항목이며 포트 reopen 시 reset 없음은 별도 확인 결과다.

[계약](../../../docs/handoff/pi5-nrf54-contract.md) · [udev 이름](../../../deploy/rpi5/udev/README.md) · [test_nrf_client.py](../../../tests/test_nrf_client.py) · [test_nrf_link.py](../../../tests/test_nrf_link.py). Windows의 pty 부재로 일부 POSIX 전송 테스트는 제외될 수 있다.
