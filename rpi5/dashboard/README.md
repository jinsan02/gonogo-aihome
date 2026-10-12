# Pi 모니터링 화면

표시와 운영 조작만 담당합니다. 구현은 아래 "2026-10-09 구현" 절(표준 라이브러리 HTTP + SSE)을 따릅니다.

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
- HTTP 스레드는 허브를 직접 읽지 않습니다. `/api/state`와 SSE 첫 상태는 허브 루프가 만든 마지막 스냅숏(`HubLoop.state`)입니다. 이 스냅숏은 0.5초마다, 그리고 운영 명령 직후에 갱신됩니다.
- 운영 명령이 2초 안에 끝나지 않을 때:
  - 아직 시작하지 않았으면 취소하고 "적용 안 됨"으로 답합니다.
  - 이미 실행 중이면 끝날 때까지 기다립니다. 실제로 적용된 명령을 "적용 안 됨"으로 알리지 않습니다.
- 상단 알림 띠: No-Go 알림과 채택된 Hold `notify`를 보여 줍니다. 로컬 화면 표시일 뿐이며 외부로 보내지 않습니다.
- 장치 상태 줄: 입력·기록(journal)·허브 오류 횟수를 보여 줍니다. 일시적인 허브 오류 문구는 10초 뒤 사라집니다.
- 2026-10-13 통합 시연 큐: `/operator`의 장면 C 버튼은 기존 장면 초기화 명령을 그대로 사용합니다. 실제 LOCAL OFF Trace가 들어온 뒤 Pi 시각 기준 경과 시간과 압력 최신값/590 기준을 보여 줍니다. 인형 놓기 37~39초는 **리허설 목표**이며 화면이 센서나 Matter 명령을 만들지 않습니다. 실제 A ON↔B OFF 간격과 성공 여부는 타임라인/판정 기록으로 확인합니다.
- 판정 카드는 이번 장면과 전체 누적을 분리합니다. LLM 카드도 이번 장면·전체 실제 호출 수를 분리해 표시합니다. 새 장면의 판정 수와 LOCAL OFF 시계는 장면 초기화 때만 0/미시작으로 돌아가며, 전체 누적은 유지됩니다.
- 노트북 리허설: `python -m rpi5.app.serve --mock` → 출력된 `/operator#t=...` 링크(토큰은 URL fragment라 서버로 전송되지 않음). 다른 기기에서 보려면 `--host 0.0.0.0`.
- 시연 표시: Pi는 Lite OS를 유지하고 노트북 브라우저로 Pi 주소에 접속해 프로젝터에 띄우는 방식을 권장합니다. Pi HDMI 키오스크는 데스크톱 이미지가 필요합니다.
