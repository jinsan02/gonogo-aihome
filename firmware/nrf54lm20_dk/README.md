# Part 3 — nRF54LM20B DK 추론 타깃

2026-10-16 · 담당 @Ldg48. 본선에서는 실제 Nordic 보드의 Axon NPU 추론을 Pi USB VCOM으로 사용했다. 이 폴더는 아직 보드 빌드 프로젝트·모델 가중치·flash 바이너리를 포함하지 않는다.

| 항목 | 확인된 기록 |
|---|---|
| 연결 | Pi USB VCOM, 기본 115200 8N1, /dev/gonogo-nrf |
| 펌웨어·모델 | fw 0x402, Axon model ID 0x61F42F04 |
| 입력·출력 | feature_spec 1, 68개 정수 입력 → p_repeat·confidence·infer_us |
| 탑재 MLP | 68→8(ReLU)→1, 561 parameters, int8 2,576 bytes |
| Pi 실물 | 요청 20/20, 보드 118 μs, RTT 중앙값 10.5 ms·최대 12 ms |
| Neuton | 계약은 수용하지만 해당 본선 펌웨어에는 미탑재 |

합성 test 762행 정확도 84.65%와 PC↔보드 점수 947/947 일치는 서로 다른 지표다. 실제 집 정확도나 Pi에서의 947개 전수 재측정으로 해석하지 않는다. confidence도 보정된 정답 확률이 아니다.

읽을 문서: [USB·프레임 계약](../../docs/handoff/pi5-nrf54-contract.md), [모델 카드](../../docs/experiments/nrf54-handoff68-n5-draft-v2-model-card.md), [Pi 특징/클라이언트](../../src/model/README.md), [실물 원장](../../experiments/registry.csv).

전원 직후 RESET 전 무응답, 정확한 NCS/빌드 재현과 별도 자산 확보는 [#28](https://github.com/jinsan02/gonogo-aihome/issues/28)의 후속 항목이다. 이 설명만으로 flash/빌드 재현 완료를 주장하지 않는다. 최종 정책·A pause는 Pi이며 Matter/Joint Fabric을 Nordic에서 구현한 것은 아니다.
