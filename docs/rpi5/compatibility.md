# 전체 시스템 호환성 점검 (Docker 없이 네이티브 실행)

2026-10-10 갱신 · Part 2. 결론: **Go/No-Go는 Docker 없이 Pi에서 네이티브로 실행합니다.** 아래 표는 시간대가 다른 확인 결과도 함께 보존합니다. 현재 통합 상태는 [진행표](integration-schedule.md)·[원장](../../experiments/registry.csv)을 우선합니다.

## Pi 실물 확인 (2026-10-10)

노트북과 유선 직결로 연결했습니다(Windows 인터넷 연결 공유, Pi `192.168.137.x`). 모두 읽기 전용으로 확인했고, 설치는 `~/gonogo` 한 곳에만 했습니다.

| 항목 | 결과 |
|---|---|
| 하드웨어 | Raspberry Pi 5 Model B Rev 1.1, RAM 7.9GB, **NVMe** 234GB(여유 143GB), 공식 전원 5.10V, `throttled=0x0` |
| OS | Debian 13 (trixie), 커널 6.12, Python **3.13.5**, gcc **14.2**, git, ninja. cmake 없음 → `~/gonogo/venv`에 pip로 설치(sudo 불필요) |
| 우리 코드 | git bundle로 `~/gonogo/repo`에 배포(`1631699`). **테스트 249개 전부 통과**(Windows에서 건너뛰던 실제 pty 시리얼 시험 포함), 모의 시연 결과는 노트북과 같음 |
| llama.cpp b11172 | **GCC 14로 문제없이 빌드**(5분 15초). LLM 실측은 [모델 선정 문서](sllm-selection.md) 참고 |
| SafeWave | docker compose 컨테이너 6개(AI 2개가 메모리 약 5GB 사용, `rp5-mqtt`가 **1883 사용**). Go/No-Go를 위해 정지했고, 2026-10-10 PR #11 Part 2 보고에서는 자동 재시작도 껐습니다. 재부팅 뒤 실제 상태는 다시 확인해야 합니다 |
| 포트 | 8080/8081 비어 있음. SafeWave를 정지하면 1883도 비어서 우리 Mosquitto가 1883을 씁니다(결정 (a)) |
| **nRF54LM20 DK** (원장 `EXP-2026-10-10-pi-nrf-01`) | 연결: Pi USB-A ↔ DK **DEBUGGER USB-C**. J-Link OB(1366:1069)가 VCOM 두 개를 만들고, **앱 UART는 인터페이스 02**(`ttyACM1` → udev로 `/dev/gonogo-nrf`, ModemManager 제외). 115200 8N1. 결과: 펌웨어 **0x402**, feature_spec 1·입력 68·Axon만 탑재. **포트를 다시 열어도 재부팅 없음**. 장면 B 골든 프레임과 Pi Feature Builder 출력이 골든과 일치. Axon 20/20, `p_q` 157 / `c_q` 59(공식 일치), 추론 118µs, **왕복 중앙값 10.5ms·최대 12ms**(150ms 기한의 1/12). Neuton 요청은 ERROR 6(미탑재)로 계약대로 거절 |
| **주의: 전원을 켠 뒤 무응답** | 처음 연결하고 전원 스위치를 껐다 켠 뒤에도 두 포트 모두 응답이 없었습니다. **RESET 버튼을 누른 뒤에야** 응답했습니다. Pi를 부팅할 때 펌웨어가 저절로 시작되는지 Part 3 확인이 필요합니다. 허브는 5초마다 다시 연결을 시도하므로, 응답이 없는 동안에는 "AI 응답 없음 · 규칙만"으로 표시됩니다 |
| Mosquitto | 2.0.21 설치. `gonogo-hub` 계정, 익명 거부, ACL 확인, 1883을 모든 주소에서 대기 |
| 네트워크(S8) | Pi가 공유기 **`SEDB`의 2.4GHz Wi-Fi**에 연결됐다고 Part 2가 PR #11에 보고했습니다. `192.168.0.13`은 DHCP 임시값이며 시연 전 고정 할당·재확인이 필요합니다. 앞선 유선 직결 `192.168.137.x`는 ESP 접속 주소가 아닙니다 |
| 현재 통합 경계 | ESP 3대 MQTT, 전구 두 Fabric·CASE A/B, 정식 CASE 90/90·LOCAL 10/10, GROUP 5/5, 브로커 재전송·오탐 방지 재시험까지 완료. 사람 승인 뒤 Pi 라이브 시험 설정은 `p0_verified`. per-command 경로의 장면 A/B 각 1회 통과, C 기능 Hold→LLM→No-Go 관측. **C의 약 40초 간격은 인형 압력 배치 0/1 때문에 미통과**. 허브 상시 세션 동시 구독·A/B/C 연속 리허설·Matter 조도 구독(선택)은 남음 |

## 구성요소별

