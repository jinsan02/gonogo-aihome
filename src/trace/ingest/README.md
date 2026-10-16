# ESP Trace 검증·순번 평가

2026-10-16 · Part 2. [esp_trace.py](esp_trace.py)는 전송과 무관한 trace/1 parser·validator와 순번 추적기다. 적용 규격은 [ESP↔Pi 계약](../../../docs/handoff/pi5-esp32-contract.md) v1.0이며 공통 필수 스키마와 ESP 확장 프로필을 구분한다.

구현 범위:

- JSON 중복 키·잘못된 타입/시간/식별자·범위와 기기발 AI/판정 필드를 거부한다.
- `device_id + boot_id + seq`로 중복·내용 충돌·gap·늦게 채워진 번호·boot 변경을 구분한다.
- 처음 본 seq 앞의 번호를 임의 누락으로 세지 않는다. boot 변경은 기록상 부팅 경계이며 물리 원인을 단정하지 않는다.
- CASE/LOCAL/GROUP의 필드 일관성을 확인한다. CASE peer JSON은 기기 주장으로 검증할 뿐 인증 증명이 아니다.

메모리 추적기만으로 영속 복구를 보장하지 않는다. [recorder/](../recorder/README.md)가 원본과 평가를 보관·복구하며 MQTT/USB 수신은 [Pi 조립](../../../rpi5/app/README.md)과 운영 도구가 맡는다. 버린 입력도 원본을 남기고 불명확한 출처를 A/B로 보정하지 않는다.

검증: [test_trace_ingest.py](../../../tests/test_trace_ingest.py), [test_trace_receipts.py](../../../tests/test_trace_receipts.py), [test_source_review.py](../../../tests/test_source_review.py).
