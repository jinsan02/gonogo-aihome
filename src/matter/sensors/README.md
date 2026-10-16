# 자동화 센서 조건

2026-10-16 · Part 2. [conditions.py](conditions.py)에 FixedOccupancy·DarknessDetector·SleepDetector가 있다.

- 조도 BH1750와 압력 FSR406은 본선에서 **모두 MQTT**로 Pi에 전달했다. 조도 Matter Endpoint는 유지하나 실제 구독 검증은 후속이다.
- 조도는 hysteresis(어두움 270/밝음 520 lux), 압력은 hysteresis(누움 590/해제 300 ADC)와 settle 0.5초를 적용한 기록이 있다.
- 센서값이 10초 이상 낡으면 조건은 알 수 없음으로 처리한다. 재실은 시연에서 true 고정이다.

문턱값은 [상자 실측](../../../docs/rpi5/sensor-calibration.md) 기반 로컬 설정이며 설치가 바뀌면 다시 확인한다. MQTT payload·장치 상태 수신은 [rpi5/app/](../../../rpi5/app/README.md)이 담당한다.

센서는 자동화 A/B 조건이다. 원시 센서값·수면/재실 내부 Rule은 Interaction 특징 68개나 Hold LLM 근거에 넣지 않는다. 검증: [test_automations.py](../../../tests/test_automations.py), [test_mqtt_input.py](../../../tests/test_mqtt_input.py), [test_sensor_calibration.py](../../../tests/test_sensor_calibration.py).
