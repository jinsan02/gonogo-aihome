# 독립 자동화 A/B

자동화는 센서와 Light 상태만 보고 동작하며 상대 Routine을 참조하지 않습니다.

```text
A: occupancy=true AND ambient_dark=true AND Light OFF → 조건 재확인 → ON
B: sleep_mode=true AND Light ON → 조건 재확인 → OFF
```

시연 권장 재확인 지연은 1.5초, A pause는 60초입니다. 미측정 설정값이며 계약/리허설에서 확정합니다. 재실은 시연에서 true로 고정하되 화면 설명에 공개합니다. B는 유지형이며 눕힘 순간에만 한 번 실행하는 트리거가 아닙니다.

Gate/Coordinator가 A pause를 요청하면 **이미 실행 중인 Matter Command가 아니라, 아직 생성되지 않은 다음 Command**를 멈춥니다. 예약된 작업도 생성 직전에 pause·조건을 재확인하도록 설계합니다. B에는 이 pause 경로를 연결하지 않습니다. 명령 생성/전송 경계의 경쟁 상태는 V6에서 검증합니다.

예정 테스트: 각각 단독 정상 동작, 동시 조건 반복, A pause/만료/수동 해제, B 비연동, 가상 시계에서 1.5초 경계. Go/No-Go 판정 자체는 `src/gate`에 둡니다.
