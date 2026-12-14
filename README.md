# ⚔️ PoE2 듀얼리스트 도우미

Path of Exile 2 **1.0.0 (Conquerors of Wraeclast, 2026-12-11 출시)** 듀얼리스트(Duelist) 전용
**항상 위(Always-on-Top) 미니 오버레이** 데스크톱 앱입니다.

- 파이썬 표준 라이브러리(`tkinter`)만 사용 → PyInstaller `--onefile` 빌드가 의존성 문제 없이 깔끔하게 됩니다.
- 한글 클라이언트와 영문 클라이언트의 **Ctrl+C 아이템 텍스트를 모두** 읽어, 현재 선택한 빌드 기준으로
  `🔥 졸업급/강추` ~ `🪙 상점/분해` 등급과 근거를 보여 줍니다.

---

## 1. 기능

### 오버레이
| 기능 | 설명 |
| --- | --- |
| 📌 항상 위 | 기본 **켜짐**. 다른 창(게임) 위에 남습니다. |
| 투명도 | 60% ~ 100% 슬라이더. 게임 화면을 가리지 않게 조절. |
| ◻ 미니 모드 | 헤더 한 줄(약 520×52)로 접혀 보스전 중 화면을 가리지 않습니다. `▣ 펼치기`로 복귀. |
| 설정 기억 | 빌드/액트/투명도/항상 위/창 크기를 `%APPDATA%\PoE2DuelistHelper\settings.json` 에 저장. |

### 빌드 3종 × 액트 4구간
| 빌드 | 승천 | 성격 |
| --- | --- | --- |
| ❄️ 아크틱 사이클론 | 무기의 달인 (Master at Arms) | 냉기·빙결, 격분 충전 → 모래 원반. 입문/안정성 추천 |
| 🩸 물리·출혈 사이클론 & 월드커터 | 무기의 달인 (Master at Arms) | 피의 전령 연쇄 폭발, 물리/출혈, Giant's Blood |
| 🛡️ 나이트 종자 & 깃발 | 나이트 (Knight) | 종자 동반자 + 바알 깃발, 막기/탱킹 |

액트 탭: `액트 1 (초반)` · `액트 2` · `액트 3~4` · `액트 5~6 & 엔드게임`
각 탭에는 **주력 스킬 + 보조 젬(우선순위 순)**, **정신력 젬**, **태세 & 콤보**, **패시브/능력치(힘·민첩)**, **승천 순서**, **장비 우선순위**가 들어 있습니다.

### Ctrl+C 아이템 감정
- `자동 감지 (Ctrl+C)` 체크 → 0.5초마다 클립보드 확인, PoE2 아이템 텍스트면 즉시 감정
- `붙여넣기` 버튼(수동), `예시` 버튼(빌드별 샘플), `지우기`
- 파싱: 아이템 종류(한손 검/양손 검/방패/투구/갑옷/장갑/장화/목걸이/반지/허리띠/주얼), 희귀도,
  요구 레벨·힘·민첩·지능, 아이템 레벨, 퀄리티, 기본 물리 DPS, 속성(접두/접미) 전체
- 고급 아이템 정보(`Ctrl+Alt+C`)의 `{ 접두어 ... (등급: n) }`, `(37-42)` 범위, `(augmented)` 표기도 처리

**등급 기준** — 슬롯별 가중치 합(레이어 6줄 기준 상한)으로 정규화한 뒤, 빌드 가중치와 '핵심 옵션 누락' 개수로 보정합니다.

| 등급 | 조건(요약) |
| --- | --- |
| 🔥 졸업급/강추 | 적합도 70% 이상, 핵심 옵션 누락 0~1 |
| ✅ 쓸만함 (교체 고려) | 50% 이상 |
| 🟡 임시용 | 28% 이상, 또는 핵심 옵션 3개 이상 누락 |
| 🪙 상점/분해 | 28% 미만 |

슬롯별 핵심 옵션

| 슬롯 | 핵심 |
| --- | --- |
| 무기 | 피해 증가/추가(물리 또는 냉기/원소), 공격 속도 |
| 장화 | 이동 속도, 최대 생명력, 저항 |
| 장갑 | 최대 생명력, 저항 (+공격 속도: 사이클론 빌드) |
| 투구/갑옷/허리띠 | 최대 생명력, 저항 |
| 반지/목걸이 | 최대 생명력, 저항 (+근접 스킬 레벨: 목걸이) |
| 방패 | 막기 확률(나이트), 생명력, 저항 |

빌드별 가중치 예: 아크틱은 **냉기 피해/동결 축적/원소 피해**를, 출혈은 **물리 피해/출혈/공격 속도**를,
나이트는 **생명력/힘/방어도/막기/정신력/소환수**를 더 높게 봅니다. 같은 아이템이라도 빌드를 바꾸면
등급이 달라집니다(빌드 변경 시 마지막 아이템을 자동 재평가).

---

## 2. 실행

```bash
python main.py
```

- Python 3.10+ (개발/테스트는 3.12)
- Windows: 파이썬 설치 시 **tcl/tk and IDLE** 포함(기본 포함)
- Ubuntu/Debian: `sudo apt install python3-tk`

