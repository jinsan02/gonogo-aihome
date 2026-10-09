# 세 파트 통합 릴리즈 준비

2026-10-09 · 정책/패키징 제안. 릴리즈·빌드·업로드는 하지 않았습니다.

## 한 버전으로 묶기

예: `v0.1.0-demo1`라는 하나의 태그 아래 **함께 시험한** ESP 펌웨어, Pi 프로그램, nRF 펌웨어를 배포합니다. 파트별 최신 파일을 무작위로 조합하지 않습니다. 소스는 저장소에, 빌드 파일은 이후 승인된 GitHub Release asset에 둡니다. 자동 생성 소스 archive만으로 설치 가능한 배포가 완성되는 것은 아닙니다.

| 예정 asset | 포함할 것 |
|---|---|
| ESP 패키지 | 대상 보드/SDK pin, flashing 산출물·주소, flash/복구 안내 |
| Pi 패키지 | 실행 코드, 설정 예시, 승인된 서비스/장치/브로커 설정, 설치·시작·종료 안내 |
| nRF 패키지 | 대상 DK·SDK/toolchain, flashing 산출물, engine/model 식별자, flash/복구 안내 |
| manifest | 소스 commit, 세 프로그램 build ID, Trace/frame/feature spec, 모델 식별자, 설정 버전, 검증 조합 |
| checksums + 안내 | 파일별 SHA-256, 하드웨어/환경 조건, 통합 시험·미검증 범위, 알려진 문제 |

Pi 패키지는 단일 `.exe`라고 가정하지 않습니다. Linux 환경의 프로그램·설정·서비스 묶음 형태로 준비하고 Python/시스템 도구/의존성 버전과 설치 절차를 명시합니다. 실제 packaging 방식은 코드가 생긴 후 결정합니다.

## 배포 전 확인

1. Part 1/2/3 관련 계약 승인, 대응 프로그램 버전 및 target SDK pin 확인.
2. Source Kill Test 오분류 0·누락 0, Command 비차단과 A pause 범위 검증.
3. 실제 nRF/fallback/Rule-only와 LLM/timeout 표시가 사실과 일치하는지 확인.
4. 깨끗한 Pi 환경에서 설치·시작·재시작·중단·복구 절차 검증. 이번에는 수행하지 않음.
5. 릴리즈에 필요한 SDK/모델/라이브러리/학습 산출물 재배포 권한 확인. 승인된 모델 포함 firmware도 같은 검토 대상.
6. 비밀·Wi-Fi·인증서·개인키·Fabric 저장소·실제 Source Registry·로그·Dataset·로컬 환경 제외 확인.
7. 통합 검증 후 태그·draft release 준비, 실제 publish는 별도 명시적 승인.

현재 `model.h` 커밋/배포와 외부 학습 서비스 사용 여부는 팀 결정 대상입니다. 릴리즈라는 이유로 가중치·데이터 업로드 권한이 생기지 않습니다. 안전한 설정 template의 placeholder는 설치 시 로컬에서 채웁니다. Commissioning 결과와 Controller credential은 대상 Pi에서 생성·보관하며 릴리즈에 묶지 않습니다.
