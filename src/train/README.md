# 오프라인 학습 경계 — Part 3 중심

2026-10-16 · 이 저장소에는 **라벨 계산·특징 export 코드**가 있으며 모델 optimizer/학습 루프·Dataset·가중치는 포함하지 않습니다. Nordic 합성 모델의 별도 학습 기록은 [모델 카드](../../docs/experiments/nrf54-handoff68-n5-draft-v2-model-card.md)에 있습니다. 아래 10/09 구현 설명의 라벨·열 계약은 현재 코드와 함께 확인합니다.

RPi5 온라인 실행 프로그램에 학습을 넣지 않습니다. 시연 runtime은 이 폴더를 import하지 않습니다.

## 2026-10-09: 라벨러와 학습 데이터 export (Part 2)

표준 라이브러리만 씁니다. 팀 결정에 따라 Part 3는 **numpy만** 쓰고 pandas는 쓰지 않습니다. 그래서 export가 라벨 계산·제외 처리·세션 번호를 모두 끝낸 뒤 넘깁니다.

- `labels.py`: 계약 6.2·6.2a·6.2b(v1.1 보완안, Part 2·3 내용 합의)의 1/0/null 라벨.
  - **1**: 개입이나 관측 중단 **전에** 15초 안의 교대 2건이 확인됨.
  - **0**: 15초 전체를 끊김·개입 없이 관측했고 반복이 없음.
  - **null**: 그 밖의 경우. 학습에서 제외하고 사유를 남깁니다.
  - 계약의 기대 라벨 표가 `tests/test_train_labels.py`의 테스트입니다.
- `export.py` + `scripts/rpi5/export_features.py`: Recorder SQLite → `features_v1.csv`, `excluded.csv`, `manifest.json`.
  - 특징값은 허브가 판정 순간 계산해 저장한 68바이트(`feature_vectors`)를 그대로 씁니다. 다시 계산하지 않으므로 학습 데이터와 Tiny AI 입력이 같습니다.
  - 미래 15초는 기기 시계(`mono_ms`)로 잽니다. 개입과의 선후는 Pi 수신 시각으로 비교합니다.

### null이 되는 경우 (`excluded.csv`의 `reason`)
| reason | 뜻 |
|---|---|
| `a_pause`, `scene_reset`, `manual_a_release` | 반복 확인 전에 미래 15초 안에서 개입이 일어남 |
| `history_*` | 이 샘플의 특징 입력(최근 8개 또는 30초) 구간에 개입이 겹침. 정지 중인 샘플 포함 |
| `local_or_group_in_future` | 확인 전에 LOCAL/GROUP 입력이 들어와 비교가 끊김 |
| `missing_record`, `reboot`, `conflicting_record`, `invalid_receipt` | 관측 품질 문제 |
| `input_outage` | MQTT 입력 중단 또는 ESP 오프라인(journal에서 읽음) |
| `observation_end` | 허브 실행이 15초가 지나기 전에 끝남 |
| `group_reference`, `failed_command_in_future` | GROUP 기준 샘플, 확인 전 실패 명령 |
| `no_online_features` | 판정되지 않은 기록(예: 순서가 어긋난 수신) |

`failed_command_in_future`(확인 전 실패한 CASE 명령 → null)는 보수적인 제외 정책입니다. 코드 구현과 최종 팀 라벨 합의/실물 학습 검증을 구분하며 후속 검토는 [#28](https://github.com/jinsan02/gonogo-aihome/issues/28)에서 추적합니다.

### 실행과 numpy로 읽기
```bash
sudo systemctl stop gonogo-hub
python3 scripts/rpi5/export_features.py /var/lib/gonogo/gonogo.sqlite3 --journal /var/lib/gonogo/journal/events-*.jsonl --p0-evidence "<원장 항목>" --out /home/gonogo/export-YYYYMMDD
```

```python
data = np.loadtxt("features_v1.csv", delimiter=",", skiprows=1, usecols=range(4, 74), dtype=np.int16)
session, X, y = data[:, 0], data[:, 1:69].astype(np.int8), data[:, 69]
```

numpy가 설치돼 있지 않아 위 numpy 코드는 실행해 보지 않았습니다. 테스트는 같은 열 규칙(쉼표 구분, 4~73열이 따옴표 없는 정수)만 확인합니다.

### 안전장치
- 모의 데이터는 `--allow-mock`이 있어야만 export하고, manifest에 `"mock": true`를 남깁니다.
- 실물 데이터는 `--p0-evidence`가 필요합니다. Source Kill Test 통과 전에는 학습용 데이터를 만들지 않습니다.
- 저장소 안에서는 무시 경로(`tmp/`, `experiments/runs/`, `experiments/results/`, `datasets/`)에만 씁니다. 결과 파일은 Git에 올리지 않습니다.

실물 Trace가 Recorder에 있다는 사실과 학습 Dataset export·재학습 완료는 다릅니다. 이 문서 갱신에서는 export·학습을 실행하지 않았고 추가 완료 근거도 만들지 않습니다. 관련 테스트는 [test_train_labels.py](../../tests/test_train_labels.py), [test_feature_export.py](../../tests/test_feature_export.py)이며 모의 임시 DB를 사용합니다. 세션 분할과 모델 학습 검증은 별도 작업입니다.
