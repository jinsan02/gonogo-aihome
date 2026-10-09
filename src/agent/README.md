# Hold 전용 Local Small LLM

Part 2 담당. LLM은 자유 행동 생성기나 Matter Controller가 아닙니다. 입력은 관측된 Interaction 기반 구조화 근거·request/episode·Safety Gate 허용 subset입니다. 출력은 허용 행동 하나와 제한된 설명이며 검증 후 Gate로 반환합니다.

시연 subset: `wait`, `notify`, `ignore`. 2.5초 응답 제한과 timeout 기본 wait는 시연 v1.1의 팀 최종 확인 전 권장안입니다. `contracts.py`는 request/episode/decision ID, 구조화 Interaction 근거, 허용 subset, monotonic deadline과 늦은/잘못된 답의 **적용 가능성**만 순수 함수로 검사합니다. 실제 LLM 호출, Safety Gate의 선택지 생성, 응답 적용은 아직 없습니다. [Pi H0 결정안](../../docs/rpi5/host-runtime.md)은 네이티브 `llama-server`와 사용자 지정 **Qwen2.5 1.5B Q4_K_M 잠정 기준**을 기록했습니다. [후보 조사](../../docs/rpi5/sllm-selection.md)의 품질/지연은 미검증이며 이번에는 다운로드·설치·호출하지 않습니다.

필수 테스트: Go/No-Go 호출 없음, 허용 외 행동·형식 오류 거부, timeout, No-Go/reset 후 stale 답 실행 금지, prompt 내 외부 데이터는 명령이 아니라 근거로 취급. '무시'는 이후 Rule 반복 검출을 해제하지 않습니다. 위험한 device 제어·B pause·임의 셸 실행을 허용하지 않습니다.
