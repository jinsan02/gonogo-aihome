# SQLite 원본·판정·운영 기록

2026-10-16 · Part 2. 원본 payload를 고치지 않고 파생 이력을 별도 테이블에 연결한다.

| 파일 | 구현 |
|---|---|
| [contracts.py](contracts.py) | RawTraceReceipt·TraceAssessment 계약 |
| [sqlite_store.py](sqlite_store.py) | 원본 commit → 형식·순번 평가, 미평가 원본 재처리, Registry 후보 |
| [decision_store.py](decision_store.py) | episode·특징·추론·Gate·Hold·A 조치·운영 marker |

`save_raw`는 원본만 commit하고, `process_pending`은 평가를 수행하며, `record`는 둘을 순서대로 호출한다. 중복·충돌도 각각 원본 행을 보관하지만 새 Interaction으로 중복 판정하지 않는다. commit 실패는 예외로 전파한다. MQTT PUBACK은 이 DB 저장 완료와 다르다.

DB는 단일 writer다. 모듈 자체는 브로커·USB·Matter 명령을 열지 않는다. 스키마는 [internal-schema-v0.1.sql](../../../configs/rpi5/internal-schema-v0.1.sql), 테이블 설명은 [정규화 설계](../../../docs/rpi5/normalized-schema.md)를 본다. 현재 스키마에는 온라인 특징을 저장하는 `feature_vectors`도 포함된다.

원본·수신시각·순번·Registry 버전과 특징 68바이트, 위험/엔진/지연, 판정·허용 선택지·LLM 결과, pause·장면 조작이 연결된다. MQTT 단절·ESP 오프라인은 Pi journal에도 남기므로 [오프라인 export](../../train/README.md)에서 DB와 journal을 함께 사용한다.

scene reset은 원본·누적 호출 수를 삭제하지 않는다. 원본 DB·journal·export는 Git 밖에 보관한다. 용량 자동 정리·무손실 운영 보장은 구현된 것으로 취급하지 않는다.

검증: [test_sqlite_trace_recorder.py](../../../tests/test_sqlite_trace_recorder.py), [test_internal_schema.py](../../../tests/test_internal_schema.py), [test_feature_export.py](../../../tests/test_feature_export.py).
