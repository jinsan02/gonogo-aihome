# README 그림 원본과 검증 범위

2026-10-16 · 문서 분류 A(기존 구현 설명). 코드·설정·장치·배포는 바꾸지 않았다.

## 그림

| 원본 · 표시용 | 설명 | 근거 |
|---|---|---|
| `system-flow.mmd` · `system-flow.svg` | Matter 제어, MQTT Trace/센서, USB VCOM 추론, 노트북 릴레이·심사관 화면. A/B Controller와 허브는 같은 Pi | [실물 구조 설명](../demo-system-presentation-guide-ko.md), [Pi 조립](../../../rpi5/app/README.md), [Vercel 경로](../../../deploy/vercel-judge/README.md) |
| `decision-boundary.mmd` · `decision-boundary.svg` | 유효한 Trace → Rule → Go/No-Go/Hold. A 정지는 Safety Gate, LLM은 본선 허용 선택지만. 지연 격리는 별도 그림 | [Pi Hub](../../../rpi5/app/hub.py), [Rule](../../../src/gate/rules.py), [Safety](../../../src/gate/safety.py), [Hold](../../../src/agent/README.md) |
| `replay-isolation.mmd` · `replay-isolation.svg` | 통신 복구 뒤 늦게 도착한 기록은 보존하되 새로운 제어의 근거로 쓰지 않음 | `hub.py`의 `delayed_delivery`, [실험 원장](../../../experiments/registry.csv) `EXP-2026-10-10-pi-reconnect-02` |

SVG는 GitHub에서 바로 볼 수 있는 정적 그림이며 Mermaid가 수정 원본이다. 별도 외부 이미지·차트 서비스에 비공개 소스를 보내지 않았다. 색 외에 글자와 화살표로 의미를 표시한다. 밝은 배경·짙은 글자를 사용해 다크 모드에서도 그림 내부 대비가 유지되게 했다.

## 읽을 때 주의

- 시스템 그림은 연결 관계를 요약한 것이며 전체 호출 순서나 동시성 보장도는 아니다. A/B Controller와 Pi 허브를 서로 다른 기기로 읽지 않는다. LLM과 제어 권한은 판정 그림을 함께 본다.
- 현재 Matter Command는 정상 처리한다. No-Go는 안전 조건이 허용할 때 연동 A의 다음 Command 생성만 정지하며 B는 정지시키지 않는다.
- Nordic의 반복 위험·confidence는 별도 기록이다. Tiny AI가 A 정지를 결정하거나 Rule보다 우수하다는 뜻이 아니다.
- 본선 Hold 선택지는 `ignore / wait / notify`. 계약상 최대 후보의 `pause`와 현재 본선 subset을 섞지 않는다.
- Go는 이 판정에서 개입하지 않는다는 뜻이다. 모든 입력 품질이 정상임을 보장하지 않는다.
- 통신 복구 그림은 지연 기록의 처리 경계다. 모든 통신 장애·재시도 상황의 신뢰성을 입증하는 결과가 아니다.

## 수치 그래프를 추가하지 않은 이유

CASE 90/90·LOCAL 10/10은 출처 대조, 20/20은 보드 연결 시험, 118 μs는 보드 추론, 10.5 ms는 USB 왕복 중앙값, 1.284초는 통합 실물 1회 Hold 응답이다. 서로 다른 표본·구간이라 하나의 정확도·지연 그래프로 합치지 않았다. 합성 test 84.65%와 PC↔보드 947/947도 실물 정확도 그래프에 쓰지 않는다. 같은 조건의 비교 실험이 확보되면 원장과 함께 별도 그래프로 추가한다.

기존 `docs/team/figures/`의 10/10 실패·타이밍 그림은 그대로 보존했다. 그 수치나 목표 스케줄을 10/13 통합 성공 실측으로 바꾸지 않았다.

## 생성·갱신

사용자 공통 `pretty-mermaid` 스킬의 `beautiful-mermaid` 렌더러로 생성했다. Mermaid 문안 변경 → SVG 재생성 → 렌더 이미지로 한글·선·분기 확인 → 루트 README의 대체 텍스트·링크를 함께 확인한다. 프로젝트 패키지에 렌더러 의존성을 추가하지 않았다.

README의 한국어 문장만 `humanize-korean` 기술 문서 기준으로 국소 윤문했다. 표·수치·코드·링크·조건을 접기 영역으로 옮긴 편집과 새 그림·수상 기록 추가는 윤문 변경률과 별도로 검증했다.
