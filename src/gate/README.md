# Rule Gate · Safety Gate · Coordinator

Part 2 담당. 기존 `decisions.py`의 Go/No-Go/Hold와 최대 Hold 행동 후보를 유지합니다. 이 폴더는 transport와 free-form LLM 실행을 포함하지 않습니다.

세 책임을 분리해 구현합니다.

1. Rule/위험 판정: 관측된 Interaction 이력과 추론 결과로 Go/No-Go/Hold를 결정. 임계값은 검증 전 미확정.
2. Safety Gate: 사용자 허용, 저위험 기기, 최근 LOCAL, 높은 위험·confidence, A 연동 권한 확인.
3. Coordinator: 승인된 A pause/notify만 수행하고 요청·완료 시각을 기록. B 자동 정지나 현재 Matter Command 차단 없음.

Go/No-Go는 LLM 호출 0. Hold는 Safety Gate가 허용한 부분집합만 전달합니다. 시연안은 wait/notify/ignore, timeout은 wait이며 pause는 Rule No-Go 경로입니다. 기준선의 최대 후보 `ignore/wait/pause/notify`를 삭제하지 않습니다.

No-Go 이후 늦은 LLM 답이 정책을 덮어쓰지 않습니다. 장면 reset은 판정 창·episode만 비우고 원본·누적·A pause·B를 보존합니다. 위험 기기, 불명확한 Source, 미허용 자동화에 pause를 실행하지 않습니다. 세부 실패 상태/설정값은 구현 PR에서 명시합니다.
