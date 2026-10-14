# Tiny AI 입력·추론 계약

Part 2·3 공동 리뷰. [Pi↔nRF 계약 v1.0](../../docs/handoff/pi5-nrf54-contract.md)은 Part 3 승인 대기 합의안이며, 승인·실물 확인 없이 구현 완료로 표현하지 않습니다.

- [features/](features/README.md): Pi의 온라인 Feature Builder. 학습 모델은 만들지 않음.
- [clients/](clients/README.md): nRF 추론 호출·프레임·응답·timeout 경계.
- 향후 승인된 Pi fallback inference는 이 경계에 두되, 모델 파일은 Git에 올리지 않음.

출력은 반복 위험 `p_repeat`와 `confidence`입니다. 계약 v1의 confidence는 `|2p-1|` 계열의 편향 정도이며 독립적인 정답 확률이 아닙니다. Go/No-Go/Hold 및 Safety Gate 결정은 `src/gate`입니다. 학습과 라벨 계산은 `src/train`입니다. Source Kill Test 전에는 mock/계약만 준비합니다.

PR #10 정수 보완: `p_hat=p_q/255`, `c_q=abs(2*p_q-255)`, `c_hat=c_q/255`. 최솟값은 1/255이며 p=0.5도 전송에서는 0이 아닙니다. 동일 p_q의 변환만 일치하며 서로 다른 모델 출력의 confidence가 같다고 보장하지 않습니다. 미래 label/null은 온라인 입력이 아닙니다.
