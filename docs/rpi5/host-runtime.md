# RPi5 호스트 환경 결정안 (H0)

2026-10-09 · Part 2 · **설계 기준이며 이번 세션의 설치/실측 결과가 아니다.** 2026-09-17의 다른 프로젝트 호스트 기록은 사용자 제공 자료로만 취급한다. 같은 장비로 10-05 검증을 했다는 사실은 현재 자원 사용량의 재측정이 아니다. SSH는 10-06 이후 계속 timeout이라고 보고되었으며, 연결 복구 전에는 현재 OS·가용 자원·서비스 상태를 확정하지 않는다.

## 1. OS와 실행 방식

| 항목 | 이번 결정 | 확인/보류 |
|---|---|---|
| 하드웨어 | Raspberry Pi 5 Model B Rev 1.1, RAM 8GB, Cortex-A76 4코어 | 09-17 기록. 커널·실제 메모리·아키텍처 재확인 필요. |
| 기존 OS | **Debian 13 기반 64-bit 헤드리스 Linux 유지** | 09-17 기록의 커널은 `6.12.75+rpt-rpi-2712`, 부팅 대상은 `multi-user.target`. 정확한 `ID`/`VERSION_ID`와 현재 버전은 SSH 확인 전 미확정. **재설치·메이저 업그레이드 없음.** |
| Python | Python **3.11 이상**, Go/No-Go 전용 venv (`/opt/gonogo/venv`) | Pi의 현재 Python 버전 미확인. Windows의 `.conda` 경로는 Pi에 적용하지 않는다. |
| 배포 | Go/No-Go는 Docker 없이 비-root `gonogo` 계정의 네이티브 `systemd` 서비스 | 기존 SafeWave Docker/Compose는 별도 프로젝트 자산. 서비스 파일 작성/활성화는 진입점과 OS 확인 후. |
| 경로 | Go/No-Go 코드 `/opt/gonogo/current`, 설정 `/etc/gonogo/hub.toml`, 상태·자격증명 `/var/lib/gonogo`, 모델 `/var/lib/gonogo/models` | 기존 `~/safewave`와 분리. 실제 디렉터리는 아직 만들지 않음. 로그는 우선 journald, 원본 Trace는 제한된 상태 경로. |

