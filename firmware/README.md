# 펌웨어 경계

2026-10-16. ESP 실제 소스와 Nordic 보드 계약/보관 안내를 분리한다.

| 경로 | 현재 저장소 내용 |
|---|---|
| [esp32_s3/](esp32_s3/README.md) | 전구·압력·조도 펌웨어, Source hook·MQTT·배선 시험 코드 |
| [nrf54lm20_dk/](nrf54lm20_dk/README.md) | USB 추론 타깃·모델 식별·보관 범위 안내. 보드 빌드 소스/모델 바이너리는 미포함 |

ESP는 현재 Matter Command를 처리하고 관측 Trace를 생성한다. 정책·Safety Gate·LLM·A pause는 Pi에 둔다. Nordic은 반복 위험·confidence를 반환하며 Matter 조명을 직접 제어하지 않는다.

본선에 실물 보드가 사용됐다는 사실과 이 저장소만으로 모든 보드를 다시 빌드할 수 있다는 주장은 다르다. SDK pin·로컬 비밀·빌드 재현 정보·별도 자산은 하위 설명을 따른다. 현재 MVP는 Multi-Admin이며 Joint Fabric 구현을 주장하지 않는다. 이번 문서 갱신에서 빌드·flash·장치 실행은 하지 않는다.
