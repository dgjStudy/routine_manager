# Routine Manager 아키텍처 문서

> 상태: 개발 중 (WIP). 이 문서는 현재 코드(`main` 브랜치) 기준의 구조를 설명합니다.

## 1. 한 줄 요약

Windows에서 **현재 포그라운드(활성) 창의 프로세스**를 1초마다 감지해, 사용자가 등록한 프로그램의 사용 시간을 누적하고 목표(TARGET) 달성 또는 제한(LIMIT) 초과 여부를 작은 항상-위 타이머 창에 보여주는 데스크톱 앱입니다.

| 항목 | 내용 |
|---|---|
| 언어 / UI | Python, PySide6 (Qt 6) |
| OS API | `pywin32`(win32gui, win32process), `psutil`, `ctypes`(GetLastInputInfo) |
| 저장소 | 로컬 `config.json` (gitignore 대상) |
| 배포 | PyInstaller 단일 실행 파일 (`RoutineManager.spec`) |
| 플랫폼 | Windows 전용 (타 OS는 더미 값 반환) |

## 2. 디렉터리 구조

```
routine_manager/
├─ main.py                 앱 진입점
├─ core/                   백엔드 (UI 비의존 로직, 단 tracker는 QThread 사용)
│  ├─ models.py            RoutineItem 데이터 모델
│  ├─ config.py            ConfigManager (JSON 입출력)
│  ├─ tracker.py           활성 창/유휴 감지 + 백그라운드 스레드
│  └─ utils.py             시간 포맷, 리소스 경로, 실행 중 프로그램 목록
├─ ui/                     프레젠테이션 계층
│  ├─ timer_widget.py      메인 창 MicroRoutineApp
│  ├─ dialogs.py           루틴 추가 다이얼로그 RoutineAddDialog
│  └─ styles.py            다크 테마 QSS (DARK_QSS)
├─ resources/icons/        timer_logo.svg / .ico
├─ app.py, models.py, tracker.py   레거시 호환 래퍼 (core/, main.py 로 위임)
├─ config.json             런타임 데이터 (루틴 목록 + 누적 시간)
└─ RoutineManager.spec     PyInstaller 빌드 설정 (build/, dist/ 는 산출물)
```

## 3. 계층 구성

```mermaid
flowchart TB
    subgraph Entry["진입점"]
        MAIN["main.py<br/>QApplication, High DPI, 아이콘"]
    end
    subgraph UI["ui/ (프레젠테이션)"]
        TW["timer_widget.py<br/>MicroRoutineApp"]
        DLG["dialogs.py<br/>RoutineAddDialog"]
        QSS["styles.py<br/>DARK_QSS"]
    end
    subgraph CORE["core/ (백엔드)"]
        MODEL["models.py<br/>RoutineItem"]
        CFG["config.py<br/>ConfigManager"]
        TRK["tracker.py<br/>ProcessWindowTracker<br/>TrackerWorkerThread"]
        UTL["utils.py"]
    end
    subgraph EXT["외부"]
        WIN["Windows API<br/>win32gui / psutil / user32"]
        JSON[("config.json")]
    end

    MAIN --> TW
    TW --> DLG
    TW --> QSS
    TW --> CFG
    TW --> TRK
    TW --> MODEL
    DLG --> TRK
    DLG --> UTL
    CFG --> MODEL
    CFG <--> JSON
    TRK --> WIN
    UTL --> WIN
```

의존 방향은 **ui → core** 한 방향입니다. `core`는 `ui`를 import하지 않습니다.

## 4. 모듈별 책임

### `main.py`
- `AppUserModelID` 설정(작업표시줄 아이콘 분리), High DPI 반올림 정책 `PassThrough` 설정.
- `QApplication` 생성 후 아이콘 적용, `MicroRoutineApp` 표시, 이벤트 루프 실행.

