# -*- coding: utf-8 -*-
"""전역 F9 단축키 모듈(poe2_helper/hotkey.py) 테스트.

실제 Windows API 대신 가짜 api 를 끼워서 검사한다:
  * 비-Windows → 조용히 실패(예외 없음, 이유 기록)
  * 등록 성공 → 워커 스레드가 감지한 입력을 poll() 이 꺼내 주는지
  * 등록 실패/예외 → 크래시 없이 False + 안내 문구
  * close() 시 UnregisterHotKey 호출
  * 표준 라이브러리만 사용(ctypes/queue/threading/sys)
"""

import ast
import ctypes
import os
import time
import types
import unittest

import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from poe2_helper import hotkey  # noqa: E402


class FakeApi:
    """RegisterHotKey/PeekMessageW/UnregisterHotKey 대역."""

    def __init__(self, ok=True, presses=0, register_exc=None, poll_exc=None):
        self.ok = ok
        self.presses = presses
        self.register_exc = register_exc
        self.poll_exc = poll_exc
        self.registered = []
        self.unregistered = []
        self.poll_calls = 0

    def register(self, hotkey_id, vk):
        if self.register_exc:
            raise self.register_exc
        self.registered.append((hotkey_id, vk))
        return self.ok

    def poll(self, hotkey_id):
        self.poll_calls += 1
        if self.poll_exc:
            raise self.poll_exc
        if self.presses > 0:
            self.presses -= 1
            return True
        return False

    def unregister(self, hotkey_id):
        self.unregistered.append(hotkey_id)


def make(api=None, platform="win32", factory=None):
    return hotkey.GlobalHotkey(platform=platform,
                               api_factory=factory or (lambda: api))


class HotkeyConstantsTest(unittest.TestCase):
    def test_win32_constants(self):
        self.assertEqual(hotkey.VK_F9, 0x78)
        self.assertEqual(hotkey.WM_HOTKEY, 0x0312)


class HotkeyOffWindowsTest(unittest.TestCase):
    def test_register_is_graceful_outside_windows(self):
        hk = make(platform="linux")
        self.assertFalse(hk.register())
        self.assertFalse(hk.registered)
        self.assertIn("Windows", hk.error)
        self.assertFalse(hk.poll())
        hk.close()                      # 예외 없이 끝나야 한다
        self.assertFalse(hk.registered)

    def test_status_text_mentions_window_only(self):
        hk = make(platform="darwin")
        hk.register()
        self.assertIn("창 안", hk.status_text())


class HotkeyWindowsTest(unittest.TestCase):
    def test_register_success_and_press_detected(self):
        api = FakeApi(ok=True, presses=1)
        hk = make(api)
        self.assertTrue(hk.register())
        self.assertTrue(hk.registered)
        self.assertEqual(hk.error, "")
        self.assertEqual(api.registered[0][1], hotkey.VK_F9)

        deadline = time.time() + 2.0
        hit = False
        while time.time() < deadline and not hit:
            hit = hk.poll()
            if not hit:
                time.sleep(0.01)
        self.assertTrue(hit, "워커 스레드가 감지한 F9 를 poll() 이 꺼내지 못했습니다")
        self.assertFalse(hk.poll())     # 큐를 비웠으니 더 이상 True 가 아니다
        self.assertIn("F9 전역", hk.status_text())

        hk.close()
        self.assertFalse(hk.registered)
        self.assertEqual(api.unregistered, [hotkey.HOTKEY_ID])   # UnregisterHotKey 호출

    def test_register_failure_reported(self):
        api = FakeApi(ok=False)
        hk = make(api)
        self.assertFalse(hk.register())
        self.assertFalse(hk.registered)
        self.assertIn("F9", hk.error)
        self.assertFalse(api.unregistered)   # 등록 실패면 해제 호출 없음
        hk.close()

    def test_register_exception_is_caught(self):
        api = FakeApi(register_exc=OSError("access denied"))
        hk = make(api)
        self.assertFalse(hk.register())
        self.assertFalse(hk.registered)
        self.assertIn("access denied", hk.error)
        hk.close()

    def test_api_factory_exception_is_caught(self):
        def boom():
            raise RuntimeError("ctypes 없음")
        hk = make(factory=boom)
        self.assertFalse(hk.register())
        self.assertIn("ctypes", hk.error)

    def test_poll_exception_does_not_crash(self):
        api = FakeApi(ok=True, poll_exc=OSError("메시지 오류"))
        hk = make(api)
        self.assertTrue(hk.register())
        deadline = time.time() + 2.0
        while time.time() < deadline and not hk.error:
            time.sleep(0.01)
        self.assertIn("메시지 처리 오류", hk.error)
        self.assertFalse(hk.poll())          # 입력은 없으니 False
        self.assertTrue(hk.registered)       # 오류 한 번으로 등록을 버리지는 않는다
        hk.close()
        self.assertEqual(api.unregistered, [hotkey.HOTKEY_ID])

    def test_register_again_returns_true(self):
        hk = make(FakeApi(ok=True))
        self.assertTrue(hk.register())
        self.assertTrue(hk.register())
        hk.close()

    def test_close_without_register_is_safe(self):
        hk = hotkey.GlobalHotkey(platform="win32")
        hk.close()
        self.assertFalse(hk.registered)


