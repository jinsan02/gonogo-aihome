# 심사관용 Vercel 화면

프레임워크와 빌드 단계가 없는 읽기 전용 모바일 화면입니다. 관리자 화면과 실제 제어는 Pi의 `/operator`에 남겨 두고, 노트북 릴레이가 비식별 상태만 HTTPS로 전송합니다.

## 경로

- `/`: 심사관용 정적 화면
- `/api/publish`: 릴레이 전용 POST. `Authorization: Bearer ...` 필수
- `/api/state`: 읽기 전용 최신 스냅숏

## Vercel 환경 변수

- `JUDGE_INGEST_TOKEN`: 충분히 긴 무작위 릴레이 토큰
- `UPSTASH_REDIS_REST_URL`: Vercel Marketplace에서 연결한 Redis REST URL
- `UPSTASH_REDIS_REST_TOKEN`: Redis REST 토큰

토큰은 Git, QR, 브라우저 JavaScript에 넣지 않습니다. 저장 상태는 20초 뒤 자동 만료되고, 화면은 마지막 발행 후 5초가 지나면 연결 지연으로 표시합니다.

## 화면 구성

- 데스크톱(폭 1100px 초과): 스크롤 없는 한 화면. 높이 660px 이상에서 잘리지 않습니다.
- 휴대폰·좁은 창: 판정 → 지표 → 타임라인 순서의 세로 화면.
- 색은 현재 판정(큰 글자)과 보류·멈춤에만 씁니다. 진행(Go)은 차트에서 회색입니다.
- 반전 간격 기준선 5초·120초는 `src/gate/rules.py`의 rule-v0.1 기본값과 같습니다. 기준을 바꾸면 `index.html` 맨 위 상수도 함께 바꿉니다.
- 판정별 반전 간격·사유, A 정지 구간, LLM 선택지·응답 시간·호출 수, 압력·조도 상태는 `scripts/rpi5/judge_relay.py`가 함께 보냅니다. 이전 중계 스크립트로도 화면은 뜨지만 이 값들은 비어 보이므로, 현장 노트북은 최신 스크립트로 실행합니다.

## 현장 연결

1. Pi는 기존 ESP/Matter Wi-Fi를 유지합니다.
2. 관리자 노트북은 유선 SSH 터널로 Pi `/operator`에 연결합니다.
3. 같은 노트북이 회의실 Wi-Fi로 인터넷에 연결합니다.
4. `scripts/rpi5/judge_relay.py`가 로컬 터널의 `/events`를 읽어 Vercel로 상태를 보냅니다.
5. 심사관 QR에는 Vercel의 `/` 주소만 넣습니다.

외부 중계가 끊겨도 Pi 허브, Matter Command, 관리자 화면에는 영향이 없습니다.

## 자동 재시작 실행

터널과 릴레이는 각각 창 하나에서 `scripts/rpi5/demo_links.ps1`로 띄웁니다. 프로세스가 끝나면 3초 뒤 다시 시작합니다.

```powershell
.\scripts\rpi5\demo_links.ps1 -Part tunnel   # 기존 18081 터널 창은 먼저 닫기
.\scripts\rpi5\demo_links.ps1 -Part relay    # 실행 직전 토큰을 클립보드에 복사
```

- 터널: SSH keep-alive 5초×3회. Wi-Fi가 끊기면 약 15초 안에 종료 후 재연결합니다.
- 릴레이: 발행 실패(네트워크·503)는 1→10초 간격으로 재시도하고 종료하지 않습니다. `http_403_token_rejected`가 보이면 토큰이 Vercel `JUDGE_INGEST_TOKEN`과 다른 것이므로 30초 간격으로만 재시도합니다.
- Pi 스트림이 5초 이상 조용하면(`source_stale`) 발행을 멈춥니다. 멈춘 화면을 실시간처럼 보내지 않고, 심사관 화면이 "연결 지연"을 표시하게 둡니다.
- 로그는 상태가 바뀔 때와 60초마다 한 줄만 찍습니다. 토큰은 출력하지 않습니다.
