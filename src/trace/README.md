# Matter Interaction Trace

2026-10-16 · Part 2. Source + Command + State + Timing을 원본과 파생 기록으로 분리한다. 상태가 변하지 않은 Command도 Trace로 보관한다.

| 파일·폴더 | 역할 |
|---|---|
| [schema.py](schema.py) | 기본 필수 필드·출처·명령 상수 |
| [interaction.py](interaction.py) | 판정용 InteractionRecord |
| [ingest/](ingest/README.md) | ESP trace/1 형식·순번·중복/충돌 검증 |
| [recorder/](recorder/README.md) | SQLite 원본 선저장·복구·정규화·판정/운영 이력 |
| [source_review.py](source_review.py) | 수신 품질과 Source 주장·Registry 후보 대조 |

parser·DB의 `valid`나 `device_claim_only`는 CASE 인증을 입증하지 않는다. 실물 P0 근거를 연결한 설정과 [Safety Gate](../gate/README.md)가 자동 정지 권한을 별도로 확인한다. CASE/LOCAL/GROUP과 device/boot/target 이력을 구분하며 가짜 A/B를 만들지 않는다.

수신 조립·지연 Trace의 live 판정 격리는 [rpi5/app/](../../rpi5/app/README.md), 학습용 export는 [train/](../train/README.md) 경계다. [JSON Schema](../../configs/interaction_trace.schema.json)·[내부 DB 스키마](../../configs/rpi5/internal-schema-v0.1.sql)·[루트 테스트](../../tests/README.md)를 함께 확인한다.