### `core/models.py` — `RoutineItem` (dataclass)
| 필드 | 설명 |
|---|---|
| `id` | 식별자 (신규 생성 시 `int(time.time())`) |
| `name` | 표시 이름 |
| `target` | 추적 대상 프로세스명 (예: `Code.exe`) |
| `type` | `"TARGET"`(목표 달성) 또는 `"LIMIT"`(시간 제한) |
| `goal_seconds` | 목표/제한 시간(초) |
| `elapsed_seconds` | 누적 사용 시간(초) |

파생 속성: `is_goal_reached`(TARGET은 `>=`, LIMIT은 `>`), `progress_ratio`(0.0~1.0).

### `core/config.py` — `ConfigManager`
- `load_routines()`: `config.json` 읽어 `RoutineItem` 리스트로 변환. 파일이 없거나 오류면 빈 리스트.
- `save_routines(items)`: 전체 목록을 JSON으로 덮어쓰기(UTF-8, indent=2).
- 경로는 기본값 `"config.json"` (현재 작업 디렉터리 기준 상대경로).

### `core/tracker.py`
- `BaseTrackerProvider`: 추적 인터페이스(`get_active_window_info`).
- `ProcessWindowTracker`: 포그라운드 창 → PID → 프로세스명, 그리고 `GetLastInputInfo`로 **유휴 시간** 계산. 반환 형태:
  `{"process_name": str, "title": str, "idle_seconds": float}`
- `TrackerWorkerThread(QThread)`: `interval_ms`(기본 1000)마다 위 정보를 수집해 `window_info_updated(dict)` 시그널로 전달.

### `core/utils.py`
- `get_resource_path()`: PyInstaller(`sys._MEIPASS`)와 개발 환경 모두 대응.
- `format_time()`: 초 → `MM:SS` / `HH:MM:SS`.
- `get_running_windows_processes()`: 보이는 최상위 창을 열거해 프로세스 이름 기준 중복 제거 후 최대 8개 반환(자기 자신, explorer 등 제외).

### `ui/timer_widget.py` — `MicroRoutineApp(QWidget)`
메인 창. 항상 위(`WindowStaysOnTopHint`), 크기 고정.

| 모드 | 크기 | 내용 |
|---|---|---|
| 타이머 모드 | 380×110 | 루틴 콤보박스, `경과 / 목표` 시계, 초기화 버튼, 프로그레스 바, 상태 문구 |
| 확장 모드 | 380×480 | 위 + 전체 루틴 카드 목록(초기화/삭제), "스마트 루틴 추가" 버튼 |

주요 상태: `routines`, `current_routine_id`, `is_expanded`. 핵심 메서드는 `_on_window_info_updated`(틱 처리), `_toggle_expand`, `_build_routine_list`, `_reset_routine`, `_delete_routine`, `_open_add_dialog`.

### `ui/dialogs.py` — `RoutineAddDialog(QDialog)`
루틴 등록 폼. 대상 프로세스를 입력하는 3가지 방법:
1. 직접 입력
2. 실행 중 프로그램 버튼 목록에서 선택 (`get_running_windows_processes`)
3. **화면 클릭 감지**: 200ms 타이머로 활성 창을 폴링(최대 15회 ≈ 3초)해 자기 자신/python 이외의 첫 프로세스를 채택

저장 시 입력 검증(이름·대상 필수, 목표 시간은 양의 정수 분) 후 `RoutineItem`을 만들어 콜백으로 전달합니다.

### `ui/styles.py`
`DARK_QSS` 단일 상수. 배경 `#20232A` / 카드 `#2B2F3A`, 강조 파랑 `#2563EB`, 위험 빨강, 성공 초록 등. `objectName` 기반 셀렉터(`MiniCard`, `TimerDisplay`, `PrimaryButton`, `ResetButton`, `DangerButton` 등)로 스타일을 적용합니다.

## 5. 런타임 흐름

### 5.1 1초 틱 (핵심 루프)

