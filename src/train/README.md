# 오프라인 학습 경계 — Part 3 중심

RPi5 온라인 실행 프로그램에 학습을 넣지 않습니다. 향후 승인된 데이터로 feature export, 라벨 계산, Rule/Markov/Logistic baseline, Tiny AI 학습을 수행하는 자리입니다.

Part 2는 Recorder 원본과 동일 Feature Builder 정의를 제공하고 Part 3와 계약을 맞춥니다. 데이터·모델 외부 업로드, 재학습, model.h 커밋/배포는 별도 합의가 필요합니다. Source Kill Test 통과와 승인 전에는 실제 학습/데이터 생성/다운로드를 하지 않습니다.

현재 README와 기존 package marker뿐이며 학습 워크플로는 없습니다. 시연 runtime에서 이 폴더를 import해 학습이나 export를 시작하지 않습니다.

[PR #10 리뷰 보완안](../../docs/rpi5/pr10-review-followup.md): 미래 15초 무개입 완전 관측만 0, 개입 전 확인된 반복은 1, 나머지 관측 부족/개입은 null 제외. LOCAL/GROUP 경계·상태 미변경 CASE 비교와 개입 후 sample 사용 조건은 Part 3 재검토 대상입니다. 계약 기대 예시를 승인 후 라벨러 테스트에 옮기며 이번에는 구현·Dataset 생성을 하지 않습니다.
