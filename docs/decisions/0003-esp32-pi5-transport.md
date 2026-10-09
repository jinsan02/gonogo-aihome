# ADR 0003: ESP32-S3 ↔ Raspberry Pi 5 연결 방식 제안

- 상태: **Proposed — Part 1(@composedly13, 김태연)·Part 2(@jinsan02) 합의 요청**
- 날짜: 2026-10-09
- 분류: **B**, 본선 Source Attribution/Trace 검증을 위한 연결 계약 정교화. 제품 방향 변경 아님.
- 적용 문서: [Pi↔ESP 계약 v0.2 제안](../handoff/pi5-esp32-contract.md)
- 우선순위: `docs/PROJECT_BASELINE.md` v1.1이 이 ADR보다 우선한다.

## 결정할 경계

```text
Pi Controller A/B ── Matter/CASE over IPv6 ──▶ ESP32-S3 On/Off Light
                                               │ 현재 Command 표준 처리
                                               ├─▶ 전구 상태 반영
                                               └─▶ authenticated Source를 붙인 Interaction Trace
                                                        │ MQTT QoS 1 / Wi-Fi 2.4GHz
                                                        ▼
Pi 로컬 브로커 ──▶ Trace ingest/recorder ──▶ Pi Gate (작업 가정, 팀 최종 정렬 대기)

ESP32-S3 ── 동일 Trace의 USB serial mirror ──▶ P0 대조 기록기
```

① Matter 제어는 MQTT/UDP로 대체하지 않는다. ② Trace는 명령 처리 뒤의 별도 관측 경로이므로 브로커 지연이 현재 Matter Command를 막거나 되돌리면 안 된다. ③ USB mirror는 MQTT의 대체 실운영 제어 경로가 아니라 P0 누락·출처 대조 수단이다.

## 제안: MQTT QoS 1 + USB mirror 유지, UDP는 기본 경로로 채택하지 않음

| 항목 | v0.2 제안 | 이유/검증 |
|---|---|---|
| 네트워크 | 시연 전용 공유기, ESP는 2.4GHz, Pi는 유선, 같은 IPv6/mDNS 허용 LAN | Matter Multi-Admin과 브로커 경로를 함께 검증. 인터넷 불필요. |
| Pi 주소 | 공유기 DHCP 예약 또는 검증된 고정 주소를 설치 시 결정; 펌웨어에 실측 IP 하드코딩 금지 | 다른 프로젝트의 DHCP 주소/노트북 목적지는 Go/No-Go 값이 아님. MQTT/NTP 대상은 로컬 설정. |
| Trace 주 경로 | MQTT 3.1.1, ESP Publish와 Pi Subscribe 모두 QoS 1, Pi 브로커 단일 목적지, `gonogo/v1/<device_id>/trace`, retain 없음 | QoS 1은 **at least once**라 중복 가능; `(device_id,boot_id,seq)`로 멱등 처리. PUBACK만으로 Pi recorder의 영구 저장 완료를 주장하지 않음. |
| 상태 경로 | 별도 status 토픽과 Last Will, `boot_id`/`last_seq`/`trace_dropped`/Source hook 상태 | 단순 last_seen/패킷 수신은 실제 Source 판독 성공 증거가 아님. Trace 신선도·gap을 별도 판정. |
| USB 대조 | 동일 Trace JSON을 `TRACE ` 접두어로 별도 serial 출력, 펌웨어 로그와 섞지 않음 | Kill Test에서 MQTT 수신과 생성 측 기록을 대조. 실물 포트·배선 확인 필요. |
| 버퍼 | 적어도 제안된 256건 링 버퍼, QoS 1 PUBACK 전 폐기 금지, overflow 카운트 | 전원 꺼짐·재부팅·버퍼 넘침 때 완전 전달 보장 아님. 장애는 누락으로 표기. |
| Source | ESP Matter stack의 Fabric context + authenticated CASE Peer Node ID를 Trace에 기록. LOCAL/GROUP 별도 | MQTT 계정·IP·MAC·예상 송신 Controller로 CASE Source를 만들어내지 않음. 앱 callback 가용성 P0 실물 확인. |

