# Hold 전용 Local Small LLM 선정

2026-10-09 재선정 · Part 2. **선정: LiquidAI LFM2.5-1.2B-Instruct (GGUF Q4_K_M, 약 731MB)**, 예비: Qwen3.5-0.8B. 공식 모델 카드·벤치마크 조사 결과이며 **Pi 실측 전 결정**입니다. Pi에서 [`scripts/rpi5/llm_bench.py`](../../scripts/rpi5/llm_bench.py)로 두 모델을 같은 조건으로 재고, 기준을 못 넘으면 예비 모델 또는 Rule-only로 바꿉니다. 이전 잠정 기준(Qwen2.5-1.5B Q4_K_M)은 비교용으로 내립니다.

## 모델이 할 일과 시간 예산

- 장면 C의 첫 긴 간격 B OFF에서만 Hold 1회. 모델은 Safety Gate가 준 `wait`/`notify`/`ignore` 중 하나와 40자 이내 이유만 답합니다. 출력은 llama.cpp JSON schema 제약으로 형식이 강제되고, 허브가 요청·장면·기한·허용 행동을 다시 검사합니다.
- **실제 여유는 약 1.5초**입니다. Hold 1.5초 뒤 A ON이 No-Go가 되어 대기 중 Hold를 대체합니다. 2.5초는 최후 기한입니다.
- Pi 5(Cortex-A76 4코어) CPU에서는 **프롬프트 처리(prefill)가 응답 시간의 대부분**입니다. 그래서 (1) CPU prefill이 빠른 구조, (2) 짧은 프롬프트, (3) 짧은 출력이 핵심 기준입니다.

## 후보 비교

