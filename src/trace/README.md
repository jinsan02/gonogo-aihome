# Interaction Trace

Part 2 담당. 최소 계약은 기존 `schema.py`와 [JSON Schema](../../configs/interaction_trace.schema.json)를 유지합니다. `Source + Command + State + Timing`을 기록하며 상태 변화가 없는 Command도 잃지 않습니다.

- [ingest/](ingest/README.md): 외부 기록 수신·검증·중복·누락·순서 관리.
- [recorder/](recorder/README.md): 원본 보관과 Pi 판정/운영 기록의 연결.
- [source_review.py](source_review.py): R3의 기록 품질·출처 주장·A/B 등록 후보 판별. 인증 Source 증명이나 자동 정지 권한은 부여하지 않음.

기기는 authenticated Source metadata를 보내고 Pi는 등록 근거로 표시명을 붙입니다. A/B 라벨이나 AI 결과를 기기가 보낸 사실로 바꾸지 않습니다. CASE/GROUP/LOCAL을 구분하고, device/boot/target별 이력을 분리합니다.

학습과 feature export는 `src/train`, 평가 지표는 `src/eval`입니다. Recorder를 만들었다고 Dataset 생성이 자동 허용되는 것은 아닙니다.
