# Pi 실행 설정과 내부 스키마

2026-10-16. [config.py](../../rpi5/app/config.py)가 TOML을 읽고 알 수 없는 키·타입·live의 mock 출처·근거 없는 P0 설정 등을 검사한다.

| 파일 | 실제 용도 |
|---|---|
| [hub.example.toml](hub.example.toml) | 허브 실행 설정의 안전 예시 |
| [runtime.env.example](runtime.env.example) | 운영 토큰 등 환경변수 자리 |
| [internal-schema-v0.1.sql](internal-schema-v0.1.sql) | 원본/정규화·출처/episode·특징/추론·Gate/Hold·조치/marker 테이블 |

현재 SQL에는 온라인 특징 저장용 feature_vectors까지 **13개 테이블**이 있다. [정규화 설계](../../docs/rpi5/normalized-schema.md)의 초기 12개 표와 추가 구현을 함께 읽는다.

## 예시와 본선 적용값

- 예시는 Source unverified, AI/LLM false로 시작한다. 실물 P0 통과가 예시를 자동으로 p0_verified로 바꾸지는 않는다.
- 예시는 Matter session=interactive, light_view=subscription, esp.lux_via=matter다. **본선 검증 경로는 명령별 chip-tool + Trace 조명 상태 + MQTT 조도**였으므로 재현 시 로컬 설정을 명시적으로 맞춘다. `lux_via` 표시만으로 Matter 구독 기능이 구현되는 것은 아니다.
- 실측 적용 문턱값: 조도 270/520 lux, 압력 590/300, settle 0.5초, stale 10초. [보정 기록](../../docs/rpi5/sensor-calibration.md)을 확인한다.
- Rule 5/120초, 최근 LOCAL 120초, A pause 60초, Nordic 150 ms, Hold 2500 ms는 서로 다른 기한이다.
- LLM model_file·sha256은 예시에 pin돼 있으나 모델 파일을 포함하거나 다운로드하지 않는다.
- Controller A/B credential 저장소·실제 Fabric context·MQTT 비밀번호 파일은 설치별로 준비한다. 비밀번호 자체를 TOML에 쓰지 않는다.

표준 설치는 /etc/gonogo·/var/lib/gonogo, 본선 홈 설치는 ~/gonogo/config·state 등으로 경로가 다르다. [배포 설명](../../deploy/rpi5/README.md)에서 설치 방식을 먼저 확인한다.

검증: [test_hub_config.py](../../tests/test_hub_config.py), [test_internal_schema.py](../../tests/test_internal_schema.py). 설정값·DB 속성명을 바꾸면 parser·계약·기존 데이터 호환성과 테스트를 함께 검토한다.
