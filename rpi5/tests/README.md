# Pi 허브 통합 테스트 자리

현재는 계획만 있으며 실행할 새 테스트 모듈은 없습니다. 기존 저장소 검사는 루트 `scripts/check.ps1`로 실행합니다. 추후 이 폴더의 테스트 발견 방식을 정할 때 루트 검사/CI에 명시적으로 연결합니다. 현재 검사에 자동 포함된다고 가정하지 않습니다.

우선 시험:

1. 설정 검증과 시작/종료, AI/LLM 비활성 경로.
2. Trace ingest → 원본 보관 → 정규화 → 판정 → A pause 전체 연결.
3. A/B 독립 동작, B pause 요청 거부, A pause 중 다음 Command 생성 없음.
4. 현재 Matter Command 비차단, 중복 제거, 누락 경고, 재부팅 구간 분리.
5. nRF 실패와 fallback/Rule-only 전환의 실제 출처 표시.
6. Hold 허용 답/timeout, Rule No-Go 우선, 오래된 LLM 답 폐기.
7. 장면 reset 보존 항목과 B→C 전환 순서.

하드웨어·네트워크·모델·LLM을 사용하는 시험은 기본 검사에서 자동 실행하지 않습니다. 실물 시험은 승인과 사전 실험 원장 등록이 필요합니다. 상세 완료 기준은 [구현 계획](../../docs/rpi5/implementation-plan.md)에 있습니다.
