# Handoff: 파트 간 계약

이 폴더는 3파트(`docs/team/parts.md`)가 서로를 기다리지 않고 동시에 개발하기 위해 **먼저 합의해야 하는 인터페이스**를 정리합니다.

| 문서 | 경계 | 담당 |
|---|---|---|
| [`pi5-esp32-contract.md`](pi5-esp32-contract.md) | Part 2 (Pi 5) ↔ Part 1 (ESP32-S3): ① Matter 제어, ② Trace 전송, LOCAL 입력, Kill Test | Part 1 + Part 2 |
| [`pi5-nrf54-contract.md`](pi5-nrf54-contract.md) | Part 2 (Pi 5) ↔ Part 3 (nRF54LM20B): ③ 추론 프로토콜, 특징 벡터, 모델과 데이터 전달 | Part 2 + Part 3 |
| [`examples/`](examples/) | 위 계약의 예시 메시지. `tests/test_handoff_examples.py`가 스키마와 맞는지 검사합니다 | 공동 |

## 현재 상태

- 시연 v1.1과의 차이는 [본선 시연 이해 동기화](https://github.com/jinsan02/gonogo-aihome/blob/codex/rpi5-recorder/docs/team/demo-sync-v1.1.md)의 7절과 [RPi5 연동 설명서](https://github.com/jinsan02/gonogo-aihome/blob/codex/rpi5-recorder/docs/rpi5/integration.md)에 정리했습니다. 판정 위치·조명 GPIO는 Part 1과 정렬이 필요합니다. 이 안내는 실물 검증 완료를 뜻하지 않습니다. 출처 Kill Test는 기준선 A→B→A 30회 반복을 유지합니다.
- 문서별 상태(2026-10-09): 이 브랜치의 Pi↔ESP 파일은 **v0.1 제안**이며 별도 [PR #11](https://github.com/jinsan02/gonogo-aihome/pull/11)에 **v0.2 제안·Part 1 답변 대기**가 있습니다. Pi↔nRF v1.0의 N1~N6/N13 보완 내용은 [Part 3 댓글 동의](https://github.com/jinsan02/gonogo-aihome/pull/10#issuecomment-6073941694)를 받았고, 이 후속 PR(브랜치 `docs/nrf54-contract-v1.1`)로 main에 반영합니다. 실물 검증은 남았습니다.
- PR #10의 기존 formal review는 **CHANGES_REQUESTED**입니다. 댓글의 내용 합의와 GitHub 보완 반영·실물 검증을 구분합니다. [반영 기록](https://github.com/jinsan02/gonogo-aihome/blob/codex/rpi5-recorder/docs/rpi5/pr10-review-followup.md).
- 기준선(`docs/PROJECT_BASELINE.md` v1.1)에 있는 내용과 **새로 제안하는 내용을 항목마다 구분**했습니다.
  - `[기준선]`: 이미 정해진 내용. 바꾸려면 기준선 절차를 따릅니다.
  - `[제안]`: 이 문서가 처음 제안하는 내용. 합의가 필요합니다.
  - `[확인]`: 실물·SDK로 검증해야 결정할 수 있는 내용.
- 각 문서 끝의 **결정 항목 표**가 M1(계약 합의, 10/07) 대상입니다.

## 합의 절차

1. 관련 파트 담당자가 결정 항목마다 동의, 수정 제안, 보류 중 하나를 PR 리뷰나 이슈 댓글로 남깁니다.
2. 모든 항목이 합의되면 문서 머리의 버전을 **v1.0**으로 올리고 상태를 `합의`로 바꿉니다.
3. 이후 변경은 `contract` 라벨을 붙인 PR로만 하며, 관련 파트 담당자 모두의 리뷰가 필요합니다. 버전은 호환이 깨지면 major, 필드 추가처럼 호환되면 minor를 올립니다.
4. 합의 전에는 각 파트가 이 문서의 v0.1 제안대로 mock을 만들어 개발합니다. 제안이 바뀌면 mock도 함께 고칩니다.

## 공통 원칙

- 기기는 판단하지 않습니다. 판정(Go·No-Go·Hold), 기준값, Safety Gate는 모두 Pi(`src/gate`)에 있습니다.
- 기기가 보내는 데이터에 **A/B 라벨을 넣지 않습니다.** A/B는 Pi가 등록 기록(Source Registry)으로 붙입니다. 가짜 Source label 금지 원칙을 지키기 위해서입니다.
- 숨겨진 자동화 정보(재실, 어두움, 수면 등)는 기기 Trace와 모델 입력에 들어가지 않습니다.
- 자격증명(Wi-Fi, MQTT 비밀번호, Fabric 저장소), 데이터셋, 모델 가중치는 Git에 올리지 않습니다.
