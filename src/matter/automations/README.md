# 독립 자동화 A/B

2026-10-16 · Part 2. [routine.py](routine.py)의 상태기계와 [demo.py](demo.py)의 A/B 조건 조합이 구현돼 있다.

| 자동화 | 자기 조건과 동작 | 조정 권한 |
|---|---|---|
| A | 재실=true + 어두움 + Light OFF → 조건 재확인 → ON | 연동·다음 Command 생성 pause 가능 |
| B | 수면/누움 + Light ON → 조건 재확인 → OFF | 비연동·pause 불가 |

상대 Routine이나 숨겨진 조건을 읽지 않는다. 재실은 시연용 true 고정이며 실제 재실 센서가 아니다. 상태는 idle/armed/awaiting_state/paused로 구분하고 생성 직전에 조건·조명·pause를 다시 확인한다.

기본 재확인 대기는 1.5초, Safety Gate의 A pause는 60초다. 대기 설정과 실제 chip-tool 왕복/조명 전환 지연은 다르다. 이미 Controller로 넘긴 Command를 회수하지 않으며 pause 만료·수동 해제를 기록한다.

검증: [test_automations.py](../../../tests/test_automations.py), [test_hub_demo.py](../../../tests/test_hub_demo.py). 실물 A/B·통합 결과는 [원장](../../../experiments/registry.csv), 미검증 재현성은 [종료 정리](../../../docs/project-closeout-2026-10-16.md)를 본다.
