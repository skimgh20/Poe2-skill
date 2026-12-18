# -*- coding: utf-8 -*-
"""전역 단축키(F9) — Windows 전용, 파이썬 표준 라이브러리만 사용.

왜 워커 스레드에서 등록하는가
------------------------------
``RegisterHotKey(NULL, ...)`` 는 **호출한 스레드의 메시지 큐**로 ``WM_HOTKEY`` 를
넣는다. tkinter 메인 루프도 같은 큐를 들여다보기 때문에 메인 스레드에서 등록하면
메시지가 Tk 쪽에서 먼저 소비되어 버릴 수 있다. 그래서 등록과 메시지 펌프
(``PeekMessageW``)를 전용 스레드에서 돌리고, 감지 결과만 ``queue.Queue`` 로 넘긴다.
UI 쪽은 ``after()`` 로 ``poll()`` 을 불러 큐를 비운다 — tkinter 위젯은 UI 스레드
밖에서 만지지 않는다.

실패해도 앱은 죽지 않는다
-------------------------
* Windows 가 아니면 ``register()`` 가 ``False`` 를 돌려주고 ``error`` 에 이유를 남긴다.
* 다른 프로그램이 이미 F9 를 쓰고 있어 ``RegisterHotKey`` 가 실패해도 마찬가지다.
  이때 UI 는 창 안쪽 ``<F9>`` 바인딩만으로 계속 동작한다.
"""

from __future__ import annotations

import queue
import sys
import threading

# --- Win32 상수 ------------------------------------------------------------
VK_F9 = 0x78          # 가상 키 코드: F9
WM_HOTKEY = 0x0312    # 등록한 전역 단축키가 눌렸을 때 오는 메시지
PM_REMOVE = 0x0001
MOD_NOREPEAT = 0x4000  # 키를 누르고 있을 때 반복 발생 방지(Windows 7+)
HOTKEY_ID = 0xB0E2     # 이 앱이 쓰는 RegisterHotKey id (임의 값)
POLL_SECONDS = 0.08    # 워커 스레드 메시지 확인 주기 (UI 확인도 100ms라 체감 차이 없음)
READY_TIMEOUT = 2.0    # 등록 결과를 기다리는 최대 시간


class WindowsHotkeyApi:
    """ctypes 로 user32 를 직접 부르는 얇은 어댑터(테스트에서 교체 가능)."""

    def __init__(self) -> None:
        import ctypes
        from ctypes import wintypes

        self._ctypes = ctypes
        self._wintypes = wintypes
        self._user32 = ctypes.windll.user32
        self._msg = wintypes.MSG()

    def register(self, hotkey_id: int, vk: int) -> bool:
        ok = self._user32.RegisterHotKey(None, int(hotkey_id), MOD_NOREPEAT, int(vk))
        return bool(ok)

    def poll(self, hotkey_id: int) -> bool:
        ctypes = self._ctypes
        hit = False
        # 스레드 메시지 큐에 쌓인 메시지를 모두 꺼내며 WM_HOTKEY 를 찾는다.
        while self._user32.PeekMessageW(ctypes.byref(self._msg), None, 0, 0, PM_REMOVE):
            msg = self._msg
            if msg.message == WM_HOTKEY and int(msg.wParam) == int(hotkey_id):
                hit = True
        return hit

    def unregister(self, hotkey_id: int) -> None:
        self._user32.UnregisterHotKey(None, int(hotkey_id))


def _default_api_factory() -> WindowsHotkeyApi:
    return WindowsHotkeyApi()


class GlobalHotkey:
    """전역 F9 단축키 등록/감지기.

    사용법::

        hk = GlobalHotkey()
        hk.register()                  # 실패해도 예외 없음(False + error)
        ...
        pressed = hk.poll()            # UI 스레드에서 after() 로 주기 호출
        ...
        hk.close()                     # 종료 시 UnregisterHotKey
    """

    def __init__(self, vk: int = VK_F9, hotkey_id: int = HOTKEY_ID,
                 api_factory=None, platform: str | None = None) -> None:
        self.vk = vk
        self.hotkey_id = hotkey_id
        self.platform = sys.platform if platform is None else platform
        self._api_factory = api_factory or _default_api_factory
        self._api = None
        self._thread: threading.Thread | None = None
        self._stop = threading.Event()
        self._ready = threading.Event()
        self._presses: "queue.Queue[bool]" = queue.Queue()
        self.registered = False
        self.error = ""

    # ------------------------------------------------------------------ 등록
    def register(self) -> bool:
        if self.platform != "win32":
            self.error = "Windows 전용입니다(창 안 F9 만 동작)"
            return False
        if self.registered:
            return True
        try:
            self._api = self._api_factory()
        except Exception as exc:  # pragma: no cover - Windows 밖/ctypes 이상
            self.error = f"ctypes 준비 실패: {exc}"
            return False

        self._stop.clear()
        self._ready.clear()
        self._thread = threading.Thread(target=self._pump, name="poe2-global-hotkey",
                                        daemon=True)
        self._thread.start()
        self._ready.wait(READY_TIMEOUT)
        if not self.registered and not self.error:
            self.error = "전역 단축키 등록 실패(다른 앱이 F9 사용 중)"
        return self.registered

    def _pump(self) -> None:
        """워커 스레드: 등록 → 메시지 확인 → 해제."""
        api = self._api
        if api is None:
            self._ready.set()
            return
        try:
            ok = bool(api.register(self.hotkey_id, self.vk))
        except Exception as exc:
            self.error = f"RegisterHotKey 예외: {exc}"
            self._ready.set()
            return
        if not ok:
            self.error = self.error or "다른 앱이 F9 를 쓰고 있습니다"
            self._ready.set()
            return

        self.registered = True
        self.error = ""
        self._ready.set()
        try:
            while not self._stop.is_set():
                try:
                    if api.poll(self.hotkey_id):
                        self._presses.put(True)
                        continue
                except Exception as exc:  # 메시지 처리 중 오류는 기록만 하고 계속
                    self.error = f"메시지 처리 오류: {exc}"
                self._stop.wait(POLL_SECONDS)
        finally:
            try:
                api.unregister(self.hotkey_id)
            except Exception:
                pass
            self.registered = False

    # ------------------------------------------------------------------ 감지
    def poll(self) -> bool:
        """UI 스레드에서 호출. 쌓인 입력이 하나라도 있으면 True."""
        hit = False
        while True:
            try:
                self._presses.get_nowait()
            except queue.Empty:
                break
            hit = True
        return hit

    def close(self) -> None:
        """등록 해제(UnregisterHotKey) 후 워커 종료."""
        self._stop.set()
        thread = self._thread
        if thread is not None and thread.is_alive():
            thread.join(1.0)
        self._thread = None
        self.registered = False

    # 편의: 종료 경로에서 close/unregister 어느 이름으로 불러도 되게.
    unregister = close

    # ------------------------------------------------------------------ 표시
    def status_text(self) -> str:
        if self.registered:
            return "F9 전역 단축키"
        return f"F9 창 안에서만({self.error or '전역 미등록'})"
