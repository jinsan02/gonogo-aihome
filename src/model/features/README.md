# 온라인 Feature Builder

Pi가 입력 벡터를 만들고 nRF는 추론만 하는 현재 계약 합의안을 따릅니다. 구현 전 Part 3 승인 및 골든 벡터 정합성 검토가 필요합니다.

핵심 계약: `feature_spec=1`, 최근 K=8 Interaction, 총 N=68 int8(0~127) 값. device/boot/target별 창, 부족한 기록 앞쪽 zero padding, 현재 Interaction의 기기 단조 시각 기준입니다. `rate_30s`는 8개 창으로 제한하지 않는 최근 30초 이력을 사용합니다.

상세 feature와 양자화 식은 [계약 5장](../../../docs/handoff/pi5-nrf54-contract.md)을 단일 기준으로 사용합니다. A/B 이름, Routine, 조도·압력·수면·재실 조건은 입력하지 않습니다. TOGGLE은 post_state로 방향을 계산합니다.

다음 테스트: 경계 시간, zero padding, boot 변경, seq 누락, 출처 교대, TOGGLE, 정수 양자화·반올림, 오래된 기록 제외. 온라인/오프라인이 같은 정의를 재사용해야 하며 별도 학습용 계산식을 복제하지 않습니다.
