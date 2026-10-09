# Matter 어댑터와 자동화 경계

Part 2 담당. 인증 Source를 만들어내는 계층이 아니라 Controller/Fabric 연동과 **실제 기기에서 수집한 Source metadata 사용 경계**입니다. 기기의 Source hook 구현은 Part 1 펌웨어입니다.

- [controllers/](controllers/README.md): A/B 별도 Controller 저장소와 명령/구독 어댑터.
- [automations/](automations/README.md): 독립 A/B Routine, A의 다음 Command 생성 pause.
- [sensors/](sensors/README.md): 조도·압력 입력을 자동화에만 전달.

Source Registry는 authenticated CASE Peer Node ID와 Fabric context의 조합으로 매핑합니다. Controller 내부 Routine은 Matter metadata만으로 식별하지 않습니다. 단일 Routine과 Controller 1:1인 시험 구성은 별도로 기록합니다. Groupcast와 CASE-unicast를 구분합니다.

Gate 임계값, Tiny AI, LLM 호출, 데이터셋 학습은 두지 않습니다. child folder는 README만 있으며 아직 Python package/SDK binding이 아닙니다.
