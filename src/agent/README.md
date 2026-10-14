# Hold 전용 Local Small LLM

Part 2 담당. LLM은 자유 행동 생성기나 Matter Controller가 아닙니다. 입력은 관측된 Interaction 기반 구조화 근거·request/episode·Safety Gate 허용 subset입니다. 출력은 허용 행동 하나와 제한된 설명이며 검증 후 Gate로 반환합니다.

시연 subset: `wait`, `notify`, `ignore`. 2.5초 응답 제한과 timeout 기본 wait는 시연 v1.1의 팀 최종 확인 전 권장안입니다. `contracts.py`는 request/episode/decision ID, 구조화 Interaction 근거, 허용 subset, monotonic deadline과 늦은/잘못된 답의 **적용 가능성**만 순수 함수로 검사합니다.

2026-10-09 현재 구현:

- `backend.py`: loopback `llama-server` 호출(JSON schema 제약, `temperature 0`).
- `prompt.py`: `hold-prompt-v2`.
  - 허브가 계산한 사실 한 줄 + 예시 2개, 약 175토큰.
  - 정답 기준 `hold-spec-v2`(`reference_answer`): 교대 2회 이상이면 notify, 아니면 wait.
  - 노트북 LFM 33문항 기준 정확도 0.58 → 1.00.
  - 화면 이유는 패턴별 고정 한국어 문장입니다. Tiny AI 값은 답을 바꾸지 못해 넣지 않습니다.
- `hold_service.py`: 비동기 호출, 동시에 1건만 처리. `HoldRecord.called`가 실제 호출 여부를 기록해 "호출 안 함"과 "응답 시간 초과"를 구분합니다.
- `supervisor.py`: 상태 감시, 예열, 연속 실패 시 일시 차단. 서버가 재시작해 예열되면 실패 횟수를 0으로 되돌립니다.
- 적용: 허브는 `notify`가 채택되면 **로컬 화면 알림**만 띄웁니다. `wait`/`ignore`는 실행하는 동작이 없습니다.
- 선정 모델: LFM2.5-1.2B-Instruct Q4_K_M ([선정 문서](../../docs/rpi5/sllm-selection.md)). Pi 지연은 아직 측정하지 않았습니다.

필수 테스트: Go/No-Go 호출 없음, 허용 외 행동·형식 오류 거부, timeout, No-Go/reset 후 stale 답 실행 금지, prompt 내 외부 데이터는 명령이 아니라 근거로 취급. '무시'는 이후 Rule 반복 검출을 해제하지 않습니다. 위험한 device 제어·B pause·임의 셸 실행을 허용하지 않습니다.