MQTT 3.1.1 QoS 1은 PUBACK을 사용하는 **at-least-once** 전송이며 중복을 허용한다. 이는 애플리케이션의 오분류/누락 0을 자동으로 보장하지 않는다. [OASIS MQTT 3.1.1 §4.3.2](https://docs.oasis-open.org/mqtt/mqtt/v3.1.1/mqtt-v3.1.1.html)

## 다른 프로젝트에서 가져온 교훈과 가져오지 않는 것

사용자가 제공한 2026-10-05 이후 다른 프로젝트 운영 기록은 **설계 참고 자료**이지 Go/No-Go의 측정 결과나 계약이 아니다. 그곳은 ESP32 5대가 Wi-Fi 공유기에서 UDP로 노트북과 Pi 두 곳에 고빈도 CSI/점수 패킷을 보냈고, 노트북 목적지는 전송 실패가 높았다고 보고했다. UDP 자체는 전달·중복 보호를 보장하지 않으므로, 손실 `seq` 감지는 문제를 **발견**할 뿐 재전송하지 않는다. [RFC 768](https://www.rfc-editor.org/rfc/rfc768)

- **가져올 것:** 단일 운영 목적지, `device_id + boot_id + seq`로 중복/누락 분리, 상태/데이터 채널 분리, `last_seen`과 실제 유효한 새 데이터의 구분, 수신 버퍼/overflow 관측, 실측 전 DHCP 주소 가정 금지.
- **가져오지 않을 것:** 다른 프로젝트의 IP·MAC·SSID·포트 5005, CSI2/CSR!/CSI! 패킷, 고빈도 송신 주기, Redis key, Docker/Compose, 낙상 모델·임계값, ESP-NOW 관련 결론. Matter Interaction Trace는 명령마다 1건이며 상태 미변경 Command도 1건이다.
- UDP는 낮은 지연의 다른 용도에 다시 검토할 수 있지만, 본선 P0의 **출처 오분류 0·기록 누락 0**을 증명할 주 Trace 경로로는 이번에 제안하지 않는다. 다른 프로젝트 노트북 장애의 근본 원인(ARP 가설 등)은 Go/No-Go에서 확인된 사실이 아니다.

## P0 Source Attribution Kill Test가 요구하는 확인

1. Part 1이 `PreCommandReceived` 등 실제 stack hook에서 Fabric context와 인증된 CASE Peer Node ID가 함께 나오는지 입증한다. 안 나오면 lower-layer hook/범위 축소를 논의하며 가짜 A/B label을 붙이지 않는다.
2. 한 부팅/기기에서 Trace `seq`가 증가하고, 재부팅마다 다른 `boot_id`를 기록한다. Pi는 `(device_id,boot_id,seq)`로 중복을 제거하고 gap·역순·overflow를 숨기지 않는다. 다른 프로젝트의 임의 seq jump/reboot 휴리스틱은 복사하지 않는다.
3. A→B→A **30회 반복**의 CASE-unicast 출처 오분류 0·기록 누락 0을 송신 목록, ESP serial mirror, MQTT 수신/recorder로 대조한다. LOCAL과 GROUP은 별도 확인한다. MQTT QoS 1을 썼다는 사실만으로 통과 판정하지 않는다.
4. MQTT 연결 단절·재연결·중복, USB mirror 부재, ESP 재부팅, 시간 미동기에서 품질 상태를 명시한다. Matter Command는 매번 표준대로 처리한다.

## Part 1·2 회신 요청

아래 항목을 [계약의 E1~E7/E13~E15](../handoff/pi5-esp32-contract.md#결정-항목-v02-part-12-회신-요청)에 `동의 / 수정 / 보류`로 남긴다.

1. **E1/E2/E13:** MQTT QoS 1 단일 Pi 목적지 + USB mirror, 전용 공유기/DHCP 예약, 토픽·Client ID. 보드가 USB mirror를 동시에 안정적으로 낼 수 있는가?
2. **E3/E4/E14:** `device_id/boot_id/seq/mono_ms` 확장, authenticated Source 필드, 스키마 반영. 현재 ESP-Matter application hook에서 Fabric context + CASE peer를 실제로 얻을 수 있는가?
3. **E5/E6:** LOCAL 결과 방향과 `delta_t` 정의. 상태 변화 없는 CASE Command도 매번 Trace를 남기는가?
4. **E7:** ESP/CHIP SDK commit pin 및 Pi Controller 호환 버전, 테스트 가능한 시점.
5. 같은 PR에서 GPIO4/5 충돌과 Pi Gate vs ESP 판정 표기도 답을 받아 별도 결정으로 기록한다. 이 ADR이 임의로 핀이나 판정 위치를 바꾸지는 않는다.

**합의와 실물 통과는 별개**다. Part 1의 댓글 동의 후 계약 상태를 갱신하되, SDK hook·전송·30회 Kill Test는 실물 결과를 요구한다. No-Go도 현재 Matter Command를 차단하지 않고 A의 다음 Command 생성만 잠시 멈춘다.
