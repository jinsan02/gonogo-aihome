# Pi 통합 테스트 위치

2026-10-16. 이 폴더 자체에는 테스트 모듈이 없다. Pi 통합·복구 테스트는 이미 루트 [tests/](../../tests/README.md)에 구현돼 있으며 공식 검사/CI가 `tests/test_*.py`를 발견한다.

| 대상 | 실제 테스트 |
|---|---|
| live 조립·A/B·수신 | [test_live_assembly.py](../../tests/test_live_assembly.py) |
| Rule·Safety·Hold·장면 | [test_hub_demo.py](../../tests/test_hub_demo.py) |
| HTTP/SSE·운영 토큰 | [test_dashboard.py](../../tests/test_dashboard.py) |
| 장애 주입·재시작·다중 관측자 | [test_smoke_faults.py](../../tests/test_smoke_faults.py) |
| 설정·사전 점검·서비스 | [test_hub_config.py](../../tests/test_hub_config.py), [test_deploy_files.py](../../tests/test_deploy_files.py) |

저장소 루트에서 `.\scripts\check.ps1`로 실행한다. 모의 네트워크 서버/프로세스 대역을 사용하며 실제 Matter 장치·LLM 모델·학습을 자동 실행하지 않는다. 이 폴더로 테스트를 옮기려면 발견 경로·CI도 명시적으로 바꿔야 한다.
