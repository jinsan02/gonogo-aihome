# Matter 연결과 자동화

2026-10-16 · Part 2. 실제 기기의 명령 경로와 자동화 조건을 다룬다. ESP Source hook은 [Part 1 펌웨어](../../firmware/esp32_s3/README.md)에 있다.

| 하위 폴더 | 구현 |
|---|---|
| [controllers/](controllers/README.md) | A/B 독립 chip-tool 신원·저장소·명령·구독 |
| [automations/](automations/README.md) | 재실 ON A, 수면 OFF B의 독립 상태기계와 A pause |
| [sensors/](sensors/README.md) | 재실 고정값·조도·압력의 조건/신선도 판정 |

기기 제어는 Matter, Trace와 센서 수신은 MQTT다. MQTT 어댑터 조립은 [rpi5/app/](../../rpi5/app/README.md)에서 수행한다. 본선 조명 상태는 Trace 기반이며 Controller별 OnOff 구독은 구현·모의 테스트와 실물 검증을 구분한다.

Source 대응은 Fabric context + authenticated CASE peer와 등록 근거를 사용한다. 인증 Node 뒤의 내부 Routine까지 알 수는 없다. CASE-unicast와 GROUP은 별도 취급한다. Gate·AI·학습은 이 폴더에 두지 않는다.

검증: [test_chip_tool_session.py](../../tests/test_chip_tool_session.py), [test_automations.py](../../tests/test_automations.py), [test_live_assembly.py](../../tests/test_live_assembly.py).
