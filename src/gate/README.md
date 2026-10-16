# Rule Gate·Safety Gate

2026-10-16 · Part 2. transport·LLM 실행과 분리된 결정론적 정책이다.

| 파일 | 구현 |
|---|---|
| [decisions.py](decisions.py) | Go/No-Go/Hold, 최대 Hold 행동 계약 |
| [rules.py](rules.py) | 실제 Interaction의 출처·방향·시간에 따른 Rule 판정 |
| [safety.py](safety.py) | A 다음 Command 생성 pause 허용 여부·Hold 선택지 필터 |

## 현재 판정

성공한 상태변화 CASE를 같은 device/boot/target의 직전 유효 CASE와 비교한다. 출처와 방향이 모두 반대일 때 5초 이하 No-Go, 5초 초과~120초 Hold, 더 길면 Go다. LOCAL/GROUP·실패·상태 미변경·동일 출처/방향 등은 사유와 함께 Go다. 이는 해당 판정에서 개입하지 않는다는 뜻이며 모든 품질이 정상이라는 뜻은 아니다.

안전 조건은 사용자 허용·저위험 기기·최근 LOCAL(기본 120초)·Rule No-Go·연동/정지 가능 A·Source 검증이다. live의 미검증 Source는 pause를 막고, mock Source는 mock 모드에서만 허용한다. A pause 기본값은 60초다. 현재 Matter Command와 B는 차단하지 않는다.

Tiny AI 위험·confidence는 현재 구현에서 참고값이다. **모델 점수가 A 정지를 직접 결정하지 않는다.** 실행·감사 기록은 [Pi Hub](../../rpi5/app/README.md)와 Routine이 맡는다.

본선 Hold 선택지는 ignore/wait/notify로 pause를 제외한다. 기준선 최대 후보 ignore/wait/pause/notify는 계약에 유지하며, Go/No-Go에는 LLM을 호출하지 않는다. 늦은 Hold 응답은 새 No-Go나 episode를 덮어쓰지 못한다.

검증: [test_gate_rules.py](../../tests/test_gate_rules.py), [test_hold_contracts.py](../../tests/test_hold_contracts.py), [test_hub_demo.py](../../tests/test_hub_demo.py).