```mermaid
sequenceDiagram
    participant W as TrackerWorkerThread
    participant T as ProcessWindowTracker
    participant OS as Windows API
    participant UI as MicroRoutineApp (메인 스레드)
    participant C as ConfigManager

    loop 1초마다
        W->>T: get_active_window_info()
        T->>OS: GetForegroundWindow / psutil / GetLastInputInfo
        OS-->>T: 프로세스명, 제목, 유휴 초
        T-->>W: info dict
        W-->>UI: window_info_updated(info) 시그널
        UI->>UI: 루틴별 target == 프로세스명 AND 유휴 < 10초 ?
        alt 일치
            UI->>UI: elapsed_seconds += 1
            UI->>C: save_routines()
        end
        UI->>UI: 시계/프로그레스 바/상태 문구 갱신
    end
```

**집계 규칙**: 프로세스명 일치(대소문자 무시) **그리고** 유휴 시간 10초 미만일 때만 +1초. 활성 상태는 현재 선택된 루틴뿐 아니라 **모든 루틴**에 대해 판정합니다.

### 5.2 상태 문구 우선순위 (현재 선택 루틴)

| 우선순위 | 조건 | 문구 / 색 |
|---|---|---|
| 1 | 목표 도달 | TARGET: "목표 달성 완료"(초록), LIMIT: "시간 초과 경고"(빨강) |
| 2 | 대상 앱 + 유휴 ≥ 10초 | "유휴 감지 … 일시정지"(주황) |
| 3 | 대상 앱 활성 | "작업 진행 중"(파랑) |
| 4 | 그 외 | "대기 중 (현재: …)"(회색) |

### 5.3 루틴 추가

```mermaid
sequenceDiagram
    actor U as 사용자
    participant UI as MicroRoutineApp
    participant D as RoutineAddDialog
    participant C as ConfigManager

    U->>UI: "스마트 루틴 추가"
    UI->>D: 다이얼로그 생성 (on_save_callback)
    U->>D: 프로세스 선택/감지, 이름·유형·시간 입력
    D->>D: 입력 검증
    D->>UI: callback(RoutineItem)
    UI->>UI: routines.append, current_routine_id 갱신
    UI->>C: save_routines()
    UI->>UI: 드롭다운/목록 재구성
```

## 6. 데이터 스키마 (`config.json`)

```json
[
  {
    "id": 1,
    "name": "VS Code 코딩",
    "target": "Code.exe",
    "type": "TARGET",
    "goal_seconds": 3600,
    "elapsed_seconds": 0
  }
]
```

루트가 루틴 객체의 배열입니다. 누락된 필드는 로드 시 기본값(`type=TARGET`, `goal_seconds=3600`, `elapsed_seconds=0`)으로 채워집니다.

## 7. 스레딩 모델

- **백그라운드**: `TrackerWorkerThread` 하나. Windows API 호출만 수행하고 UI·데이터를 직접 건드리지 않습니다.
- **메인(UI) 스레드**: 시그널 수신 후 모델 갱신, 파일 저장, 화면 갱신을 모두 처리합니다. 데이터 경쟁은 시그널/슬롯 경계로 회피합니다.
- **종료**: `closeEvent`에서 `worker.stop()`(루프 종료 후 `wait()`), 마지막으로 저장.

## 8. 빌드 / 배포

- PyInstaller로 `.exe` 생성. 아이콘은 `resources/icons/`에 있고, 번들 환경에서는 `get_resource_path()`가 `sys._MEIPASS` 기준으로 경로를 해석합니다.
- `build/`, `dist/`, `*.spec`, `config.json`은 `.gitignore`에 포함되어 있습니다.

## 9. 알려진 한계 / 향후 과제 (WIP 메모)

- 매 틱마다 `config.json` 전체를 저장 (I/O 빈도 높음).
- `config.json` 경로가 cwd 상대경로 (exe 배포 시 위치 불안정).
- 틱 횟수 기반 집계 (실측 경과 시간 아님), 날짜별 기록/자동 리셋 없음.
- 로드 실패 시 빈 목록 반환 → 이후 저장에서 기존 데이터 덮어쓸 위험.
- 프로세스명만으로 매칭 (창 제목 기반 구분 불가).
- 레거시 래퍼(`app.py`, `models.py`, `tracker.py`) 정리 여부 결정 필요.
- 테스트, `requirements.txt`, README 부재.
