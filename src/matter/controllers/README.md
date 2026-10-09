# Controller A/B 어댑터

입력은 등록/명령/속성 구독 요청, 출력은 실제 상태·결과·Controller 등록 근거입니다. chip-tool 등 구현 방식은 SDK pin과 실행 환경 확인 후 결정합니다.

- A: 재실 자동화 전용, ON 방향, 연동 가능.
- B: 수면 자동화 전용, OFF 방향, 비연동.
- 각각 다른 Fabric, 독립 credential 저장소, 명시적인 Controller Node ID를 사용합니다.
- 속성 구독으로 현재 상태를 받고, 송신 시각·결과는 기기 Trace와 별도로 기록합니다.
- 기기 Trace의 CASE peer와 등록 근거를 대조해 Source Registry를 구성합니다. 보냈다는 추측만으로 수신 Source를 A/B라고 기록하지 않습니다.

예정 테스트는 A/B 저장소 독립, 전송 실패/timeout, 구독 재연결입니다. 실제 등록·Matter 송신은 이번 단계에서 하지 않습니다. 인증서는 저장소나 릴리즈에 포함하지 않습니다.
