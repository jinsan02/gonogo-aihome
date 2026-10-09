# PR #10 리뷰 반영 기록

2026-10-09 · 분류 B(본선 실험 계약 보완) · Part 2·3 내용 합의, 로컬 보완의 후속 PR 검토 대기

## 확인한 사실

- [PR #10](https://github.com/jinsan02/gonogo-aihome/pull/10)의 merge commit은 `dca8e83`입니다. 현재 RPi5 브랜치의 시작점에 이미 포함돼 있어 다시 merge/cherry-pick하지 않았습니다.
- 리뷰 대상은 `9ba5039`. Part 3(@Ldg48)의 기존 리뷰 상태는 여전히 **CHANGES_REQUESTED**이며 Approve가 아닙니다. CI 성공과 PR 병합을 계약 최종 승인으로 바꾸지 않습니다.
- 리뷰 등록은 10/09 00:02 KST, 병합은 10/09 00:30 KST입니다. 라벨·confidence 지적은 확인 당시 GitHub main의 계약 문서에 아직 반영되지 않았습니다.
- USB 가상 시리얼, Pi 특징 계산/판정, nRF 추론 역할 분리에는 리뷰에서 동의했습니다. 10/09 [후속 댓글](https://github.com/jinsan02/gonogo-aihome/pull/10#issuecomment-6073941694)의 **“동의합니다”**는 직전 질문의 N5·N6·전체 v1.0 보완안에 대한 Part 3의 내용 동의로 기록합니다. 따라서 N1~N6/N13은 Part 2·3 **내용 합의**입니다. 보완 파일은 아직 로컬 변경이며 후속 PR에서 검토 가능하게 올려야 합니다. ADR 전체 accepted와 실물 검증은 별도입니다.

## 반영한 두 리뷰

| 리뷰 | 로컬 보완 | 남은 일 |
|---|---|---|
| [라벨 0/null](https://github.com/jinsan02/gonogo-aihome/pull/10#discussion_r4220622018) | 완전한 무개입 15초 관측에서만 0. 중단/누락/재부팅/pause는 확인 불가 시 null 제외. 개입 전에 확인된 1은 보존 | Part 3 댓글 동의 확인; 후속 PR/라벨러 구현·테스트는 남음 |
| [정수 confidence](https://github.com/jinsan02/gonogo-aihome/pull/10#discussion_r4220622032) | 최솟값 1/255, p_hat/c_hat 복원 정의, 같은 p_q에 한정한 변환 일치, 경계 테스트 3개 추가 | Part 3 댓글 동의 확인; 실제 모델 보정/성능 검증은 미수행 |

LOCAL/GROUP이 미래 구간에 나타나면 비교를 끊고 미확인 sample은 null, 상태 미변경 CASE도 직전 비교자는 갱신하는 **보완안**과 기대 라벨 예시를 계약에 추가했습니다. Part 3는 이 경계를 포함한 댓글에 동의했습니다. 개입 후 학습 입력 이력을 언제 정상으로 재사용할지의 상세 기준은 여전히 합의 전 제외로 둡니다. 댓글 동의는 실제 코드·모델 검증 완료가 아닙니다.

이 규칙은 미래 관측을 이용한 **오프라인 정답 생성**에만 해당합니다. 미래 15초·label/null·개입 이후 정보는 온라인 Feature Builder나 Tiny AI 입력에 넣지 않습니다. null을 Hold 판정으로 변환하지도 않습니다.

## 실물 보고의 범위

팀원 보고: Windows, `gonogo-nordic-base 0.1.0`, PCA10184에서 COM3/VCOM 1, 115200bps 8N1, DTR=true/RTS=false. 포트 재열기 5회에 reset 미관측, **ASCII 진단 PING** 10/10 통과.

아직 확인하지 않은 것:

- Pi에서의 앱 UART 장치 이름·port-open reset.
- 계약의 `0xA5` 바이너리 PING/INFO/INFER 요청·응답.
- Tiny AI 탑재·실제 추론·모델 정합성.

Pi 어댑터는 ASCII 진단 성공을 바이너리 추론 성공으로 표시하지 않습니다. 실제 J-Link serial은 리뷰/로컬 설정으로 관리하고 배포 예시에 포함하지 않습니다. 이번 작업은 보고를 읽어 문서에 반영한 것이며 실물 재시험을 하지 않았습니다.

## 다음 조치

1. 2026-10-09 [PR #10 추가 댓글](https://github.com/jinsan02/gonogo-aihome/pull/10#issuecomment-6073801459)에 N5/N6/전체 계약 재확인을 요청했고, Part 3의 [“동의합니다” 회신](https://github.com/jinsan02/gonogo-aihome/pull/10#issuecomment-6073941694)을 확인했습니다. [게시한 질문 원문](pr10-confirmation-comment.md)은 당시 기록으로 보존합니다.
2. 로컬 보완 문서·테스트를 후속 PR에 올려 검토 가능하게 합니다. GitHub의 기존 리뷰 상태는 역사적 기록으로 그대로 보이며, ADR은 Part 2·3 내용 합의/Part 1 참고 회신·후속 PR 대기로 표시합니다. 댓글 동의와 formal review/실물 시험을 구분합니다.
3. H1/H2의 parser·Recorder 인터페이스 준비에 관측 품질·개입 marker를 포함합니다. label 계산과 AI 입력은 분리합니다.
4. H6에서 실제 바이너리 전송과 골든 feature를 검증합니다. 학습/데이터 생성은 Source Kill Test 및 별도 승인 후입니다.

로컬 검증: `scripts/check.ps1`의 저장소 계약 검사와 표준 라이브러리 테스트 **15개 통과**. 기존 예시 프레임도 검사합니다. 라벨 기대 표는 아직 실행 가능한 라벨러 테스트가 아니며, 합의 후 구현할 테스트 명세입니다. 기준 Python이 없어 기존 bootstrap Python을 사용했고 설치하지 않았습니다.
