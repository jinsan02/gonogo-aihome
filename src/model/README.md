# Tiny AI 특징·추론 경계

2026-10-16 · Part 2/3 공동 경계. [Pi↔Nordic 계약](../../docs/handoff/pi5-nrf54-contract.md) #10/#13 보완이 반영됐고 Pi USB 추론 20/20 근거가 있다.

- [features/](features/README.md): Pi 온라인 특징 68개 생성. 학습하지 않는다.
- [clients/](clients/README.md): 프레임 검증·USB 시리얼·Nordic 요청/응답·장애 처리.

출력은 `p_repeat`와 `confidence`. 계약 v1은 `p=p_q/255`, `c_q=abs(2*p_q-255)`, `confidence=c_q/255`다. confidence는 양자화 점수의 편향 정도이며 보정된 정답 확률이나 정확도가 아니다.

탑재 모델은 MLP 68→8→1, 561 parameters, Axon int8, model ID `0x61F42F04`다. 모델 가중치·Nordic 빌드 프로젝트는 이 Python 경계에 포함하지 않는다. [모델 카드](../../docs/experiments/nrf54-handoff68-n5-draft-v2-model-card.md)에 수치와 한계가 있다.

최종 Go/No-Go/Hold·Safety Gate는 [gate/](../gate/README.md), 학습용 라벨·export는 [train/](../train/README.md)다. 실제 Pi fallback 모델이 없으면 숫자를 만들지 않고 Rule-only/unavailable로 표시한다.
