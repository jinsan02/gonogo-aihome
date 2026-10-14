# 심사관용 Vercel 화면

프레임워크와 빌드 단계가 없는 읽기 전용 시연 화면입니다. 심사관 개인 휴대폰과 QR 배포 대신 별도 노트북 또는 외부 모니터에서 16:9 한 화면으로 보여 주는 구성을 우선합니다. 관리자 화면과 실제 제어는 Pi의 `/operator`에 남겨 두고, 노트북 릴레이가 비식별 상태만 HTTPS로 전송합니다.

## 경로

- `/`: 심사관용 정적 화면
- `/?preview=1`: 실제 제어와 분리된 A·B·C 장면 선택 미리보기
- `/?preview=abc`: A → B → C Hold → C No-Go 자동 재생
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
5. 별도 노트북에서 Vercel의 `/` 주소를 전체 화면으로 열고 1280×720 이상 해상도에서 표시합니다.

외부 중계가 끊겨도 Pi 허브, Matter Command, 관리자 화면에는 영향이 없습니다.

## 화면 원칙

- 세로 스크롤 없이 한 화면에서 현재 판단, 이유, Interaction, nRF·LFM 근거를 확인합니다.
- 화면은 읽기 전용이며 제어 버튼과 운영 토큰을 노출하지 않습니다.
- 외부 웹 폰트를 받지 않고 시스템 한글 글꼴을 사용해 현장 네트워크 영향을 줄입니다.
- 발표자료와 같은 신호등 색상만 상태 강조에 사용합니다: Go `#2BB673`, Hold `#FFC943`, No-Go `#FF5A3C`.
- A/B/LOCAL 출처는 색이 아니라 글자로 구분해 화면의 의미 색상을 늘리지 않습니다.
- 압력·조도는 자동화 입력이며 반복 위험 판정 입력이 아님을 화면에 명시합니다.
- 미리보기 수치는 원본 로그가 아니라 실험 원장에 기록된 A·B·C 실측 흐름을 바탕으로 만든 더미 데이터입니다.
