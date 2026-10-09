# Pi 모니터링 화면

표시만 담당합니다. 웹 프레임워크·UI 라이브러리는 미선정이며 이번에는 설치하거나 코드를 만들지 않습니다.

필수 표시:

- 실제 Matter Interaction: Source Registry 표시명, Fabric context, authenticated CASE Peer Node ID, Command, 전/후 상태, 시각, 누락 상태.
- Tiny AI: `p_repeat`, `confidence`, 실제 실행 엔진, `ai_source=nrf/fallback`, 추론/왕복 시간.
- 판정: Go/No-Go/Hold, 근거, LLM 진행/timeout/늦은 답, 장면별·누적 호출 수.
- 실행: 개입 없음, A pause 남은 시간, A 정지 해제(시연 조작), 알림.
- 상단: 장면명, mock/실물 구분, 녹화 재생 여부·배속·녹화 일시.

장면 reset과 A pause 해제는 다른 버튼/요청입니다. 권한 있는 운영 조작만 허용하며, 버튼은 Gate/Coordinator의 명시적 API를 호출하고 감사 기록을 남깁니다. 화면이 B를 정지하거나 임의 Matter Command를 생성해서는 안 됩니다. UI 상태 전달 형식은 [연동 설명서](../../docs/rpi5/integration.md)에서 다음 세션에 정합니다.
