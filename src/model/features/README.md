# 온라인 Feature Builder

2026-10-16 · Part 2 생성/Part 3 계약. [spec_v1.py](spec_v1.py)에 구현됐으며 [골든 벡터](../../../docs/handoff/examples/nrf54-features-scene-b.json)와 Pi↔Nordic 실물 대조 근거가 있다.

- `feature_spec=1`, 최근 K=8 Interaction, N=68개의 int8 범위 0~127 값.
- 기록 8개×8개 특징(64) + 요약 4개. 부족한 과거 칸은 앞쪽 zero padding.
- device/boot/target별 창과 현재 Interaction의 기기 단조시각을 사용한다.
- `rate_30s`는 K=8로 자르기 전 최근 30초 전체 이력을 사용한다.
- TOGGLE 방향은 post_state로 계산한다. A/B 이름·Routine·조도·압력·수면·재실·미래 라벨을 넣지 않는다.

정확한 필드·양자화는 [계약 5장](../../../docs/handoff/pi5-nrf54-contract.md)을 따른다. 온라인 특징 bytes를 Recorder에 보관하고 오프라인 export가 그대로 읽으므로 학습용 계산식을 복제하지 않는다.

검증: [test_interfaces.py](../../../tests/test_interfaces.py), [test_handoff_examples.py](../../../tests/test_handoff_examples.py), [test_feature_export.py](../../../tests/test_feature_export.py). 합성 입력 일치는 실제 집 분류 성능이 아니다.
