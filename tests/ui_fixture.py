# -*- coding: utf-8 -*-
"""가짜 tkinter 로 poe2_helper.ui 를 불러오는 테스트 도우미.

샌드박스(리눅스)에는 Tk 가 없으므로 tests/fake_tk.py 스텁을 sys.modules 에 끼워
UI 를 실제로 생성·조작한다. 테스트마다 임시 APPDATA 를 써서 실제 사용자 설정
파일을 건드리지 않고, 테스트끼리 설정이 새지 않게 한다.
"""

import importlib
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import fake_tk  # noqa: E402  (tests/ 안의 스텁)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


class FakeTkUiTest(unittest.TestCase):
    """self.ui(모듈) · self.root(스텁 Tk) · self.app 을 준비해 주는 베이스."""

    @classmethod
    def setUpClass(cls):
        cls._base_appdata = os.environ.get("APPDATA")
        cls._saved_modules = {name: sys.modules.get(name)
                              for name in ("tkinter", "tkinter.font")}
        cls._saved_ui = sys.modules.get("poe2_helper.ui")
        mod, font_mod = fake_tk.build_module()
        sys.modules["tkinter"] = mod
        sys.modules["tkinter.font"] = font_mod
        sys.modules.pop("poe2_helper.ui", None)
        cls.ui = importlib.import_module("poe2_helper.ui")
        # 클립보드 내용은 가짜 Tk(root._clip)가 들고 있는데, Windows 변경
        # 번호(GetClipboardSequenceNumber)는 진짜 OS 클립보드 것이라 서로
        # 어긋난다. 앱 시작 폴링이 진짜 번호를 저장해 두면, 테스트가
        # _clip 만 바꿔도 "안 바뀐 것"으로 보고 읽기를 건너뛰어 Windows
        # CI 에서만 자동 감지 테스트가 깨진다. 가짜 환경에서는 번호 없음
        # (None → 내용 비교 폴백)으로 고정하고, 번호 경로는
        # test_perf_lag 가 명시적으로 목을 끼워 검사한다.
        cls._orig_clip_seq = cls.ui._clipboard_sequence
        cls.ui._clipboard_sequence = lambda: None

    @classmethod
    def tearDownClass(cls):
        cls.ui._clipboard_sequence = cls._orig_clip_seq
        if cls._base_appdata is None:
            os.environ.pop("APPDATA", None)
        else:
            os.environ["APPDATA"] = cls._base_appdata
        for name, saved in cls._saved_modules.items():
            if saved is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = saved
        sys.modules.pop("poe2_helper.ui", None)
        if cls._saved_ui is not None:
            sys.modules["poe2_helper.ui"] = cls._saved_ui

    def setUp(self):
        self.appdata = tempfile.mkdtemp(prefix="poe2helper-toggle-")
        os.environ["APPDATA"] = self.appdata
        # 전역 단축키는 호스트 OS 와 상관없이 결과가 같도록 스텁으로 고정한다.
        self._orig_hotkey_cls = self.ui.hotkeys.GlobalHotkey
        self.patch_hotkey()
        self.root = fake_tk.Tk()
        self.app = self.ui.DuelistHelperApp(self.root)

    def tearDown(self):
        try:
            self.app.on_close()
        except Exception:
            pass
        self.ui.hotkeys.GlobalHotkey = self._orig_hotkey_cls
        if self._base_appdata is None:
            os.environ.pop("APPDATA", None)
        else:
            os.environ["APPDATA"] = self._base_appdata
        shutil.rmtree(self.appdata, ignore_errors=True)

    # --- 도우미 -----------------------------------------------------------
    def patch_hotkey(self, platform="linux", api_factory=None):
        """앱이 만드는 GlobalHotkey 의 platform/api 를 바꿔 끼운다.

        기본값 linux → 전역 등록 실패 경로(비-Windows 와 같은 동작).
        platform="win32" + api_factory 로 등록 성공 경로도 검사할 수 있다.
        """
        orig = self._orig_hotkey_cls

        class _TestHotkey(orig):
            def __init__(self, *a, **kw):
                kw["platform"] = platform
                if api_factory is not None:
                    kw["api_factory"] = api_factory
                super().__init__(*a, **kw)

        self.ui.hotkeys.GlobalHotkey = _TestHotkey
        return _TestHotkey
    def settings_file(self):
        import json
        path = os.path.join(self.appdata, "PoE2Helper", "settings.json")
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)

    def write_settings(self, data):
        import json
        folder = os.path.join(self.appdata, "PoE2Helper")
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, "settings.json"), "w", encoding="utf-8") as fh:
            json.dump(data, fh)


def new_root():
    return fake_tk.Tk()