| 구성요소 | Pi 실행 방식 | 호환성 근거 | 위험·조치 |
|---|---|---|---|
| 허브 (`rpi5/`, `src/`) | `/opt/gonogo/venv` Python, systemd | 표준 라이브러리만 사용(외부 패키지 0). Python 3.11 이상 필요(`tomllib`, `StrEnum`). Debian 13 기본 Python 3.13. CI에서 3.11·3.12·3.13 테스트 | 낮음 |
| LLM 실행기 llama.cpp | 네이티브 `llama-server` (Docker 불필요) | 고정 버전 **b11172 (2026-09-24)**. 노트북에서 같은 빌드로 LFM2.5 로드·응답 확인. GGUF 모델 파일은 OS·CPU와 무관하게 같은 파일을 씀 | Pi에서는 **소스 빌드 권장**: `cmake -B build -DGGML_NATIVE=ON -DLLAMA_CURL=OFF && cmake --build build -j4 --target llama-server` (Cortex-A76 dotprod·fp16 활용). 공식 `ubuntu-arm64` 실행 파일도 있으나 라이브러리 의존성은 `[Pi 확인]` |
| LLM 모델 LFM2.5-1.2B Q4_K_M | `/var/lib/gonogo/models/` | 공식 GGUF, SHA256 고정(`hub.toml`의 `model_sha256`, preflight가 검사). LFM2 구조는 b11172에서 지원 확인 | Pi 속도는 `[Pi 확인]` (아래 지연 참고) |
| chip-tool (Matter A/B) | 네이티브, Controller별 `interactive` 세션 | Part 1 E7 회신: connectedhomeip `9c2a63634e880b92e29b25a49543b70a4baf1572`; Pi에서 해당 커밋으로 빌드·A/B CASE 명령 실측 | 전구 두 Fabric·개별 A/B 명령은 확인. **허브 상시 세션의 동시 OnOff 구독과 전체 장면은 아직 미검증.** 실제 출력/구독 형식을 확인하며 임의 SDK 업그레이드는 하지 않는다 |
| Mosquitto | Debian 패키지 2.0.x | 사용하는 기능(`per_listener_settings`, 비밀번호 파일, ACL `%u` 패턴, `mosquitto_sub -F "%t %x"`, `--id-prefix`, 옵션 파일)은 2.0에 있음 | 낮음 |
| nRF 시리얼 | 커널 `cdc_acm` + `termios` | 원장 `EXP-2026-10-10-pi-nrf-01`: 앱 UART if02·`/dev/gonogo-nrf`, 계약 프레임 실물 확인 | 포트 재열기 리셋 없음. **전원 직후 RESET 전 무응답** 원인은 Part 3 확인 대기. 이 결과는 ESP USB 미러 포트 시험이 아니다 |
| systemd 서비스 | Debian 13 systemd | 사용한 보안 옵션은 모두 표준 | 낮음 |
| 대시보드 | 브라우저(노트북) | 표준 HTTP + SSE, 외부 라이브러리 없음 | 낮음 |
| 시각 동기화 | chrony(Pi) ← ESP SNTP | Debian 기본 | ESP 설정은 Part 1 (PR #11 1.6) |

## 같은 Pi의 기존 서비스와의 충돌

기존 SafeWave는 Docker로 돌고 있습니다. Go/No-Go는 Docker를 쓰지 않으므로 런타임 충돌은 없지만 **포트와 메모리**는 겹칠 수 있습니다.

| 자원 | Go/No-Go 사용 | 확인 |
|---|---|---|
| 1883 (MQTT) | Mosquitto | SafeWave가 자체 브로커를 1883에 띄우고 있으면 충돌 `[Pi 확인]` |
| 8080 | llama-server (loopback) | 다른 서비스가 쓰면 `hub.toml`·서비스 파일의 포트를 함께 변경 |
| 8081 | 대시보드 | preflight가 비어 있는지 검사 |
| 메모리 | LLM 약 0.9GB + chip-tool 2개 + 허브·브로커 | 시연 때 SafeWave 중지 결정(호스트 결정안) 유지 |

## LLM 지연 (노트북 실측 → Pi 추정)

노트북(x86, 4스레드) 실측: 프롬프트 약 175토큰(hold-prompt-v2) 처리 약 0.44초(약 400 tok/s), 출력 약 16토큰 약 0.2초, **전체 중앙값 0.64초 / 최대 0.70초**. 프롬프트 1토큰당 약 2.4ms가 더해집니다. 이 모델은 하이브리드 구조라 요청마다 프롬프트 전체를 다시 처리합니다(접두 캐시 재사용 안 됨, 확인함). Pi 5는 노트북보다 느리므로 **1.5초 예산을 넘을 가능성**이 있습니다. Pi에서 `scripts/rpi5/llm_bench.py`로 확인하고, 넘으면 장면 C 화면에는 "No-Go로 대체"가 사실대로 표시됩니다.

## 예외 처리·대체 흐름 (LLM)

| 상황 | 동작 | 확인 |
|---|---|---|
| 정상 | 허용된 행동 적용, 이유는 패턴별 고정 한국어 문장 | 노트북 실서버 |
| 늦은 답·잘못된 답·서버 오류 | 규칙 기본값 `wait` | 단위 테스트 |
| 서버 중단·로딩 중 | **호출하지 않고 즉시 `wait`**, 화면에 "LLM 중단" | 노트북에서 서버를 강제 종료해 확인 (0.0초) |
| 3회 연속 실패 | 30초 동안 호출 차단 후 한 번 시험 호출 | 단위 테스트 |
| Hold 처리 중 새 Hold | 대기열에 넣지 않고 `wait` (Pi 4코어 보호) | 단위 테스트 |
| 서버 재시작 | 상태 감시(5초)가 감지 → 예열 1회 → 준비 | 노트북 실서버 |
| 모델 파일 손상·교체 | preflight가 SHA256 불일치를 실패로 보고 | 단위 테스트 |
| 저장한 고정 프롬프트 상태 손실(`/run` 비워짐 등) | 그 호출은 일반 경로로 같은 답(느림). 다음 상태 확인 때 supervisor가 상태를 다시 만듦 | 단위 테스트(가짜 서버) |
| `--slot-save-path` 없이 실행 | 빠른 경로를 끄고 일반 경로로만 동작. 화면에 "LLM 준비 (일반 경로)" | 단위 테스트 |
| 예비 모델 전환 | 자동 전환하지 않음(시연 재현성). 설정의 모델 파일·`model_id`만 바꿈 | — |
