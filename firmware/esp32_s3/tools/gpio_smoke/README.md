# gpio_smoke — 배선 확인용 GPIO 시험 앱 (단계 0)

2026-10-16 · 독립 ESP-IDF 진단 앱입니다. 아래 flash 명령은 해당 보드의 실행 앱을 교체하므로 본선 전구 펌웨어를 유지하는 일반 점검과 구분합니다. 여기에는 Matter·MQTT·Source Attribution·Pi 정책이 없습니다. 저장소 Python 기본 검사는 이 앱을 빌드·업로드하지 않습니다.

Matter 없이 전구 구동 핀과 벽 스위치 배선만 확인합니다.

| 신호 | 핀 | 동작 |
|---|---|---|
| 전구 구동 | GPIO4 출력 | 1초마다 켜짐/꺼짐. HIGH = 켜짐 (`GONOGO_BULB_ACTIVE_HIGH`, 기본 y) |
| 벽 스위치 | GPIO5 입력, 내부 풀업 | 누르면 LOW. 하강 에지 + 50ms 디바운스, 누를 때마다 1회 |

## 빌드와 실행

ESP-IDF v5.5.5 환경(`. ~/esp/esp-idf/export.sh`)에서:

```bash
idf.py -B ~/gonogo-build/gpio_smoke build
idf.py -B ~/gonogo-build/gpio_smoke -p <PORT> flash monitor
```

## 통과 기준

- LED가 1초마다 켜지고 꺼지며, 직렬에 `LED ON` / `LED OFF`가 번갈아 나옵니다.
- 스위치를 누를 때마다 `BUTTON`이 한 줄 나옵니다 (길게 눌러도 한 줄).
