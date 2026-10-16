# 저장소 계약 검사기

2026-10-16. [check_repo.py](check_repo.py)는 필수 경로·디렉토리 경계, Trace 최소 스키마, 판정 이름·핵심 README 용어·안전 정책 계약 등을 Python 표준 라이브러리로 검사한다.

공식 진입점은 [scripts/check.ps1](../scripts/check.ps1)이며 Git hook·CI도 같은 검사기와 루트 테스트를 사용한다. 이 검사기는 패키지를 설치하거나 장치·모델·데이터셋을 실행하지 않는다.

통과는 검사 대상 계약의 일관성 증거이며 모든 Markdown 문장·링크·Source 인증·실물 시연 재현을 보장하지 않는다. 관련 테스트: [test_repository_contracts.py](../tests/test_repository_contracts.py). 새 문서나 경계를 추가할 때 실제 파일·코드와도 대조한다.
