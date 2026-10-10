# 실물 통합 진행표 (시연 10/15)

이슈 [#15](https://github.com/jinsan02/gonogo-aihome/issues/15)의 단계 순서를 따릅니다. ✅ 완료 · ⏳ 진행 중 · ⬜ 남음 · ⚠️ 막힘. 근거는 `experiments/registry.csv` 원장 번호와 이슈 댓글입니다. 갱신: 2026-10-10, [GROUP 해결 회신](https://github.com/jinsan02/gonogo-aihome/issues/15#issuecomment-6097896122)까지.

## 10/10 (토)

| 상태 | 단계 | 항목 | 근거 |
|---|---|---|---|
| ✅ | 준비 | Pi Wi-Fi `SEDB` 연결(`192.168.0.13`, 임시 DHCP), 절전 끔 | — |
| ✅ | 준비 | ESP 3대 MQTT 계정·접속(#1 전구, #2 압력, #3 조도) | `EXP-2026-10-10-pi-esp-01` |
| ✅ | 준비 | LOCAL Trace 실물 수신 8/8, 지연 45~131ms | `EXP-2026-10-10-pi-esp-02` |
| ✅ | 준비 | 말단 장치 점검(스위치·GPIO 출력·전구→조도 5/5) | `EXP-2026-10-10-pi-esp-03` |
| ✅ | 1단계 | 센서 실측(상자 안)·기준값 적용: 조도 270/520 lux, 압력 590/300 | `EXP-2026-10-10-pi-cal-01` |
| ⚠️ | 1단계 | 인형이 FSR406을 벗어나면 0: 놓는 자리 표시/분산판 뒤 눕힘 3회 재측정 | [#15 1단계 결과](https://github.com/jinsan02/gonogo-aihome/issues/15#issuecomment-6097213623) |
| ✅ | 2단계 | chip-tool 빌드(connectedhomeip `9c2a636`) | — |
| ✅ | 3단계 | 펌웨어 `0.2.1` 세 보드 반영(Part 1) | #14 `9c29d50` |
| ✅ | 2단계 | 전구 Fabric A·B 등록(Multi-Admin), `fabric_context` 설정 | — |
| ✅ | 2단계 | CASE On(A)·Off(B) 출처 일치 | — |
| ✅ | 2단계 | 전구 status `fabrics: 2`, `fabric_ids`가 Pi `fabric_context`와 일치(0.2.1) | — |
| ✅ | 2·4단계 | **예비 Kill Test A→B→A 30회: 90/90** | `EXP-2026-10-10-pi-p0-pre-01` |
| ✅ | 2단계 | Group 설정(키·그룹 `0x0101`·ACL) 확인 | — |
| ✅ | 2단계 | Group 복호화 문제 해결: 전구에 키 세트 `0x01a1` 추가, `0x0101→0x01a1` 매핑. GROUP Off/On Trace seq 304/306 확인 | [#15 해결 회신](https://github.com/jinsan02/gonogo-aihome/issues/15#issuecomment-6097896122) |
| ⏳ | 2단계 | GROUP 5회 중 2회 예비 확인. GROUP Off 뒤 조도가 어두워져 자동화 A의 실제 CASE On seq 305도 관측. 남은 3회 정식 대조 필요 | [#15 해결 회신](https://github.com/jinsan02/gonogo-aihome/issues/15#issuecomment-6097896122) |
| ✅ | 4단계 | **CASE/LOCAL 정식 Kill Test PASS**: A→B→A 30회 90/90, LOCAL 10/10, 장치 카운터 일치(USB 대신 계약 6.4 대체 대조 합의). GROUP/재전송까지 완료했다는 뜻은 아님 | `EXP-2026-10-10-pi-p0-01` |

## 10/11 (일)

| 상태 | 단계 | 항목 |
|---|---|---|
| ⬜ | 2단계 | GROUP 남은 3회로 계약 6.6의 총 5회 정식 대조 완료. CASE와 별도 Source/Trace로 기록 |
| ⬜ | 2단계(선택) | 조도 #3 Fabric A 등록 + Matter 값 확인. 시나리오 v1.1의 "조도는 Matter/관리 영역 A"와 맞추는 용도. 자동화 A는 MQTT `lux`로 이미 동작하므로 Kill Test·시연 필수 아님 |
| ⬜ | 2단계 | Wi-Fi 변경 방법 시험(시연 망 대비, Fabric 유지 확인) |
| ⬜ | 2단계 | 허브를 실제 설정(chip-tool 상시 세션 + Controller별 구독)으로 실행 |
| ⬜ | 4단계 | 브로커 재연결 후 재전송, Trace 지연(S9) |
| ⬜ | 4단계 | GROUP 구분·브로커 재연결 재전송 결과를 원장에 추가하고 사람이 확인한 뒤에만 `p0_verified` 검토 |

## 10/12 ~ 10/13

| 상태 | 단계 | 항목 |
|---|---|---|
| ⬜ | 리허설 | 실제 자동화로 장면 A·B·C 각 3회, 지표 V4·V6·V7·V8 |
| ⬜ | 정리 | 열린 PR #11 계약 본문(연습망·GPIO·MQTT 조도·6.4 카운터 대체) 정리·리뷰, PR #14 펌웨어 `0.2.1` 리뷰·병합 |
| ⬜ | Part 3 | 전원 직후 RESET, 골든 `p_q=157`, CSV 변환기 |

## 10/14 (수) · 10/15 (목)

| 상태 | 단계 | 항목 |
|---|---|---|
| ⬜ | 5단계 | 현장 공유기 사전 설정(Pi 주소 고정·포트) → 최종 브로커·SNTP 주소 공유 → 세 보드 재빌드 |
| ⬜ | 5단계 | 시연 망에서 세 보드 접속·전체 흐름 점검 |
| ⬜ | 시연 | 시작 전 "장치 점검" 3개 ✓ → 시연 |
