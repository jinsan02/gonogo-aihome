# Pi 설치·점검·실험·릴레이 도구

2026-10-16. 런타임은 [rpi5/app/](../../rpi5/app/README.md), 서비스 템플릿은 [deploy/rpi5/](../../deploy/rpi5/README.md)에 있다.

| 도구 | 동작과 주의 |
|---|---|
| [install.sh](install.sh) | /opt·/etc·/var/lib 표준 설치. 기본 dry-run, --apply로 변경, --enable로 부팅 등록 |
| [install_home.sh](install_home.sh) | ~/gonogo 홈 경로용 unit/설정 렌더링. 기본 dry-run, --render는 파일 생성, --apply는 시스템 반영. 서비스 시작은 안 함 |
| [sync_to_pi.sh](sync_to_pi.sh) | 코드 동기화. 대상 경로·옵션 확인 필요, 점검용 조회 명령과 다름 |
| [preflight.py](preflight.py) | 설정·Python·도구·권한·USB·LLM health·토큰·포트 사전 점검 |
| [build_chip_tool.sh](build_chip_tool.sh) | pin된 chip-tool 준비/빌드. 단순 검사나 자동 실행 대상 아님 |
| [provision_esp_mqtt.py](provision_esp_mqtt.py) | 기기 계정 추가·브로커 reload. 기존 계정/비밀 파일 덮어쓰기 거부 |
| [check_mqtt_credentials.py](check_mqtt_credentials.py) | 비밀번호를 출력하지 않고 계정 인증 확인 |
| [calibrate_sensors.py](calibrate_sensors.py) | 읽기 전용 센서 수집·보정값 제안, 결과 파일 생성. TOML 자동 수정 안 함 |
| [kill_test.py](kill_test.py) | **실제 Matter Command 송신**, CASE 30회·LOCAL·USB/장치 카운터 대조·보고서 |
| [llm_bench.py](llm_bench.py) | 지정된 로컬 LLM 실제 호출 비교. 기본 검사에 모델 호출 포함 안 됨 |
| [export_features.py](export_features.py) | Recorder·journal → 특징/라벨/제외·manifest 생성. mock/P0·출력 경로 검사 |
| [report.py](report.py) | 기존 journal 판정·실제 LLM 호출 집계 |
| [judge_relay.py](judge_relay.py) | Pi /events → 비식별 상태 → Vercel /api/publish |

설치 도구는 패키지·모델을 자동 설치하지 않는다. install_home은 새 runtime.env가 없을 때 운영 토큰을 생성하므로 --render도 순수 조회가 아니다. 실제 설정·기기 계정·모델·등록 저장소는 Git 밖에 준비한다.

MQTT 허브와 ESP 3대 계정은 본선 준비 때 생성했다. 현재 기기 상태를 조회한 결과는 아니며 일상 점검 중 provisioning을 재실행하거나 password 파일을 초기화하지 않는다.

## 심사관 릴레이

노트북 SSH 터널이 18081→Pi 8081이면 다음 인터페이스를 쓴다. 토큰은 별도 비공개 절차로 `GONOGO_JUDGE_INGEST_TOKEN` 환경변수에 넣고 명령에 직접 쓰지 않는다.

```powershell
python scripts/rpi5/judge_relay.py --source http://127.0.0.1:18081 --target https://gonogo-judge.vercel.app/api/publish
```

main은 SSE 읽기 재접속은 처리하지만 publish 실패 시 전체 루프의 자동 복구/원본 신선도 보강은 보장하지 않는다. `demo_links.ps1`·재시도 보강은 **미반영 codex/demo-link-stability 브랜치**에 있다. 실행 파일이 현재 폴더에 있다고 가정하지 않는다. 후속 검토는 [#28](https://github.com/jinsan02/gonogo-aihome/issues/28).

저장소 공식 검사는 위 실물·배포 명령을 실행하지 않고 mock/정적 계약으로 확인한다. 관련 테스트는 [루트 tests](../../tests/README.md)를 따른다.