| 후보 | 크기(Q4) | 지시 따르기 (IFEval) | 구조·CPU 속도 | 한국어 | 라이선스 | 판단 |
|---|---|---|---|---|---|---|
| **[LFM2.5-1.2B-Instruct](https://huggingface.co/LiquidAI/LFM2.5-1.2B-Instruct)** ([공식 GGUF](https://huggingface.co/LiquidAI/LFM2.5-1.2B-Instruct-GGUF)) | Q4_K_M 731MB | **86.2** | CPU용 하이브리드 구조. Snapdragon 모바일 CPU llama.cpp Q4_0에서 prefill 335 / decode 70 tok/s, 719MB (모델 카드) | 공식 지원 8개 언어에 포함 | LFM Open License v1.0: 연매출 1천만 달러 미만 상업 사용 허용, 고지 의무 | **선정** |
| [Qwen3.5-0.8B](https://huggingface.co/Qwen/Qwen3.5-0.8B) (2026-02) | 약 0.5–0.6GB | 52.1 | Gated DeltaNet 하이브리드 + 비전 인코더(텍스트만 사용 가능), 기본 non-thinking. 공식 GGUF 없음(커뮤니티) | 201개 언어 | Apache-2.0 | **예비** (가장 작고 라이선스 자유) |
| [Qwen3.5-2B](https://huggingface.co/Qwen/Qwen3.5-2B) | 약 1.3GB | 61.2 | 위와 같은 구조, 더 큼 | 201개 언어 | Apache-2.0 | 1.5초 안에 들기 어려울 것으로 보고 제외 |
| [Qwen2.5-1.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF) | 1.12GB | 더 낮음(2024 세대) | Pi 5 decode 약 7~12 tok/s 보고 | 지원 | Apache-2.0 | 이전 잠정안 → 비교용 |
| [Gemma 4 E2B](https://knightli.com/ja/2026/04/08/gemma4-on-raspberry-pi5-benchmark/) | 수 GB | — | Pi 5 CPU 첫 토큰 약 7.8초 보고 | 지원 | Gemma 약관 | 제외 (너무 느림) |

선정 이유: 2B 이하 후보 중 **지시 따르기 점수가 가장 높고**(86.2 vs 52~61), **CPU 추론용으로 설계**되어 Pi에서 병목인 prefill에 유리하며, 한국어를 공식 지원하고, 공식 GGUF를 제조사가 직접 배포합니다. Pi 5에서 이 모델을 잰 공개 수치는 찾지 못했습니다. 위 속도는 다른 기기의 값이므로 **Pi 실측으로 확인**합니다.

## 라이선스 검토 (2026-10-09, 법률 자문 아님)

[LFM Open License v1.0](https://huggingface.co/LiquidAI/LFM2.5-1.2B-Instruct-GGUF/blob/main/LICENSE)과 [대회 요강](https://linkareer.com/activity/338955)을 대조한 결과, **이 대회에서 LFM2.5를 쓸 수 있다**고 판단합니다.

| 쟁점 | 원문 기준 | 우리 경우 |
|---|---|---|
| 상금이 "상업적 사용"인가 | 상업적 사용 = 직간접 상업적 이익 또는 **금전적 보상**을 위한 사용 | 상금(대상 300만 원 등)을 받을 수 있으므로 **보수적으로 상업적 사용으로 간주** |
| 상업적 사용 허용 조건 | 사용자(및 지배·피지배·공동지배 관계의 법인)의 **연매출 1천만 달러 미만**이면 허용 | 학생·개인 팀은 연매출이 기준보다 훨씬 낮음 → **허용 범위** |
| 등록·통지 | 요구 없음 | 해당 없음 |
| 배포 시 의무 | 라이선스 사본 제공, 수정 표시, 출처·고지 유지, NOTICE 포함 | 모델 파일을 저장소·제출물에 넣지 않고 Pi에서 따로 받음. 문서·발표 자료에 출처 표기 |
| 대회 저작권 조항 | 응모작 저작권은 응모자, 주관사는 목적 범위 내 이용, **타인 권리 침해 책임은 응모자** | 라이선스 조건을 지키면 문제 없음. [제3자 고지](third-party-notices.md) 유지 |

**예외로 다시 확인할 경우**: 팀원 소속 기업·기관의 업무로 수행해 그 법인의 매출이 기준을 넘는 경우, 수상 후 주관사·제휴사가 모델을 포함한 결과물을 상업적으로 재배포하는 경우, 이후 사업화로 연매출이 1천만 달러에 가까워지는 경우. 이때는 Liquid AI의 상업 라이선스를 받거나 **Apache-2.0인 Qwen3.5-0.8B로 교체**합니다. 교체는 설정의 모델 파일과 `model_id`만 바꾸면 되도록 만들어 두었습니다.

## 노트북 실측 (2026-10-09, llama.cpp b11172, 모델 SHA256 확인)

| 시험 | 결과 |
|---|---|
| 형식 | JSON 유효 21/21 (schema 제약) |
| 지연 | 프롬프트 약 182토큰, **중앙값 0.67초 / 최대 0.72초**, 첫 호출 0.75초 (노트북 x86 4스레드, Pi 수치 아님) |
| 캐시 | 하이브리드 구조라 요청마다 프롬프트 전체 재처리(체크포인트 옵션으로도 재사용 안 됨) → **프롬프트 길이가 곧 지연** |
| 판단 | 장면 C(긴 간격 뒤 1회 반대) → `wait` ✓. 반대가 2회인 경우도 `wait`로 답해 설계 기대와 14/21 일치. 프롬프트 문구·선택지 순서·예시를 바꿔 9가지를 시험했으나 1.2B 모델은 여러 사실을 조건으로 판단을 바꾸는 능력이 약했습니다 |
| 실서버 장애 | 서버 강제 종료 → Hold는 호출 없이 즉시 `wait`, 재시작 → 예열 후 정상 |
| 시연 전체 | 모의 방 + 실제 LFM: 장면 C Hold → LFM `wait` 0.7초 → No-Go로 A 정지 |

**설계 결론**: Hold는 Rule상 "긴 간격 뒤 1회 반대"일 때만 생기므로 실제 시연 입력에서는 기대대로 동작합니다. 다만 모델이 판단을 크게 바꾸지 못하므로 LLM의 가치는 **허용된 선택지 안의 안전한 응답과 설명**이며, V10에서 Rule-only 대비 이득을 따로 측정해 과장하지 않습니다. 모델은 자유 문장을 쓰지 않고(패턴 코드 → 고정 한국어 문장), 사실 계산은 허브가 합니다.

## 적용한 설정

| 항목 | 값 | 이유 |
|---|---|---|
| 실행기 | llama.cpp `llama-server`, `127.0.0.1:8080` 전용 | 허브와 별도 프로세스, 외부 노출 없음 |
| 서비스 | [`gonogo-llm.service`](../../deploy/rpi5/systemd/gonogo-llm.service): llama.cpp **b11172** 고정, `--threads 4 --ctx-size 2048 --parallel 1` | 동시에 Hold 1건 |
| 운영 | `LlmSupervisor`: 5초 상태 감시, 준비 시 예열 1회, 3회 연속 실패 시 30초 차단, Hold 동시 1건 | [호환성·예외 처리](compatibility.md) |
| 프롬프트 | 시스템(패턴→행동 안내) + 이벤트 줄 + 허브가 계산한 사실(반대 횟수, 간격, 사람 입력), 합계 약 180토큰. Source는 `S1`/`S2`/`LOCAL`로만 표시 | 재처리 비용 최소화, Controller 신원·센서 값 미포함 |
| 출력 | JSON schema `{pattern: enum, action: enum}`, `temperature 0`, `max_tokens 32`. 화면 이유는 패턴별 고정 한국어 | 형식 강제, 자유 문장 없음 |
| 설정 | `configs/rpi5/hub.example.toml`의 `llm.model_id = "lfm2.5-1.2b-instruct-q4_k_m"` | 기록·화면에 모델 식별 |

## Pi 실측 관문 (V8)

1. P0 Source Kill Test 통과 후, 모델 파일과 `llama-server`를 승인받아 준비합니다(이 저장소는 다운로드하지 않음).
2. 허브·Matter A/B·MQTT·화면을 켠 상태에서 `python scripts/rpi5/llm_bench.py --model-id lfm2.5-1.2b-q4_k_m --runs 20` → 같은 방식으로 Qwen3.5-0.8B 측정.
3. 합격 기준: **20회 모두 허용 답(JSON 유효)**, **최댓값 2.5초 미만**, 장면 C 여유 **1.5초 미만 비율** 기록, 전체 RSS·swap·온도 확인.
4. LFM2.5가 1.5초를 못 넘기고 0.8B가 넘기면 예비로 교체. 둘 다 2.5초를 못 지키면 LLM을 끄고 Rule-only(Hold → `wait`)를 사실대로 표시합니다. V10에서 Rule-only 대비 추가 가치가 없으면 LLM 필요성을 주장하지 않습니다.

현재 모델·런타임을 다운로드·설치·실행하지 않았습니다. 위 속도·점수는 공개 자료 인용이며 이 프로젝트의 측정값이 아닙니다.
