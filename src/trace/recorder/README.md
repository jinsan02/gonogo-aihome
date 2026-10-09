# 원본·판정·운영 기록 보관

원본 Trace는 수정하지 않고, Pi의 표시명·판정·추론·LLM·pause 결과는 연결된 별도 기록으로 둡니다. [Pi 내부 데이터 계약](../../../docs/rpi5/internal-data-contract.md)의 `RawTraceReceipt`·`TraceAssessment` 메모리 타입과 순수 평가 함수가 있습니다. `SQLiteTraceRecorder`는 원본 bytes를 먼저 SQLite `raw_receipts`에 commit하고, 그 뒤 형식·순번 검사를 `interaction_traces`와 `receipt_assessments`에 원자적으로 기록합니다. 이 단계의 실행은 테스트용 임시 DB만 사용하며 Dataset는 생성하지 않습니다.

`save_raw(receipt)`는 원본만 commit하므로 그 반환 이후에만 전송 계층의 저장 완료를 알릴 수 있습니다. `process_pending()`은 저장된 원본의 형식·순번을 별도 평가하며, `record(receipt)`는 둘을 연달아 수행하는 편의 함수입니다. 검사 중 장애가 나면 원본만 남으며 다음 시작 시 미평가 수신을 순서대로 복구합니다. DB가 가득 차거나 원본 commit이 실패하면 예외를 전달하므로 수신 어댑터는 성공 응답을 보내면 안 됩니다. `valid`와 `source_evidence=device_claim_only`는 CASE 인증 증거가 아닙니다. 중복·충돌 수신도 원본 행을 각각 남기되 새 Interaction으로 취급하지 않습니다. SQLite 단일 writer이며 외부 브로커·USB를 열거나 자동화·Gate를 호출하지 않습니다.

예정 기록:

- Trace 참조 `(device_id, boot_id, seq)`와 session/episode.
- source registry 버전, 설정/프로그램/모델 식별자.
- risk/confidence, 엔진·ai_source, infer_us/rtt_ms, 판정 근거와 Safety Gate 결과.
- Hold request, 허용 답, 응답/timeout/늦은 답·적용 여부, 호출 수.
- 장면 구분과 A pause 해제의 운영 marker.

PR #10 라벨 보완안에 필요한 기록은 다음과 같이 남깁니다(2026-10-09). 라벨 export는 [학습 경계](../../train/README.md)를 봅니다.
- 원본: seq/mono_ms와 Pi 수신 시각.
- 개입: pause 적용·해제(`automation_actions`), 장면 구분·수동 해제(`operation_markers`).
- 관측 범위: 허브 실행 시작(장면 없는 episode)과 정상 종료(episode 종료 시각).
- 판정 순간의 특징값(`feature_vectors`).
- 연결 단절과 ESP 오프라인: hub journal에만 남습니다. 미래 15초가 완전하게 관측됐다는 근거 없이 '추가 Command 없음'을 label 0으로 만들지 않습니다. label/null과 제외 사유 계산은 오프라인 `src/train` 작업이며 원본을 고치지 않습니다.

장면 reset은 원본과 누적 호출 수를 삭제하지 않습니다. 보관 경로는 로컬 개발 시 무시된 `tmp/` 등, Pi에서는 권한 제한된 운영 경로로 정합니다. 운영 DB 경로·파일 권한·credential/개인정보 마스킹·보관 기간·용량 경보는 배포 전에 정해야 합니다. 현재의 disk-full 대응은 예외 전파/성공 응답 금지까지이며 자동 정리·재시도 큐는 미구현입니다. 평가용 원본과 Dataset export는 별도 승인/원장으로 관리합니다.
