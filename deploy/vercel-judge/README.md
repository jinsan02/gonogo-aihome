# 심사관용 Vercel 화면

2026-10-16. PR #26 디자인과 #27 Go 초록 표시가 main에 반영됐다. 정적 HTML/JS와 Vercel 서버리스 API이며 프런트엔드 프레임워크·빌드 단계는 없다. 관리자 화면은 [Pi /operator](../../rpi5/dashboard/README.md)에 있다.

| 경로·파일 | 역할 |
|---|---|
| [index.html](index.html) / | 읽기 전용 심사관 화면·상태 조회 |
| [api/publish.js](api/publish.js) /api/publish | 릴레이 POST, Bearer 수신 토큰 검증 |
| [api/state.js](api/state.js) /api/state | 최신 스냅숏 GET, cache 금지·연결 지연 표시 |
| [api/_store.js](api/_store.js) | Redis REST 읽기/쓰기, 최신 상태 TTL 20초 |
| [vercel.json](vercel.json) | 보안 헤더 |

화면은 Go 초록·Hold 노랑·No-Go 빨강을 일관되게 쓰며 판정 근거·타임라인·Nordic 참고값·LLM 호출·A 조치를 보여 준다. 데스크톱 한 화면 구성이며 좁은 창은 세로 배치다. 모든 기기/뷰포트의 육안 검증 완료를 주장하지 않는다.

## 환경과 연결

- Vercel 수신 토큰: JUDGE_INGEST_TOKEN.
- Redis: `UPSTASH_REDIS_REST_URL` + `UPSTASH_REDIS_REST_TOKEN`, 또는 `KV_REST_API_URL` + `KV_REST_API_TOKEN`. 쓰기 권한이 필요하며 read-only token으로 대체하지 않는다.
- 릴레이 환경변수: GONOGO_JUDGE_INGEST_TOKEN. Git·QR·브라우저 JS·관리자 운영 토큰과 혼용하지 않는다.

Pi가 /events를 제공하고 노트북 [judge_relay.py](../../scripts/rpi5/judge_relay.py)가 비식별 상태를 HTTPS로 전송한다. 노트북↔Pi는 SSH 터널로 연결할 수 있고 유선 여부보다 실제 IP 도달·포트·터널 유지가 중요하다. 심사관은 Vercel URL에 인터넷으로 접속하므로 같은 LAN일 필요는 없지만, 릴레이 노트북에는 Pi 접근과 인터넷이 모두 필요하다.

Redis의 마지막 발행 시각이 5초를 넘으면 connected=false, 저장 키는 20초 뒤 만료된다. **현재 main은 릴레이 발행 시각을 기준으로 확인하며 원본 Pi 데이터 신선도와 동일하지 않다.** SSE 재접속은 있으나 publish 실패 복구·source-stale 보강은 미반영 안정화 브랜치에 있어 후속 검토 대상이다. 사이트가 열린다는 사실만으로 live 수신 정상이라고 판단하지 않는다.

외부 화면은 읽기 전용이며 Vercel 장애가 Matter 제어 경로를 호출하지 않는다. 현재 가동/배포 상태는 이번 문서 갱신에서 조회하지 않았다. 공개 주소는 [gonogo-judge.vercel.app](https://gonogo-judge.vercel.app/), 운영·잔여 검증은 [#28](https://github.com/jinsan02/gonogo-aihome/issues/28)을 본다.
