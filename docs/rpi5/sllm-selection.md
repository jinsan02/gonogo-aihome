# Hold 전용 Local Small LLM 후보 조사

2026-10-09 · 문서·공식 모델 카드 조사 후 **사용자가 1.5B 양자화 버전을 잠정 기준으로 지정**. 설치/실측 결과가 아니다. 최신 시연 원본은 Downloads의 2026-10-08 v1.1이며 두 사본의 내용이 같다. 프로젝트 기준선은 별도 `docs/PROJECT_BASELINE.md` v1.1이다.

## 시연에서 모델이 할 일

장면 A(Go)와 B(No-Go)는 LLM 호출 0, C의 첫 불확실한 B OFF에서만 Hold 1회가 목표다. 모델은 Matter Command를 보내거나 현재 명령을 막지 않는다. Safety Gate가 허용한 `wait`(대기), `notify`(로컬 화면 알림), `ignore`(현재 사건 묶음만 넘김) 중 하나와 짧은 이유만 돌려준다. `pause`는 기준선의 최대 행동 후보에 있지만 **시연 v1.1 Hold subset 밖**이다. D3/D6의 최종 확인란은 아직 미기입이다. 2.5초 제한을 넘기거나 잘못된 답이면 규칙 기본값 `wait`를 쓰고, 뒤따르는 짧은 반복의 Rule No-Go가 우선한다.

| 후보 | 공식 GGUF 파일 크기·라이선스 | 판단 |
|---|---|---|
| [Qwen2.5-1.5B-Instruct Q4_K_M](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF) | 약 1.12GB, Apache-2.0 | **사용자 지정 잠정 기준**. 한국어 선택지 준수·2.5초·실제 RSS는 Pi 미실측. |
| [Qwen2.5-0.5B-Instruct Q4_K_M](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF) | 약 491MB, Apache-2.0 | 1.5B의 지연·자원 실패 시 비교할 축소 후보. 품질도 별도 평가 필요. |
| [ggml-org Qwen3.5-0.8B Q4_0](https://huggingface.co/ggml-org/Qwen3.5-0.8B-GGUF) | 약 563MB, Apache-2.0 | 신규 계열 대조 후보. 시연 직전 기본 모델 교체 사유로 삼지 않음. 프롬프트/런타임 정합성을 별도 검증해야 함. |

위 수치는 **모델 파일 크기**이지 Pi의 실제 RSS, KV cache, 처리속도, 전체 서비스 메모리 사용량이 아니다. Pi 5는 8GB 장비지만 약 7GB는 Go/No-Go 전체의 **계획 예산**이고 LLM 단독 가용량이 아니다. SafeWave 중지는 시연 때 가능하다는 사용자 확인이 있으나 현재 서비스를 건드리지 않는다.

실행기 후보는 네이티브 CPU-only [`llama.cpp`의 `llama-server`](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md)다. JSON schema 제약 출력 기능을 사용하더라도 허브가 `request_id`·`episode_id`·허용 행동·기한·늦은 답을 **다시 검증**한다. 서버는 loopback 전용으로 두고, 모델 응답은 `src/agent/contracts.py`의 순수 계약을 통과한 뒤에만 후속 Gate 판단 대상으로 삼는다. 자유 텍스트 이유를 명령으로 해석하지 않는다.

## 승인 후 Pi 실측 관문

1. P0 Source Attribution Kill Test를 먼저 통과하고, Part 1 계약/실제 Pi OS·Python·메모리 상태를 확인한다. 그 전에는 모델·실행기를 설치하거나 받지 않는다.
2. 실제 허브·Matter A/B·MQTT·화면을 함께 켠 상태에서 cold/warm Hold 각각을 측정한다. 시연 V8의 Hold 20회 **최댓값 2.5초 미만**과 구조화 응답 유효율, 전체 RSS/기동 피크·swap·온도를 기록한다. 현재 수치는 전부 미측정이다.
3. 모델을 끈 경우 timeout→`wait`, 허용 외 답·stale 응답 거부, 뒤따른 Rule No-Go 우선, 장면 reset 후 늦은 답 폐기를 검증한다.
4. 잠정 1.5B가 지연·자원·응답 품질 기준을 함께 만족하지 못하면 0.5B를 동일 입력으로 비교한다. 어느 후보도 통과하지 못하면 Rule-only/기본값을 사실대로 표시하고, V10에서 Rule-only보다 추가 가치가 있는지 확인한다.

이번에는 모델·데이터·런타임을 다운로드/설치/호출하지 않았다. Pi 연결과 팀 승인 후 측정값으로만 선택을 확정한다.
