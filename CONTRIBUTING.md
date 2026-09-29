# Go/No-Go 협업 규칙

이 문서는 Private GitHub 저장소에서 팀이 코드, 펌웨어, 문서, 실험을 같은 기준으로 관리하기 위한 규칙입니다.

## 1. 작업 시작 전

1. `AGENTS.md`와 기준선 문서를 확인합니다.
2. 작업을 다음 중 하나로 분류합니다.
   - A: 제출안의 고도화
   - B: 본선 실험을 위한 추가
   - C: 제품 자체를 바꾸는 피벗
3. C 작업은 팀 합의와 ADR 없이 구현하지 않습니다.
4. AI 관련 작업은 Source Attribution Kill Test보다 앞서지 않습니다.

## 2. 브랜치 이름

영문 소문자와 하이픈을 사용합니다.

```text
feature/interaction-trace
fix/source-token-parsing
docs/demo-script
experiment/e001-rule-baseline
firmware/esp32-source-hook
```

장기 브랜치를 만들기보다 작은 단위로 자주 병합합니다.

## 3. 커밋 메시지

권장 형식:

```text
<type>(<optional-scope>): <summary>
```

허용 type:

- `feat`: 기능 또는 계약 추가
- `fix`: 오류 수정
- `docs`: 문서 변경
- `test`: 테스트 추가·수정
- `refactor`: 동작을 바꾸지 않는 구조 개선
- `chore`: 저장소 설정과 유지보수
- `ci`: CI 변경
- `firmware`: 펌웨어 변경
- `experiment`: 실험 계획·평가 코드 변경

예:

```text
feat(trace): add CASE source fields
docs: clarify Multi-Admin scope
test(gate): protect current-command invariant
```

## 4. Pull Request

PR은 다음을 포함해야 합니다.

- 작업 분류 A/B/C
- 변경 목적과 범위
- Matter Interaction 용어와 Source Attribution 영향
- 현재 Matter Command 정상 처리 원칙 영향
- 저위험/고위험 기기 경계 영향
- 실행한 검사와 결과
- 실행하지 않은 항목과 이유

PR은 가능한 한 하나의 주제만 다룹니다. 리뷰 가능한 크기로 나누고, CI 실패를 해결한 뒤 병합합니다.

## 5. 필수 검사

커밋 전 실행:

```powershell
.\scripts\check.ps1
```

pre-commit 훅과 GitHub Actions도 같은 저장소 계약과 표준 라이브러리 테스트를 실행합니다. 검사 과정에서 패키지를 설치하거나 업그레이드하지 않습니다.

## 6. 경계 규칙

- `src/matter`: Matter 연결과 Source metadata 획득
- `src/trace`: Interaction 기록
- `src/gate`: 결정론적 판정과 안전 정책
- `src/model`: Tiny AI inference
- `src/train`: 오프라인 학습
- `src/agent`: Hold 전용 Small LLM
- `src/eval`: 비교 평가
- `firmware`: 타깃별 펌웨어

Matter transport, Trace, Gate, 모델, LLM을 한 모듈에 섞지 않습니다.

## 7. 실험 변경

- 실험 전에 `experiments/registry.csv`에 ID를 등록합니다.
- 템플릿에 질문, 고정 조건, 비교군, 지표를 기록합니다.
- 실험 결과가 나오기 전에는 예상치를 실제 성능처럼 쓰지 않습니다.
- Dataset, 모델 Weight, Run 출력은 Git에 커밋하지 않습니다.

## 8. 보안

다음은 커밋 금지입니다.

- GitHub token, API key, Fabric credential
- 인증서와 개인키
- Wi-Fi 자격증명
- 사용자 또는 기기 개인정보가 담긴 로그
- 로컬 가상환경
- 배포 권한이 없는 외부 문서·Dataset·모델

민감정보가 커밋되었다면 단순 삭제 커밋으로 끝내지 말고 즉시 팀에 알리고 해당 자격증명을 폐기·재발급합니다.

## 9. 리뷰 체크리스트

- A/B 역할이 뒤집히지 않았는가?
- Matter Event와 Matter Interaction을 혼용하지 않았는가?
- Multi-Admin과 Joint Fabric을 구분했는가?
- Controller를 내부 Routine으로 오인하지 않았는가?
- Groupcast와 CASE-unicast가 구분되는가?
- No-Go가 현재 Matter Command를 막지 않는가?
- Hold만 Small LLM으로 전달되는가?
- 고위험 기기 자동 조정 가능성이 생기지 않았는가?
- 테스트와 문서가 함께 갱신됐는가?