이미 쓰던 OS와 NVMe를 보존한다. 배포판을 Raspberry Pi OS라고 추정하지 않는다. Raspberry Pi OS를 쓴다면 Bookworm 이후의 Python 패키지는 시스템 Python에 직접 넣지 않고 venv를 사용하도록 공식 문서가 안내한다. 이 프로젝트도 기존 OS와 관계없이 전용 venv를 원칙으로 한다. [Raspberry Pi Python 환경 안내](https://www.raspberrypi.com/documentation/computers/os.html)

## 1a. 공유 장비 자원 경계

09-17 사용자 제공 기록: NVMe SSD 약 234GB, 캐시 정리 후 사용률 33%; 2분 최대 부하 최고 73.8°C, 당시 throttling 없음; swap 약 2GB. 이 수치는 **현재 여유 공간/온도/안정성의 증거가 아니다.** 당시 SafeWave 서비스 예상 사용량 5.8~6.4GB, 기동 직후 최대 7.4GB, swap 최대 1.75GB였다. 따라서 보고서의 “논문 실험용 약 7GB”를 **SafeWave와 Go/No-Go가 동시에 쓸 수 있는 빈 RAM**으로 읽지 않는다.

**시연 운영 결정:** 사용자는 10/15 시연 때 기존 SafeWave 서비스를 중지하고 Pi의 전체 시스템 자원을 Go/No-Go에 쓸 수 있다고 확인했다. 따라서 Go/No-Go의 **계획 메모리 예산은 전체 8GB 중 약 7GB**로 잡고, 나머지 약 1GB를 OS·여유로 남긴다. 7GB는 현재 `free` 출력이나 성능 보장이 아니라 **시연 배치 목표 상한**이다. 허브·Matter A/B·MQTT·화면·Hold LLM의 합계와 기동 피크를 실제 Pi에서 측정해야 한다. swap 2GB를 지연 목표를 위한 추가 RAM으로 계산하지 않는다. 실측이 이 예산을 넘거나 swap 때문에 2.5초 응답이 깨지면 LLM을 축소/비활성화하고 검증된 Rule-only 상태를 표시한다.

09-17 기록에서는 memory cgroup이 꺼져 Docker의 `mem_limit`/`docker stats`가 신뢰할 수 없는 상태였다. Go/No-Go는 컨테이너를 쓰지 않지만, 시연 자원 검증도 `docker stats`의 0B 대신 호스트의 사용 가능 메모리·swap과 **Go/No-Go 각 프로세스의 실제 RSS/기동 피크**를 확인한다.

SafeWave 중지 허용은 지금 즉시 중지/삭제하라는 뜻이 아니다. SSH가 복구되면 정확한 컨테이너/서비스·볼륨·포트와 복구 절차를 먼저 확인하고, 시연 전 계획된 정지/재가동만 수행한다. 기존 이미지 약 15GB, 저장소, 데이터, 모델을 임의로 삭제·재사용하지 않는다. Go/No-Go 모델은 별도 승인·출처/라이선스 확인 없이 SafeWave의 M5 모델(Qwen2.5-1.5B Q5_K_M 보고)을 가져다 쓰지 않는다.

## 2. 호스트 프레임워크/프로세스 경계

| 역할 | 선택 | 실행 경계 |
|---|---|---|
| 허브 로직 | Python 3.11+; 코어는 `asyncio`, `dataclasses`, `tomllib`, `logging`, `sqlite3` 등 표준 라이브러리 우선 | `rpi5/app`은 조립만, 정책은 `src/gate`, Trace는 `src/trace` |
| 로컬 화면 | **표준 라이브러리 HTTP + SSE**, 프런트는 빌드 없는 HTML/CSS/JS (2026-10-09 결정, FastAPI 미도입) | 설치 없음. 기본 loopback, LAN 노출 시 운영 토큰 필수. 화면이 정책을 결정하지 않음. [화면 설명](../../rpi5/dashboard/README.md) |
| Matter A/B | 별도 Controller/Fabric 및 독립 credential 저장소를 가진 승인된 CHIP 실행 경로 | 정확한 chip-tool/SDK 버전과 Python 연계 방식은 Part 1 계약·Pi 환경 확인 후 pin. Controller는 Routine과 동일하지 않음. |
| ESP Trace | 로컬 MQTT 브로커(Mosquitto) + `mosquitto_sub` CLI(파이썬 패키지 없음), USB는 대조/복구 후보 | 로컬 handoff v0.1과 별도 PR #11의 v0.2 모두 제안 상태. Part 1 답변 전 transport와 토픽을 승인된 계약으로 확정하지 않음. 브로커는 인증/ACL, 외부 인터넷 노출 금지. |
| nRF | USB 가상 시리얼 + Python client 후보 | Part 3 앱 UART·프레임 승인 전 연결/실행하지 않음. |
| Hold LLM | **네이티브 `llama.cpp`의 `llama-server`**, CPU 추론, 허브와 별도 프로세스 | `127.0.0.1` 전용. H4 Source Kill Test 이후 H7에서만 활성화. 모델·실행기 다운로드/설치는 별도 승인 후. |

FastAPI/Uvicorn, MQTT/시리얼 클라이언트의 버전·의존성은 아직 `pyproject.toml`에 추가하지 않는다. 이 표는 선택한 기술 경계이지 설치 완료·실물 호환성의 증거가 아니다. `llama-server`는 로컬 바인딩과 구조화 JSON 응답을 지원한다. 다만 출력은 반드시 허브의 schema 검증·Safety Gate를 다시 통과해야 한다. [llama.cpp 공식 서버 문서](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md)

## 3. 환경변수 계약과 설정 우선순위

환경변수는 **부트스트랩 항목만** 둔다. `GONOGO_CONFIG`가 가리키는 TOML은 공개 가능한 구조 예시만 Git에 두고, 실제 값·credential은 Pi의 권한 제한 파일에 둔다. 비밀을 systemd `Environment=`나 Git에 넣지 않는다. 아직 loader가 없으므로 아래 값은 구현 목표이며 현재 읽히지 않는다.

| 이름 | 배포 기준값 | 규칙 |
|---|---|---|
| `GONOGO_CONFIG` | `/etc/gonogo/hub.toml` | 필수. 없거나 파싱 오류면 시작 실패. 개발 시에는 명시적으로 예시 파일 지정. |
| `GONOGO_STATE_DIR` | `/var/lib/gonogo` | 필수. A/B 저장소와 Trace의 부모 경로. 코드와 분리. |
| `GONOGO_RUN_MODE` | `mock` | `mock`, `rule_only`, `integrated` 중 하나. 배포 예시값은 `mock`이고 실제 서비스에서는 명시 필수; 미지정·미인식은 시작 실패. |
| `GONOGO_LOG_LEVEL` | `INFO` | `DEBUG`, `INFO`, `WARNING`, `ERROR`만. secret/credential/raw prompt는 기록 금지. |

우선순위는 **필수 env 경로/모드 검증 → TOML 로드 → 키/schema 검증 → 허용된 env 로그 레벨 적용**이다. 실행 모드는 env에만, 개별 기능 활성화는 설정 파일에만 둔다. `LLM_ENABLED` 같은 중복 env 토글은 만들지 않는다. `mock`은 실물 I/O 0, `rule_only`는 승인된 실물 Matter/Trace만 허용하고 nRF/LLM은 끄며, `integrated`는 H4와 계약 검증 후 각 기능을 명시적으로 켤 수 있는 모드다. 모드와 기능이 충돌하거나 알 수 없는 키·필수 장치 경로가 누락되면 시작 실패한다. [안전한 TOML 예시](../../configs/rpi5/hub.example.toml)와 [env 예시](../../configs/rpi5/runtime.env.example)는 함께 사용해도 실물 Command를 송신하지 않아야 한다.

## 4. Small LLM 용량과 허용 범위

- 2026-10-09 사용자 결정에 따라 잠정 기준은 **Qwen2.5-1.5B-Instruct-GGUF Q4_K_M** (모델 파일 약 **1.12 GB**)다. [0.5B Q4_K_M](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/tree/main)(약 491MB)는 Pi 실측에서 1.5B가 지연·자원 조건을 충족하지 못할 때의 비교/축소 후보로 둔다. 이는 파일 크기이며 실제 RAM 사용량이 아니다. 둘 다 현재 미다운로드·미실행이다. [Qwen 1.5B 공식 파일](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/tree/main)
- Pi 5는 2.4 GHz Cortex-A76 **4코어**다. 시연 시 약 7GB 계획 예산은 후보를 시험할 출발점이지, **Hold 2.5초 이내**를 보장하는 사양이 아니다. LLM뿐 아니라 Matter·MQTT·화면을 함께 켜고 메모리·swap·온도·최악 지연을 실측한다. [Raspberry Pi 프로세서 문서](https://www.raspberrypi.com/documentation/computers/processors.html)
- 초기 튜닝 가정: LLM 단일 요청, CPU 2~3스레드, 짧은 구조화 입력/출력, 컨텍스트 512~1024 토큰, 최대 출력 16~32 토큰. 이는 목표를 위한 출발값이며 고정 성능 수치가 아니다. H7에서 **20회 응답의 최댓값 ≤2.5초**를 측정하고 메모리/스레드가 허브 수신을 방해하지 않는지 함께 확인한다.
- Go/No-Go에서는 LLM 호출 **0**. Hold에서만 구조화 근거와 Safety Gate가 허용한 `ignore`/`wait`/`notify` subset을 제공한다. 응답은 request/episode/deadline과 함께 검사하고, timeout·오류·허용 외 답·늦은 답은 실행하지 않고 `wait`로 귀결한다. `notify`는 로컬 화면 알림뿐이며 임의 네트워크 발송이 아니다.
- 모델이 정책을 새로 만들거나 Matter Command를 차단하지 않는다. No-Go는 현 Command를 표준 처리하고 A의 **다음 Command 생성만** 잠시 pause할 수 있다. 실제 모델이 준비되지 않거나 기준을 못 맞추면 LLM 성공을 연출하지 않고 Rule-only/비활성 상태를 표시한다.

## 5. SSH에서 먼저 확인할 값 (읽기 전용)

사용자가 접속 가능해질 때 아래 출력만 공유한다. 주소, 비밀번호, 키, credential 파일 내용은 보내지 않는다.

```sh
cat /etc/os-release
uname -m
uname -r
python3 --version
free -h
getconf _NPROCESSORS_ONLN
df -h /
lsblk -o NAME,SIZE,FSTYPE,MOUNTPOINTS
systemctl get-default
```

`aarch64`와 Python 3.11+, 메모리 약 8GB, 사용 가능 저장 공간을 확인한 뒤 OS/런타임 결정을 실물값으로 고정한다. 이어 기존 서비스/포트와 온도 상태를 **읽기 전용**으로 점검하고 Go/No-Go와 충돌하지 않는지 판단한다. 불일치하면 설치부터 하지 말고 영향과 선택지를 다시 정리한다. 기존 주소는 DHCP로 바뀔 수 있고 10-06 이후 SSH timeout이라는 사용자 보고가 있으므로, 접속이 재개되기 전 IP·전원·네트워크 상태도 미확정이다. 이번 세션에서 원격 접속이나 서비스 변경은 하지 않았다.
