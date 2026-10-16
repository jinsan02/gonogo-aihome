# Pi 관리자·읽기 전용 화면

2026-10-16. [server.py](server.py)의 Python 표준 라이브러리 HTTP/SSE 서버와 [static/index.html](static/index.html)의 단일 HTML/JS다. 별도 프런트엔드 빌드나 Python 웹 프레임워크를 사용하지 않는다.

| 경로 | 기능·권한 |
|---|---|
| `/` | Pi 로컬 읽기 전용 관측 화면 |
| `/operator` | 관리자·시연자 화면. 조회와 운영 조작 UI |
| `/api/state` | 허브 루프가 만든 상태 스냅숏 |
| `/events` | 최근 이벤트 재생 후 실시간 SSE |
| `/api/command` | 운영 조작 POST, X-Operator-Token 필수 |

운영 조작은 장면 구분·A 정지 해제·AI 활성 여부이며 실물 모드에 모의 센서 입력을 허용하지 않는다. 일반 모니터링과 토큰이 필요한 조작을 구분한다. 임의 Matter 명령·B pause 기능은 없다.

## 표시

- 실제 Interaction·Source 표시, 전후 조명 상태·품질, Go/Hold/No-Go와 이유.
- Nordic 엔진·모델·위험/신뢰도·RTT, LLM 호출·응답·상태, A pause 잔여 시간.
- ESP 3대·조도/압력의 신선도와 장치 진단.
- 장면 C의 실제 LOCAL OFF 경과 시계, 인형 놓기 37~39초 목표 큐, 압력 문턱값, pause 만료 전 제거·해제·복구 상태.
- 이번 장면과 전체 누적 판정·LLM 호출을 구분. 목표 큐 자체를 실제 성공 기록으로 세지 않는다.

HTTP 스레드는 루프의 마지막 스냅숏을 사용한다. 장면 reset과 A pause 해제는 다르며 원본·누적을 지우지 않는다. notify는 로컬 알림이다. 심박·호흡을 실제로 측정하는 경로는 없으며 정책 입력도 아니다.

## 접속과 분리

로컬 모의 화면: 저장소 루트에서 `python -m rpi5.app.serve --mock`. Pi는 설치별 설정을 확인하고 관리자 노트북에서 SSH 터널로 접속한다. 터널이 18081→Pi 8081이면 관리자 주소는 `http://127.0.0.1:18081/operator`다. 보이는 Windows PowerShell 창에서 터널을 유지하는 운영 방식을 쓴다.

외부 심사관 화면은 별도 [Vercel 배포](../../deploy/vercel-judge/README.md)이며 Pi의 공개 경로와 같은 서버라고 혼동하지 않는다. QR/발표자료에 관리자 URL·운영 토큰을 넣지 않는다. Vercel 화면은 읽기 전용 비식별 상태만 받는다.

검증: [test_dashboard.py](../../tests/test_dashboard.py), [test_smoke_faults.py](../../tests/test_smoke_faults.py). 기본 검사는 mock HTTP/SSE이며 현재 Pi 연결·화면 배포의 실시간 성공 증거는 아니다.