### EXE 만들기 (Windows)

```bat
build_windows.bat
```

또는 직접:

```bat
python -m pip install --upgrade pyinstaller
python -m PyInstaller --noconfirm --clean --onefile --windowed --noconsole --name PoE2-Duelist-Helper main.py
```

결과: `dist\PoE2-Duelist-Helper.exe` (단일 파일, 콘솔 창 없음)

### GitHub Actions

워크플로는 **`ci/build-exe.yml`** 에 있습니다. GitHub Actions 로 자동 실행하려면 저장소에
`.github/workflows/build-exe.yml` 로 복사해 두면 됩니다(파일 내용은 동일).

- `windows-latest` 에서 단위 테스트 → PyInstaller 빌드 → 아티팩트 업로드
- `v*` 태그 푸시 시 GitHub Release 에 `PoE2-Duelist-Helper.exe` 첨부
- `workflow_dispatch` 로 수동 실행 가능(아티팩트만 생성)

---

## 3. 테스트

```bash
python -m unittest discover -s tests -v
```

| 파일 | 범위 |
| --- | --- |
| `tests/test_items.py` | 한글/영문 Ctrl+C 파싱(무기·장화·반지·갑옷·고급 정보·잡템), 예외 처리 |
| `tests/test_evaluate.py` | 빌드별 채점, 등급, 핵심 옵션 누락, 빌드 편향 |
| `tests/test_data.py` | 3빌드 × 4액트 데이터 완전성, 한글/영문 병기, 출처 |
| `tests/test_present.py` | 화면 텍스트 조립 |
| `tests/test_ui_source.py` | UI 문법/표준 라이브러리만 사용/필수 기능 존재 |
| `tests/test_ui_smoke.py` | 가짜 tkinter 로 앱 생성·빌드 전환·미니 모드·자동 감지 배선 검증 |

> 샌드박스(리눅스, Tk 없음)에서는 실제 창을 띄울 수 없어 `test_ui_smoke.py` 가 tkinter 스텁으로
> UI 배선을 검사합니다. Windows 에서는 EXE 로 직접 실행해 확인하세요.

---

## 4. 데이터 출처 (1.0.0 기준)

| 구간 | 근거 | 신뢰도 |
| --- | --- | --- |
| 아크틱 사이클론 액트 1~4 | Game8 Arctic Cyclone leveling / ConquestCapped Duelist leveling | 가이드 검증 |
| 아크틱 사이클론 액트 5~6·엔드게임 | 위 가이드 + Ronarray(원소→물리 전환 보고) + poe2db 젬 등급 | 가이드 조각 + 1.0 데이터 |
| 물리·출혈 액트 1~6 | p4wnyhof Explosive Bleed(액트 1~6 런), Ronarray Cyclone/Charged Slash | 가이드 검증 |
| 물리·출혈 엔드게임 | Ronarray(2026-12-13 갱신), p4wnyhof Day2(레벨 80/T13) | 가이드 검증 |
| 나이트 전 구간 | Jorgen Squire Knight, GAMES.GG, Output Lag, PoExile Knight 트리 | 가이드 검증(Jorgen은 WIP) |
| 스킬/전직 한글명·요구치 | poe2db 한국어판(1.0.0) | 데이터 검증 |

- 게임 패치: **1.0.0 (2026-12-11 출시)**, 데이터 확인일 2026-12-14
- 한글명 규칙: `한글 (English)` — poe2db 한국어판에서 확인.
  `한글* (English)` — 한글명 미확인, 괄호 안 영문명이 정확한 이름.
- 주요 1.0 변경: 깃발 소모 영광 200 → **100**, 지속 10초. 듀얼리스트 검 요구치는 힘·민첩이 동일(1:1 유지).

---

## 5. 프로젝트 구조

```
poe2-duelist-helper/
├─ main.py                 # 진입점 (DPI 인식, tkinter 미설치 안내)
├─ poe2_helper/
│  ├─ data.py              # 3빌드 × 4액트 데이터 + 출처/승천 순서
│  ├─ items.py             # 한글/영문 Ctrl+C 파서
│  ├─ evaluate.py          # 빌드별 채점/등급
│  ├─ present.py           # 화면 텍스트 조립 (tkinter 없이 테스트 가능)
│  ├─ samples.py           # 예시/테스트용 실제 형식 아이템
│  └─ ui.py                # tkinter 오버레이 UI
├─ tests/                  # unittest 71개
├─ ci/build-exe.yml        # GitHub Actions (windows-latest)
├─ build_windows.bat
└─ README.md
```

## 6. 알려진 한계

- **액트 5~6·엔드게임**의 일부 항목은 공개 가이드가 액트 3~4까지만 다루는 빌드(아크틱)에서
  1.0 데이터와 일반 원칙을 합쳐 구성했습니다(앱 하단 '근거'에 표시).
- 아이템 텍스트 형식은 게임/클라이언트 버전에 따라 바뀔 수 있습니다. 인식되지 않는 줄은
  조용히 무시하고 나머지로 채점합니다.
- 아이템 시세나 제작 비용은 다루지 않습니다(빌드 적합도만 판단).
