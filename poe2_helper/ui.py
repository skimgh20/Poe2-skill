# -*- coding: utf-8 -*-
"""PoE2-Helper — Windows 오버레이 UI (tkinter 표준 라이브러리만 사용).

구성
----
* 상단: 🔍 감별 ON/OFF(한 번에 켜고 끄기, F9) / ⚙ 옵션 / 미니 모드
* 옵션 창(⚙): 테마 색상·투명도·항상 위·까망이 ON/OFF·대화 알림음
  (종류 고르기·미리듣기·소리 ON/OFF)을 한곳에 모았다. 바꾸면 즉시
  반영되고 기존 설정 파일에 그대로 저장된다.
* 메뉴 탭: 📖 빌드 / 🎯 아이템 / 🌳 패시브 / ✅ 캠페인 / 💬 대화 / ▦ 둘 다
  — 눌러서 보는 화면을 바꾼다. 빌드나 아이템 하나만 보면 창이 확 작아진다.
* 대화 화면: ntfy.sh 공개 토픽으로 헬퍼 사용자끼리 채팅한다(chat.py).
  기본은 꺼짐이라 연결 버튼을 눌러야 네트워크를 쓴다. 대화 탭의
  🪟 창 분리나 미니 모드의 💬 버튼으로 별도 창으로 떼어낼 수 있고,
  메인 창을 미니로 줄여도 분리 창은 그대로 남는다(연결·메시지 공유).
  안 보고 있을 때 새 메시지가 오면 대화 탭·미니 💬 버튼에 안 읽은
  개수 배지가 붙고, 켜 두면 고른 알림음(기본/팝/종소리/차임/멜로디,
  미리듣기 가능)도 난다(기본 꺼짐, 외부 파일 없이 winsound 사용).
* 빌드 화면: 직업 선택 → 빌드 선택 → 액트 탭(4구간) → 스킬·패시브·장비 패널
  빌드를 정한 뒤에는 선택 영역을 접어(▲ 선택 접기) 가이드만 크게 볼 수 있고,
  접힌 상태에서는 선택한 직업·빌드·액트 구간이 한 줄 요약으로 남는다.
* 아이템 화면: Ctrl+C 아이템 감정 (자동 감지 500ms 폴링 / 붙여넣기 / 예시)
  — 감별 OFF 면 이 패널을 접는다.
* Windows 에서는 전역 F9 단축키(poe2_helper/hotkey.py, 표준 라이브러리 ctypes)로
  게임 창이 앞에 있어도 감별을 켜고 끌 수 있다.
* 시작할 때 GitHub Releases 에서 새 버전을 확인하고, 있으면 업데이트 버튼이
  금색으로 바뀐다. 누르면 새 EXE 를 받아 교체·재시작한다(updater.py).
* 꾸미기: ⚙ 옵션에서 테마 색상(기본 다크/보라/파랑/초록/흰색)을 고를 수 있고,
  아이템 칸 구석의 까망이가 판정 결과를 말풍선으로 말해준다.
  까망이 켜기/끄기도 옵션에 있다. 둘 다 설정에 저장된다.

이 파일은 tkinter 가 있는 환경(Windows/macOS, python3-tk 포함 리눅스)에서만
동작한다. 파서/평가/텍스트 조립 로직은 별도 모듈에 있어 tkinter 없이 테스트된다.
"""

from __future__ import annotations

import faulthandler
import json
import math
import os
import queue
import re
import shutil
import sys
import threading
import time
import traceback
import webbrowser
import tkinter as tk
from tkinter import font as tkfont
from typing import List, Optional, Tuple

from . import __version__
from . import campaign, chat, compare, data, decor, trade, tree as tree_mod
from . import evaluate as evaluator
from . import hotkey as hotkeys
from . import items, present, samples, updater
from .evaluate import Evaluation

# --- 팔레트 (기본 다크 테마 값 — 실제 색은 decor.THEMES 에서 고른다) --------
BG = "#111318"
BG_PANEL = "#171A21"
BG_ALT = "#1E222B"
BG_DEEP = "#0C0E12"
GOLD = "#D4AF37"
GOLD_LIGHT = "#E8C766"
TEXT = "#DCDCDC"
TEXT_SOFT = "#B9C0CB"
DIM = "#8B909A"
GREEN = "#6FD08C"
YELLOW = "#E0B84A"
ORANGE = "#E08A5A"

APP_TITLE = "PoE2-Helper"
POLL_MS = 500
HOTKEY_POLL_MS = 100      # 전역 F9 감지 큐를 확인하는 주기
CHAT_POLL_MS = 300        # 대화 연결 중 큐 확인 주기
CHAT_IDLE_POLL_MS = 1000  # 연결 안 했을 때는 느리게 — 할 일이 없다
# 아이템 텍스트는 길어야 수 KB다. 이보다 긴 클립보드(엑셀 표 복사 등)는
# 아이템이 아니므로 통째로 비교·검사하지 않는다.
MAX_CLIP_TEXT = 30000

_clip_seq_fn = None
_clip_seq_tried = False


def _clipboard_sequence():
    """Windows 클립보드 변경 번호. 안 바뀌었으면 내용 자체를 안 읽는다.

    0.5초마다 clipboard_get() 으로 내용을 통째로 가져오면, 큰 표를
    복사해 둔 상태나 다른 앱이 클립보드를 잡고 있을 때 UI 스레드가
    그때그때 멈춰 렉처럼 느껴진다. 변경 번호만 먼저 보면 그럴 일이 없다.
    Windows 가 아니거나 실패하면 None(기존처럼 내용을 읽어 비교).
    """
    global _clip_seq_fn, _clip_seq_tried
    if not _clip_seq_tried:
        _clip_seq_tried = True
        if sys.platform == "win32":
            try:
                import ctypes
                _clip_seq_fn = ctypes.windll.user32.GetClipboardSequenceNumber
            except Exception:
                _clip_seq_fn = None
    if _clip_seq_fn is None:
        return None
    try:
        return int(_clip_seq_fn())
    except Exception:
        return None
EVAL_ON_TEXT = "🔍 감별 ON (F9)"
EVAL_OFF_TEXT = "🔍 감별 OFF (F9)"
# 메뉴 탭 — 빌드만 / 아이템만 / 둘 다
VIEW_TABS = (("build", "📖 빌드"), ("item", "🎯 아이템"), ("tree", "🌳 패시브"),
             ("campaign", "✅ 캠페인"), ("chat", "💬 대화"), ("both", "▦ 둘 다"))
VIEW_MODES = tuple(key for key, _label in VIEW_TABS)


SETTINGS_FOLDER = "PoE2Helper"
# 이름 바꾸기 전(PoE2-Duelist-Helper 시절) 설정 폴더 — 있으면 새 폴더로 옮긴다.
LEGACY_SETTINGS_FOLDER = "PoE2DuelistHelper"


def _settings_path() -> str:
    base = os.environ.get("APPDATA") or os.path.join(os.path.expanduser("~"), ".config")
    folder = os.path.join(base, SETTINGS_FOLDER)
    try:
        os.makedirs(folder, exist_ok=True)
    except OSError:
        return ""
    path = os.path.join(folder, "settings.json")
    if not os.path.exists(path):
        # 옛 이름 폴더에 설정이 있으면 복사해 온다(등록 장비·체크 유지).
        legacy = os.path.join(base, LEGACY_SETTINGS_FOLDER, "settings.json")
        if os.path.exists(legacy):
            try:
                shutil.copyfile(legacy, path)
            except OSError:
                pass
    return path


def _read_settings_file(path: str):
    try:
        with open(path, "r", encoding="utf-8") as fh:
            loaded = json.load(fh)
        return loaded if isinstance(loaded, dict) else None
    except (OSError, ValueError):
        return None


def _load_settings() -> dict:
    path = _settings_path()
    if not path:
        return {}
    # 본 파일이 깨졌으면(저장 중 종료·정전 등) 백업에서 되살린다.
    # 등록 장비·체크가 통째로 날아가는 것을 막기 위해서다.
    for candidate in (path, path + ".bak"):
        if os.path.exists(candidate):
            loaded = _read_settings_file(candidate)
            if loaded is not None:
                return loaded
    return {}


def _save_settings(settings: dict) -> None:
    path = _settings_path()
    if not path:
        return
    # 본 파일에 바로 쓰면 쓰는 도중 죽었을 때 파일이 반쪽으로 남아
    # 다음 실행에서 설정이 전부 초기화된다. 임시 파일에 다 쓴 뒤
    # 한 번에 교체하고, 성공한 내용을 백업으로도 남긴다.
    tmp = path + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(settings, fh, ensure_ascii=False, indent=2)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)
    except OSError:
        try:
            os.remove(tmp)
        except OSError:
            pass
        return
    try:
        shutil.copyfile(path, path + ".bak")
    except OSError:
        pass


# 대화 알림음 종류 — 외부 파일 없이 winsound 로만 낸다.
# "기본"은 윈도우 시스템 알림음(MessageBeep), 나머지는 짧은 음 조합(Beep)이다.
CHAT_SOUND_OPTIONS = (
    ("default", "기본"),
    ("pop", "팝"),
    ("bell", "종소리"),
    ("chime", "차임"),
    ("melody", "멜로디"),
)
CHAT_SOUND_IDS = tuple(sound_id for sound_id, _label in CHAT_SOUND_OPTIONS)
# (주파수 Hz, 길이 ms) — 전부 0.6초 안에 끝나는 짧은 알림으로 둔다.
CHAT_SOUND_TONES = {
    "pop": ((880, 90),),
    "bell": ((1568, 180), (1175, 240)),
    "chime": ((1047, 110), (1319, 110), (1568, 180)),
    "melody": ((784, 120), (988, 120), (1175, 160), (988, 140)),
}


def normalize_chat_sound(sound_id) -> str:
    """설정에 저장된 알림음 id를 검증한다. 모르는 값이면 기본음으로."""
    return sound_id if sound_id in CHAT_SOUND_IDS else "default"


def chat_sound_label(sound_id) -> str:
    sound_id = normalize_chat_sound(sound_id)
    return dict(CHAT_SOUND_OPTIONS)[sound_id]


def _play_notification_sound(root=None, sound_id="default") -> bool:
    """고른 알림음을 낸다. 외부 파일 없이 winsound 표준 라이브러리만.

    윈도우가 아니거나 소리를 못 내면 Tk 종소리(root.bell)로 대신하고,
    그것도 안 되면 조용히 False — 알림 실패로 앱이 죽으면 안 된다.
    음 조합(Beep)은 길이가 있는 동안 멈추므로 백그라운드 스레드에서 낸다.
    """
    sound_id = normalize_chat_sound(sound_id)
    try:
        import winsound  # 윈도우 전용 표준 라이브러리
        if sound_id == "default":
            winsound.MessageBeep(getattr(winsound, "MB_ICONASTERISK", 0))
        else:
            tones = CHAT_SOUND_TONES[sound_id]

            def _play_tones():
                for frequency, duration in tones:
                    winsound.Beep(frequency, duration)

            threading.Thread(target=_play_tones, daemon=True).start()
        return True
    except Exception:
        pass
    try:
        if root is not None:
            root.bell()
            return True
    except Exception:
        pass
    return False


def _pick_font(root: tk.Misc) -> str:
    try:
        families = set(tkfont.families(root))
    except tk.TclError:
        return "TkDefaultFont"
    for name in ("Malgun Gothic", "맑은 고딕", "Segoe UI", "Noto Sans CJK KR",
                 "AppleGothic", "NanumGothic", "DejaVu Sans"):
        if name in families:
            return name
    return "TkDefaultFont"


