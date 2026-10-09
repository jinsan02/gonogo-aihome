# MQTT 브로커 (Mosquitto)

| 파일 | 내용 |
|---|---|
| [`gonogo.conf`](gonogo.conf) | `/etc/mosquitto/conf.d/` 드롭인. 포트 1883, **익명 금지**, 비밀번호 파일·ACL 필수 |
| [`gonogo.acl.example`](gonogo.acl.example) | 허브(`gonogo-hub`)는 `gonogo/v1/#` 읽기 전용(+기기 config 쓰기). 각 ESP는 사용자명=`device_id`로 자기 토픽(`trace`·`status`·`pressure`·`lux`)에만 쓰기 |

토픽은 PR #11 제안(E2)과 추가 제안 S1~S4(압력·조도 MQTT, 1초 주기, QoS 0)를 따릅니다. Part 1 답변 전에는 제안 상태입니다. 압력·조도 값은 자동화 입력일 뿐 판정·모델 입력에 섞지 않습니다.

비밀번호는 Pi에서 `mosquitto_passwd -c /etc/mosquitto/gonogo.passwd gonogo-hub`처럼 만들고 Git에 올리지 않습니다. 허브 쪽 비밀번호는 `/etc/gonogo/mqtt-hub.pw`(0640 root:gonogo)에 두며, 허브는 이를 명령줄이 아닌 `mosquitto_sub` 옵션 파일로 전달합니다. 인증은 암호화가 아닙니다(평문 TCP). 시연 LAN 밖으로 포트를 열지 않습니다.