class WindowsHotkeyApiTest(unittest.TestCase):
    """ctypes 어댑터(진짜 Windows 경로)를 가짜 user32 로 검사한다."""

    def setUp(self):
        self.fake = FakeUser32()
        self._had_windll = hasattr(ctypes, "windll")
        self._saved = getattr(ctypes, "windll", None)
        ctypes.windll = types.SimpleNamespace(user32=self.fake)

    def tearDown(self):
        if self._had_windll:
            ctypes.windll = self._saved
        else:
            del ctypes.windll

    def test_register_uses_hotkey_constants(self):
        api = hotkey.WindowsHotkeyApi()
        self.assertTrue(api.register(hotkey.HOTKEY_ID, hotkey.VK_F9))
        kind, hwnd, hotkey_id, mods, vk = self.fake.calls[0]
        self.assertEqual(kind, "register")
        self.assertIsNone(hwnd)                      # hWnd = NULL (스레드 큐)
        self.assertEqual(hotkey_id, hotkey.HOTKEY_ID)
        self.assertEqual(mods, hotkey.MOD_NOREPEAT)
        self.assertEqual(vk, hotkey.VK_F9)

    def test_register_failure_returns_false(self):
        self.fake.register_ok = False
        self.assertFalse(hotkey.WindowsHotkeyApi().register(hotkey.HOTKEY_ID, hotkey.VK_F9))

    def test_poll_picks_only_our_wm_hotkey(self):
        self.fake.messages = [(hotkey.WM_HOTKEY, hotkey.HOTKEY_ID + 1),   # 다른 핫키
                              (0x0100, hotkey.HOTKEY_ID),               # 다른 메시지
                              (hotkey.WM_HOTKEY, hotkey.HOTKEY_ID)]     # 우리 F9
        api = hotkey.WindowsHotkeyApi()
        self.assertTrue(api.poll(hotkey.HOTKEY_ID))
        self.assertFalse(api.poll(hotkey.HOTKEY_ID))   # 큐를 다 비웠다

    def test_poll_without_messages(self):
        self.assertFalse(hotkey.WindowsHotkeyApi().poll(hotkey.HOTKEY_ID))

    def test_unregister_calls_user32(self):
        api = hotkey.WindowsHotkeyApi()
        api.unregister(hotkey.HOTKEY_ID)
        self.assertEqual(self.fake.calls[-1], ("unregister", None, hotkey.HOTKEY_ID))


class FakeUser32:
    """user32.dll 의 RegisterHotKey/PeekMessageW/UnregisterHotKey 대역."""

    def __init__(self):
        self.register_ok = True
        self.messages = []       # [(message, wParam), ...]
        self.calls = []

    def RegisterHotKey(self, hwnd, hotkey_id, mods, vk):
        self.calls.append(("register", hwnd, hotkey_id, mods, vk))
        return 1 if self.register_ok else 0

    def UnregisterHotKey(self, hwnd, hotkey_id):
        self.calls.append(("unregister", hwnd, hotkey_id))
        return 1

    def PeekMessageW(self, msg_ref, hwnd, msg_min, msg_max, flags):
        if not self.messages:
            return 0
        message, wparam = self.messages.pop(0)
        msg = msg_ref._obj          # ctypes.byref(MSG) 가 가리키는 구조체
        msg.message = message
        msg.wParam = wparam
        return 1


class HotkeySourceTest(unittest.TestCase):
    def test_module_imports_only_stdlib(self):
        path = os.path.join(ROOT, "poe2_helper", "hotkey.py")
        with open(path, "r", encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        allowed = {"ctypes", "queue", "sys", "threading", "time", "__future__"}
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self.assertIn(alias.name.split(".")[0], allowed)
            elif isinstance(node, ast.ImportFrom):
                if node.level:
                    continue
                self.assertIn((node.module or "").split(".")[0], allowed)

    def test_no_tkinter_dependency(self):
        path = os.path.join(ROOT, "poe2_helper", "hotkey.py")
        with open(path, "r", encoding="utf-8") as fh:
            self.assertNotIn("import tkinter", fh.read())


if __name__ == "__main__":
    unittest.main()
