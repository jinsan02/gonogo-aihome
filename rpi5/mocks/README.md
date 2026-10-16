# 하드웨어 없는 테스트 대역

2026-10-16. 외부 장치·모델 없이 허브 흐름을 검증하는 구현이 있다.

| 파일 | 대역 |
|---|---|
| [trace_source.py](trace_source.py) | 원본 저장 후 완료를 알리는 정적 bytes 입력 |
| [demo_room.py](demo_room.py) | 전구·LOCAL·조도·압력·독립 A/B 모의 방 |
| [chip_tool.py](chip_tool.py) | 명령·속성 보고·interactive 프로세스 |
| [nrf_device.py](nrf_device.py) | 바이너리 프레임·추론·오류/지연 |
| [llm.py](llm.py) | 제한된 답을 반환하는 scripted LLM |
| [clock.py](clock.py) | 결정론적 단조 가상 시계 |

모의 Fabric·Source·고정 AI·LLM 답은 실제 CASE 인증이나 AI 성능 증거가 아니다. 테스트에서는 모의 Trace UTC와 허브 freshness 시계를 함께 맞춰 날짜에 따른 실패를 막는다.

`python -m rpi5.app.simulate`와 `python -m rpi5.app.serve --mock`이 이 경계를 사용한다. 실제 Nordic/LLM을 섞는 별도 옵션은 기본 mock 실행과 구분하며 장치·모델 실행은 별도 권한이 필요하다. [테스트 안내](../../tests/README.md)를 참조한다.
