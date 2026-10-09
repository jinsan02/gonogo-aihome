# Pi 모니터링 화면

표시만 담당합니다. 웹 프레임워크·UI 라이브러리는 미선정이며 이번에는 설치하거나 코드를 만들지 않습니다.

필수 표시:

- 실제 Matter Interaction: Source Registry 표시명, Fabric context, authenticated CASE Peer Node ID, Command, 전/후 상태, 시각, 누락 상태.
- Tiny AI: `p_repeat`, `confidence`, 실제 실행 엔진, `ai_source=nrf/fallback`, 추론/왕복 시간.
- 판정: Go/No-Go/Hold, 근거, LLM 진행/timeout/늦은 답, 장면별·누적 호출 수.
- 실행: 개입 없음, A pause 남은 시간, A 정지 해제(시연 조작), 알림.
- 상단: 장면명, mock/실물 구분, 녹화 재생 여부·배속·녹화 일시.

장면 reset과 A pause 해제는 다른 버튼/요청입니다. 권한 있는 운영 조작만 허용하며, 버튼은 Gate/Coordinator의 명시적 API를 호출하고 감사 기록을 남깁니다. 화면이 B를 정지하거나 임의 Matter Command를 생성해서는 안 됩니다. UI 상태 전달 형식은 [연동 설명서](../../docs/rpi5/integration.md)에서 다음 세션에 정합니다.

## 2026-10-09 구현 (프레임워크 결정)

**Python 표준 라이브러리 `ThreadingHTTPServer` + Server-Sent Events + 단일 HTML/JS**로 정했습니다. 설치가 필요 없고(현장 오프라인), 허브 이벤트를 그대로 흘리면 되며, 조작은 POST 몇 개로 충분합니다. FastAPI/uvicorn은 Debian 13 apt 패키지로 쓸 수 있지만 이 규모에서는 이득이 없습니다. Streamlit/Gradio/NiceGUI는 실시간 이벤트 스트림에 맞지 않고 Pi에서 무겁습니다.

- `server.py`: `/`(발표 화면, 읽기 전용), `/operator`(운영 화면), `/events`(SSE, 최근 이벤트 재생 후 실시간), `/api/state`, `/api/command`(헤더 `X-Operator-Token` 필수).
- 운영 명령: 장면 구분(A/B/C), A 정지 해제, AI 경로 끄기/켜기. 모의 모드에서만 LOCAL 버튼·인형 눕힘/일으킴 모의 입력.
- Matter 명령을 보내거나 B를 정지하는 경로는 없습니다. 명령은 허브 루프 스레드가 실행하며, 한 명령의 오류가 루프를 멈추지 않고 화면에 표시됩니다.
- 노트북 리허설: `python -m rpi5.app.serve --mock` → 출력된 `/operator#t=...` 링크(토큰은 URL fragment라 서버로 전송되지 않음). 다른 기기에서 보려면 `--host 0.0.0.0`.
- 시연 표시: Pi는 Lite OS를 유지하고 노트북 브라우저로 Pi 주소에 접속해 프로젝터에 띄우는 방식을 권장합니다. Pi HDMI 키오스크는 데스크톱 이미지가 필요합니다.
