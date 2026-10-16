# 3파트 역할과 저장소 경계

2026-10-16 · 기준선은 [PROJECT_BASELINE.md v1.1](../PROJECT_BASELINE.md), 현재 진행/실물 근거는 [종료 정리](../project-closeout-2026-10-16.md)다. 10/15 본선 시연은 종료됐고 남은 검증은 [#28](https://github.com/jinsan02/gonogo-aihome/issues/28)에 모았다.

## 파트별 책임

| 파트·담당 | 구현과 위치 | 하지 않는 일 |
|---|---|---|
| Part 1 ESP · @composedly13 | [firmware/esp32_s3](../../firmware/esp32_s3/README.md): 전구 Matter 처리·Source/LOCAL Trace, 압력·조도 MQTT | 최종 Gate 정책·LLM 판단 |
| Part 2 Pi · @jinsan02 | [rpi5](../../rpi5/README.md), [src](../../src/README.md): A/B 독립 Controller·자동화·기록·특징·Rule/Safety·Hold LLM·관리자 화면 | 임의 외부 B 정지·현재 Command 차단 |
| Part 3 Nordic · @Ldg48 | [Nordic 타깃 안내](../../firmware/nrf54lm20_dk/README.md), [model](../../src/model/README.md): Axon 추론·모델/특징 계약 | Matter 조명 직접 제어·최종 정책 |

Pi에는 전용 재실 센서 없이 occupancy=true를 고정했다. 압력·조도는 각각 B/A 자동화 조건이며 Tiny AI·Hold LLM의 원시 입력은 아니다. 특징 생성과 wire 계약은 Part 2·3가 함께 검토한다. 담당 변경은 CODEOWNERS와 함께 확인한다.

## 실제 연결

| 연결 | 본선 적용 | 근거 |
|---|---|---|
| Pi A/B → ESP 전구 | 별도 Fabric의 Matter CASE-unicast | P0 CASE 90/90·LOCAL 10/10 |
| ESP → Pi | Trace QoS 1, pressure/lux MQTT 5 Hz, status/Last Will | #14·#15, [ESP 적용 계약](../handoff/pi5-esp32-contract.md) |
| Pi ↔ Nordic | USB VCOM, 특징 68개·추론 응답 | [계약](../handoff/pi5-nrf54-contract.md), Pi 추론 20/20 |
| Pi → 관리자 | HTTP/SSE, 노트북 SSH 터널 | [관리자 화면](../../rpi5/dashboard/README.md) |
| 노트북 → 심사관 | 비식별 HTTPS 릴레이, Vercel API/Redis·정적 화면 | [심사관 배포](../../deploy/vercel-judge/README.md) |

정식 P0는 USB mirror 대신 합의한 장치 카운터 대조를 사용했다. GPIO4 전구/GPIO5 버튼, Pi 정책·USB Nordic이 실제 경계다. Neuton은 본선 fw 미탑재이며 CPU/NPU 두 엔진 비교를 완료했다고 말하지 않는다.

## 완료와 후속의 구분

실제 단독 장면 A/B와 통합 1회·현장 망 점검을 확인했다. 전체 2분·3회 연속·합성 모델 대비 실제 집 성능·Rule/Markov/Logistic 및 LLM 비교 우월성은 미검증이다. 초기 M1~M5 일정과 '10회 연속 성공' 목표는 [본선 이전 로드맵](../demo-roadmap-2026-10-15.html) 등 과거 계획으로 보존하며 완료 근거로 사용하지 않는다.

Nordic 빌드 프로젝트·모델 바이너리는 이 저장소에 없고, Pi/모델 설치·기기 commissioning은 소스 복제와 별도다. 통합 상태·원장·배포 설정을 확인하고 상대 파트의 미완료를 임의 완료 처리하지 않는다.

## 협업

최신 main에서 짧은 작업 브랜치를 만들고 관련 파트가 계약·설정·DB 속성명·예시·테스트를 함께 검토한다. 계약 변경은 [handoff 안내](../handoff/README.md), 기타 절차는 [CONTRIBUTING](../../CONTRIBUTING.md)를 따른다. 현재 문서 갱신은 실행 코드·정책·wire/DB 계약·기기 설정을 바꾸지 않는다.
