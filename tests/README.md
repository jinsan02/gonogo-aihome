# 표준 라이브러리 테스트

2026-10-16. 초기 저장소 검사뿐 아니라 Trace·SQLite·자동화·Gate·Hold·프레임·조립·HTTP/SSE·장애 주입 테스트가 구현돼 있다. 별도 Python 패키지 설치 없이 실행한다.

| 영역 | 주요 파일 |
|---|---|
| 계약·설정·스키마 | test_repository_contracts.py, test_handoff_examples.py, test_hub_config.py, test_internal_schema.py |
| Trace·Source·Recorder | test_trace_ingest.py, test_trace_receipts.py, test_source_review.py, test_sqlite_trace_recorder.py |
| Controller·자동화·Gate | test_chip_tool_session.py, test_automations.py, test_gate_rules.py, test_hub_demo.py |
| 특징·Nordic | test_interfaces.py, test_nrf_client.py, test_nrf_link.py |
| Hold·LLM | test_hold_contracts.py, test_hold_service.py, test_llm_prefix_cache.py, test_llm_supervisor.py, test_llm_bench.py |
| 조립·화면·운영 도구 | test_live_assembly.py, test_dashboard.py, test_smoke_faults.py, test_pi_tools.py, test_deploy_files.py |
| 라벨·export | test_train_labels.py, test_feature_export.py |

공식 실행은 저장소 루트에서 `.\scripts\check.ps1`. 직접 실행하려면 기존 Python으로 `python -m unittest discover -s tests -p "test_*.py"`를 사용한다. 기준 인터프리터는 `C:\gonogo-aihome\.conda\python.exe`이며 없으면 기존 python을 사용한다.

테스트는 mock 장치·HTTP 서버·프로세스와 임시 DB를 사용한다. 기본 검사에 실제 Matter·학습·모델 다운로드·LLM 모델 기동은 없다. localhost 소켓 권한이 제한되면 HTTP 테스트가 실패할 수 있고 POSIX pty가 없는 Windows에서는 일부 테스트가 제외된다.

CI는 Python 3.12 계약/전체 검사와 Python 3.11·3.13 호환 검사를 수행한다. [rpi5/tests/](../rpi5/tests/README.md)는 위치 안내이며 별도 자동 발견 대상이 아니다. 로컬 검사 통과는 [실물 원장](../experiments/registry.csv)의 시험을 대체하지 않는다.
