# Mosquitto 브로커·인증·ACL

2026-10-16. ESP Trace·센서·장치 상태의 주 운영 수신지는 Pi 브로커 한 곳이다.

| 파일 | 내용 |
|---|---|
| [gonogo.conf](gonogo.conf) | 포트 1883, 익명 금지, 비밀번호/ACL 파일 경로 |
| [gonogo.acl.example](gonogo.acl.example) | 허브 gonogo-hub 읽기, 각 ESP는 자기 device_id 토픽에만 발행 |

[ESP 계약](../../../docs/handoff/pi5-esp32-contract.md) v1.0 적용: Trace QoS 1·retain 없음, status 10초·QoS 1·retain/Last Will, pressure/lux 200 ms(5 Hz)·QoS 0·retain 없음. 두 센서는 자동화 조건이며 AI/LLM 정책 입력이 아니다.

본선 준비 중 허브·ESP 3대 계정과 익명 거부·ACL을 확인했다. 이는 현재 로그인/접속 상태를 새로 조회한 결과는 아니다. 계정 생성은 [provision_esp_mqtt.py](../../../scripts/rpi5/provision_esp_mqtt.py), 인증 점검은 [check_mqtt_credentials.py](../../../scripts/rpi5/check_mqtt_credentials.py)를 구분해 사용한다.

브로커는 해시 password 파일, 허브는 별도 제한된 비밀번호 파일을 사용한다. 허브 비밀은 mosquitto_sub 옵션 파일로 전달하며 명령줄에 쓰지 않는다. 기존 password 파일을 -c로 초기화하거나 비밀번호를 일상 점검에서 재생성하지 않는다. 표준/홈 설치별 비밀 경로가 다르다.

QoS 1 PUBACK은 Pi SQLite 저장 완료 확인이 아니다. 인증된 TCP라도 이 구성의 1883은 TLS 암호화가 아니므로 LAN 밖에 공개하지 않는다. MQTT 기기 계정은 authenticated CASE peer Source를 대신하지 않는다.
