# -*- coding: utf-8 -*-
"""자동 업데이트 UI 배선 테스트 — 가짜 tkinter + 가짜 업데이터 결과."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import ui_fixture  # noqa: E402
from poe2_helper import updater  # noqa: E402


def make_release(tag="v9.9.9"):
    return updater.ReleaseInfo(
        tag=tag, version=tag.lstrip("v"),
        asset_url="https://github.com/skimgh20/Poe2-skill/releases/"
                  f"download/{tag}/PoE2-Helper.exe",
        asset_size=4)


class UpdateUiTest(ui_fixture.FakeTkUiTest):
    def test_button_shows_current_version(self):
        from poe2_helper import __version__
        self.assertIn(f"v{__version__}", self.app.update_btn.options["text"])

    def test_startup_check_is_scheduled_not_immediate(self):
        # 앱 생성만으로 네트워크를 타지 않는다 — after 예약만 걸린다.
        scheduled = [ms for ms, _fn in self.root._after]
        self.assertIn(1500, scheduled)

    def test_update_found_turns_button_gold(self):
        result = updater.UpdateCheck(
            "update", release=make_release(), message="새 버전")
        self.app._on_update_checked(result, manual=False)
        self.assertIn("v9.9.9", self.app.update_btn.options["text"])
        self.assertEqual(self.app.update_btn.options["bg"], self.ui.GOLD)
        self.assertIn("새 버전", self.app.status_var.get())

    def test_startup_latest_or_error_stays_quiet(self):
        before = self.app.status_var.get()
        for status in ("latest", "no_release", "error"):
            self.app._on_update_checked(
                updater.UpdateCheck(status, message="조용히"), manual=False)
            self.assertEqual(self.app.status_var.get(), before)

    def test_manual_check_reports_result(self):
        self.app._on_update_checked(
            updater.UpdateCheck("latest", message="최신 버전이야."), manual=True)
        self.assertEqual(self.app.status_var.get(), "최신 버전이야.")

    def test_click_with_release_applies_and_restarts(self):
        self.app._update_release = make_release()
        applied = []
        orig_apply = self.ui.updater.apply_update
        orig_close = self.app.on_close
        self.ui.updater.apply_update = (
            lambda release, progress=None: applied.append(release.tag))
        closed = []
        self.app.on_close = lambda: closed.append(True)
        # 스레드 대신 즉시 실행, after 콜백도 즉시 실행으로 바꾼다.
        orig_thread = self.ui.threading.Thread
        orig_after = self.root.after

        class ImmediateThread:
            def __init__(self, target=None, daemon=None):
                self._target = target

            def start(self):
                self._target()

        self.ui.threading.Thread = ImmediateThread
        self.root.after = lambda ms, fn=None, *a: fn() if fn else None
        try:
            self.app.on_update_click()
            self.app._drain_ui_queue()  # 워커 결과는 큐를 거쳐 UI 에서 실행
        finally:
            self.ui.threading.Thread = orig_thread
            self.root.after = orig_after
            self.ui.updater.apply_update = orig_apply
            self.app.on_close = orig_close
        self.assertEqual(applied, ["v9.9.9"])
        self.assertEqual(closed, [True])   # 교체 후 종료 → 새 버전 재시작

    def test_status_wraps_long_update_error(self):
        self.assertEqual(self.app.status_label.options["wraplength"], 408)
        self.assertEqual(self.app.status_label.options["justify"], "left")

    def test_apply_failure_keeps_app_open(self):
        self.app._update_release = make_release()

        def fail(release, progress=None):
            raise updater.UpdateError("다운로드에 실패했어.")

        orig_apply = self.ui.updater.apply_update
        orig_thread = self.ui.threading.Thread
        orig_after = self.root.after

        class ImmediateThread:
            def __init__(self, target=None, daemon=None):
                self._target = target

            def start(self):
                self._target()

        self.ui.updater.apply_update = fail
        self.ui.threading.Thread = ImmediateThread
        self.root.after = lambda ms, fn=None, *a: fn() if fn else None
        try:
            self.app.on_update_click()
            self.app._drain_ui_queue()  # 워커 결과는 큐를 거쳐 UI 에서 실행
        finally:
            self.ui.updater.apply_update = orig_apply
            self.ui.threading.Thread = orig_thread
            self.root.after = orig_after
        self.assertFalse(self.app._update_busy)
        self.assertIn("실패", self.app.status_var.get())
        self.assertIn("v9.9.9", self.app.update_btn.options["text"])

    def test_worker_result_goes_through_queue_not_root_after(self):
        # 워커 스레드가 root.after 를 직접 부르면 tkinter 가 멈추거나
        # 창이 사라질 수 있다 — 결과는 큐에 쌓이고 폴링에서만 실행돼야 한다.
        ran = []
        self.app._post_ui(lambda: ran.append(True))
        self.assertEqual(ran, [])
        self.app._drain_ui_queue()
        self.assertEqual(ran, [True])

    def test_price_check_failure_reports_instead_of_stuck(self):
        import types
        self.app.last_eval = types.SimpleNamespace(item=object())
        orig_price = self.ui.trade.price_check
        orig_thread = self.ui.threading.Thread

        def boom(item):
            raise RuntimeError("network down")

        class ImmediateThread:
            def __init__(self, target=None, daemon=None):
                self._target = target

            def start(self):
                self._target()

        self.ui.trade.price_check = boom
        self.ui.threading.Thread = ImmediateThread
        try:
            self.app.on_price_check()
            self.app._drain_ui_queue()
        finally:
            self.ui.trade.price_check = orig_price
            self.ui.threading.Thread = orig_thread
        self.assertIn("실패", self.app.status_var.get())


if __name__ == "__main__":
    unittest.main()
