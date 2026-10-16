# 실험 원장과 계획

2026-10-16. [registry.csv](registry.csv)에 본선 준비 중 실물·모의·LLM bench·실패/재시험 메타데이터가 기록돼 있다. 비어 있는 골격이 아니다.

- 새 실행은 [templates/experiment.md](templates/experiment.md)로 질문·조건·비교군·기한·안전 기준을 정하고 원장에 등록한다.
- 코드 SHA·설정 경로·기기/모델 식별·측정 범위·원본 보관 위치와 실패 사유를 함께 기록한다.
- 생성 Dataset·모델·원본 DB/journal·대용량 출력은 Git에 넣지 않는다. 로컬 결과는 무시된 experiments/runs 또는 experiments/results 등에 둔다.
- done_with_issue 회차와 후속 수동 압력 조사도 보존한다. 성공한 회차만 남기거나 다른 시도의 수치를 합치지 않는다.

주요 기록은 P0 CASE 90/90·LOCAL 10/10, GROUP 5/5, 재전송 2/2, Pi↔Nordic 20/20와 10/13 통합 1회다. 마지막 원장 통합 회차와 10/15 현장 점검 댓글은 서로 다른 근거다.

전체 2분·3회 연속·실제 집 정확도·Tiny AI/LLM 비교 우월성은 미측정이면 미검증으로 둔다. [종료 정리](../docs/project-closeout-2026-10-16.md)·[평가 계획](../docs/experiments/evaluation-plan.md)·[모델 카드](../docs/experiments/nrf54-handoff68-n5-draft-v2-model-card.md)를 참조한다. 이번 설명 갱신은 원장 수치나 실험을 추가하지 않는다.
