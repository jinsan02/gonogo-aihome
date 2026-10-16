# 비교 평가 경계

2026-10-16 · Part 2. 현재 Python 평가 실행기는 없고 패키지 경계와 [A/B/C/D/E 평가 계획](../../docs/experiments/evaluation-plan.md)을 보관한다. 개별 집계 도구 [report.py](../../scripts/rpi5/report.py)·[llm_bench.py](../../scripts/rpi5/llm_bench.py)는 운영 도구 폴더에 있다.

동일한 기록·정답·설정·세션 분할에서 호출 수, False Pause, 지연, 출처 오분류·누락 등을 비교해야 한다. 합성 정확도·보드 점수 일치·실물 통합 1회는 서로 다른 근거다. Tiny AI가 Rule보다 낫거나 Hold LLM이 추가 가치를 냈다는 전체 비교 결과는 아직 없다.

후속 검증은 [#28](https://github.com/jinsan02/gonogo-aihome/issues/28). 실행 전 원장에 계획을 등록하고 결과·원본·데이터셋은 Git 밖에 보관한다. 이번 문서 갱신은 실험 실행 권한을 추가하지 않는다.