class DuelistHelperApp:
    # 분리 대화창 미니 크기 — 아이콘만 남기지 않고, 최근 메시지와
    # 입력칸·보내기까지 들어가는 네모에 가까운 작은 채팅 창이다.
    CHAT_MINI_WIDTH = 280
    CHAT_MINI_HEIGHT = 340

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.settings = _load_settings()
        self.build_id = self.settings.get("build_id", data.BUILD_IDS[0])
        if self.build_id not in data.BUILD_IDS:
            self.build_id = data.BUILD_IDS[0]
        # 직업은 저장된 빌드에서 파생한다(빌드가 직업을 정하므로 서로 어긋나지 않게).
        self.class_id = data.build_class(self.build_id)
        saved_class = self.settings.get("class_id")
        if saved_class in data.CLASS_IDS and data.build_class(self.build_id) != saved_class:
            self.class_id = saved_class
            self.build_id = data.builds_for_class(saved_class)[0]["id"]
        self.stage_key = self.settings.get("stage_key", data.STAGE_KEYS[0])
        if self.stage_key not in data.STAGE_KEYS:
            self.stage_key = data.STAGE_KEYS[0]

        self._last_clip = ""
        self._last_clip_seq = None
        self._tree_draw_job = None
        self._asc_draw_job = None
        self._poll_job: Optional[str] = None
        self._hotkey_job: Optional[str] = None
        # 백그라운드 스레드(시세·업데이트)가 UI 에 결과를 넘기는 큐.
        # tkinter 는 스레드 안전하지 않아 워커에서 root.after 를 직접
        # 부르면 창이 멈추거나 사라질 수 있다 — 채팅·단축키와 같은
        # 방식으로 큐에 넣고 UI 스레드 폴링에서만 실행한다.
        self._ui_queue: "queue.Queue" = queue.Queue()
        self._ui_poll_job: Optional[str] = None
        self._full_geometry: Optional[str] = None
        self._closing = False
        self.mini = False
        self.last_eval: Optional[Evaluation] = None
        self.last_item_text = ""
        # 현재 착용 장비 (슬롯키 → Ctrl+C 원문). 설정 파일에 저장돼 유지된다.
        self.current_gear = compare.normalize_gear(self.settings.get("current_gear"))
        # 게임 장비창처럼 생긴 등록 칸 — 켜고 끌 수 있고 상태가 저장된다.
        self.gear_grid_on = bool(self.settings.get("gear_grid_on", True))
        self.gear_grid_buttons = {}
        self.gear_selected_key = None
        # 일괄 등록 모드 — 켜면 Ctrl+C 할 때마다 맞는 칸에 자동 등록된다.
        self.gear_bulk_on = False
        self.gear_bulk_counts = {}
        self.gear_bulk_total = 0
        # 감별(아이템 평가) 마스터 스위치 — OFF 면 패널을 접고 Ctrl+C 감지를 끈다.
        self.eval_on = bool(self.settings.get("eval_on", True))
        # 메뉴 탭 상태 — 예전 guide_open 설정도 이어받는다(접었으면 아이템 화면).
        self.view_mode = self.settings.get("view_mode")
        if self.view_mode not in VIEW_MODES:
            self.view_mode = "both" if self.settings.get("guide_open", True) else "item"
        # 빌드 선택 영역(직업·빌드·액트) 접힘 — 빌드를 정하면 접어 두고
        # 가이드만 크게 본다. 접힌 상태는 설정에 저장돼 다음 실행에도 유지된다.
        self.selector_collapsed = bool(self.settings.get("selector_collapsed", False))
        self._guide_height = 0
        self.hotkey: Optional[hotkeys.GlobalHotkey] = None
        # 자동 업데이트 상태 — 새 버전이 확인되면 release 가 채워진다.
        # 꾸미기 — 테마 색상과 까망이 말풍선. 둘 다 설정에 저장돼 유지된다.
        self.theme_id = decor.normalize_theme(self.settings.get("theme"))
        self.c = decor.theme_colors(self.theme_id)
        self.kkamang_on = bool(self.settings.get("kkamang_on", True))
        # 까망이 분리 창 — 열려 있으면 감정 칸 구석 대신 별도 작은 창에
        # 떠 있고, 닫으면 구석으로 돌아온다. 위치는 설정에 저장된다.
        self.kkamang_window = None
        self.kkamang_detached = False
        self._kkamang_text = decor.KKAMANG_IDLE
        self._kkamang_drag = None
        # 분리 창 큰 판정 — 메인 창이 미니여도 여기서 한눈에 본다.
        self._kkamang_verdict_level = None
        self._kkamang_item_text = ""
        self._text_widgets: List[Tuple[tk.Text, int]] = []
        # 채팅 — 기본 꺼짐. 연결 버튼을 눌러야만 네트워크를 쓴다.
        self.chat_client: Optional[chat.ChatClient] = None
        self.chat_nickname = chat.sanitize_nickname(
            self.settings.get("chat_nickname"))
        self._chat_messages: list = []
        self._chat_seen_ids: set = set()
        self._chat_poll_job: Optional[str] = None
        # 대화 화면은 메인 탭과 분리 창이 같은 연결·메시지·입력값을 공유한다.
        # 화면(view)만 여러 개 두고 상태는 여기 한곳에만 둔다.
        self._chat_views: list = []
        self.chat_window = None
        self._chat_detached_view = None
        # 분리 창 미니 모드 — 메인 창 미니와 독립이다. 상태는 설정에
        # 저장돼 다시 열 때 마지막 모습(미니/펼침)으로 열린다.
        self.chat_window_mini = bool(self.settings.get("chat_window_mini", False))
        # 분리 창 제목 라벨 — 미니 상태의 안 읽은 개수 배지도 여기 붙는다.
        self._chat_mini_label = None
        # 새 메시지 알림 — 안 보고 있을 때 온 남의 메시지 수(배지).
        # 대화 탭을 보거나 분리 창에 포커스가 있으면 읽은 것으로 지운다.
        self.chat_unread = 0
        self._chat_detached_focused = False
        # 알림음 토글 — 기본 꺼짐, 설정에 저장된다.
        # 종류(기본/팝/종소리/차임/멜로디)도 따로 저장돼 유지된다.
        self.chat_sound_on = bool(self.settings.get("chat_sound", False))
        self.chat_sound_type = normalize_chat_sound(
            self.settings.get("chat_sound_type"))
        self._chat_connected_at = 0.0
        self._last_chat_sound_at = 0.0
        self.chat_nick_var = None
        self.chat_status_var = None
        self.chat_input_var = None
        # 옵션 창 — 테마·투명도·항상 위·까망이·알림음을 모은 별도 창.
        # 닫혀 있을 때는 위젯 참조가 None 이고, 열 때 새로 만든다.
        self.options_window = None
        self.theme_buttons = {}
        self.kkamang_btn = None
        self.opacity_label = None
        self.opacity_scale = None
        self.hotkey_label = None
        self.options_topmost_check = None
        self.options_sound_btn = None
        self.options_sound_menu = None
        self.options_sound_var = None
        self.options_sound_preview_btn = None
        self._update_release: Optional[updater.ReleaseInfo] = None
        self._update_busy = False
        self._update_progress_pct = -1

        self.family = _pick_font(root)
        self._init_window()
        self._build_full_ui()
        self._build_mini_ui()
        self._apply_topmost()
        self._apply_opacity()
        # 저장된 상태 반영: 시작할 때는 사용자가 꺼 둔 자동 감지 값을 덮어쓰지 않는다.
        self._apply_eval_state(announce=False, sync_auto=False)
        self._apply_view_state()
        self._setup_hotkey()
        self.refresh_stage()
        self._refresh_tree_list()
        self._render_item_hint()
        self._poll_clipboard()
        self._poll_chat()
        self._poll_ui_queue()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        # 업데이트 찌꺼기(.old.exe 등)와 옛 이름 복사본 정리.
        # 업데이트 직후엔 옛 프로세스가 아직 살아 있어 .old.exe 가 잠겨
        # 있으니, 백그라운드에서 재시도하며 지운다(실패해도 조용히 넘어감).
        try:
            updater.cleanup_leftovers_async()
        except Exception:
            pass
        # 시작 직후 백그라운드로 새 버전만 확인한다(실패해도 조용히 넘어감).
        try:
            self.root.after(1500, lambda: self._check_update(manual=False))
        except Exception:
            pass

    # ------------------------------------------------------------------ 창 설정
    def _init_window(self) -> None:
        self.root.title(APP_TITLE)
        self.root.configure(bg=self.c["bg"])
        self.root.geometry(self.settings.get("geometry") or "500x900")
        self.root.minsize(440, 520)
        try:
            self.root.iconname("PoE2-Helper")
        except tk.TclError:
            pass

        self.topmost_var = tk.BooleanVar(value=bool(self.settings.get("topmost", True)))
        self.opacity_var = tk.IntVar(value=int(self.settings.get("opacity", 92)))
        self.auto_clip_var = tk.BooleanVar(value=bool(self.settings.get("auto_clip", True)))
        self.class_var = tk.StringVar(value=self.class_id)
        self.build_var = tk.StringVar(value=self.build_id)

    # ------------------------------------------------------------------ 전체 UI
    def _build_full_ui(self) -> None:
        self.full = tk.Frame(self.root, bg=self.c["bg"])
        self.full.pack(fill="both", expand=True)
        self.full.columnconfigure(0, weight=1)
        # 행 구성: 0 상단 바 / 2 선택 접기 바 / 3 직업 / 4 빌드
        #          5 액트 구간 / 6 가이드(패시브·캠페인 공용) / 7 아이템 / 8 상태
        # (1행은 예전 투명도 줄 자리 — 옵션으로 옮겨 비어 있다)
        self.full.rowconfigure(6, weight=2)
        self.full.rowconfigure(7, weight=3)

        self._make_top_bar(self.full)
        self._make_selector_bar(self.full)
        self._make_class_selector(self.full)
        self._make_build_selector(self.full)
        self._make_stage_tabs(self.full)
        self._make_content(self.full)
        self._make_tree_panel(self.full)
        self._make_campaign_panel(self.full)
        self._make_chat_panel(self.full)
        self._make_item_panel(self.full)
        self._make_status(self.full)

    def _button(self, parent, text, command, *, width=None, font_size=9, pad=4):
        btn = tk.Button(
            parent, text=text, command=command, font=(self.family, font_size),
            bg=self.c["alt"], fg=self.c["text"], activebackground=self.c["accent"], activeforeground=self.c["bg"],
            relief="flat", bd=0, highlightthickness=1, highlightbackground=self.c["alt"],
            highlightcolor=self.c["accent"], padx=8, pady=pad, cursor="hand2",
        )
        if width:
            btn.configure(width=width)
        return btn

    def _make_top_bar(self, parent) -> None:
        bar = tk.Frame(parent, bg=self.c["panel"])
        bar.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 4))
        bar.columnconfigure(0, weight=1)

        title = tk.Label(bar, text=APP_TITLE, bg=self.c["panel"], fg=self.c["accent"],
                         font=(self.family, 13, "bold"), anchor="w")
        title.grid(row=0, column=0, sticky="w", padx=(8, 4), pady=6)

        # 업데이트 확인/적용 버튼 — 새 버전이 있으면 금색으로 바뀐다.
        # 예전 투명도 줄에 있던 것을 상단으로 올려 항상 보이게 둔다.
        self.update_btn = self._button(
            bar, f"🔄 v{__version__}", self.on_update_click, font_size=8, pad=2)
        self.update_btn.grid(row=0, column=1, padx=(4, 2))

        # 테마·투명도·항상 위·까망이·알림음은 ⚙ 옵션 창 한곳에 모았다.
        self.options_btn = self._button(
            bar, "⚙ 옵션", self.open_options_window, font_size=9)
        self.options_btn.grid(row=0, column=2, padx=(2, 2))

        mini = self._button(bar, "◻ 미니", self.toggle_mini, font_size=9)
        mini.grid(row=0, column=3, padx=(2, 8))

        # 한 번에 감별 ON/OFF — 맨 위에 폭을 꽉 채운 버튼으로 두어 바로 누를 수 있게.
        self.eval_toggle_btn = tk.Button(
            bar, text=EVAL_ON_TEXT, command=self.toggle_eval,
            font=(self.family, 10, "bold"), bg=self.c["accent"], fg=self.c["bg"],
            activebackground=self.c["accent_light"], activeforeground=self.c["bg"], relief="flat", bd=0,
            highlightthickness=1, highlightbackground=self.c["accent_light"], highlightcolor=self.c["accent_light"],
            padx=8, pady=6, cursor="hand2",
        )
        self.eval_toggle_btn.grid(row=1, column=0, columnspan=4, sticky="ew",
                                  padx=8, pady=(0, 6))

        # 메뉴 탭 — 빌드 / 아이템 / 둘 다. 하나만 보면 창이 작아진다.
        tabs = tk.Frame(bar, bg=self.c["panel"])
        tabs.grid(row=2, column=0, columnspan=4, sticky="ew", padx=8, pady=(0, 8))
        self.view_buttons = {}
        for i, (key, label) in enumerate(VIEW_TABS):
            tabs.columnconfigure(i, weight=1)
            btn = self._button(tabs, label, lambda k=key: self.set_view(k),
                               font_size=9, pad=5)
            btn.grid(row=0, column=i, sticky="ew", padx=2)
            self.view_buttons[key] = btn

    # ------------------------------------------------------------------ 옵션 창
    def open_options_window(self):
        """⚙ 옵션 창을 연다. 이미 열려 있으면 그 창을 앞으로 가져온다.

        테마·투명도·항상 위·까망이·대화 알림음을 한곳에 모았다.
        예전처럼 상단·대화 화면에 흩어 두지 않아 중복으로 헷갈리지 않는다.
        바꾸면 즉시 반영되고 기존 설정 파일에 그대로 저장된다.
        """
        window = getattr(self, "options_window", None)
        if window is not None:
            try:
                if window.winfo_exists():
                    window.lift()
                    try:
                        window.focus_force()
                    except Exception:
                        pass
                    self._paint_options_buttons()
                    return window
            except Exception:
                pass
            self.options_window = None
        try:
            window = tk.Toplevel(self.root)
        except Exception:
            return None
        self.options_window = window
        try:
            window.title("⚙ PoE2-Helper 옵션")
        except Exception:
            pass
        try:
            window.configure(bg=self.c["bg"])
        except Exception:
            pass
        geometry = self.settings.get("options_window_geometry") or "400x480"
        parts = self._geometry_parts(geometry)
        if not parts or parts[0] < 340 or parts[1] < 400:
            pos = parts[2] if parts else ""
            geometry = f"400x480{pos}"
        try:
            window.geometry(str(geometry))
            window.minsize(360, 440)
        except Exception:
            pass
        # 메인 창과 같은 항상 위·투명도를 따라간다.
        try:
            window.attributes("-topmost", bool(self.topmost_var.get()))
            window.attributes(
                "-alpha", max(0.35, int(self.opacity_var.get()) / 100.0))
        except Exception:
            pass

        wrap = tk.Frame(window, bg=self.c["bg"])
        wrap.pack(fill="both", expand=True, padx=14, pady=12)
        wrap.columnconfigure(0, weight=1)

        head = tk.Frame(wrap, bg=self.c["bg"])
        head.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        head.columnconfigure(0, weight=1)
        tk.Label(head, text="⚙ 옵션", bg=self.c["bg"], fg=self.c["accent"],
                 font=(self.family, 14, "bold"), anchor="w").grid(
                     row=0, column=0, sticky="w")
        self.options_close_btn = self._button(
            head, "닫기", self.close_options_window, font_size=9)
        self.options_close_btn.grid(row=0, column=1, sticky="e")

        row = 1

        def section(title):
            nonlocal row
            tk.Label(wrap, text=title, bg=self.c["bg"], fg=self.c["accent"],
                     font=(self.family, 10, "bold"), anchor="w").grid(
                         row=row, column=0, sticky="ew", pady=(10, 4))
            row += 1

        # --- 테마 ---
        section("🎨 테마 색상")
        theme_row = tk.Frame(wrap, bg=self.c["bg"])
        theme_row.grid(row=row, column=0, sticky="ew")
        row += 1
        self.theme_buttons = {}
        for theme_id in decor.THEME_IDS:
            btn = self._button(theme_row, decor.theme_label(theme_id),
                               lambda t=theme_id: self.set_theme(t),
                               font_size=9, pad=4)
            btn.pack(side="left", padx=2)
            self.theme_buttons[theme_id] = btn

        # --- 투명도 ---
        section("투명도")
        opacity_row = tk.Frame(wrap, bg=self.c["bg"])
        opacity_row.grid(row=row, column=0, sticky="ew")
        row += 1
        opacity_row.columnconfigure(0, weight=1)
        self.opacity_scale = tk.Scale(
            opacity_row, from_=60, to=100, orient="horizontal",
            variable=self.opacity_var, command=self._on_opacity_change,
            showvalue=0, bg=self.c["bg"], fg=self.c["text"],
            troughcolor=self.c["alt"], activebackground=self.c["accent"],
            highlightthickness=0, bd=0, sliderrelief="flat",
            sliderlength=18, width=12,
        )
        self.opacity_scale.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.opacity_label = tk.Label(
            opacity_row, text=f"{self.opacity_var.get()}%", bg=self.c["bg"],
            fg=self.c["accent_light"], font=(self.family, 10, "bold"),
            width=5, anchor="e")
        self.opacity_label.grid(row=0, column=1, sticky="e")

        # --- 항상 위 · 까망이 ---
        section("창 · 까망이")
        self.options_topmost_check = tk.Checkbutton(
            wrap, text="📌 항상 위 (게임 위에 남기)",
            variable=self.topmost_var, command=self._on_topmost_toggle,
            bg=self.c["bg"], fg=self.c["text"],
            activebackground=self.c["bg"], activeforeground=self.c["accent"],
            selectcolor=self.c["alt"], font=(self.family, 10), bd=0,
            highlightthickness=0, cursor="hand2", anchor="w",
        )
        self.options_topmost_check.grid(row=row, column=0, sticky="ew",
                                        pady=(0, 6))
        row += 1
        # 까망이 토글 — 친구가 싫어할 수도 있어서 크게, 바로 보이게 둔다.
        self.kkamang_btn = tk.Button(
            wrap, text="", command=self.toggle_kkamang,
            font=(self.family, 10, "bold"), relief="flat", bd=0,
            highlightthickness=1, padx=10, pady=6, cursor="hand2")
        self.kkamang_btn.grid(row=row, column=0, sticky="ew", pady=(0, 2))
        row += 1

        # --- 대화 알림음 ---
        section("💬 대화 알림음")
        self.options_sound_btn = self._button(
            wrap, "🔕 소리 OFF", self.toggle_chat_sound, font_size=10, pad=6)
        self.options_sound_btn.grid(row=row, column=0, sticky="ew",
                                    pady=(0, 6))
        row += 1
        sound_row = tk.Frame(wrap, bg=self.c["bg"])
        sound_row.grid(row=row, column=0, sticky="ew")
        row += 1
        sound_row.columnconfigure(1, weight=1)
        tk.Label(sound_row, text="알림음", bg=self.c["bg"], fg=self.c["dim"],
                 font=(self.family, 9)).grid(
                     row=0, column=0, sticky="w", padx=(0, 6))
        # 알림음은 눌러서 순환하지 않고 드롭다운 목록에서 고른다.
        # 고르면 바로 미리듣기가 나온다(소리 OFF 여도).
        self.options_sound_var = tk.StringVar(
            value=chat_sound_label(self.chat_sound_type))
        self.options_sound_menu = tk.OptionMenu(
            sound_row, self.options_sound_var,
            *[label for _id, label in CHAT_SOUND_OPTIONS],
            command=self._on_options_sound_selected)
        self.options_sound_menu.configure(
            bg=self.c["alt"], fg=self.c["text"],
            activebackground=self.c["accent"],
            activeforeground=self.c["bg"], relief="flat", bd=0,
            highlightthickness=1, highlightbackground=self.c["alt"],
            highlightcolor=self.c["accent"], font=(self.family, 9),
            padx=8, pady=4, cursor="hand2", anchor="w")
        self.options_sound_menu.grid(row=0, column=1, sticky="ew", padx=2)
        self.options_sound_preview_btn = self._button(
            sound_row, "▶ 듣기", self.preview_chat_sound, font_size=9, pad=4)
        self.options_sound_preview_btn.grid(row=0, column=2, padx=(2, 0))

        # --- 안내 ---
        self.hotkey_label = tk.Label(
            wrap, text="⌨ F9", bg=self.c["bg"], fg=self.c["dim"],
            font=(self.family, 9), anchor="w")
        self.hotkey_label.grid(row=row, column=0, sticky="ew", pady=(14, 2))
        row += 1
        tk.Label(
            wrap, text="바꾸면 바로 적용되고 저장돼. 소리가 꺼져 있어도 "
                       "미리듣기는 돼.",
            bg=self.c["bg"], fg=self.c["dim"], font=(self.family, 8),
            anchor="w", justify="left", wraplength=360).grid(
                row=row, column=0, sticky="ew")

        try:
            window.protocol("WM_DELETE_WINDOW", self.close_options_window)
        except Exception:
            pass
        self._update_hotkey_label()
        self._paint_options_buttons()
        self._apply_opacity()
        try:
            window.lift()
        except Exception:
            pass
        return window

    def close_options_window(self) -> None:
        window = getattr(self, "options_window", None)
        if window is None:
            return
        try:
            geometry = window.geometry()
            if geometry:
                self.settings["options_window_geometry"] = geometry
                _save_settings(self.settings)
        except Exception:
            pass
        self.options_window = None
        self.theme_buttons = {}
        self.kkamang_btn = None
        self.opacity_label = None
        self.opacity_scale = None
        self.hotkey_label = None
        self.options_topmost_check = None
        self.options_sound_btn = None
        self.options_sound_menu = None
        self.options_sound_var = None
        self.options_sound_preview_btn = None
        try:
            window.destroy()
        except Exception:
            pass

    def _paint_options_buttons(self) -> None:
        """옵션 창 버튼 표시를 현재 설정값에 맞춘다(닫혀 있으면 아무것도 안 함)."""
        for theme_id, btn in getattr(self, "theme_buttons", {}).items():
            try:
                if theme_id == self.theme_id:
                    btn.configure(bg=self.c["accent"], fg=self.c["bg"],
                                  highlightbackground=self.c["accent_light"],
                                  activebackground=self.c["accent_light"],
                                  activeforeground=self.c["bg"])
                else:
                    btn.configure(bg=self.c["alt"], fg=self.c["text"],
                                  highlightbackground=self.c["alt"],
                                  activebackground=self.c["accent"],
                                  activeforeground=self.c["bg"])
            except Exception:
                pass
        btn = getattr(self, "kkamang_btn", None)
        if btn is not None:
            try:
                if self.kkamang_on:
                    btn.configure(text="⚫ 까망이 ON", bg=self.c["accent"],
                                  fg=self.c["bg"],
                                  highlightbackground=self.c["accent_light"],
                                  activebackground=self.c["accent_light"],
                                  activeforeground=self.c["bg"])
                else:
                    btn.configure(text="⚫ 까망이 OFF", bg=self.c["alt"],
                                  fg=self.c["dim"],
                                  highlightbackground=self.c["border"],
                                  activebackground=self.c["alt"],
                                  activeforeground=self.c["text"])
            except Exception:
                pass
        sound_btn = getattr(self, "options_sound_btn", None)
        if sound_btn is not None:
            try:
                if self.chat_sound_on:
                    sound_btn.configure(
                        text="🔔 소리 ON", bg=self.c["accent"],
                        fg=self.c["bg"],
                        highlightbackground=self.c["accent_light"],
                        activebackground=self.c["accent_light"],
                        activeforeground=self.c["bg"])
                else:
                    sound_btn.configure(
                        text="🔕 소리 OFF", bg=self.c["alt"],
                        fg=self.c["text"],
                        highlightbackground=self.c["alt"],
                        activebackground=self.c["accent"],
                        activeforeground=self.c["bg"])
            except Exception:
                pass
        sound_menu = getattr(self, "options_sound_menu", None)
        if sound_menu is not None:
            try:
                var = getattr(self, "options_sound_var", None)
                if var is not None:
                    var.set(chat_sound_label(self.chat_sound_type))
                sound_menu.configure(
                    bg=self.c["alt"], fg=self.c["text"],
                    highlightbackground=self.c["alt"],
                    activebackground=self.c["accent"],
                    activeforeground=self.c["bg"])
                # 드롭다운 목록(메뉴) 색도 테마를 따라간다.
                sound_menu["menu"].configure(
                    bg=self.c["alt"], fg=self.c["text"],
                    activebackground=self.c["accent"],
                    activeforeground=self.c["bg"],
                    font=(self.family, 9))
            except Exception:
                pass
        preview_btn = getattr(self, "options_sound_preview_btn", None)
        if preview_btn is not None:
            try:
                preview_btn.configure(
                    text="▶ 듣기", bg=self.c["alt"], fg=self.c["text"],
                    highlightbackground=self.c["alt"],
                    activebackground=self.c["accent"],
                    activeforeground=self.c["bg"])
            except Exception:
                pass

    # ------------------------------------------------------ 빌드 선택 접기/펼치기
    def _make_selector_bar(self, parent) -> None:
        """선택 영역(직업·빌드·액트) 위 한 줄 바 — 접기 토글과 선택 요약.

        빌드를 정한 뒤 접으면 아래 선택 칸이 사라지고 가이드가 그만큼
        위로 올라와 더 많이 보인다. 접힌 동안에는 뭘 골랐는지 한 줄
        요약(직업 · 빌드 · 액트 구간)이 이 바에 남는다.
        """
        bar = tk.Frame(parent, bg=self.c["panel"], highlightthickness=1,
                       highlightbackground=self.c["border"],
                       highlightcolor=self.c["border"])
        bar.grid(row=2, column=0, sticky="ew", padx=10, pady=(4, 2))
        bar.columnconfigure(0, weight=1)
        self.selector_bar = bar
        self._selector_wrap = 0
        self.selector_summary = tk.Label(
            bar, text="", bg=self.c["panel"], fg=self.c["text"],
            font=(self.family, 9, "bold"), anchor="w", justify="left")
        self.selector_summary.grid(row=0, column=0, sticky="ew",
                                   padx=(8, 4), pady=4)
        self.selector_toggle_btn = self._button(
            bar, "", self.toggle_selector, font_size=9, pad=3)
        self.selector_toggle_btn.grid(row=0, column=1, padx=(4, 6), pady=4)
        # 창 너비에 맞춰 요약 줄바꿈 폭을 잡는다(좁으면 두 줄로 접히고,
        # 넓으면 한 줄로 펴진다 — 글자가 잘리지 않게).
        bar.bind("<Configure>", self._on_selector_bar_configure)
        self._paint_selector_bar()

    def _on_selector_bar_configure(self, event) -> None:
        width = getattr(event, "width", 0) or 0
        if width <= 0:
            return
        # 토글 버튼(약 120px)과 여백을 뺀 나머지가 요약 자리다.
        wrap = max(160, width - 132)
        if wrap != self._selector_wrap:
            self._selector_wrap = wrap
            try:
                self.selector_summary.configure(wraplength=wrap)
            except Exception:
                pass

    def _selector_summary_text(self) -> str:
        build = data.get_build(self.build_id)
        icon = build["name"].split(" ")[0]
        return (f"{data.class_label(self.class_id)} · {icon} {build['short']}"
                f" · {data.stage_label(self.stage_key)}")

    def _paint_selector_bar(self) -> None:
        """접힘 상태에 맞춰 요약 문구와 토글 버튼을 칠한다(전 테마 공용)."""
        label = getattr(self, "selector_summary", None)
        if label is not None:
            try:
                if self.selector_collapsed:
                    label.configure(text=self._selector_summary_text(),
                                    bg=self.c["panel"], fg=self.c["text"],
                                    font=(self.family, 9, "bold"))
                else:
                    label.configure(text="직업 · 빌드 · 액트 구간",
                                    bg=self.c["panel"], fg=self.c["dim"],
                                    font=(self.family, 9))
            except Exception:
                pass
        btn = getattr(self, "selector_toggle_btn", None)
        if btn is not None:
            try:
                if self.selector_collapsed:
                    # 접힌 동안은 강조색으로 칠해 펼치는 버튼이 바로 보이게.
                    btn.configure(text="▼ 선택 펼치기", bg=self.c["accent"],
                                  fg=self.c["bg"],
                                  highlightbackground=self.c["accent_light"],
                                  highlightcolor=self.c["accent_light"],
                                  activebackground=self.c["accent_light"],
                                  activeforeground=self.c["bg"])
                else:
                    btn.configure(text="▲ 선택 접기", bg=self.c["alt"],
                                  fg=self.c["text"],
                                  highlightbackground=self.c["border"],
                                  highlightcolor=self.c["accent"],
                                  activebackground=self.c["accent"],
                                  activeforeground=self.c["bg"])
            except Exception:
                pass

    def toggle_selector(self) -> None:
        self.set_selector_collapsed(not self.selector_collapsed)

    def set_selector_collapsed(self, collapsed: bool) -> None:
        self.selector_collapsed = bool(collapsed)
        self.settings["selector_collapsed"] = self.selector_collapsed
        _save_settings(self.settings)
        self._apply_view_state()
        if self.selector_collapsed:
            self._set_status(f"선택 접음 · {self._selector_summary_text()}")
        else:
            self._set_status("선택 펼침 · 직업·빌드·액트 구간을 바꿀 수 있어")

    def _make_class_selector(self, parent) -> None:
        box = tk.LabelFrame(parent, text=" 직업 ", bg=self.c["panel"], fg=self.c["accent"],
                            font=(self.family, 9, "bold"), bd=1, relief="flat",
                            labelanchor="nw")
        box.grid(row=3, column=0, sticky="ew", padx=10, pady=(4, 2))
        self.class_box = box
        # 직업 10개를 한 줄에 넣으면 글자가 잘리므로 5개씩 두 줄로 배치한다.
        for c in range(5):
            box.columnconfigure(c, weight=1)

        self.class_buttons = {}
        for i, (key, label) in enumerate(present.class_choices()):
            rb = tk.Radiobutton(
                box, variable=self.class_var, value=key, command=self.on_class_change,
                text=label, indicatoron=False,
                bg=self.c["alt"], fg=self.c["text"], activebackground=self.c["alt"], activeforeground=self.c["accent"],
                selectcolor=self.c["alt"], font=(self.family, 10, "bold"), anchor="center",
                bd=0, highlightthickness=1, highlightbackground=self.c["alt"],
                cursor="hand2", padx=10, pady=5,
            )
            rb.grid(row=i // 5, column=i % 5, sticky="ew", padx=4, pady=4)
            self.class_buttons[key] = rb
        self._paint_class_buttons()

    def _paint_class_buttons(self) -> None:
        for key, btn in getattr(self, "class_buttons", {}).items():
            if key == self.class_id:
                btn.configure(bg=self.c["accent"], fg=self.c["bg"], highlightbackground=self.c["accent_light"])
            else:
                btn.configure(bg=self.c["alt"], fg=self.c["text"], highlightbackground=self.c["alt"])

    def _clear_children(self, frame) -> None:
        """프레임의 자식 위젯을 모두 없앤다.

        tkinter 에서 frame.children 은 내부 dict({위젯이름: 위젯})이므로
        직접 비우거나 다른 형으로 덮어쓰면 다음 위젯 생성 시
        _setup 에서 TypeError 가 난다. 표준 방식(winfo_children + destroy)만 쓴다.
        """
        for child in list(frame.winfo_children()):
            try:
                child.destroy()
            except Exception:
                pass

    def _make_build_selector(self, parent) -> None:
        box = tk.LabelFrame(parent, text=" 빌드 ", bg=self.c["panel"], fg=self.c["accent"],
                            font=(self.family, 9, "bold"), bd=1, relief="flat",
                            labelanchor="nw")
        box.grid(row=4, column=0, sticky="ew", padx=10, pady=4)
        box.columnconfigure(0, weight=1)
        self.build_box = box
        self.build_buttons = {}
        self._render_build_options()

    def _render_build_options(self) -> None:
        """선택한 직업의 빌드만 보여 준다(직업을 바꾸면 다시 그린다)."""
        box = self.build_box
        self._clear_children(box)
        self.build_buttons = {}
        for i, build in enumerate(data.builds_for_class(self.class_id)):
            rb = tk.Radiobutton(
                box, variable=self.build_var, value=build["id"], command=self.on_build_change,
                text=f"{build['name']}  ·  {build['ascendancy']}\n     {build['tagline']}",
                bg=self.c["panel"], fg=self.c["text"], activebackground=self.c["alt"], activeforeground=self.c["accent"],
                selectcolor=self.c["alt"], font=(self.family, 9), anchor="w", justify="left",
                bd=0, highlightthickness=1, highlightbackground=self.c["panel"],
                cursor="hand2", padx=10, pady=3,
            )
            rb.grid(row=i, column=0, sticky="ew", padx=6, pady=1)
            self.build_buttons[build["id"]] = rb

    def _make_stage_tabs(self, parent) -> None:
        wrap = tk.Frame(parent, bg=self.c["bg"])
        wrap.grid(row=5, column=0, sticky="ew", padx=10, pady=(2, 4))
        self.stage_wrap = wrap
        for c in range(4):
            wrap.columnconfigure(c, weight=1)

        self.stage_buttons = {}
        for i, (key, label, rng) in enumerate(present.stage_choices()):
            btn = tk.Button(
                wrap, text=f"{label}\n{rng}", command=lambda k=key: self.select_stage(k),
                bg=self.c["alt"], fg=self.c["text"], activebackground=self.c["accent"], activeforeground=self.c["bg"],
                relief="flat", bd=0, highlightthickness=1, highlightbackground=self.c["alt"],
                font=(self.family, 8), padx=2, pady=3, cursor="hand2", wraplength=105,
            )
            btn.grid(row=0, column=i, sticky="ew", padx=2)
            self.stage_buttons[key] = btn

    def _make_text(self, parent, height: int, font_size: int = 9):
        """(프레임, 텍스트 위젯)을 돌려준다. 프레임을 부모에 grid 해서 쓴다."""
        frame = tk.Frame(parent, bg=self.c["panel"])
        text = tk.Text(
            frame, height=height, wrap="word", bg=self.c["panel"], fg=self.c["text"],
            insertbackground=self.c["accent"], relief="flat", bd=0, padx=14, pady=10,
            spacing1=1, spacing3=2, font=(self.family, font_size),
            selectbackground=self.c["accent"], selectforeground=self.c["bg"], cursor="arrow",
        )
        sb = tk.Scrollbar(frame, orient="vertical", command=text.yview,
                          bg=self.c["alt"], troughcolor=self.c["deep"], activebackground=self.c["accent"],
                          bd=0, highlightthickness=0, width=10)
        self._text_widgets.append((text, font_size))
        text.configure(yscrollcommand=sb.set)
        text.grid(row=0, column=0, sticky="nsew")
        sb.grid(row=0, column=1, sticky="ns")
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)
        self._configure_tags(text, font_size)
        self._bind_wheel(text)
        return frame, text

    def _configure_tags(self, widget: tk.Text, size: int) -> None:
        f = self.family
        widget.tag_configure("h1", foreground=self.c["accent"], font=(f, size + 4, "bold"), spacing1=2, spacing3=4)
        widget.tag_configure("sub", foreground=self.c["soft"], font=(f, size))
        widget.tag_configure("h2", foreground=self.c["accent_light"], font=(f, size + 2, "bold"),
                             spacing1=8, spacing3=3)
        widget.tag_configure("h3", foreground=self.c["accent"], font=(f, size, "bold"), spacing1=6, spacing3=2)
        widget.tag_configure("body", foreground=self.c["text"], font=(f, size), lmargin1=2, lmargin2=2)
        widget.tag_configure("body_bullet", foreground=self.c["text"], font=(f, size), lmargin1=10, lmargin2=22)
        widget.tag_configure("skill", foreground=self.c["skill"], font=(f, size, "bold"), lmargin1=8, lmargin2=20)
        widget.tag_configure("supp", foreground=self.c["supp"], font=(f, size - 1), lmargin1=22, lmargin2=32)
        widget.tag_configure("note", foreground=self.c["dim"], font=(f, size - 1), lmargin1=22, lmargin2=30)
        widget.tag_configure("dim", foreground=self.c["dim"], font=(f, size - 1))
        widget.tag_configure("gap", font=(f, 3))
        widget.tag_configure("footer", foreground=self.c["footer"], font=(f, size - 2), spacing1=4)
        widget.tag_configure("warn", foreground=self.c["warn"], font=(f, size), lmargin1=10, lmargin2=20)
        widget.tag_configure("chat_mine", foreground=self.c["accent"], font=(f, size, "bold"), lmargin1=2, lmargin2=2)
        widget.tag_configure("chat_other", foreground=self.c["text"], font=(f, size), lmargin1=2, lmargin2=2)
        widget.tag_configure("chat_sys", foreground=self.c["dim"], font=(f, size - 1), lmargin1=2, lmargin2=2)
        widget.tag_configure("verdict_good", foreground=self.c["good"], font=(f, size + 3, "bold"), spacing1=3)
        widget.tag_configure("verdict_ok", foreground=self.c["ok"], font=(f, size + 3, "bold"), spacing1=3)
        widget.tag_configure("verdict_mid", foreground=self.c["mid"], font=(f, size + 3, "bold"), spacing1=3)
        widget.tag_configure("verdict_bad", foreground=self.c["bad"], font=(f, size + 3, "bold"), spacing1=3)

    def _bind_wheel(self, widget: tk.Text) -> None:
        def on_wheel(event):
            try:
                widget.yview_scroll(int(-1 * (event.delta / 120)), "units")
            except Exception:
                pass
            return "break"
        widget.bind("<MouseWheel>", on_wheel)
        widget.bind("<Button-4>", lambda e: widget.yview_scroll(-3, "units"))
        widget.bind("<Button-5>", lambda e: widget.yview_scroll(3, "units"))

    def _make_content(self, parent) -> None:
        wrap = tk.Frame(parent, bg=self.c["panel"], highlightthickness=1, highlightbackground=self.c["border"])
        wrap.grid(row=6, column=0, sticky="nsew", padx=10, pady=2)
        self.content_wrap = wrap
        wrap.rowconfigure(0, weight=1)
        wrap.columnconfigure(0, weight=1)
        frame, text = self._make_text(wrap, height=14)
        frame.grid(row=0, column=0, sticky="nsew")
        self.content_text = text
        text.configure(state="disabled")

    def _make_item_panel(self, parent) -> None:
        wrap = tk.Frame(parent, bg=self.c["bg"])
        wrap.grid(row=7, column=0, sticky="nsew", padx=10, pady=(4, 4))
        wrap.rowconfigure(4, weight=1)
        wrap.columnconfigure(0, weight=1)
        self.item_panel = wrap          # 감별 OFF 때 grid_remove 로 접는다

        head = tk.Frame(wrap, bg=self.c["bg"])
        head.grid(row=0, column=0, sticky="ew", pady=(4, 3))
        head.columnconfigure(1, weight=1)

        tk.Label(head, text="🎯 아이템 감정", bg=self.c["bg"], fg=self.c["accent"],
                 font=(self.family, 10, "bold")).grid(row=0, column=0, sticky="w")

        auto = tk.Checkbutton(
            head, text="자동 감지 (Ctrl+C)", variable=self.auto_clip_var,
            command=self._on_auto_toggle, bg=self.c["bg"], fg=self.c["soft"],
            activebackground=self.c["bg"], activeforeground=self.c["accent"], selectcolor=self.c["alt"],
            font=(self.family, 9), bd=0, highlightthickness=0, cursor="hand2",
        )
        auto.grid(row=0, column=1, sticky="w", padx=8)

        price = self._button(head, "💰 시세", self.on_price_check, font_size=8)
        price.grid(row=0, column=2, padx=2)
        paste = self._button(head, "붙여넣기", self.on_paste, font_size=8)
        paste.grid(row=0, column=3, padx=2)
        sample = self._button(head, "예시", self.on_sample, font_size=8)
        sample.grid(row=0, column=4, padx=2)
        clear = self._button(head, "지우기", self.on_clear, font_size=8)
        clear.grid(row=0, column=5, padx=2)

        # 현재 장비 등록 줄 — 창을 키우지 않고 감정 칸 위 한 줄만 쓴다.
        gear_row = tk.Frame(wrap, bg=self.c["bg"])
        gear_row.grid(row=1, column=0, sticky="ew", pady=(0, 3))
        gear_row.columnconfigure(0, weight=1)
        self.gear_label = tk.Label(
            gear_row, text="", bg=self.c["bg"], fg=self.c["soft"], font=(self.family, 8),
            anchor="w", justify="left")
        self.gear_label.grid(row=0, column=0, sticky="ew")
        self.gear_register_button = self._button(
            gear_row, "📌 현재 장비로 등록", self.on_register_gear, font_size=8)
        self.gear_register_button.grid(row=0, column=1, padx=2)
        gear_clear = self._button(gear_row, "등록 지우기",
                                  self.on_clear_gear, font_size=8)
        gear_clear.grid(row=0, column=2, padx=2)
        self.gear_grid_toggle_btn = self._button(
            gear_row, "", self.on_toggle_gear_grid, font_size=8)
        self.gear_grid_toggle_btn.grid(row=0, column=3, padx=2)
        self.gear_bulk_button = self._button(
            gear_row, "📋 일괄 등록", self.on_toggle_gear_bulk, font_size=8)
        self.gear_bulk_button.grid(row=0, column=4, padx=2)
        self._refresh_gear_label()

        self._make_gear_grid(wrap)
        self._make_kkamang_strip(wrap, row=3)

        box = tk.Frame(wrap, bg=self.c["panel"], highlightthickness=1, highlightbackground=self.c["border"])
        box.grid(row=4, column=0, sticky="nsew", pady=(0, 2))
        box.rowconfigure(0, weight=1)
        box.columnconfigure(0, weight=1)
        frame, text = self._make_text(box, height=13, font_size=9)
        frame.grid(row=0, column=0, sticky="nsew")
        self.item_text = text
        text.configure(state="disabled")

    # ------------------------------------------------------------------ 까망이 말풍선
    def _make_kkamang_strip(self, wrap, row=2) -> None:
        """아이템 칸 구석의 작은 까망이 + 말풍선. 창 크기는 그대로고
        감정 칸이 그만큼 줄어든다. 끄면 칸이 접혀 공간이 돌아온다."""
        strip = tk.Frame(wrap, bg=self.c["bg"])
        strip.grid(row=row, column=0, sticky="ew", pady=(0, 3))
        self.kkamang_strip = strip
        self.kkamang_canvas = tk.Canvas(
            strip, width=44, height=44, bg=self.c["bg"],
            highlightthickness=0, bd=0)
        self.kkamang_canvas.pack(side="left", padx=(2, 4))
        # 말풍선은 배경과 반전된 색 — 어두운 테마에선 밝은 바탕,
        # 흰색 테마에선 검은 바탕이라 어느 테마에서도 제일 잘 읽힌다.
        self.kkamang_bubble = tk.Label(
            strip, text=decor.KKAMANG_IDLE,
            font=(self.family, 10, "bold"), padx=10, pady=5,
            relief="flat", bd=0, highlightthickness=1,
            anchor="w", justify="left", wraplength=300)
        self.kkamang_bubble.pack(side="left", pady=4)
        self.kkamang_detach_btn = self._button(
            strip, "🪟 분리", self.open_kkamang_window, font_size=8, pad=2)
        self.kkamang_detach_btn.pack(side="right", padx=2, pady=4)
        self._paint_kkamang_bubble()
        self._draw_kkamang()
        self._apply_kkamang_visibility()

    def _paint_kkamang_bubble(self) -> None:
        for bubble in (getattr(self, "kkamang_bubble", None),
                       getattr(self, "kkamang_win_bubble", None)):
            if bubble is None:
                continue
            try:
                bubble.configure(bg=self.c["text"], fg=self.c["bg"],
                                 highlightbackground=self.c["border"],
                                 highlightcolor=self.c["border"])
            except Exception:
                pass

    def _draw_kkamang(self, canvas=None, size=44) -> None:
        """검은 털복숭이 까망이를 캔버스 도형으로 그린다(외부 파일 없음)."""
        if canvas is None:
            canvas = getattr(self, "kkamang_canvas", None)
        if canvas is None:
            return
        try:
            canvas.configure(bg=self.c["bg"])
            canvas.delete("all")
            s = size / 44.0
            cx = cy = size / 2
            r = 15 * s
            # 털 — 둘레에 작은 원을 빙 둘러 복슬복슬하게
            for i in range(18):
                ang = 2 * math.pi * i / 18
                x = cx + (r - 2 * s) * math.cos(ang)
                y = cy + (r - 2 * s) * math.sin(ang)
                canvas.create_oval(x - 5 * s, y - 5 * s, x + 5 * s, y + 5 * s,
                                   fill="#0A0A0C", outline="#2E2E33")
            canvas.create_oval(cx - r, cy - r, cx + r, cy + r,
                               fill="#0A0A0C", outline="#2E2E33")
            # 눈 — 흰 눈알에 검은 눈동자
            for dx in (-6 * s, 6 * s):
                canvas.create_oval(cx + dx - 4 * s, cy - 6 * s,
                                   cx + dx + 4 * s, cy + 3 * s,
                                   fill="#FFFFFF", outline="")
                canvas.create_oval(cx + dx - 2 * s, cy - 4 * s,
                                   cx + dx + 2 * s, cy + 1 * s,
                                   fill="#0A0A0C", outline="")
            # 입
            canvas.create_line(cx - 3 * s, cy + 7 * s, cx + 3 * s, cy + 7 * s,
                               fill="#FFFFFF", width=max(1, round(2 * s)))
        except Exception:
            pass

    def _apply_kkamang_visibility(self) -> None:
        strip = getattr(self, "kkamang_strip", None)
        if strip is not None:
            try:
                # 분리 창이 열려 있으면 구석 칸은 비워 둔다(한 곳에만 뜬다).
                if self.kkamang_on and not self.kkamang_detached:
                    strip.grid()
                else:
                    strip.grid_remove()
            except Exception:
                pass
        window = getattr(self, "kkamang_window", None)
        if window is not None:
            try:
                if self.kkamang_on and self.kkamang_detached:
                    window.deiconify()
                    window.lift()
                else:
                    window.withdraw()
            except Exception:
                pass
        self._paint_options_buttons()

    # --- 까망이 분리 창 ---------------------------------------------------
    def open_kkamang_window(self):
        """까망이를 별도 작은 창으로 분리한다. 이미 열려 있으면 앞으로."""
        if not self.kkamang_on:
            self.set_kkamang(True)
        window = getattr(self, "kkamang_window", None)
        if window is not None:
            try:
                if window.winfo_exists():
                    self.kkamang_detached = True
                    self._apply_kkamang_visibility()
                    return window
            except Exception:
                pass
            self.kkamang_window = None
        try:
            window = tk.Toplevel(self.root)
        except Exception:
            return None
        self.kkamang_window = window
        self.kkamang_detached = True
        try:
            window.title("⚫ 까망이")
            window.configure(bg=self.c["bg"])
            window.resizable(False, False)
        except Exception:
            pass
        geometry = self.settings.get("kkamang_window_geometry") or "340x132"
        parts = self._geometry_parts(geometry)
        if not parts or parts[0] < 300 or parts[1] < 110:
            pos = parts[2] if parts else ""
            geometry = f"340x132{pos}"
        try:
            window.geometry(str(geometry))
        except Exception:
            pass
        # 분리 창은 메인 창 설정과 상관없이 항상 위에 떠 있는다.
        try:
            window.attributes("-topmost", True)
            window.attributes(
                "-alpha", max(0.35, int(self.opacity_var.get()) / 100.0))
        except Exception:
            pass
        frame = tk.Frame(window, bg=self.c["bg"])
        frame.pack(fill="both", expand=True, padx=6, pady=6)
        frame.columnconfigure(1, weight=1)
        self.kkamang_win_canvas = tk.Canvas(
            frame, width=72, height=72, bg=self.c["bg"],
            highlightthickness=0, bd=0, cursor="fleur")
        self.kkamang_win_canvas.grid(row=0, column=0, rowspan=3,
                                     padx=(2, 6), sticky="ns")
        # 판정을 제일 크게 — 확정/임시/버림 색상 배경에 큰 글자.
        self.kkamang_win_verdict = tk.Label(
            frame, text="", font=(self.family, 17, "bold"),
            padx=10, pady=4, relief="flat", bd=0, highlightthickness=1,
            anchor="center", cursor="fleur")
        self.kkamang_win_verdict.grid(row=0, column=1, sticky="ew")
        self.kkamang_win_item = tk.Label(
            frame, text="", bg=self.c["bg"], fg=self.c["soft"],
            font=(self.family, 9), anchor="w", cursor="fleur")
        self.kkamang_win_item.grid(row=1, column=1, sticky="ew", pady=(3, 0))
        self.kkamang_win_bubble = tk.Label(
            frame, text=self._kkamang_text,
            font=(self.family, 11, "bold"), padx=10, pady=5,
            relief="flat", bd=0, highlightthickness=1,
            anchor="w", justify="left", wraplength=210, cursor="fleur")
        self.kkamang_win_bubble.grid(row=2, column=1, sticky="ew",
                                     pady=(3, 0))
        self.kkamang_win_close_btn = self._button(
            frame, "↩", self.close_kkamang_window, font_size=10, pad=2)
        self.kkamang_win_close_btn.grid(row=0, column=2, padx=(4, 0),
                                        sticky="n")
        self._draw_kkamang(self.kkamang_win_canvas, 72)
        self._paint_kkamang_bubble()
        self._refresh_kkamang_verdict()
        # 그림·판정·말풍선·빈 곳을 잡고 드래그하면 창이 따라온다.
        for widget in (frame, self.kkamang_win_canvas,
                       self.kkamang_win_verdict, self.kkamang_win_item,
                       self.kkamang_win_bubble):
            try:
                widget.bind("<ButtonPress-1>", self._on_kkamang_drag_start)
                widget.bind("<B1-Motion>", self._on_kkamang_drag_move)
                widget.bind("<ButtonRelease-1>", self._on_kkamang_drag_end)
            except Exception:
                pass
        try:
            window.protocol("WM_DELETE_WINDOW", self.close_kkamang_window)
        except Exception:
            pass
        self._apply_kkamang_visibility()
        self._set_status("⚫ 까망이 분리했어 — 끌어서 옮길 수 있어")
        return window

    def _on_kkamang_drag_start(self, event=None) -> None:
        window = getattr(self, "kkamang_window", None)
        if window is None or event is None:
            return
        try:
            self._kkamang_drag = (event.x_root - window.winfo_x(),
                                  event.y_root - window.winfo_y())
        except Exception:
            self._kkamang_drag = None

    def _on_kkamang_drag_move(self, event=None) -> None:
        window = getattr(self, "kkamang_window", None)
        if window is None or event is None or not self._kkamang_drag:
            return
        dx, dy = self._kkamang_drag
        try:
            window.geometry(f"+{event.x_root - dx}+{event.y_root - dy}")
        except Exception:
            pass

    def _on_kkamang_drag_end(self, event=None) -> None:
        self._kkamang_drag = None
        self._save_kkamang_window_geometry()

    def _save_kkamang_window_geometry(self) -> None:
        window = getattr(self, "kkamang_window", None)
        if window is None:
            return
        try:
            geometry = window.geometry()
        except Exception:
            return
        # 화면에 뜨기 전 1x1 같은 값은 저장하지 않는다.
        parts = self._geometry_parts(geometry)
        if parts and parts[0] >= 300 and parts[1] >= 110:
            self.settings["kkamang_window_geometry"] = geometry
            _save_settings(self.settings)

    def close_kkamang_window(self) -> None:
        """분리 창을 닫고 감정 칸 구석으로 돌려놓는다."""
        window = getattr(self, "kkamang_window", None)
        self._save_kkamang_window_geometry()
        self.kkamang_window = None
        self.kkamang_detached = False
        self._kkamang_drag = None
        for name in ("kkamang_win_canvas", "kkamang_win_bubble",
                     "kkamang_win_verdict", "kkamang_win_item",
                     "kkamang_win_close_btn"):
            if hasattr(self, name):
                delattr(self, name)
        if window is not None:
            try:
                window.destroy()
            except Exception:
                pass
        self._apply_kkamang_visibility()

    def toggle_kkamang(self) -> None:
        self.set_kkamang(not self.kkamang_on)

    def set_kkamang(self, on: bool) -> None:
        self.kkamang_on = bool(on)
        self.settings["kkamang_on"] = self.kkamang_on
        _save_settings(self.settings)
        self._apply_kkamang_visibility()
        self._set_status("⚫ 까망이 켰어" if self.kkamang_on
                         else "⚫ 까망이 껐어 — 말풍선이 안 떠")

    def _paint_kkamang_verdict(self) -> None:
        """분리 창의 큰 판정과 아이템 이름을 현재 상태로 칠한다."""
        label = getattr(self, "kkamang_win_verdict", None)
        if label is None:
            return
        level = self._kkamang_verdict_level
        styles = {
            "확정": ("🟢 확정", self.c["good"]),
            "임시": ("🟡 임시", self.c["mid"]),
            "버림": ("🔴 버림", self.c["bad"]),
        }
        text, bg = styles.get(level, ("⚫ 판정 대기", self.c["alt"]))
        fg = self.c["bg"] if level in styles else self.c["dim"]
        try:
            label.configure(text=text, bg=bg, fg=fg,
                            highlightbackground=bg, highlightcolor=bg)
        except Exception:
            pass
        item_label = getattr(self, "kkamang_win_item", None)
        if item_label is not None:
            try:
                item_label.configure(text=self._kkamang_item_text,
                                     bg=self.c["bg"], fg=self.c["soft"])
            except Exception:
                pass

    def _refresh_kkamang_verdict(self) -> None:
        """마지막 감정 결과로 분리 창 판정을 갱신한다(메인 미니여도)."""
        if self.last_eval is None:
            self._kkamang_verdict_level = None
            self._kkamang_item_text = "아이템을 Ctrl+C 하면 판정해줄게"
        else:
            item = self.last_eval.item
            final = present.final_verdict(
                self.last_eval, self._comparison_for(item))
            self._kkamang_verdict_level = final.level
            name = item.name or item.base or "(이름 없음)"
            if len(name) > 26:
                name = name[:25] + "…"
            self._kkamang_item_text = f"{name} · {item.slot_label}"
        self._paint_kkamang_verdict()

    def _kkamang_say(self, text: str) -> None:
        if not self.kkamang_on:
            return
        self._kkamang_text = text
        for bubble in (getattr(self, "kkamang_bubble", None),
                       getattr(self, "kkamang_win_bubble", None)):
            if bubble is not None:
                try:
                    bubble.configure(text=text)
                except Exception:
                    pass

    # ------------------------------------------------------------------ 테마
    def set_theme(self, theme_id: str) -> None:
        theme_id = decor.normalize_theme(theme_id)
        if theme_id == self.theme_id:
            self._paint_options_buttons()
            return
        old = self.c
        self.theme_id = theme_id
        self.c = decor.theme_colors(theme_id)
        # 이미 만들어진 위젯들의 색을 옛 팔레트 → 새 팔레트로 갈아입힌다.
        remap = {old[key].lower(): self.c[key] for key in old}
        # 분리 창(대화·까망이)도 root 자식이라 같이 갈아입혀진다.
        self._repaint_widgets(self.root, remap)
        for widget, size in self._text_widgets:
            try:
                self._configure_tags(widget, size)
            except Exception:
                pass
        self._draw_kkamang()
        win_canvas = getattr(self, "kkamang_win_canvas", None)
        if win_canvas is not None:
            self._draw_kkamang(win_canvas, 72)
        self._paint_kkamang_bubble()
        self._paint_kkamang_verdict()
        if self.view_mode == "tree":
            self._draw_tree()
        self._paint_class_buttons()
        self._paint_view_buttons()
        self._paint_eval_buttons()
        self._paint_options_buttons()
        self._paint_selector_bar()
        self._paint_chat_button()
        self.refresh_stage()
        self.settings["theme"] = theme_id
        _save_settings(self.settings)
        self._set_status(f"🎨 테마: {decor.theme_label(theme_id)}")

    _COLOR_OPTIONS = (
        "bg", "fg", "background", "foreground", "activebackground",
        "activeforeground", "selectcolor", "highlightbackground",
        "highlightcolor", "troughcolor", "insertbackground",
        "selectbackground", "selectforeground",
    )

    def _repaint_widgets(self, widget, remap) -> None:
        try:
            current = widget.configure()
        except Exception:
            current = None
        if isinstance(current, dict):
            options = {name: (value[-1] if isinstance(value, (list, tuple))
                              else value)
                       for name, value in current.items()}
        else:
            options = dict(getattr(widget, "options", {}) or {})
        changes = {}
        for name in self._COLOR_OPTIONS:
            value = options.get(name)
            if isinstance(value, str) and value.lower() in remap:
                changes[name] = remap[value.lower()]
        if changes:
            try:
                widget.configure(**changes)
            except Exception:
                pass
        try:
            children = widget.winfo_children()
        except Exception:
            children = []
        for child in children:
            self._repaint_widgets(child, remap)

    # ------------------------------------------------------------------ 패시브 길잡이
    def _make_tree_panel(self, parent) -> None:
        wrap = tk.Frame(parent, bg=self.c["panel"], highlightthickness=1,
                        highlightbackground=self.c["border"])
        wrap.grid(row=6, column=0, sticky="nsew", padx=10, pady=2)
        wrap.rowconfigure(1, weight=1)
        wrap.columnconfigure(0, weight=1)
        self.tree_panel = wrap
        head = tk.Frame(wrap, bg=self.c["panel"])
        head.grid(row=0, column=0, sticky="ew", padx=8, pady=6)
        tk.Label(head, text="🌳 패시브 길잡이 — 하늘색 길을 시작점부터 순서대로 찍어",
                 bg=self.c["panel"], fg=self.c["accent"], font=(self.family, 10, "bold")).pack(side="left")
        self.tree_reset_btn = self._button(
            head, "전체 보기", self._tree_fit, font_size=8)
        self.tree_reset_btn.pack(side="right", padx=2)
        self.tree_zoom_in_btn = self._button(
            head, "＋", lambda: self._tree_zoom(1.35), font_size=9, pad=2)
        self.tree_zoom_in_btn.pack(side="right", padx=1)
        self.tree_zoom_out_btn = self._button(
            head, "−", lambda: self._tree_zoom(1 / 1.35), font_size=9, pad=2)
        self.tree_zoom_out_btn.pack(side="right", padx=1)
        self._button(head, "목표로 이동", self._tree_focus_next, font_size=8).pack(side="right", padx=2)
        self.tree_canvas = tk.Canvas(wrap, bg=self.c["deep"], highlightthickness=0,
                                     cursor="fleur")
        self.tree_canvas.grid(row=1, column=0, sticky="nsew")
        self._tree_scale = None
        self._tree_cx = self._tree_cy = 0.0
        self._tree_drag = None
        self._tree_view_key = None
        self._tree_fit_all = False
        self.tree_canvas.bind("<ButtonPress-1>",
                              lambda e: setattr(self, "_tree_drag", (e.x, e.y)))
        self.tree_canvas.bind("<B1-Motion>", self._tree_drag_move)
        self.tree_canvas.bind("<ButtonRelease-1>",
                              lambda e: setattr(self, "_tree_drag", None))
        self.tree_canvas.bind("<MouseWheel>", self._tree_wheel)
        self.tree_canvas.bind("<Button-4>", lambda e: self._tree_wheel(e, 1))
        self.tree_canvas.bind("<Button-5>", lambda e: self._tree_wheel(e, -1))
        self.tree_canvas.bind("<Double-Button-1>", lambda e: self._tree_fit())
        self.tree_canvas.bind("<Configure>", lambda e: self._schedule_tree_draw())
        asc_head = tk.Frame(wrap, bg=self.c["panel"])
        asc_head.grid(row=2, column=0, sticky="ew", padx=8, pady=(6, 2))
        tk.Label(asc_head, text="⭐ 전직 트리 — 휠 확대 · 드래그 이동",
                 bg=self.c["panel"], fg=self.c["accent"],
                 font=(self.family, 9, "bold")).pack(side="left")
        self.asc_reset_btn = self._button(
            asc_head, "초기화", self._asc_reset, font_size=8, pad=2)
        self.asc_reset_btn.pack(side="right", padx=2)
        self.asc_zoom_in_btn = self._button(
            asc_head, "＋", lambda: self._asc_zoom_by(1.4), font_size=9, pad=2)
        self.asc_zoom_in_btn.pack(side="right", padx=1)
        self.asc_zoom_out_btn = self._button(
            asc_head, "−", lambda: self._asc_zoom_by(1 / 1.4), font_size=9, pad=2)
        self.asc_zoom_out_btn.pack(side="right", padx=1)
        self.asc_canvas = tk.Canvas(wrap, bg=self.c["deep"], height=160,
                                    highlightthickness=1,
                                    highlightbackground=self.c["border"],
                                    cursor="fleur")
        self.asc_canvas.grid(row=3, column=0, sticky="ew", padx=8, pady=(0, 0))
        self._asc_zoom = 1.0
        self._asc_cx = self._asc_cy = None
        self._asc_scale = None
        self._asc_bounds = None
        self._asc_drag = None
        self._asc_view_key = None
        self.asc_canvas.bind("<ButtonPress-1>",
                             lambda e: setattr(self, "_asc_drag", (e.x, e.y)))
        self.asc_canvas.bind("<B1-Motion>", self._asc_drag_move)
        self.asc_canvas.bind("<ButtonRelease-1>",
                             lambda e: setattr(self, "_asc_drag", None))
        self.asc_canvas.bind("<MouseWheel>", self._asc_wheel)
        self.asc_canvas.bind("<Button-4>", lambda e: self._asc_wheel(e, 1))
        self.asc_canvas.bind("<Button-5>", lambda e: self._asc_wheel(e, -1))
        self.asc_canvas.bind("<Double-Button-1>", lambda e: self._asc_reset())
        self.asc_canvas.bind("<Configure>", lambda e: self._schedule_asc_draw())
        self.tree_list = tk.Listbox(wrap, height=6, bg=self.c["alt"], fg=self.c["text"],
                                    font=(self.family, 9), relief="flat",
                                    highlightthickness=0, selectbackground=self.c["accent"],
                                    selectforeground=self.c["bg"])
        self.tree_list.grid(row=4, column=0, sticky="ew", padx=8, pady=(4, 8))
        self.tree_list.bind("<<ListboxSelect>>", self._tree_list_select)
        self.tree_list.bind("<Double-Button-1>", self._tree_toggle_done)

    def _tree_targets(self):
        try:
            return tree_mod.target_nodes(self.build_id)
        except Exception:
            return []

    def _tree_done(self):
        return set(self.settings.get("tree_done", {}).get(self.build_id, []))

    def _refresh_tree_list(self) -> None:
        if not hasattr(self, "tree_list"):
            return
        done = self._tree_done()
        self.tree_list.delete(0, "end")
        try:
            # 근사 빌드는 목록에 전 구간 목표를 보여주므로 누적 포인트도
            # 전체 길(act5_6) 기준으로 계산한다. 캔버스 길은 선택 구간까지만.
            list_stage = (self.stage_key if self.build_id in tree_mod.EXACT_TREES
                          else data.STAGE_KEYS[-1])
            _taken, _edges, marks = tree_mod.route(self.build_id, list_stage)
            points = {name: pts for name, _nid, pts in marks}
        except Exception:
            marks = []
            points = {}
        if self.build_id in tree_mod.EXACT_TREES:
            for i, (name, _nid, pts) in enumerate(marks, 1):
                mark = "✅" if name in done else "⬜"
                self.tree_list.insert(
                    "end", f"{mark} {i}. {name} · 시작점에서 {pts}칸")
            return
        for i, (name, _nid, stage) in enumerate(self._tree_targets(), 1):
            mark = "✅" if name in done else "⬜"
            pts = f" · 누적 {points[name]}포인트" if name in points else ""
            self.tree_list.insert(
                "end", f"{mark} {i}. {name}{pts}  ({data.stage_label(stage)})")

    def _tree_fit(self) -> None:
        # "전체 보기"를 눌렀을 때만 본 트리 전체를 맞춘다.
        # 처음 열 때와 빌드·구간이 바뀔 때는 시작 구역 길 범위로 연다.
        self._tree_fit_all = True
        self._tree_scale = None
        self._tree_drag = None
        self._draw_tree()

    def _tree_focus_next(self) -> None:
        done = self._tree_done()
        for name, nid, _stage in self._tree_targets():
            if name not in done:
                self._tree_center_on(nid)
                return
        self._set_status("목표 노드를 전부 찍었어 🎉")

    def _tree_center_on(self, nid) -> None:
        node = tree_mod.load_tree()["nodes"].get(nid)
        if not node:
            return
        if self._tree_scale is None:
            self._tree_scale = 0.04
        self._tree_cx, self._tree_cy = node[0], node[1]
        self._draw_tree()

    def _tree_list_select(self, _event=None) -> None:
        sel = self.tree_list.curselection()
        targets = self._tree_targets()
        if sel and sel[0] < len(targets):
            self._tree_center_on(targets[sel[0]][1])

    def _tree_toggle_done(self, _event=None) -> None:
        sel = self.tree_list.curselection()
        targets = self._tree_targets()
        if not sel or sel[0] >= len(targets):
            return
        name = targets[sel[0]][0]
        done_map = dict(self.settings.get("tree_done", {}))
        done = set(done_map.get(self.build_id, []))
        done.symmetric_difference_update({name})
        done_map[self.build_id] = sorted(done)
        self.settings["tree_done"] = done_map
        _save_settings(self.settings)
        self._refresh_tree_list()
        self._draw_tree()

    def _tree_drag_move(self, event) -> None:
        if not self._tree_drag or not self._tree_scale:
            return
        dx = (event.x - self._tree_drag[0]) / self._tree_scale
        dy = (event.y - self._tree_drag[1]) / self._tree_scale
        self._tree_cx -= dx
        self._tree_cy -= dy
        self._tree_drag = (event.x, event.y)
        self._schedule_tree_draw()

    def _tree_zoom(self, factor: float, x=None, y=None) -> None:
        """본 트리 확대/축소. 휠이면 마우스 아래 지점을 붙잡고 확대한다."""
        if self._tree_scale is None:
            self._draw_tree()
        if not self._tree_scale:
            return
        old = self._tree_scale
        new = max(0.004, min(0.3, old * factor))
        if new == old:
            return
        if x is not None and y is not None:
            canvas = self.tree_canvas
            width = max(canvas.winfo_width(), 200)
            height = max(canvas.winfo_height(), 200)
            self._tree_cx += (x - width / 2) * (1 / old - 1 / new)
            self._tree_cy += (y - height / 2) * (1 / old - 1 / new)
        self._tree_scale = new
        if x is not None:      # 휠은 몰려 오므로 합쳐서, 버튼은 즉시
            self._schedule_tree_draw()
        else:
            self._draw_tree()

    def _tree_wheel(self, event, direction=None) -> str:
        delta = direction if direction is not None else getattr(event, "delta", 0)
        if delta:
            factor = 1.2 if delta > 0 else 1 / 1.2
            self._tree_zoom(factor, getattr(event, "x", None),
                            getattr(event, "y", None))
        return "break"

    # ------------------------------------------------------------ 전직 트리 줌/이동
    def _asc_reset(self) -> None:
        self._asc_zoom = 1.0
        self._asc_cx = self._asc_cy = None
        self._asc_drag = None
        self._draw_ascendancy()

    def _asc_clamp_center(self) -> None:
        if not self._asc_bounds or self._asc_cx is None:
            return
        min_x, min_y, max_x, max_y = self._asc_bounds
        pad_x = max((max_x - min_x) * 0.25, 200)
        pad_y = max((max_y - min_y) * 0.25, 200)
        self._asc_cx = max(min_x - pad_x, min(max_x + pad_x, self._asc_cx))
        self._asc_cy = max(min_y - pad_y, min(max_y + pad_y, self._asc_cy))

    def _asc_zoom_by(self, factor: float, x=None, y=None) -> None:
        """전직 트리 확대/축소. 1.0 이 전체 보기, 최대 6배까지."""
        if self._asc_scale is None or self._asc_cx is None:
            self._draw_ascendancy()
        if not self._asc_scale or self._asc_cx is None:
            return
        old_zoom = self._asc_zoom
        new_zoom = max(0.6, min(6.0, old_zoom * factor))
        if new_zoom == old_zoom:
            return
        if x is not None and y is not None:
            canvas = self.asc_canvas
            width = max(canvas.winfo_width(), 200)
            height = max(canvas.winfo_height(), 100)
            old_scale = self._asc_scale
            new_scale = old_scale * new_zoom / old_zoom
            self._asc_cx += (x - width / 2) * (1 / old_scale - 1 / new_scale)
            self._asc_cy += (y - (height / 2 + 4)) * (1 / old_scale - 1 / new_scale)
        self._asc_zoom = new_zoom
        self._asc_clamp_center()
        if x is not None:      # 휠은 몰려 오므로 합쳐서, 버튼은 즉시
            self._schedule_asc_draw()
        else:
            self._draw_ascendancy()

    def _asc_wheel(self, event, direction=None) -> str:
        delta = direction if direction is not None else getattr(event, "delta", 0)
        if delta:
            factor = 1.25 if delta > 0 else 1 / 1.25
            self._asc_zoom_by(factor, getattr(event, "x", None),
                              getattr(event, "y", None))
        return "break"

    def _asc_drag_move(self, event) -> None:
        if not self._asc_drag or not self._asc_scale or self._asc_cx is None:
            return
        dx = (event.x - self._asc_drag[0]) / self._asc_scale
        dy = (event.y - self._asc_drag[1]) / self._asc_scale
        self._asc_cx -= dx
        self._asc_cy -= dy
        self._asc_drag = (event.x, event.y)
        self._asc_clamp_center()
        self._schedule_asc_draw()

    def _canvas_text_halo(self, canvas, x, y, *, text, fill, font,
                          anchor="center") -> None:
        """연결선 위에서도 노드 이름이 읽히게 어두운 테두리를 먼저 그린다."""
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            canvas.create_text(x + dx, y + dy, anchor=anchor, text=text,
                               fill=self.c["deep"], font=font)
        canvas.create_text(x, y, anchor=anchor, text=text, fill=fill, font=font)

    def _edge_line(self, canvas, a, b, px, **kwargs) -> None:
        """노드 사이 연결선을 게임처럼 클러스터 원을 따라 곡선으로 그린다."""
        coords = []
        for x, y in tree_mod.edge_points(a, b):
            coords.extend(px(x, y))
        canvas.create_line(*coords, **kwargs)

    def _schedule_tree_draw(self) -> None:
        """드래그·휠·창 크기 변경이 몰릴 때 그리기를 한 번으로 합친다.

        마우스 움직임마다 캔버스 아이템 수천 개를 지우고 다시 만들면
        움직임이 끊겨 보인다. 16ms 안에 온 요청은 마지막 상태로 한 번만 그린다.
        """
        if getattr(self, "_tree_draw_job", None) is not None:
            return
        try:
            self._tree_draw_job = self.root.after(16, self._run_tree_draw)
        except Exception:
            self._tree_draw_job = None
            self._draw_tree()

    def _run_tree_draw(self) -> None:
        self._tree_draw_job = None
        self._draw_tree()

    def _schedule_asc_draw(self) -> None:
        if getattr(self, "_asc_draw_job", None) is not None:
            return
        try:
            self._asc_draw_job = self.root.after(16, self._run_asc_draw)
        except Exception:
            self._asc_draw_job = None
            self._draw_ascendancy()

    def _run_asc_draw(self) -> None:
        self._asc_draw_job = None
        self._draw_ascendancy()

    def _draw_tree(self) -> None:
        canvas = getattr(self, "tree_canvas", None)
        if canvas is None or self.view_mode != "tree":
            return
        try:
            width = max(canvas.winfo_width(), 200)
            height = max(canvas.winfo_height(), 200)
            tree = tree_mod.load_tree()
        except Exception:
            return
        nodes = tree["nodes"]
        # 빌드·구간이 바뀌면 옛 직업 구역을 보던 화면을 버리고
        # 새 빌드 시작 구역으로 다시 연다. 안 그러면 워리어로 바꿔도
        # 듀얼리스트 구역이 떠서 시작점부터 모양이 달라 보인다.
        view_key = (self.build_id, self.stage_key)
        if view_key != getattr(self, "_tree_view_key", None):
            self._tree_view_key = view_key
            self._tree_fit_all = False
            self._tree_scale = None
        if self._tree_scale is None:
            if getattr(self, "_tree_fit_all", False):
                min_x, min_y, max_x, max_y = tree_mod.main_bounds()
            else:
                min_x, min_y, max_x, max_y = tree_mod.route_bounds(
                    self.build_id, self.stage_key)
            self._tree_scale = min(
                width / (max_x - min_x), height / (max_y - min_y)) * 0.98
            self._tree_cx = (min_x + max_x) / 2
            self._tree_cy = (min_y + max_y) / 2
        scale, cx, cy = self._tree_scale, self._tree_cx, self._tree_cy

        def px(x, y):
            return (width / 2 + (x - cx) * scale, height / 2 + (y - cy) * scale)

        try:
            upto = data.STAGE_KEYS.index(self.stage_key)
        except ValueError:
            upto = len(data.STAGE_KEYS) - 1
        all_targets = self._tree_targets()
        targets = {nid: name for name, nid, stage in all_targets
                   if data.STAGE_KEYS.index(stage) <= upto}
        target_order = {nid: i for i, (_name, nid, _s)
                        in enumerate(all_targets, 1)}
        try:
            route_set, route_edges, route_marks = tree_mod.route(
                self.build_id, self.stage_key)
        except Exception:
            route_set, route_edges, route_marks = set(), [], []
        if self.build_id in tree_mod.EXACT_TREES and route_marks:
            targets = {nid: name for name, nid, _p in route_marks}
        done = self._tree_done()
        canvas.delete("all")
        # 보이는 영역의 연결선만 그린다. 곡선이 직선보다 최대 631만큼
        # 부풀어 오르므로 여유를 그만큼 둔다.
        vx = width / 2 / scale + 700
        vy = height / 2 / scale + 700
        seen_edges = set()
        for nid, node in nodes.items():
            if node[5]:
                continue
            x, y = node[0], node[1]
            if abs(x - cx) > vx or abs(y - cy) > vy:
                continue
            for other in node[4]:
                o = nodes.get(other)
                if not o or o[5]:
                    continue
                # 연결은 양방향으로 들어 있어 같은 선을 두 번 그리게 된다.
                key = (nid, other) if nid < other else (other, nid)
                if key in seen_edges:
                    continue
                seen_edges.add(key)
                self._edge_line(canvas, nid, other, px,
                                fill=self.c["alt"])
        for a, b in route_edges:
            if a in nodes and b in nodes:
                self._edge_line(canvas, a, b, px, fill=self.c["route"],
                                width=5 if scale >= 0.07 else 3 if scale >= 0.035 else 2)
        start_id = tree_mod.CLASS_START.get(data.build_class(self.build_id))
        if start_id in nodes:
            sx, sy = px(nodes[start_id][0], nodes[start_id][1])
            # 게임 시작점은 큰 메달리온이다. 작은 점으로 그리면
            # 첫 노드 두 개가 어디 붙는지 대조가 안 된다.
            r = max(8, min(18, scale * 260))
            canvas.create_oval(sx - r, sy - r, sx + r, sy + r,
                               fill=self.c["deep"], outline=self.c["route"],
                               width=3)
            canvas.create_oval(sx - 4, sy - 4, sx + 4, sy + 4,
                               fill=self.c["route"], outline="")
            self._canvas_text_halo(
                canvas, sx, sy - r - 10, text="▶ 시작", fill=self.c["route"],
                font=(self.family, 11 if scale >= 0.035 else 10, "bold"))
        order = target_order
        for nid, node in nodes.items():
            if node[5]:
                continue
            x, y = node[0], node[1]
            if abs(x - cx) > vx or abs(y - cy) > vy:
                continue
            x1, y1 = px(x, y)
            # 노드 크기는 확대 배율에 비례시킨다. 고정 작은 점으로 그리면
            # 확대해도 게임의 큰 노드·클러스터 모양과 대조가 안 된다.
            if nid in route_set and nid not in targets:
                r = max(3, min(7, scale * 110))
                canvas.create_oval(x1 - r, y1 - r, x1 + r, y1 + r,
                                   fill=self.c["route"], outline="")
            if nid in targets:
                is_done = targets[nid] in done
                r = max(7, min(14, scale * 200))
                label_size = 12 if scale >= 0.07 else 10 if scale >= 0.035 else 9
                canvas.create_oval(x1 - r, y1 - r, x1 + r, y1 + r,
                                   fill=self.c["good"] if is_done else self.c["accent"], outline="")
                self._canvas_text_halo(
                    canvas, x1, y1 - r - 8,
                    text=f"{order.get(nid, '')}. {targets[nid]}",
                    fill=self.c["good"] if is_done else self.c["accent_light"],
                    font=(self.family, label_size, "bold"))
            elif node[2].endswith("Mastery"):
                # 클러스터 중심(마스터리)은 게임처럼 고리로 그려서
                # 어느 클러스터인지 모양으로 알아볼 수 있게 한다.
                r = max(3, min(10, scale * 150))
                canvas.create_oval(x1 - r, y1 - r, x1 + r, y1 + r,
                                   fill="", outline=self.c["dim"], width=2)
            elif node[3]:
                r = max(3, min(11, scale * (160 if node[3] == 1 else 220)))
                canvas.create_oval(x1 - r, y1 - r, x1 + r, y1 + r,
                                   fill=self.c["dim"], outline="")
            elif scale > 0.02:
                r = max(1.5, min(6, scale * 90))
                canvas.create_oval(x1 - r, y1 - r, x1 + r, y1 + r,
                                   fill=self.c["border"], outline="")

        self._draw_ascendancy()

    def _draw_ascendancy(self) -> None:
        canvas = getattr(self, "asc_canvas", None)
        if canvas is None:
            return
        canvas.delete("all")
        width = canvas.winfo_width()
        height = canvas.winfo_height()
        if width < 50 or height < 50:
            return
        try:
            nodes = tree_mod.load_tree()["nodes"]
            asc_ids, asc_taken = tree_mod.ascendancy_nodes(
                self.build_id, self.stage_key)
        except Exception:
            return
        # 다른 전직으로 바꾸면 옛 확대 위치가 엉뚱한 곳을 보므로 전체 보기로 되돌린다.
        view_key = tree_mod.build_ascendancy_id(self.build_id, self.stage_key)
        if view_key != self._asc_view_key:
            self._asc_view_key = view_key
            self._asc_zoom = 1.0
            self._asc_cx = self._asc_cy = None
            self._asc_drag = None
        if not asc_ids:
            canvas.create_text(width / 2, height / 2, text="전직 트리 정보가 없어",
                               fill=self.c["dim"], font=(self.family, 9))
            return
        xs = [nodes[n][0] for n in asc_ids]
        ys = [nodes[n][1] for n in asc_ids]
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        self._asc_bounds = (min_x, min_y, max_x, max_y)
        span_x = max(max_x - min_x, 1)
        span_y = max(max_y - min_y, 1)
        fit_scale = min((width - 36) / span_x, (height - 28) / span_y)
        scale = fit_scale * self._asc_zoom
        self._asc_scale = scale
        if self._asc_cx is None or self._asc_cy is None:
            self._asc_cx = (min_x + max_x) / 2
            self._asc_cy = (min_y + max_y) / 2
        self._asc_clamp_center()
        cx, cy = self._asc_cx, self._asc_cy
        center_x, center_y = width / 2, height / 2 + 4

        def apx_xy(x, y):
            return (center_x + (x - cx) * scale,
                    center_y + (y - cy) * scale)

        def apx(nid):
            n = nodes[nid]
            return apx_xy(n[0], n[1])

        asc_set = set(asc_ids)
        zoom = self._asc_zoom
        seen_edges = set()
        for nid in asc_ids:
            for other in nodes[nid][4]:
                key = (nid, other) if nid < other else (other, nid)
                if other in asc_set and key not in seen_edges:
                    seen_edges.add(key)
                    both = nid in asc_taken and other in asc_taken
                    self._edge_line(
                        canvas, nid, other, apx_xy,
                        fill=self.c["accent"] if both else self.c["alt"],
                        width=(3 if zoom >= 2 else 2) if both else (2 if zoom >= 2.5 else 1))
        # 확대할수록 노드와 글자를 같이 키워 이름이 읽히게 한다.
        node_factor = min(1.7, 0.85 + 0.25 * zoom)
        taken_size = 11 if zoom >= 3 else 10 if zoom >= 1.5 else 9
        other_size = 10 if zoom >= 3 else 9
        for nid in asc_ids:
            x1, y1 = apx(nid)
            if not (-80 <= x1 <= width + 80 and -40 <= y1 <= height + 40):
                continue
            taken = nid in asc_taken
            notable = bool(nodes[nid][3])
            r = (6 if notable else 3.5) * node_factor
            fill = (self.c["accent"] if taken
                    else self.c["soft"] if notable else self.c["border"])
            canvas.create_oval(x1 - r, y1 - r, x1 + r, y1 + r,
                               fill=fill,
                               outline=self.c["accent_light"] if taken and notable else "")
            # 전체 보기에서는 찍은 노드만, 확대하면 안 찍은 큰 노드 이름도
            # 보여준다. 아직 전직 전이라 찍은 노드가 없을 때는 미리보기로
            # 큰 노드 이름을 전부 보여준다(흰 점만 보이면 뭔지 모른다).
            if notable and nodes[nid][2] and (taken or zoom >= 1.5
                                              or not asc_taken):
                self._canvas_text_halo(
                    canvas, x1, y1 - r - 7, text=nodes[nid][2],
                    fill=self.c["accent_light"] if taken else self.c["soft"],
                    font=(self.family, taken_size if taken else other_size, "bold"))
        # 전직 시작 노드 이름(예: Titan)도 표시해 방향을 잡게 한다.
        asc_start = tree_mod.ascendancy_start(view_key)
        if asc_start in asc_set and nodes[asc_start][2]:
            sx, sy = apx(asc_start)
            canvas.create_oval(sx - 5, sy - 5, sx + 5, sy + 5,
                               fill=self.c["accent"], outline="")
            self._canvas_text_halo(
                canvas, sx, sy - 14, text=nodes[asc_start][2],
                fill=self.c["accent_light"],
                font=(self.family, 10, "bold"))
        canvas.create_text(width - 8, height - 8, anchor="se",
                           text=f"{zoom:.1f}×", fill=self.c["dim"],
                           font=(self.family, 8, "bold"))

    # ------------------------------------------------------------------ 캠페인 체크리스트
    def _make_campaign_panel(self, parent) -> None:
        wrap = tk.Frame(parent, bg=self.c["panel"], highlightthickness=1,
                        highlightbackground=self.c["border"])
        wrap.grid(row=6, column=0, sticky="nsew", padx=10, pady=2)
        wrap.rowconfigure(1, weight=1)
        wrap.columnconfigure(0, weight=1)
        self.campaign_panel = wrap
        self.campaign_title = tk.Label(wrap, text="", bg=self.c["panel"], fg=self.c["accent"],
                                       font=(self.family, 10, "bold"), anchor="w")
        self.campaign_title.grid(row=0, column=0, sticky="ew", padx=10, pady=6)
        canvas = tk.Canvas(wrap, bg=self.c["panel"], highlightthickness=0)
        canvas.grid(row=1, column=0, sticky="nsew")
        scroll = tk.Scrollbar(wrap, orient="vertical", command=canvas.yview)
        scroll.grid(row=1, column=1, sticky="ns")
        canvas.configure(yscrollcommand=scroll.set)
        inner = tk.Frame(canvas, bg=self.c["panel"])
        canvas.create_window((0, 0), window=inner, anchor="nw")
        inner.bind("<Configure>",
                   lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<MouseWheel>",
                    lambda e: canvas.yview_scroll(-1 if e.delta > 0 else 1, "units"))
        self.campaign_vars = {}
        done = set(self.settings.get("campaign_done", []))
        last_act = None
        for i, (act, where, reward, desc) in enumerate(campaign.REWARDS):
            if act != last_act:
                tk.Label(inner, text=f"액트 {act}", bg=self.c["panel"], fg=self.c["accent_light"],
                         font=(self.family, 10, "bold"), anchor="w").pack(
                             fill="x", padx=10, pady=(8, 2))
                last_act = act
            key = campaign.reward_key(i)
            var = tk.BooleanVar(value=key in done)
            self.campaign_vars[key] = var
            tk.Checkbutton(
                inner, text=f"{where} — {reward} ({desc})", variable=var,
                command=self._campaign_changed, bg=self.c["panel"], fg=self.c["text"],
                activebackground=self.c["panel"], activeforeground=self.c["accent"],
                selectcolor=self.c["alt"], font=(self.family, 9), bd=0,
                highlightthickness=0, anchor="w", justify="left",
                wraplength=430, cursor="hand2").pack(fill="x", padx=14, pady=1)
        self._campaign_changed(save=False)

    def _campaign_changed(self, save: bool = True) -> None:
        done = [k for k, v in self.campaign_vars.items() if v.get()]
        if save:
            self.settings["campaign_done"] = done
            _save_settings(self.settings)
        total = len(campaign.REWARDS)
        self.campaign_title.configure(
            text=f"✅ 캠페인 영구 보상 {len(done)}/{total} 챙김 — 놓쳐도 웨이포인트로 돌아가면 돼")

    # ------------------------------------------------------------------ 대화 (ntfy.sh 채팅)
    def _make_chat_panel(self, parent) -> None:
        """💬 대화 탭 패널 — 분리 창과 같은 화면을 공유 상태로 그린다."""
        view = self._build_chat_view(parent, detached=False)
        self.chat_panel = view["wrap"]

    def _build_chat_view(self, parent, *, detached: bool) -> dict:
        """채팅 화면 한 벌(닉네임·연결·목록·입력)을 만들어 돌려준다.

        메인 탭과 분리 창이 이걸 각각 한 벌씩 갖지만, 연결(chat_client)·
        메시지 목록·닉네임/상태/입력 StringVar 는 앱에 하나만 있어
        어느 창에서 보내든 양쪽에 똑같이 보인다. 연결도 하나만 만든다.
        기본은 꺼짐이라 연결 버튼을 눌러야 ntfy.sh 토픽을 구독한다.
        네트워크 작업은 chat.ChatClient 백그라운드 스레드가 하고,
        이 화면은 큐(_poll_chat)만 비우므로 창이 멈추지 않는다.
        """
        view: dict = {"detached": detached}
        wrap = tk.Frame(parent, bg=self.c["panel"], highlightthickness=1,
                        highlightbackground=self.c["border"])
        if detached:
            wrap.pack(fill="both", expand=True, padx=10, pady=10)
        else:
            wrap.grid(row=6, column=0, sticky="nsew", padx=10, pady=2)
        wrap.rowconfigure(1, weight=1)
        wrap.columnconfigure(0, weight=1)
        view["wrap"] = wrap

        # 닉네임·상태·입력값은 화면끼리 같은 변수를 쓴다(한쪽에서 치면
        # 다른 쪽에도 그대로 보인다).
        if self.chat_nick_var is None:
            self.chat_nick_var = tk.StringVar(value=self.chat_nickname)
        if self.chat_status_var is None:
            self.chat_status_var = tk.StringVar(
                value="꺼져 있어 · 연결을 누르면 헬퍼 사용자끼리 대화할 수 있어")
        if self.chat_input_var is None:
            self.chat_input_var = tk.StringVar(value="")

        head = tk.Frame(wrap, bg=self.c["panel"])
        head.grid(row=0, column=0, sticky="ew", padx=8, pady=(6, 3))
        head.columnconfigure(2, weight=1)
        view["head"] = head
        title_label = tk.Label(
            head, text="💬 대화", bg=self.c["panel"], fg=self.c["accent"],
            font=(self.family, 10, "bold"), padx=4, pady=2)
        title_label.grid(row=0, column=0, sticky="w")
        view["title_label"] = title_label
        nick_label = tk.Label(head, text="닉네임", bg=self.c["panel"],
                              fg=self.c["dim"], font=(self.family, 9))
        nick_label.grid(row=0, column=1, sticky="w", padx=(8, 3))
        view["nick_label"] = nick_label
        nick_entry = tk.Entry(
            head, textvariable=self.chat_nick_var, width=10,
            bg=self.c["alt"], fg=self.c["text"],
            insertbackground=self.c["accent"], relief="flat", bd=0,
            highlightthickness=1, highlightbackground=self.c["border"],
            highlightcolor=self.c["accent"], font=(self.family, 9))
        nick_entry.grid(row=0, column=2, sticky="ew", padx=2)
        nick_entry.bind("<FocusOut>",
                        lambda e: self._save_chat_nickname())
        nick_entry.bind("<Return>",
                        lambda e: self._save_chat_nickname())
        view["nick_entry"] = nick_entry
        connect_btn = self._button(
            head, "🔌 연결", self.toggle_chat, font_size=9)
        connect_btn.grid(row=0, column=3, padx=(4, 2))
        view["connect_btn"] = connect_btn
        if detached:
            window_btn = self._button(
                head, "↩ 탭으로", self.close_chat_window, font_size=9)
        else:
            window_btn = self._button(
                head, "🪟 창 분리", self.open_chat_window, font_size=9)
        window_btn.grid(row=0, column=4, padx=(2, 2))
        view["window_btn"] = window_btn
        if detached:
            # 분리 창만 작은 미니 채팅 창으로 접을 수 있다(메인 탭은 해당 없음).
            # 같은 버튼이 미니 상태에서는 펼치기 버튼으로 바뀐다.
            mini_btn = self._button(
                head, "◻ 미니", self.toggle_chat_window_mini, font_size=9)
            mini_btn.grid(row=0, column=5, padx=(2, 2))
            view["mini_btn"] = mini_btn
        # 상태 줄 — 연결 상태·오류 문구만 남긴다.
        # 알림음 토글·종류·미리듣기는 ⚙ 옵션으로 옮겨 중복을 없앴다.
        status_row = tk.Frame(wrap, bg=self.c["panel"])
        status_row.grid(row=2, column=0, sticky="ew", padx=8, pady=(1, 1))
        status_row.columnconfigure(0, weight=1)
        view["status_row"] = status_row
        status_label = tk.Label(
            status_row, textvariable=self.chat_status_var,
            bg=self.c["panel"], fg=self.c["dim"],
            font=(self.family, 8), anchor="w", justify="left",
            wraplength=300)
        status_label.grid(row=0, column=0, sticky="ew", padx=2)
        view["status_label"] = status_label

        box = tk.Frame(wrap, bg=self.c["panel"], highlightthickness=1,
                       highlightbackground=self.c["border"])
        box.grid(row=1, column=0, sticky="nsew", padx=8, pady=2)
        view["box"] = box
        box.rowconfigure(0, weight=1)
        box.columnconfigure(0, weight=1)
        frame, text = self._make_text(box, height=13, font_size=9)
        frame.grid(row=0, column=0, sticky="nsew")
        view["text"] = text
        text.configure(state="disabled")

        bottom = tk.Frame(wrap, bg=self.c["panel"])
        bottom.grid(row=3, column=0, sticky="ew", padx=8, pady=(3, 8))
        bottom.columnconfigure(0, weight=1)
        view["bottom"] = bottom
        chat_input = tk.Entry(
            bottom, textvariable=self.chat_input_var,
            bg=self.c["alt"], fg=self.c["text"],
            insertbackground=self.c["accent"], relief="flat", bd=0,
            highlightthickness=1, highlightbackground=self.c["border"],
            highlightcolor=self.c["accent"], font=(self.family, 10))
        chat_input.grid(row=0, column=0, sticky="ew", padx=(0, 4))
        chat_input.bind("<Return>", lambda e, v=view: self.on_chat_send(v))
        view["input"] = chat_input
        send_btn = self._button(
            bottom, "보내기", lambda v=view: self.on_chat_send(v), font_size=9)
        send_btn.grid(row=0, column=1)
        view["send_btn"] = send_btn

        self._chat_views.append(view)
        if not detached:
            # 기존 이름 호환 — 메인 탭 위젯을 가리킨다.
            self.chat_nick_entry = nick_entry
            self.chat_connect_btn = connect_btn
            self.chat_detach_btn = window_btn
            self.chat_text = text
            self.chat_input = chat_input
            self.chat_send_btn = send_btn
        self._paint_chat_button()
        self._render_chat_messages()
        return view

    # --- 분리 창 -----------------------------------------------------------
    @staticmethod
    def _geometry_parts(geometry):
        """'420x560+30+40' → (420, 560, '+30+40'). 위치 없으면 ''."""
        match = re.match(r"^(\d+)x(\d+)((?:[+-]\d+){0,2})$",
                         str(geometry or "").strip())
        if not match:
            return None
        return int(match.group(1)), int(match.group(2)), match.group(3) or ""

    @classmethod
    def _chat_mini_geometry(cls, geometry=None) -> str:
        """저장된 위치만 살리고 크기는 미니 채팅 창 크기로 맞춘다.

        옛 버전의 300x44 막대나 130x130 아이콘 창 크기가 설정에 남아
        있어도 위치는 유지한 채, 메시지와 입력칸이 들어가는
        280x340 크기로 바꿔 연다.
        """
        parts = cls._geometry_parts(geometry)
        pos = parts[2] if parts else ""
        return f"{cls.CHAT_MINI_WIDTH}x{cls.CHAT_MINI_HEIGHT}{pos}"

    def _set_chat_mini_layout(self, view) -> None:
        """분리 창 화면을 미니/펼침 레이아웃으로 바꾼다.

        미니 상태에서도 같은 메시지 목록·입력칸·보내기·연결 버튼을
        그대로 쓴다. 좁은 폭에서 눌리는 닉네임 칸과 탭으로 버튼만
        숨기고 제목(배지)·연결·펼치기는 남긴다.
        """
        mini = self.chat_window_mini
        try:
            view["wrap"].pack(fill="both", expand=True,
                              padx=6 if mini else 10,
                              pady=6 if mini else 10)
        except Exception:
            pass
        try:
            view["head"].grid(row=0, column=0, sticky="ew",
                              padx=4 if mini else 8,
                              pady=(4, 2) if mini else (6, 3))
            view["box"].grid(row=1, column=0, sticky="nsew",
                             padx=4 if mini else 8, pady=2)
            view["status_row"].grid(row=2, column=0, sticky="ew",
                                    padx=4 if mini else 8, pady=(1, 1))
            view["bottom"].grid(row=3, column=0, sticky="ew",
                                padx=4 if mini else 8,
                                pady=(3, 4) if mini else (3, 8))
        except Exception:
            pass
        for key in ("nick_label", "nick_entry", "window_btn"):
            widget = view.get(key)
            if widget is None:
                continue
            try:
                if mini:
                    widget.grid_remove()
                else:
                    widget.grid()
            except Exception:
                pass
        mini_btn = view.get("mini_btn")
        if mini_btn is not None:
            try:
                mini_btn.configure(text="▣ 펼치기" if mini else "◻ 미니")
            except Exception:
                pass
        status_label = view.get("status_label")
        if status_label is not None:
            try:
                status_label.configure(wraplength=238 if mini else 300)
            except Exception:
                pass
        text = view.get("text")
        if text is not None:
            try:
                text.configure(padx=8 if mini else 14,
                               pady=6 if mini else 10)
            except Exception:
                pass

    def toggle_chat_window_mini(self) -> None:
        """분리 창을 작은 미니 채팅 창 ↔ 원래 크기로 접었다 펼친다.

        메인 창 미니 모드와 독립이라 서로 영향을 주지 않는다.
        미니 상태에서도 메시지가 보이므로, 접거나 펼치는 순간은
        대화를 보고 있는 것으로 안 읽은 배지를 지운다.
        """
        if getattr(self, "chat_window", None) is None:
            return
        self.chat_window_mini = not self.chat_window_mini
        self._apply_chat_window_mini()
        self._chat_detached_focused = True
        self._mark_chat_read()
        view = self._chat_detached_view
        if view is not None:
            try:
                view["input"].focus_set()
            except Exception:
                pass

    def _apply_chat_window_mini(self) -> None:
        """현재 미니/펼침 상태를 분리 창에 반영하고 설정에 저장한다."""
        window = getattr(self, "chat_window", None)
        view = self._chat_detached_view
        if window is None or view is None:
            return
        try:
            current = window.geometry()
        except Exception:
            current = ""
        parts = self._geometry_parts(current)
        pos = parts[2] if parts else ""
        if self.chat_window_mini:
            # 펼친 크기는 따로 기억해 둔다 — 미니 크기로 덮으면
            # 다시 펼칠 때 원래 크기를 잃는다. 미니 창 자체도
            # 280x340이라, 펼친 창 최소 크기 이상일 때만 저장한다.
            if parts and parts[0] >= 340 and parts[1] >= 420:
                self.settings["chat_window_geometry"] = current
            # 위치는 지금 창 자리 그대로 — 접었다고 창이 튀면 안 된다.
            geometry = self._chat_mini_geometry(current)
            self.settings["chat_window_mini_geometry"] = geometry
            self._set_chat_mini_layout(view)
            try:
                window.minsize(self.CHAT_MINI_WIDTH, self.CHAT_MINI_HEIGHT)
                window.maxsize(self.CHAT_MINI_WIDTH, self.CHAT_MINI_HEIGHT)
                window.resizable(False, False)
            except Exception:
                pass
            try:
                window.geometry(geometry)
            except Exception:
                pass
        else:
            # 창이 화면에 뜨기 전 geometry() 는 1x1 로 나올 수 있어
            # 그 값을 미니 위치로 저장하면 안 된다. 옛 막대/아이콘 창도
            # 위치만 살려 새 미니 크기로 저장한다.
            if (parts and 100 <= parts[0] <= 320
                    and 40 <= parts[1] <= 380):
                self.settings["chat_window_mini_geometry"] = (
                    self._chat_mini_geometry(current))
            full = self.settings.get("chat_window_geometry") or "420x560"
            full_parts = self._geometry_parts(full)
            if full_parts and full_parts[0] >= 340 and full_parts[1] >= 420:
                # 크기는 기억한 펼친 크기, 위치는 미니 창이 있던 자리.
                geometry = f"{full_parts[0]}x{full_parts[1]}{pos or full_parts[2]}"
            else:
                geometry = f"420x560{pos}"
            self.settings["chat_window_geometry"] = geometry
            self._set_chat_mini_layout(view)
            try:
                window.minsize(340, 420)
                window.maxsize(10000, 10000)
                window.resizable(True, True)
            except Exception:
                pass
            try:
                window.geometry(geometry)
            except Exception:
                pass
        self.settings["chat_window_mini"] = self.chat_window_mini
        _save_settings(self.settings)
        # 접힌 뒤에도 최근 메시지가 목록 아래쪽에 보이게 다시 그린다.
        self._render_chat_messages()
        self._paint_chat_badges()

    def open_chat_window(self):
        """채팅을 별도 창으로 연다. 이미 열려 있으면 그 창을 앞으로."""
        window = getattr(self, "chat_window", None)
        if window is not None:
            try:
                if window.winfo_exists():
                    window.lift()
                    try:
                        window.focus_force()
                    except Exception:
                        pass
                    self._chat_detached_focused = True
                    # 미니 상태에서도 메시지가 보이므로 읽은 것으로 지운다.
                    self._mark_chat_read()
                    view = self._chat_detached_view
                    if view is not None:
                        try:
                            view["input"].focus_set()
                        except Exception:
                            pass
                    return window
            except Exception:
                pass
            self.chat_window = None
            self._chat_detached_view = None
        try:
            window = tk.Toplevel(self.root)
        except Exception:
            return None
        self.chat_window = window
        try:
            window.title("💬 PoE2-Helper 대화")
        except Exception:
            pass
        try:
            window.configure(bg=self.c["bg"])
        except Exception:
            pass
        if self.chat_window_mini:
            geometry = self._chat_mini_geometry(
                self.settings.get("chat_window_mini_geometry"))
        else:
            geometry = self.settings.get("chat_window_geometry") or "420x560"
            parts = self._geometry_parts(geometry)
            if not parts or parts[0] < 340 or parts[1] < 420:
                pos = parts[2] if parts else ""
                geometry = f"420x560{pos}"
        try:
            window.geometry(str(geometry))
        except Exception:
            try:
                window.geometry(
                    self._chat_mini_geometry() if self.chat_window_mini
                    else "420x560")
            except Exception:
                pass
        try:
            if self.chat_window_mini:
                window.minsize(self.CHAT_MINI_WIDTH, self.CHAT_MINI_HEIGHT)
                window.maxsize(self.CHAT_MINI_WIDTH, self.CHAT_MINI_HEIGHT)
                window.resizable(False, False)
            else:
                window.minsize(340, 420)
                window.maxsize(10000, 10000)
                window.resizable(True, True)
        except Exception:
            pass
        # 메인 창과 같은 항상 위·투명도를 따라간다. transient 로 묶지는
        # 않는다 — 메인 창을 미니로 줄이거나 옮겨도 분리 창은 그대로 남아야 한다.
        try:
            window.attributes("-topmost", bool(self.topmost_var.get()))
        except Exception:
            pass
        try:
            window.attributes(
                "-alpha", max(0.35, int(self.opacity_var.get()) / 100.0))
        except Exception:
            pass
        view = self._build_chat_view(window, detached=True)
        self._chat_detached_view = view
        self._chat_mini_label = view.get("title_label")
        self.chat_win_mini_btn = view.get("mini_btn")
        self.chat_win_mini_label = view.get("title_label")
        self.chat_win_expand_btn = view.get("mini_btn")
        self.chat_win_nick_entry = view["nick_entry"]
        self.chat_win_connect_btn = view["connect_btn"]
        self.chat_win_text = view["text"]
        self.chat_win_input = view["input"]
        self.chat_win_send_btn = view["send_btn"]
        try:
            window.protocol("WM_DELETE_WINDOW", self.close_chat_window)
        except Exception:
            pass
        # 분리 창을 보고 있으면(포커스) 배지를 지우고, 다른 창(게임 등)으로
        # 포커스가 넘어가면 그때부터 온 메시지는 메인 배지로 알린다.
        try:
            window.bind("<FocusIn>", self._on_chat_window_focus_in)
            window.bind("<FocusOut>", self._on_chat_window_focus_out)
        except Exception:
            pass
        # 마지막 상태(미니/펼침)로 연다. 미니 상태에서도 메시지 목록과
        # 입력칸이 보이므로 바로 채팅할 수 있고 배지도 지운다.
        self._apply_chat_window_mini()
        try:
            window.lift()
            view["input"].focus_set()
        except Exception:
            pass
        self._chat_detached_focused = True
        self._paint_chat_button()
        self._mark_chat_read()
        return window

    def _save_chat_window_geometry(self) -> None:
        window = getattr(self, "chat_window", None)
        if window is None:
            return
        try:
            geometry = window.geometry()
        except Exception:
            return
        if geometry:
            # 미니 크기가 펼친 크기를 덮지 않게 따로 저장한다.
            key = ("chat_window_mini_geometry" if self.chat_window_mini
                   else "chat_window_geometry")
            self.settings[key] = (
                self._chat_mini_geometry(geometry)
                if self.chat_window_mini else geometry)
            self.settings["chat_window_mini"] = self.chat_window_mini
            _save_settings(self.settings)

    def close_chat_window(self) -> None:
        """분리 창을 닫고 메인 대화 탭으로 돌아온다(연결·메시지는 유지)."""
        window = getattr(self, "chat_window", None)
        if window is None:
            return
        self._save_chat_window_geometry()
        view = self._chat_detached_view
        self.chat_window = None
        self._chat_detached_view = None
        self._chat_detached_focused = False
        if view is not None:
            if view in self._chat_views:
                self._chat_views.remove(view)
            # 닫힌 창의 텍스트 위젯은 테마 변경 때 다시 칠하지 않는다.
            text = view.get("text")
            self._text_widgets = [
                (w, size) for (w, size) in self._text_widgets if w is not text]
        self._chat_mini_label = None
        for name in ("chat_win_nick_entry", "chat_win_connect_btn",
                     "chat_win_text",
                     "chat_win_input", "chat_win_send_btn",
                     "chat_win_mini_btn", "chat_win_mini_label",
                     "chat_win_expand_btn"):
            if hasattr(self, name):
                delattr(self, name)
        try:
            window.destroy()
        except Exception:
            pass
        self._paint_chat_button()
        self._render_chat_messages()
        # 미니 모드에서는 메인 창을 펼치지 않는다 — 미니인 채로 대화만
        # 닫는 게 목적이라, 펼치는 건 사용자가 ▣ 펼치기로 정한다.
        if not self.mini and not self._closing:
            self.set_view("chat")

    # --- 새 메시지 알림(배지·소리) ---------------------------------------
    def _chat_is_viewing(self) -> bool:
        """지금 대화를 보고 있는지 — 대화 탭이 보이거나 분리 창에 포커스."""
        if not self.mini and self.view_mode == "chat":
            return True
        # 분리 창은 미니 상태에서도 메시지가 보이므로, 포커스가 있으면
        # 펼친 상태와 똑같이 대화를 보고 있는 것이다.
        return (getattr(self, "chat_window", None) is not None
                and self._chat_detached_focused)

    def _mark_chat_read(self) -> None:
        """안 읽은 배지를 지운다(대화를 보기 시작했을 때)."""
        if self.chat_unread:
            self.chat_unread = 0
        self._paint_chat_badges()

    def _on_chat_window_focus_in(self, event=None) -> None:
        self._chat_detached_focused = True
        self._mark_chat_read()

    def _on_chat_window_focus_out(self, event=None) -> None:
        self._chat_detached_focused = False
        self._paint_chat_badges()

    def _chat_badge_text(self, base: str) -> str:
        if not self.chat_unread:
            return base
        count = "99+" if self.chat_unread > 99 else str(self.chat_unread)
        return f"{base} {count}"

    def _paint_chat_badges(self) -> None:
        """대화 탭 버튼과 미니 💬 버튼에 안 읽은 개수를 같이 표시한다.

        배지가 있으면 강조색(accent) 배경 + 창 배경색 글자 + 굵은 글씨로
        칠한다. 전 테마(흰색 포함)에서 대비가 읽을 만한 조합이다.
        분리 창이 열려 있어도 메인 창 배지는 이 함수 하나로 같이 움직인다.
        """
        unread = self.chat_unread > 0
        tab_btn = getattr(self, "view_buttons", {}).get("chat")
        if tab_btn is not None:
            try:
                if unread:
                    tab_btn.configure(
                        text=self._chat_badge_text("💬 대화"),
                        bg=self.c["accent"], fg=self.c["bg"],
                        highlightbackground=self.c["accent_light"],
                        activebackground=self.c["accent_light"],
                        activeforeground=self.c["bg"],
                        font=(self.family, 9, "bold"))
                elif self.view_mode == "chat":
                    tab_btn.configure(
                        text="💬 대화", bg=self.c["accent"], fg=self.c["bg"],
                        highlightbackground=self.c["accent_light"],
                        activebackground=self.c["accent"],
                        activeforeground=self.c["bg"],
                        font=(self.family, 9))
                else:
                    tab_btn.configure(
                        text="💬 대화", bg=self.c["alt"], fg=self.c["text"],
                        highlightbackground=self.c["alt"],
                        activebackground=self.c["accent"],
                        activeforeground=self.c["bg"],
                        font=(self.family, 9))
            except Exception:
                pass
        mini_btn = getattr(self, "mini_chat_btn", None)
        if mini_btn is not None:
            try:
                if unread:
                    mini_btn.configure(
                        text=self._chat_badge_text("💬"),
                        bg=self.c["accent"], fg=self.c["bg"],
                        highlightbackground=self.c["accent_light"],
                        activebackground=self.c["accent_light"],
                        activeforeground=self.c["bg"],
                        font=(self.family, 8, "bold"))
                elif getattr(self, "chat_window", None) is not None:
                    # 분리 창이 열려 있으면 금색으로 표시한다.
                    mini_btn.configure(
                        text="💬", bg=self.c["accent"], fg=self.c["bg"],
                        highlightbackground=self.c["accent_light"],
                        activebackground=self.c["accent_light"],
                        activeforeground=self.c["bg"],
                        font=(self.family, 8))
                else:
                    mini_btn.configure(
                        text="💬", bg=self.c["alt"], fg=self.c["text"],
                        highlightbackground=self.c["alt"],
                        activebackground=self.c["accent"],
                        activeforeground=self.c["bg"],
                        font=(self.family, 8))
            except Exception:
                pass
        # 분리 창 제목에도 같은 개수를 표시한다. 미니 상태에서도
        # 제목이 그대로 보이므로 배지를 놓치지 않는다.
        mini_label = getattr(self, "_chat_mini_label", None)
        if mini_label is not None:
            try:
                if unread:
                    mini_label.configure(
                        text=self._chat_badge_text("💬 대화"),
                        bg=self.c["accent"], fg=self.c["bg"])
                else:
                    mini_label.configure(
                        text="💬 대화", bg=self.c["panel"],
                        fg=self.c["accent"])
            except Exception:
                pass

    def toggle_chat_sound(self) -> None:
        """새 메시지 알림음 켜기/끄기 — 설정에 저장된다(기본 꺼짐)."""
        self.chat_sound_on = not self.chat_sound_on
        self.settings["chat_sound"] = self.chat_sound_on
        _save_settings(self.settings)
        self._paint_chat_button()
        message = (
            f"🔔 새 메시지 알림음 켰어 ({chat_sound_label(self.chat_sound_type)})"
            if self.chat_sound_on else "🔕 새 메시지 알림음 껐어")
        self._set_chat_status(message)
        self._set_status(message)

    def set_chat_sound_type(self, sound_id, *, preview=False) -> str:
        """알림음 종류를 바꾸고 설정에 저장한다. 옵션 드롭다운도 같이 갱신."""
        self.chat_sound_type = normalize_chat_sound(sound_id)
        self.settings["chat_sound_type"] = self.chat_sound_type
        _save_settings(self.settings)
        self._paint_chat_button()
        if preview:
            self.preview_chat_sound()
        return self.chat_sound_type

    def _on_options_sound_selected(self, label) -> None:
        """옵션 드롭다운에서 알림음을 고르면 바꾸고 바로 들려준다."""
        sound_id = {name: sid for sid, name in CHAT_SOUND_OPTIONS}.get(
            label, normalize_chat_sound(label))
        self.set_chat_sound_type(sound_id, preview=True)

    def preview_chat_sound(self) -> None:
        """지금 고른 알림음을 한 번 들려준다.

        소리 OFF 여도 미리듣기는 돼야 종류를 고를 수 있으므로
        토글과 무관하게 재생한다. 토글 자체는 바꾸지 않는다.
        """
        self._last_chat_sound_at = time.monotonic()
        _play_notification_sound(self.root, self.chat_sound_type)
        message = (
            f"♪ 알림음: {chat_sound_label(self.chat_sound_type)}"
            + ("" if self.chat_sound_on else " (소리 OFF — 미리듣기만)"))
        self._set_chat_status(message)
        self._set_status(message)

    def _play_chat_sound(self) -> None:
        """알림음이 켜져 있을 때만 윈도우 기본 알림음을 낸다.

        메시지가 한꺼번에 몰려 와도 소리가 겹치지 않게 최소 간격을 둔다.
        """
        if not self.chat_sound_on:
            return
        now = time.monotonic()
        if now - self._last_chat_sound_at < 0.8:
            return
        self._last_chat_sound_at = now
        _play_notification_sound(self.root, self.chat_sound_type)

    def _paint_chat_button(self) -> None:
        connected = self.chat_client is not None and self.chat_client.running
        for view in list(getattr(self, "_chat_views", [])):
            btn = view.get("connect_btn")
            if btn is not None:
                try:
                    if connected:
                        btn.configure(text="🔌 끊기", bg=self.c["accent"],
                                      fg=self.c["bg"],
                                      highlightbackground=self.c["accent_light"],
                                      activebackground=self.c["accent_light"],
                                      activeforeground=self.c["bg"])
                    else:
                        btn.configure(text="🔌 연결", bg=self.c["alt"],
                                      fg=self.c["text"],
                                      highlightbackground=self.c["alt"],
                                      activebackground=self.c["accent"],
                                      activeforeground=self.c["bg"])
                except Exception:
                    pass
        self._paint_chat_badges()
        # 알림음 버튼은 옵션 창에 있다 — 소리 상태가 바뀌면 같이 맞춘다.
        self._paint_options_buttons()

    def _save_chat_nickname(self) -> str:
        raw = ""
        var = getattr(self, "chat_nick_var", None)
        if var is not None:
            try:
                raw = var.get()
            except Exception:
                raw = ""
        self.chat_nickname = chat.sanitize_nickname(raw)
        if var is not None:
            try:
                var.set(self.chat_nickname)
            except Exception:
                pass
        self.settings["chat_nickname"] = self.chat_nickname
        _save_settings(self.settings)
        return self.chat_nickname

    def toggle_chat(self) -> None:
        if self.chat_client is not None and self.chat_client.running:
            self.chat_client.stop()
            self.chat_client = None
            self._set_chat_status("연결 끊었어")
            self._paint_chat_button()
            return
        self._save_chat_nickname()
        client = chat.ChatClient()
        self.chat_client = client
        # 연결 직후 불러오는 지난 30분 메시지는 새 메시지 알림으로 세지 않는다.
        self._chat_connected_at = time.time()
        client.start()
        self._set_chat_status("연결하는 중…")
        self._paint_chat_button()

    def _set_chat_status(self, text: str) -> None:
        var = getattr(self, "chat_status_var", None)
        if var is not None:
            try:
                var.set(text)
            except Exception:
                pass

    def on_chat_send(self, view=None) -> None:
        raw = ""
        try:
            raw = self.chat_input_var.get()
        except Exception:
            pass
        text = chat.sanitize_text(raw)
        if not text:
            self._set_chat_status("빈 메시지는 못 보내")
            return
        if len(str(raw).strip()) > chat.MAX_MESSAGE_LEN:
            self._set_chat_status(
                f"{chat.MAX_MESSAGE_LEN}자까지만 보낼 수 있어 · 줄여서 보내줘")
            return
        if self.chat_client is None or not self.chat_client.running:
            self._set_chat_status("먼저 연결 버튼을 눌러줘")
            return
        nickname = self._save_chat_nickname()
        try:
            msg = self.chat_client.send_async(nickname, text)
        except ValueError:
            self._set_chat_status("빈 메시지는 못 보내")
            return
        # 내 메시지는 바로 띄우고, 구독으로 되돌아온 같은 id 는 버린다.
        if msg.msg_id:
            self._chat_seen_ids.add(msg.msg_id)
        self._append_chat_message(msg)
        try:
            self.chat_input_var.set("")
        except Exception:
            pass
        entry = (view or {}).get("input") if isinstance(view, dict) else None
        if entry is None:
            entry = getattr(self, "chat_input", None)
        try:
            entry.focus_set()
        except Exception:
            pass

    def _append_chat_message(self, msg, render: bool = True) -> bool:
        if msg.msg_id and not msg.mine:
            if msg.msg_id in self._chat_seen_ids:
                return False
            self._chat_seen_ids.add(msg.msg_id)
        self._chat_messages.append(msg)
        self._chat_messages = chat.trim_messages(self._chat_messages)
        if render:
            self._render_chat_messages()
        # 알림: 내 메시지는 세지 않는다. 대화를 보고 있으면 읽은 것으로
        # 지우고, 안 보고 있으면 배지를 올리고(켜 뒀으면) 소리를 낸다.
        # 연결할 때 불러온 지난 메시지는 새 메시지가 아니라 세지 않는다.
        if msg.mine:
            self._mark_chat_read()
            return True
        is_history = bool(
            msg.time and self._chat_connected_at
            and msg.time < self._chat_connected_at - 2)
        if is_history:
            return True
        if self._chat_is_viewing():
            self._mark_chat_read()
            return True
        self.chat_unread += 1
        self._paint_chat_badges()
        self._play_chat_sound()
        return True

    def _render_chat_messages(self) -> None:
        for view in list(getattr(self, "_chat_views", [])):
            widget = view.get("text")
            if widget is None:
                continue
            try:
                widget.configure(state="normal")
                widget.delete("1.0", "end")
                for msg in self._chat_messages:
                    tag = "chat_mine" if msg.mine else "chat_other"
                    widget.insert("end", msg.format() + "\n", tag)
                widget.configure(state="disabled")
                widget.see("end")
            except Exception:
                pass

    def _poll_chat(self) -> None:
        """채팅 큐를 비워 화면에 반영한다. 연결 안 했으면 할 일이 없다."""
        if self._closing:
            return
        client = self.chat_client
        if client is not None:
            # 연결 직후 지난 메시지가 한꺼번에 오면, 메시지마다 전체
            # 목록(최대 200개 × 창 2개)을 다시 그리지 말고 한 번만 그린다.
            appended = False
            for kind, payload in client.drain():
                if kind == "message":
                    if self._append_chat_message(payload, render=False):
                        appended = True
                elif kind == "status":
                    self._set_chat_status(str(payload))
                    self._paint_chat_button()
                elif kind == "error":
                    self._set_chat_status(str(payload))
            if appended:
                self._render_chat_messages()
        try:
            delay = CHAT_POLL_MS if client is not None else CHAT_IDLE_POLL_MS
            self._chat_poll_job = self.root.after(delay, self._poll_chat)
        except Exception:
            self._chat_poll_job = None

    def _make_status(self, parent) -> None:
        self.status_var = tk.StringVar(value="자동 감지 대기 중 · 0.5초 간격")
        # 업데이트 실패 원인처럼 긴 메시지도 잘리지 않게 줄바꿈한다.
        self.status_label = tk.Label(
            parent, textvariable=self.status_var, bg=self.c["bg"],
            fg=self.c["dim"], font=(self.family, 8), anchor="w",
            justify="left", wraplength=408)
        self.status_label.grid(
            row=8, column=0, sticky="ew", padx=16, pady=(0, 8))

    # ------------------------------------------------------------------ 메뉴 탭 (빌드/아이템/둘 다)
    @property
    def guide_open(self) -> bool:
        """예전 이름 호환 — 빌드 화면이 보이는지."""
        return self.view_mode in ("build", "both")

    def _selector_frames(self):
        """접으면 사라지는 선택 칸들 — 직업 버튼·빌드 목록·액트 구간 버튼."""
        frames = []
        for name in ("class_box", "build_box", "stage_wrap"):
            frame = getattr(self, name, None)
            if frame is not None:
                frames.append(frame)
        return frames

    def _guide_frames(self):
        """지금 가이드 화면에 실제로 보이는 칸들(창 축소 높이 계산용).

        접힌 동안에는 선택 칸이 빠져 있어, 아이템 화면으로 갈 때
        숨은 칸 높이까지 창을 줄이지 않는다.
        """
        frames = []
        bar = getattr(self, "selector_bar", None)
        if bar is not None:
            frames.append(bar)
        if not self.selector_collapsed:
            frames.extend(self._selector_frames())
        content = getattr(self, "content_wrap", None)
        if content is not None:
            frames.append(content)
        return frames

    def set_view(self, mode: str) -> None:
        if mode not in VIEW_MODES or mode == self.view_mode:
            if mode in VIEW_MODES:
                self._paint_view_buttons()
                if mode == "chat" and not self.mini:
                    self._mark_chat_read()
            return
        was_item_only = self.view_mode == "item"
        self.view_mode = mode
        self._apply_view_state(resize=True, was_item_only=was_item_only)
        if mode == "chat" and not self.mini:
            self._mark_chat_read()
        labels = {"build": "📖 빌드 화면", "item": "🎯 아이템 화면 · Ctrl+C 감정",
                  "tree": "🌳 패시브 길잡이", "campaign": "✅ 캠페인 영구 보상",
                  "chat": "💬 대화 · 연결 버튼을 눌러야 시작해",
                  "both": "▦ 빌드+아이템 화면"}
        self._set_status(labels[mode])

    def toggle_guide(self) -> None:
        """예전 접기 버튼 호환 — 아이템만 ↔ 둘 다."""
        self.set_view("both" if self.view_mode == "item" else "item")

    def _apply_view_state(self, *, resize: bool = False,
                          was_item_only: bool = False) -> None:
        frames = self._guide_frames()
        if resize and not self.mini:
            self._resize_for_view(frames, was_item_only=was_item_only)
        show_guide = self.view_mode in ("build", "both")
        # 접기 바와 가이드는 빌드/둘 다 화면에서만, 선택 칸은 접히지
        # 않았을 때만 보인다. 접으면 가이드 행(6)이 빈 공간을 차지해
        # 내용이 위로 올라오고 더 많이 보인다.
        show_selector = show_guide and not self.selector_collapsed
        for frame in self._selector_frames():
            try:
                if show_selector:
                    frame.grid()
                else:
                    frame.grid_remove()
            except Exception:
                pass
        for name in ("selector_bar", "content_wrap"):
            frame = getattr(self, name, None)
            if frame is not None:
                try:
                    if show_guide:
                        frame.grid()
                    else:
                        frame.grid_remove()
                except Exception:
                    pass
        self._paint_selector_bar()
        for name, mode in (("tree_panel", "tree"), ("campaign_panel", "campaign"),
                           ("chat_panel", "chat")):
            panel = getattr(self, name, None)
            if panel is not None:
                try:
                    if self.view_mode == mode:
                        panel.grid()
                    else:
                        panel.grid_remove()
                except Exception:
                    pass
        if self.view_mode == "tree":
            self._draw_tree()
        show_item = self.eval_on and self.view_mode in ("item", "both")
        panel = getattr(self, "item_panel", None)
        if panel is not None:
            try:
                if show_item:
                    panel.grid()
                else:
                    panel.grid_remove()
            except Exception:
                pass
        try:
            self.full.rowconfigure(6, weight=2 if show_guide or self.view_mode in ("tree", "campaign", "chat") else 0)
            self.full.rowconfigure(7, weight=3 if show_item else 0)
        except Exception:
            pass
        self._paint_view_buttons()
        try:
            self.root.minsize(440, 360 if self.view_mode == "item" else 520)
        except Exception:
            pass

    def _paint_view_buttons(self) -> None:
        for key, btn in getattr(self, "view_buttons", {}).items():
            try:
                if key == self.view_mode:
                    btn.configure(bg=self.c["accent"], fg=self.c["bg"], highlightbackground=self.c["accent_light"])
                else:
                    btn.configure(bg=self.c["alt"], fg=self.c["text"], highlightbackground=self.c["alt"])
            except Exception:
                pass
        # 대화 탭 배지(안 읽은 개수)는 탭 색을 칠한 뒤에 덮어 표시한다.
        self._paint_chat_badges()

    def _resize_for_view(self, frames, *, was_item_only: bool) -> None:
        """아이템 화면으로 갈 때 창 높이를 줄이고, 돌아올 때 되돌린다."""
        try:
            geo = self.root.geometry()
            size, _, pos = geo.partition("+")
            width_s, _, height_s = size.partition("x")
            width, height = int(width_s), int(height_s)
        except Exception:
            return
        if self.view_mode == "item" and not was_item_only:
            guide_h = 0
            for frame in frames:
                try:
                    guide_h += int(frame.winfo_height())
                except Exception:
                    pass
            # 비정상 값(테스트 스텁 등)이면 창을 건드리지 않는다.
            if guide_h <= 0 or guide_h >= height - 300:
                self._guide_height = 0
                return
            # 가이드 높이만큼 다 줄이지 않는다 — 남는 공간은 감정 패널이
            # 차지해서, 아이템 화면에서 감정 칸이 오히려 커진다.
            shrink = int(guide_h * 0.6)
            new_height = max(360, height - shrink)
            self._guide_height = height - new_height
        elif was_item_only and self.view_mode != "item":
            if not self._guide_height:
                return
            new_height = height + self._guide_height
            self._guide_height = 0
        else:
            return
        suffix = f"+{pos}" if pos else ""
        try:
            self.root.geometry(f"{width}x{new_height}{suffix}")
        except Exception:
            pass

    # ------------------------------------------------------------------ 미니 모드
    def _build_mini_ui(self) -> None:
        self.mini_bar = tk.Frame(self.root, bg=self.c["panel"], highlightthickness=1,
                                 highlightbackground=self.c["border"])
        self.mini_bar.columnconfigure(1, weight=1)

        self.mini_icon = tk.Label(self.mini_bar, text=data.class_icon(self.class_id), bg=self.c["panel"],
                                  fg=self.c["accent"], font=(self.family, 12, "bold"))
        self.mini_icon.grid(row=0, column=0, padx=(10, 6), pady=6)

        self.mini_label = tk.Label(self.mini_bar, text="", bg=self.c["panel"], fg=self.c["text"],
                                   font=(self.family, 9, "bold"), anchor="w")
        self.mini_label.grid(row=0, column=1, sticky="ew")

        self.mini_verdict = tk.Label(self.mini_bar, text="", bg=self.c["panel"], fg=self.c["good"],
                                     font=(self.family, 9, "bold"))
        self.mini_verdict.grid(row=0, column=2, padx=6)

        self.mini_eval_btn = self._button(self.mini_bar, "🔍 감별 ON", self.toggle_eval,
                                          font_size=8)
        self.mini_eval_btn.grid(row=0, column=3, padx=(2, 2), pady=4)

        # 미니 모드에서도 대화를 별도 창으로 열 수 있게 💬 버튼을 둔다.
        # 분리 창은 메인 창을 미니로 줄여도 그대로 남는다.
        self.mini_chat_btn = self._button(self.mini_bar, "💬", self.open_chat_window,
                                          font_size=8)
        self.mini_chat_btn.grid(row=0, column=4, padx=(2, 2), pady=4)

        self.mini_options_btn = self._button(
            self.mini_bar, "⚙", self.open_options_window, font_size=8)
        self.mini_options_btn.grid(row=0, column=5, padx=(2, 2), pady=4)

        expand = self._button(self.mini_bar, "▣ 펼치기", self.toggle_mini, font_size=8)
        expand.grid(row=0, column=6, padx=(2, 8), pady=4)
        self._paint_chat_button()

    def _update_mini_label(self) -> None:
        text = present.mini_text(self.build_id, self.stage_key, None)
        self.mini_label.configure(text=text)
        try:
            self.mini_icon.configure(text=data.class_icon(self.class_id))
        except Exception:
            pass
        if self.last_eval is not None:
            # 미니 모드도 화면과 같은 최종 판정 하나만 보여준다.
            final = present.final_verdict(
                self.last_eval, self._comparison_for(self.last_eval.item))
            colors = {"확정": self.c["good"], "임시": self.c["mid"], "버림": self.c["bad"]}
            self.mini_verdict.configure(text=final.short,
                                        fg=colors.get(final.level, self.c["text"]))
        else:
            self.mini_verdict.configure(text="")
        # 분리 까망이 창 판정도 같은 최종 판정으로 맞춘다.
        self._refresh_kkamang_verdict()

    def toggle_mini(self) -> None:
        if not self.mini:
            self._full_geometry = self.root.geometry()
            self.full.pack_forget()
            self.mini_bar.pack(fill="both", expand=True)
            self.root.minsize(360, 44)
            self.root.geometry("520x52")
            self.mini = True
        else:
            self.mini_bar.pack_forget()
            self.full.pack(fill="both", expand=True)
            self.root.minsize(440, 360 if self.view_mode == "item" else 520)
            self.root.geometry(self._full_geometry or "500x900")
            self.mini = False
        self._update_mini_label()
        # 펼쳤을 때 대화 탭이 보이면 읽은 것으로, 미니로 줄이면 배지를
        # 미니 💬 버튼에도 그대로 보여준다.
        if not self.mini and self.view_mode == "chat":
            self._mark_chat_read()
        else:
            self._paint_chat_badges()

    # ------------------------------------------------------------------ 상태/설정
    def _apply_topmost(self, *_args) -> None:
        on = bool(self.topmost_var.get())
        # 메인 창과 분리 대화·옵션 창이 같이 따라간다.
        # 까망이 분리 창은 설정과 상관없이 항상 위에 떠 있는다.
        for window in (self.root, getattr(self, "chat_window", None),
                       getattr(self, "options_window", None)):
            if window is None:
                continue
            try:
                window.attributes("-topmost", on)
            except Exception:
                pass

    def _on_topmost_toggle(self) -> None:
        """옵션의 항상 위 체크 — 즉시 반영하고 바로 저장한다."""
        self._apply_topmost()
        self.settings["topmost"] = bool(self.topmost_var.get())
        _save_settings(self.settings)
        self._set_status("📌 항상 위 켰어" if self.topmost_var.get()
                         else "📌 항상 위 껐어")

    def _apply_opacity(self, *_args) -> None:
        value = int(self.opacity_var.get())
        label = getattr(self, "opacity_label", None)
        if label is not None:
            try:
                label.configure(text=f"{value}%")
            except Exception:
                pass
        alpha = max(0.35, value / 100.0)
        for window in (self.root, getattr(self, "kkamang_window", None),
                       getattr(self, "chat_window", None),
                       getattr(self, "options_window", None)):
            if window is None:
                continue
            try:
                window.attributes("-alpha", alpha)
            except Exception:
                pass

    def _on_opacity_change(self, *_args) -> None:
        """옵션의 투명도 슬라이더 — 즉시 반영하고 바로 저장한다."""
        self._apply_opacity()
        self.settings["opacity"] = int(self.opacity_var.get())
        _save_settings(self.settings)

    def _set_status(self, message: str) -> None:
        self.status_var.set(message)

    def _on_auto_toggle(self) -> None:
        state = "켜짐" if self.auto_clip_var.get() else "꺼짐"
        self._set_status(f"자동 감지 {state} · 0.5초 간격")

    # ------------------------------------------------------------------ 감별 ON/OFF
    def toggle_eval(self, event=None) -> str:
        """버튼·F9 로 부르는 한 번에 켜기/끄기."""
        self.set_eval_enabled(not self.eval_on)
        return "break"

    def set_eval_enabled(self, on, *, announce: bool = True) -> None:
        self.eval_on = bool(on)
        self._apply_eval_state(announce=announce)

    def _apply_eval_state(self, *, announce: bool = True, sync_auto: bool = True) -> None:
        """eval_on 값에 맞춰 자동 감지·패널 표시·버튼 표시를 한 번에 맞춘다."""
        if self.eval_on:
            if sync_auto:
                self.auto_clip_var.set(True)
        else:
            self.auto_clip_var.set(False)
        self._apply_view_state()
        self._paint_eval_buttons()
        if announce:
            self._set_status(self._eval_status_text())

    def _paint_eval_buttons(self) -> None:
        """ON=금색(강조) / OFF=흐린 색으로 글자와 색을 함께 바꿔 준다."""
        main = getattr(self, "eval_toggle_btn", None)
        mini = getattr(self, "mini_eval_btn", None)
        main_text = EVAL_ON_TEXT if self.eval_on else EVAL_OFF_TEXT
        mini_text = "🔍 감별 ON" if self.eval_on else "🔍 감별 OFF"
        bg = self.c["accent"] if self.eval_on else self.c["alt"]
        fg = self.c["bg"] if self.eval_on else self.c["dim"]
        edge = self.c["accent_light"] if self.eval_on else self.c["border"]
        active = self.c["accent_light"] if self.eval_on else self.c["alt"]
        for btn, text in ((main, main_text), (mini, mini_text)):
            if btn is None:
                continue
            try:
                btn.configure(text=text, bg=bg, fg=fg, highlightbackground=edge,
                              activebackground=active)
            except Exception:
                pass

    def _hotkey_mode_text(self) -> str:
        if self.hotkey is not None and self.hotkey.registered:
            return "전역"
        return "창 안에서만"

    def _eval_status_text(self) -> str:
        if self.eval_on:
            return (f"감별 ON · Ctrl+C 자동 감지 · 0.5초 · "
                    f"F9 {self._hotkey_mode_text()}")
        return (f"감별 OFF · 패널 숨김(빌드 가이드만) · "
                f"F9 로 다시 켜기({self._hotkey_mode_text()})")

    # ------------------------------------------------------------------ 전역 F9
    def _setup_hotkey(self) -> None:
        """전역 F9 등록 + 창 안 <F9> 바인딩(둘 다 같은 토글)."""
        self.hotkey = hotkeys.GlobalHotkey()
        try:
            self.hotkey.register()
        except Exception as exc:               # 어떤 예외도 앱을 죽이지 않는다
            self.hotkey.error = f"단축키 초기화 실패: {exc}"
        try:
            self.root.bind("<F9>", self.on_f9_key)
        except Exception:
            pass
        self._update_hotkey_label()
        self._set_status(self._eval_status_text())
        self._schedule_hotkey_poll()

    def _update_hotkey_label(self) -> None:
        label = getattr(self, "hotkey_label", None)
        if label is None:
            return
        ready = self.hotkey is not None and self.hotkey.registered
        try:
            label.configure(text="⌨ F9 전역" if ready else "⌨ F9 창 안",
                            fg=self.c["accent_light"] if ready else self.c["warn"])
        except Exception:
            pass

    def _schedule_hotkey_poll(self) -> None:
        if self._closing:
            return
        try:
            self._hotkey_job = self.root.after(HOTKEY_POLL_MS, self._poll_hotkey)
        except Exception:
            self._hotkey_job = None

    def _poll_hotkey(self) -> None:
        """after() 로 도는 확인 — 워커 스레드가 쌓은 입력만 꺼낸다(위젯은 여기서만)."""
        if self._closing:
            return
        self._schedule_hotkey_poll()
        try:
            pressed = self.hotkey is not None and self.hotkey.poll()
        except Exception:
            pressed = False
        if pressed:
            self.on_f9_hotkey()

    def on_f9_hotkey(self) -> None:
        """전역 F9 가 눌렸을 때(워커 스레드 → UI 스레드)."""
        self.toggle_eval()

    def on_f9_key(self, event=None) -> str:
        """창 안 <F9> 바인딩. 전역 등록이 실패해도 이것으로 동작한다."""
        return self.toggle_eval(event)

    # ------------------------------------------------------------------ 렌더링
    def _render(self, widget: tk.Text, lines: List[Tuple[str, str]]) -> None:
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        for tag, text in lines:
            widget.insert("end", text + "\n", tag)
        widget.configure(state="disabled")

    def refresh_stage(self) -> None:
        lines = present.stage_lines(self.build_id, self.stage_key)
        self._render(self.content_text, lines)
        self.content_text.yview_moveto(0.0)
        for key, btn in self.stage_buttons.items():
            if key == self.stage_key:
                btn.configure(bg=self.c["accent"], fg=self.c["bg"], highlightbackground=self.c["accent_light"],
                              font=(self.family, 8, "bold"))
            else:
                btn.configure(bg=self.c["alt"], fg=self.c["text"], highlightbackground=self.c["alt"],
                              font=(self.family, 8))
        self._update_mini_label()
        build = data.get_build(self.build_id)
        self.root.title(f"{APP_TITLE} — {build['short']} · {data.stage_label(self.stage_key)}")
        self._paint_class_buttons()
        # 직업·빌드·액트가 바뀌면 접힌 상태의 한 줄 요약도 따라 바뀐다.
        self._paint_selector_bar()

    def select_stage(self, key: str) -> None:
        if key not in data.STAGE_KEYS:
            return
        self.stage_key = key
        self.refresh_stage()
        self._refresh_tree_list()
        self._set_status(f"{data.stage_label(key)} ({data.stage_range(key)}) 표시 중")

    def on_class_change(self) -> None:
        class_id = self.class_var.get()
        if class_id not in data.CLASS_IDS:
            return
        self.class_id = class_id
        builds = data.builds_for_class(class_id)
        if self.build_id not in [b["id"] for b in builds]:
            self.build_id = builds[0]["id"]
        self.build_var.set(self.build_id)
        self._render_build_options()
        self.refresh_stage()
        self._refresh_tree_list()
        if self.last_item_text:
            self.evaluate_text(self.last_item_text, auto=False)
        self._set_status(f"직업 변경 → {data.class_label(class_id)} · {data.get_build(self.build_id)['short']}")

    def on_build_change(self) -> None:
        self.build_id = self.build_var.get()
        self.class_id = data.build_class(self.build_id)
        self.class_var.set(self.class_id)
        self.refresh_stage()
        if self.last_item_text:
            self.evaluate_text(self.last_item_text, auto=False)
        self._set_status(f"빌드 변경 → {data.get_build(self.build_id)['short']}")

    def _render_item_hint(self) -> None:
        hint = present.empty_item_hint().split("\n")
        lines = [("h2", "🎯 아이템 감정")]
        lines += [("body", line) for line in hint]
        lines += [("gap", ""),
                  ("dim", f"📌 등록 장비: {compare.gear_summary(self.current_gear)}"),
                  ("dim", "한글·영문 Ctrl+C 텍스트 지원 · 마법봉·셉터·지팡이·집중구와 소환수·주문 속성도 읽습니다.")]
        self._render(self.item_text, lines)

    # ------------------------------------------------------------------ 현재 장비 등록/비교
    def _refresh_gear_label(self) -> None:
        if hasattr(self, "gear_label"):
            self.gear_label.configure(
                text=f"📌 등록 장비: {compare.gear_summary(self.current_gear)}")

    def _save_gear(self) -> None:
        self.settings["current_gear"] = self.current_gear
        _save_settings(self.settings)
        self._refresh_gear_label()
        self._refresh_gear_grid()

    # 게임 장비창과 비슷하게 배치한 등록 칸.
    # (키, 이름, 행, 열, 행합침, 열합침) — 무기/보조는 세트 탭에 따라
    # weapon1/offhand1 또는 weapon2/offhand2 로 바뀐다.
    GEAR_GRID_SLOTS = (
        ("weapon", "무기", 0, 0, 3, 1),
        ("helmet", "투구", 0, 2, 1, 1),
        ("offhand", "보조 장비", 0, 4, 3, 1),
        ("amulet", "목걸이", 1, 3, 1, 1),
        ("ring1", "반지 1", 2, 1, 1, 1),
        ("body", "갑옷", 1, 2, 2, 1),
        ("ring2", "반지 2", 2, 3, 1, 1),
        ("gloves", "장갑", 3, 0, 1, 2),
        ("belt", "벨트", 3, 2, 1, 1),
        ("boots", "신발", 3, 3, 1, 2),
        ("flask1", "생명 플라스크", 4, 0, 1, 1),
        ("flask2", "마나 플라스크", 4, 4, 1, 1),
    )

    def _make_gear_grid(self, wrap) -> None:
        """장비 등록 칸 — 켜고 끌 수 있고, 칸을 누르면 그 칸에만 등록한다.
        분리 버튼으로 별도 작은 창으로 떼어낼 수도 있다."""
        panel = tk.Frame(wrap, bg=self.c["panel"], highlightthickness=1,
                         highlightbackground=self.c["border"])
        panel.grid(row=2, column=0, sticky="ew", pady=(0, 3))
        panel.columnconfigure(0, weight=1)
        self.gear_grid_panel = panel
        self.gear_weapon_set = 1
        self.gear_window = None
        self._build_gear_grid(panel, detached=False)
        self._gear_inline_buttons = self.gear_grid_buttons
        self._gear_inline_set_buttons = self.gear_set_buttons
        self._apply_gear_grid_visibility()
        self._refresh_gear_grid()

    def _build_gear_grid(self, panel, detached: bool) -> None:
        # 무기 세트 1/2 탭 — 게임 장비창 위쪽 세트 전환과 같은 자리.
        tabs = tk.Frame(panel, bg=self.c["panel"])
        tabs.grid(row=0, column=0, columnspan=5, sticky="ew", padx=4, pady=(2, 1))
        self.gear_set_buttons = {}
        for set_no in (1, 2):
            btn = self._button(tabs, f"무기 세트 {set_no}",
                               lambda n=set_no: self.on_gear_weapon_set(n),
                               font_size=8, pad=2)
            btn.pack(side="left", padx=2)
            self.gear_set_buttons[set_no] = btn
        tk.Label(tabs, text="칸을 누르면 그 칸에만 등록돼",
                 bg=self.c["panel"], fg=self.c["soft"],
                 font=(self.family, 8)).pack(side="left", padx=6)
        detach = self._button(
            tabs, "🪟 붙이기" if detached else "🪟 분리",
            self.close_gear_window if detached else self.open_gear_window,
            font_size=8, pad=2)
        detach.pack(side="right", padx=2)
        report = self._button(tabs, "📋 요약 복사", self.on_copy_gear_report,
                              font_size=8, pad=2)
        report.pack(side="right", padx=2)

        grid = tk.Frame(panel, bg=self.c["panel"])
        grid.grid(row=1, column=0, columnspan=5, sticky="ew", padx=4, pady=(0, 2))
        for col, weight in enumerate((3, 2, 3, 2, 3)):
            grid.columnconfigure(col, weight=weight, uniform="gear")
        for row, minsize in enumerate((26, 26, 26, 26, 26)):
            grid.rowconfigure(row, minsize=minsize)
        self.gear_grid_buttons = {}
        for slot, label, row, col, rowspan, colspan in self.GEAR_GRID_SLOTS:
            btn = tk.Button(
                grid, text=label, font=(self.family, 7),
                bg=self.c["alt"], fg=self.c["text"],
                activebackground=self.c["accent"], activeforeground=self.c["bg"],
                relief="flat", bd=0, highlightthickness=1,
                highlightbackground=self.c["border"],
                highlightcolor=self.c["accent"],
                padx=0, pady=0, cursor="hand2", wraplength=78,
                command=lambda s=slot: self.on_gear_slot_click(s))
            btn.grid(row=row, column=col, rowspan=rowspan, columnspan=colspan,
                     sticky="nsew", padx=2, pady=2)
            self.gear_grid_buttons[slot] = btn
        # 부적 3칸 — 게임처럼 아래 가운데 한 줄로.
        charms = tk.Frame(grid, bg=self.c["panel"])
        charms.grid(row=4, column=1, columnspan=3, sticky="nsew", padx=2, pady=2)
        for i in range(3):
            charms.columnconfigure(i, weight=1, uniform="charm")
            key = f"charm{i + 1}"
            btn = tk.Button(
                charms, text=f"부적 {i + 1}", font=(self.family, 7),
                bg=self.c["alt"], fg=self.c["text"],
                activebackground=self.c["accent"], activeforeground=self.c["bg"],
                relief="flat", bd=0, highlightthickness=1,
                highlightbackground=self.c["border"],
                highlightcolor=self.c["accent"],
                padx=0, pady=0, cursor="hand2", wraplength=44,
                command=lambda k=key: self.on_gear_slot_click(k))
            btn.grid(row=0, column=i, sticky="nsew", padx=1)
            self.gear_grid_buttons[key] = btn

    def open_gear_window(self) -> None:
        """장비 칸을 별도 작은 창으로 분리한다. 메인 창에서는 접힌다."""
        if getattr(self, "gear_window", None) is not None:
            return
        window = tk.Toplevel(self.root)
        window.title("장비 칸")
        window.configure(bg=self.c["panel"])
        try:
            window.attributes("-topmost", bool(self.topmost_var.get()))
        except Exception:
            pass
        window.columnconfigure(0, weight=1)
        panel = tk.Frame(window, bg=self.c["panel"])
        panel.grid(row=0, column=0, sticky="nsew")
        panel.columnconfigure(0, weight=1)
        self.gear_window = window
        self._build_gear_grid(panel, detached=True)
        self._gear_grid_state = {}
        window.protocol("WM_DELETE_WINDOW", self.close_gear_window)
        self._apply_gear_grid_visibility()
        self._refresh_gear_grid()
        self._set_status("장비 칸을 분리했어. 창을 원하는 곳에 두고 써.")

    def close_gear_window(self) -> None:
        """분리 창을 닫고 장비 칸을 메인 창으로 되돌린다."""
        window = getattr(self, "gear_window", None)
        if window is None:
            return
        self.gear_window = None
        try:
            window.destroy()
        except Exception:
            pass
        self.gear_grid_buttons = self._gear_inline_buttons
        self.gear_set_buttons = self._gear_inline_set_buttons
        self._gear_grid_state = {}
        self._apply_gear_grid_visibility()
        self._refresh_gear_grid()

    def _gear_grid_key(self, slot: str) -> str:
        """화면 칸 → 실제 등록 키. 무기/보조는 지금 고른 세트를 따른다."""
        if slot in ("weapon", "offhand"):
            return f"{slot}{getattr(self, 'gear_weapon_set', 1)}"
        return slot

    def _apply_gear_grid_visibility(self) -> None:
        panel = getattr(self, "gear_grid_panel", None)
        if panel is not None:
            if self.gear_grid_on and getattr(self, "gear_window", None) is None:
                panel.grid()
            else:
                panel.grid_remove()
        btn = getattr(self, "gear_grid_toggle_btn", None)
        if btn is not None:
            btn.configure(text="🧩 장비 칸 끄기" if self.gear_grid_on
                          else "🧩 장비 칸 켜기")

    def on_toggle_gear_grid(self) -> None:
        if self.gear_grid_on and getattr(self, "gear_window", None) is not None:
            self.close_gear_window()
        self.gear_grid_on = not self.gear_grid_on
        self.settings["gear_grid_on"] = self.gear_grid_on
        _save_settings(self.settings)
        self._apply_gear_grid_visibility()
        self._set_status("장비 칸을 켰어. 칸을 누르면 그 칸에만 등록돼."
                         if self.gear_grid_on else "장비 칸을 껐어.")

    def on_toggle_gear_bulk(self) -> None:
        """일괄 등록 켜기/끄기. 켜면 복사할 때마다 맞는 칸에 자동 등록."""
        self.gear_bulk_on = not self.gear_bulk_on
        self.gear_bulk_counts = {}
        self.gear_bulk_total = 0
        btn = getattr(self, "gear_bulk_button", None)
        if btn is not None:
            btn.configure(text="📋 일괄 등록 중… (끄기)" if self.gear_bulk_on
                          else "📋 일괄 등록")
        if self.gear_bulk_on:
            self._set_status("일괄 등록 켰어. 게임에서 착용 장비를 하나씩 "
                             "Ctrl+C 해줘. 반지·부적은 복사한 순서대로 "
                             "1번 칸부터 들어가. 다 하면 버튼 다시 눌러서 꺼줘.")
        else:
            self._set_status("일괄 등록 껐어. 이제 Ctrl+C 하면 평소처럼 감정해.")

    def _bulk_register(self, text: str) -> bool:
        item = items.parse_item(text)
        key = compare.bulk_target_key(
            item, self.gear_bulk_counts,
            weapon_set=getattr(self, "gear_weapon_set", 1))
        if key is None:
            return False
        self.current_gear, key, item = compare.register_gear(
            self.current_gear, text, target_key=key)
        self._save_gear()
        self.gear_bulk_total += 1
        name = item.name or item.base
        self._set_status(f"📋 일괄 등록 {self.gear_bulk_total}개째 · "
                         f"{compare.gear_label(key, item)} ← {name}")
        return True

    def on_copy_gear_report(self) -> None:
        """등록 장비 전체 요약을 클립보드에 복사한다(AI에게 붙여넣기용)."""
        if not self.current_gear:
            self._set_status("등록된 장비가 없어. 먼저 일괄 등록으로 넣어줘.")
            return
        build = data.get_build(self.build_id)
        text = compare.gear_report(self.current_gear,
                                   build_name=build.get("name", ""))
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self._set_status("📋 장비 요약을 복사했어. AI 채팅에 붙여넣으면 "
                         "장비 전체를 한눈에 보고 답해줄 거야.")

    def on_gear_weapon_set(self, set_no: int) -> None:
        self.gear_weapon_set = set_no
        self._refresh_gear_grid()
        self._set_status(f"무기 세트 {set_no} 칸을 보고 있어. "
                         "무기·보조 장비를 누르면 이 세트에 등록돼.")

    def _refresh_gear_grid(self) -> None:
        if not getattr(self, "gear_grid_buttons", None):
            return
        for set_no, btn in getattr(self, "gear_set_buttons", {}).items():
            selected = set_no == getattr(self, "gear_weapon_set", 1)
            btn.configure(bg=self.c["accent"] if selected else self.c["alt"],
                          fg=self.c["bg"] if selected else self.c["text"])
        labels = {slot: label for slot, label, *_ in self.GEAR_GRID_SLOTS}
        # 바뀐 칸만 다시 그린다. 매번 전 칸을 파싱·재설정하면 렉이 걸린다.
        state_cache = getattr(self, "_gear_grid_state", None)
        if state_cache is None:
            state_cache = self._gear_grid_state = {}
        for slot, btn in self.gear_grid_buttons.items():
            key = self._gear_grid_key(slot)
            label = labels.get(slot) or compare.gear_label(key)
            if slot in ("weapon", "offhand"):
                label = f"{label} {self.gear_weapon_set}"
            text = self.current_gear.get(key)
            selected = key == self.gear_selected_key
            state = (key, label, text, selected, self.theme_id)
            if state_cache.get(slot) == state:
                continue
            state_cache[slot] = state
            if text:
                item = items.parse_item(text)
                name = item.name or item.base or "등록됨"
                if len(name) > 9:
                    name = name[:8] + "…"
                btn.configure(text=f"{label} {name}", fg=self.c["text"],
                              bg=self.c["alt"],
                              highlightbackground=self.c["accent"],
                              highlightthickness=2 if selected else 1)
            else:
                btn.configure(text=label if slot.startswith("charm") else f"{label} 빈 칸", fg=self.c["soft"],
                              bg=self.c["panel"],
                              highlightbackground=(self.c["accent"] if selected
                                                   else self.c["border"]),
                              highlightthickness=2 if selected else 1)

    def on_gear_slot_click(self, slot: str) -> None:
        """장비 칸을 눌러 그 칸에만 등록한다. 종류가 다르면 등록하지 않는다."""
        key = self._gear_grid_key(slot)
        self.gear_selected_key = key
        self._refresh_gear_grid()
        label = compare.gear_label(key)
        text = self.last_item_text
        if not text:
            try:
                text = self.root.clipboard_get()
            except tk.TclError:
                text = ""
        if not text or not items.looks_like_item(text):
            self._set_status(f"{label} 칸이야. 게임에서 그 장비를 Ctrl+C 한 뒤 "
                             "이 칸을 다시 눌러줘.")
            return
        item = items.parse_item(text)
        if key not in compare.allowed_gear_keys(item):
            self._set_status(f"지금 복사한 건 {item.slot_label}라서 {label} 칸에 "
                             "못 넣어. 칸 종류를 맞춰줘.")
            return
        self._register_gear_text(text, key)

    def on_register_gear(self) -> None:
        """지금 감정한(또는 클립보드의) 아이템을 현재 착용 장비로 등록한다."""
        text = self.last_item_text
        if not text:
            try:
                text = self.root.clipboard_get()
            except tk.TclError:
                text = ""
        if not text or not items.looks_like_item(text):
            self._set_status("먼저 착용 장비를 게임에서 Ctrl+C 해줘. 그다음 이 버튼을 눌러.")
            return
        item = items.parse_item(text)
        if item.slot == "unknown":
            self._set_status("이건 장비 슬롯을 못 알아봤어. 착용 장비를 Ctrl+C 해줘.")
            return
        if len(compare.allowed_gear_keys(item)) > 1:
            # 반지·부적·플라스크·무기 세트는 Ctrl+C 텍스트에 칸 정보가 없어
            # 자동으로 나누면 등록할수록 자리가 바뀐다. 어느 칸에 넣을지
            # 사용자가 직접 고르게 하고, 고른 칸만 바꾼다.
            self._choose_gear_slot(text, item)
            return
        self._register_gear_text(text)

    def _choose_gear_slot(self, text, item) -> None:
        menu = tk.Menu(self.root, tearoff=0)
        self.gear_slot_menu = menu
        for key in compare.allowed_gear_keys(item):
            current_text = self.current_gear.get(key)
            if current_text:
                current = items.parse_item(current_text)
                label = (f"{compare.gear_label(key, current)}에 등록"
                         f" · 지금: {current.name or current.base}")
            else:
                label = f"{compare.gear_label(key, item)}에 등록 · 지금: 빈 칸"
            menu.add_command(
                label=label,
                command=lambda key=key: self._register_gear_text(text, key))
        button = getattr(self, "gear_register_button", self.root)
        try:
            x = button.winfo_rootx()
            y = button.winfo_rooty() + button.winfo_height()
        except Exception:
            x = y = 0
        menu.tk_popup(x, y)
        self._set_status("어느 칸에 등록할지 골라줘. 고른 칸만 바뀌고 나머지는 그대로야.")

    def _register_gear_text(self, text, target_key=None) -> None:
        self.current_gear, key, item = compare.register_gear(
            self.current_gear, text, target_key=target_key)
        self._save_gear()
        name = item.name or item.base
        self._kkamang_say(decor.KKAMANG_REGISTERED)
        self._set_status(f"📌 {compare.gear_label(key, item)} 등록 완료 · {name} "
                         "— 이제 새 아이템과 비교해줄게")
        if self.last_item_text:
            self.evaluate_text(self.last_item_text, auto=False)

    def on_clear_gear(self) -> None:
        self.current_gear = {}
        self._save_gear()
        self._set_status("등록 장비를 전부 지웠어.")
        if self.last_item_text:
            self.evaluate_text(self.last_item_text, auto=False)
        else:
            self._render_item_hint()

    def _comparison_for(self, item):
        return compare.find_comparison(self.current_gear, item)

    def _render_evaluation(self, extra_lines=None) -> None:
        if not self.last_eval:
            return
        lines = present.evaluation_lines(
            self.last_eval, comparison=self._comparison_for(self.last_eval.item))
        if extra_lines:
            lines += extra_lines
        self._render(self.item_text, lines)

    # ------------------------------------------------------------------ 아이템 감정
    def on_paste(self) -> None:
        try:
            text = self.root.clipboard_get()
        except tk.TclError:
            self._set_status("클립보드가 비어 있습니다. 게임에서 아이템을 Ctrl+C 로 복사하세요.")
            return
        if not text.strip():
            self._set_status("클립보드가 비어 있습니다.")
            return
        self._last_clip = text
        self.evaluate_text(text, auto=False)

    def on_sample(self) -> None:
        text = samples.SAMPLE_BY_BUILD.get(self.build_id, samples.DEFAULT_SAMPLE)
        self._last_clip = text
        self.evaluate_text(text, auto=False)

    def on_clear(self) -> None:
        self.last_eval = None
        self.last_item_text = ""
        self._render_item_hint()
        self._update_mini_label()
        self._kkamang_say(decor.KKAMANG_IDLE)
        self._set_status("감정 결과를 지웠습니다.")

    def evaluate_text(self, text: str, auto: bool = False) -> None:
        item = items.parse_item(text)
        if item.slot == "unknown" and not item.mods:
            self._set_status("아이템 텍스트를 인식하지 못했습니다. 아이템에 마우스를 올리고 Ctrl+C 하세요.")
            return
        ev = evaluator.evaluate(item, self.build_id)
        self.last_eval = ev
        self.last_item_text = text
        self._render_evaluation()
        self.item_text.yview_moveto(0.0)
        self._update_mini_label()
        mode = "자동" if auto else "수동"
        ilvl = item.item_level if item.item_level else "-"
        final = present.final_verdict(ev, self._comparison_for(item))
        self._kkamang_say(decor.pick_kkamang_line(final.level))
        self._set_status(f"{mode} 감정 · {final.label} · {item.slot_label} · "
                         f"{item.rarity_label} · ilvl {ilvl}")

    # ------------------------------------------------------------------ 워커 → UI 큐
    def _post_ui(self, fn) -> None:
        """워커 스레드에서 안전하게 UI 작업을 예약한다(큐에 넣기만)."""
        self._ui_queue.put(fn)

    def _poll_ui_queue(self) -> None:
        self._ui_poll_job = self.root.after(50, self._poll_ui_queue)
        self._drain_ui_queue()

    def _drain_ui_queue(self) -> None:
        while True:
            try:
                fn = self._ui_queue.get_nowait()
            except queue.Empty:
                return
            if not self._closing:
                fn()

    def on_price_check(self) -> None:
        if not self.last_eval:
            self._set_status("먼저 아이템을 Ctrl+C 로 감정해줘")
            return
        item = self.last_eval.item
        self._set_status("💰 거래소 시세 조회 중…")

        def work():
            try:
                lines, link = trade.price_check(item)
            except Exception:
                # 조회가 터져도 "조회 중"에 멈춰 있지 않게 실패를 알린다.
                self._post_ui(lambda: self._set_status(
                    "💰 시세 조회에 실패했어. 잠시 뒤 다시 눌러줘"))
                return
            self._post_ui(lambda: self._show_price(lines, link))

        threading.Thread(target=work, daemon=True).start()

    def _show_price(self, lines, link) -> None:
        if self.last_eval:
            self._render_evaluation(
                [("gap", "")] + [("body", line) for line in lines])
        self._trade_link = link
        self._set_status("💰 시세 조회 완료")

    # ------------------------------------------------------------------ 자동 업데이트
    def on_update_click(self) -> None:
        """새 버전이 확인됐으면 바로 받고, 아니면 지금 확인한다."""
        if self._update_busy:
            return
        if self._update_release is not None:
            self._apply_update()
        else:
            self._check_update(manual=True)

    def _check_update(self, manual: bool) -> None:
        if self._update_busy or self._closing:
            return
        self._update_busy = True
        if manual:
            self._set_status("🔄 업데이트 확인 중…")

        def work():
            result = updater.check_for_update()
            self._post_ui(lambda: self._on_update_checked(result, manual))

        threading.Thread(target=work, daemon=True).start()

    def _on_update_checked(self, result, manual: bool) -> None:
        self._update_busy = False
        if self._closing:
            return
        if result.status == "update" and result.release is not None:
            self._update_release = result.release
            try:
                self.update_btn.configure(
                    text=f"⬆ {result.release.tag} 업데이트",
                    bg=self.c["accent"], fg=self.c["bg"], highlightbackground=self.c["accent_light"])
            except Exception:
                pass
            self._set_status(
                f"⬆ 새 버전 {result.release.tag} 나왔어 — 위 업데이트 버튼 눌러줘")
        elif manual:
            # 시작할 때 확인한 결과는 최신/실패여도 조용히 넘어간다.
            self._set_status(result.message)

    def _apply_update(self) -> None:
        release = self._update_release
        if release is None or self._update_busy:
            return
        self._update_busy = True
        self._update_progress_pct = -1
        self._set_status(f"⬇ {release.tag} 다운로드 중…")
        try:
            self.update_btn.configure(text="⬇ 받는 중…")
        except Exception:
            pass

        def progress(received: int, total: int) -> None:
            if not total:
                return
            pct = min(100, received * 100 // total)
            if pct == self._update_progress_pct:
                return
            self._update_progress_pct = pct
            self._post_ui(lambda p=pct: self._set_status(
                f"⬇ {release.tag} 다운로드 중… {p}%"))

        def work():
            try:
                updater.apply_update(release, progress=progress)
            except updater.UpdateError as exc:
                message = str(exc)
                self._post_ui(lambda: self._on_update_failed(message))
                return
            except Exception:
                self._post_ui(lambda: self._on_update_failed(
                    "업데이트에 실패했어. 다시 눌러줘."))
                return
            # 새 버전이 이미 실행됐다 — 설정을 저장하고 이 앱은 종료한다.
            self._post_ui(self._restart_for_update)

        threading.Thread(target=work, daemon=True).start()

    def _on_update_failed(self, message: str) -> None:
        self._update_busy = False
        if self._closing:
            return
        if self._update_release is not None:
            try:
                self.update_btn.configure(
                    text=f"⬆ {self._update_release.tag} 업데이트")
            except Exception:
                pass
        self._set_status(message)

    def _restart_for_update(self) -> None:
        self._set_status("⬆ 업데이트 적용 중 — 잠시 뒤 새 버전으로 다시 켜져")
        # 창을 닫아도 프로세스가 안 죽으면 옛 버전이 계속 떠 있게 된다.
        # 설정 저장(on_close) 뒤에는 강제 종료 타이머로 확실히 끝낸다.
        try:
            timer = threading.Timer(2.0, lambda: os._exit(0))
            timer.daemon = True
            timer.start()
        except Exception:
            pass
        self.on_close()

    # ------------------------------------------------------------------ 클립보드 폴링
    def _poll_clipboard(self) -> None:
        self._poll_job = self.root.after(POLL_MS, self._poll_clipboard)
        if not self.gear_bulk_on and (not self.eval_on
                                      or not self.auto_clip_var.get()):
            return
        seq = _clipboard_sequence()
        if seq is not None and seq == self._last_clip_seq:
            return  # 안 바뀌었으면 내용 자체를 안 읽는다
        try:
            text = self.root.clipboard_get()
        except tk.TclError:
            return
        except Exception:
            return
        # 읽기에 성공한 뒤에만 변경 번호를 기억한다. 다른 앱이 클립보드를
        # 잡고 있어 읽기가 실패했는데 번호부터 저장하면, 다음 폴링에서
        # "안 바뀐 것"으로 보고 그 아이템을 영영 놓친다.
        if seq is not None:
            self._last_clip_seq = seq
        if not text or text == self._last_clip:
            return
        if len(text) > MAX_CLIP_TEXT:
            # 큰 표 복사 등 — 아이템이 아니다. 원문 전체를 들고 있지 않게
            # 길이만 기억하고 넘어간다(같은 길이의 다른 큰 복사도 무시).
            self._last_clip = f"\x00big:{len(text)}"
            return
        self._last_clip = text
        if items.looks_like_item(text):
            if self.gear_bulk_on and self._bulk_register(text):
                return
            self.evaluate_text(text, auto=True)

    # ------------------------------------------------------------------ 종료
    def on_close(self) -> None:
        self._closing = True
        # 정리 작업 동안 창이 멈춘 것처럼 보이지 않게 먼저 숨긴다.
        try:
            self.root.withdraw()
        except Exception:
            pass
        if self.chat_client is not None:
            self.chat_client.stop()
            self.chat_client = None
        # 분리 창 위치/크기를 저장하고 같이 닫는다(_closing 이라 탭 전환 없음).
        self.close_chat_window()
        self.close_kkamang_window()
        self.close_gear_window()
        self.close_options_window()
        for job in (self._poll_job, self._hotkey_job, self._chat_poll_job,
                    self._tree_draw_job, self._asc_draw_job,
                    self._ui_poll_job):
            try:
                if job is not None:
                    self.root.after_cancel(job)
            except Exception:
                pass
        self._poll_job = None
        self._hotkey_job = None
        self._chat_poll_job = None
        self._ui_poll_job = None
        try:
            if self.hotkey is not None:
                self.hotkey.close()          # UnregisterHotKey
        except Exception:
            pass
        geometry = self._full_geometry if self.mini else self.root.geometry()
        # 기존 설정을 통째로 덮지 않는다 — 등록 장비·캠페인·패시브 체크가 날아간다.
        self.settings.update({
            "class_id": self.class_id,
            "build_id": self.build_id,
            "stage_key": self.stage_key,
            "topmost": bool(self.topmost_var.get()),
            "opacity": int(self.opacity_var.get()),
            "auto_clip": bool(self.auto_clip_var.get()),
            "eval_on": bool(self.eval_on),
            "guide_open": bool(self.guide_open),
            "view_mode": self.view_mode,
            "geometry": geometry,
            "current_gear": self.current_gear,
            "theme": self.theme_id,
            "kkamang_on": bool(self.kkamang_on),
            "selector_collapsed": bool(self.selector_collapsed),
            "chat_nickname": self.chat_nickname,
        })
        _save_settings(self.settings)
        self.root.destroy()


def _crash_log_path() -> str:
    path = _settings_path()
    if not path:
        return ""
    return os.path.join(os.path.dirname(path), "crash.log")


def _write_crash_log(exc_type, exc, tb) -> None:
    """튕겼을 때 원인을 남긴다. 오류 창 없이 사라져도 기록이 남게."""
    try:
        path = _crash_log_path()
        if not path:
            return
        stamp = time.strftime("%Y-%m-%d %H:%M:%S")
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(f"\n[{stamp}] v{__version__}\n")
            fh.write("".join(traceback.format_exception(exc_type, exc, tb)))
    except Exception:
        pass


_crash_log_fh = None


def _install_crash_logging() -> None:
    """파이썬 예외뿐 아니라 스레드 예외·네이티브 충돌까지 crash.log 에 남긴다.

    창이 오류 창 없이 사라지는 경우(네이티브 충돌 등)는 콜백 예외
    기록만으로는 아무것도 안 남을 수 있어 faulthandler 까지 건다.
    """
    global _crash_log_fh
    sys.excepthook = _write_crash_log
    threading.excepthook = lambda args: _write_crash_log(
        args.exc_type, args.exc_value, args.exc_traceback)
    try:
        path = _crash_log_path()
        if path:
            _crash_log_fh = open(path, "a", encoding="utf-8")
            faulthandler.enable(file=_crash_log_fh)
    except Exception:
        pass


def run() -> None:
    _install_crash_logging()
    root = tk.Tk()
    # 클릭 처리 중 오류가 나도 창이 사라지지 않게 기록만 남기고 계속 돈다.
    root.report_callback_exception = _write_crash_log
    DuelistHelperApp(root)
    root.mainloop()
