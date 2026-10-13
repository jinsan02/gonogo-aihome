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

## 현장 연결

1. Pi는 기존 ESP/Matter Wi-Fi를 유지합니다.
2. 관리자 노트북은 유선 SSH 터널로 Pi `/operator`에 연결합니다.
3. 같은 노트북이 회의실 Wi-Fi로 인터넷에 연결합니다.
4. `scripts/rpi5/judge_relay.py`가 로컬 터널의 `/events`를 읽어 Vercel로 상태를 보냅니다.
5. 심사관 QR에는 Vercel의 `/` 주소만 넣습니다.

외부 중계가 끊겨도 Pi 허브, Matter Command, 관리자 화면에는 영향이 없습니다.
