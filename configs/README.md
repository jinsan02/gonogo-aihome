# 설정·스키마

2026-10-16. Git에는 스키마와 비밀 없는 예시만 둔다.

| 경로 | 내용 |
|---|---|
| [interaction_trace.schema.json](interaction_trace.schema.json) | Matter Interaction 공통 최소 필드 계약 |
| [safety_policy.example.json](safety_policy.example.json) | 판정·최대 Hold 행동·자동 pause 경계 예시 |
| [rpi5/](rpi5/README.md) | 실행 TOML·환경변수 예시와 SQLite 스키마 |

실제 TOML parser는 [rpi5/app/config.py](../rpi5/app/config.py)에 구현돼 있다. JSON 정책 예시를 실행기가 자동으로 읽는다고 가정하지 않는다. 실제 장치 등록 정보·운영 값은 설치별 TOML과 제한된 자격증명 파일에 둔다.

`configs/local/`는 Git 무시 경로다. 비밀번호·토큰·Fabric 저장소·개인 메모를 커밋하지 않는다. 예시 파일은 실제 Pi 배포 설정의 사본이 아니며 기본값과 실물 적용값은 [하위 설명](rpi5/README.md)에서 구분한다.
