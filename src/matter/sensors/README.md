# 자동화 센서 입력

최신 시연안: 조도 BH1750는 Matter Illuminance/Fabric A → 자동화 A, 압력 FSR406은 MQTT → 자동화 B입니다. 재실은 true 고정이며 실제 재실 센서 측정으로 표현하지 않습니다.

다음 세션에서 조도 Endpoint/Cluster·보고 주기·문턱값·hysteresis, 압력 토픽/payload·문턱값·debounce, stale/offline 상태를 관련 파트와 합의합니다. 현장 값은 실측 후 로컬 설정에 둡니다.

센서값은 Routine의 조건 입력입니다. Interaction Trace, Feature Builder, Tiny AI, Hold 근거에 원시 센서값이나 숨겨진 Routine 조건을 주입하지 않습니다. 센서 끊김 때 자동화를 어떻게 안전하게 유보할지는 명시적 상태와 테스트로 정하며, 임의로 true를 유지하지 않습니다.
