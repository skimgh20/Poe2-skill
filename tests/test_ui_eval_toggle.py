# -*- coding: utf-8 -*-
"""감별 ON/OFF 버튼 + F9 단축키 배선 테스트 (가짜 tkinter).

검사 범위:
  * 시작 상태(감별 ON) — 버튼 글자/색, 패널 표시, Ctrl+C 자동 감지
  * 한 번에 끄기/켜기 — 패널 접힘/복귀, 자동 감지 off/on, 버튼 글자·색
  * 미니 모드 버튼도 같은 상태를 따르고 동작하는지
  * 창 안 <F9> 바인딩, 전역 F9 감지(poll) 경로
  * 전역 등록 실패(비-Windows/다른 앱이 F9 점유) 시 안내 문구 + 창 안 단축키 폴백
  * OFF 상태가 설정 파일에 저장되고 다음 실행에 복원되는지
  * OFF 중에는 클립보드 500ms 폴링이 감정하지 않는지
"""

import unittest

import ui_fixture

GOLD = "#D4AF37"
BG_ALT = "#1E222B"
DIM = "#8B909A"


class EvalToggleTest(ui_fixture.FakeTkUiTest):
    # ---------------------------------------------------------------- 시작 상태
    def test_starts_enabled(self):
        self.assertTrue(self.app.eval_on)
        self.assertTrue(self.app.auto_clip_var.get())
        self.assertEqual(self.app.eval_toggle_btn.options["text"], "🔍 감별 ON (F9)")
        self.assertEqual(self.app.eval_toggle_btn.options["bg"], GOLD)
        self.assertTrue(self.app.item_panel.winfo_ismapped())
        self.assertIn("감별 ON", self.app.status_var.get())

    # ---------------------------------------------------------------- 끄기 / 켜기
    def test_toggle_off_hides_panel_and_disables_auto_clip(self):
        self.app.eval_toggle_btn.invoke()

        self.assertFalse(self.app.eval_on)
        self.assertFalse(self.app.auto_clip_var.get())          # Ctrl+C 자동 감지 꺼짐
        self.assertFalse(self.app.item_panel.winfo_ismapped())  # 감별 패널 접힘
        self.assertIn("감별 OFF", self.app.eval_toggle_btn.options["text"])
        self.assertEqual(self.app.eval_toggle_btn.options["bg"], BG_ALT)  # 흐린 색
        self.assertEqual(self.app.eval_toggle_btn.options["fg"], DIM)
        # 빌드 가이드는 그대로 보인다
        self.assertIn("액트", self.app.content_text.get())
        self.assertIn("감별 OFF", self.app.status_var.get())

    def test_toggle_back_on_restores_panel_and_auto_clip(self):
        self.app.toggle_eval()
        self.app.toggle_eval()

        self.assertTrue(self.app.eval_on)
        self.assertTrue(self.app.auto_clip_var.get())
        self.assertTrue(self.app.item_panel.winfo_ismapped())
        self.assertEqual(self.app.eval_toggle_btn.options["text"], "🔍 감별 ON (F9)")
        self.assertEqual(self.app.eval_toggle_btn.options["bg"], GOLD)

    def test_hidden_row_loses_weight(self):
        self.app.toggle_eval()
        self.assertEqual(self.app.full.rowcfg[7]["weight"], 0)   # 숨은 행 공간 정리
        self.app.toggle_eval()
        self.assertEqual(self.app.full.rowcfg[7]["weight"], 3)

    def test_off_state_keeps_last_verdict_but_stops_detection(self):
        self.app.on_sample()
        self.assertIsNotNone(self.app.last_eval)
        self.app.toggle_eval()
        self.root._clip = "아이템 희귀도: 희귀\n--------\n새 아이템"
        self.app._poll_clipboard()
        # OFF 동안에는 클립보드가 바뀌어도 새로 감정하지 않는다
        self.assertIn(self.app.last_eval.verdict, self.app.item_text.get())
        self.assertNotIn("새 아이템", self.app.item_text.get())

    # ---------------------------------------------------------------- 미니 모드
    def test_mini_button_follows_state_and_toggles(self):
        self.app.toggle_mini()
        self.assertIn("감별 ON", self.app.mini_eval_btn.options["text"])
        self.app.mini_eval_btn.invoke()
        self.assertFalse(self.app.eval_on)
        self.assertIn("감별 OFF", self.app.mini_eval_btn.options["text"])
        self.assertEqual(self.app.mini_eval_btn.options["bg"], BG_ALT)
        self.app.mini_eval_btn.invoke()
        self.assertTrue(self.app.eval_on)
        self.assertEqual(self.app.mini_eval_btn.options["bg"], GOLD)

    # ---------------------------------------------------------------- F9
    def test_f9_bound_in_window(self):
        self.assertIn("<F9>", self.root.bindings)
        self.root.event_generate("<F9>")
        self.assertFalse(self.app.eval_on)
        self.root.event_generate("<F9>")
        self.assertTrue(self.app.eval_on)

    def test_global_hotkey_press_toggles(self):
        # 워커 스레드가 큐에 넣는 입력을 UI 스레드(_poll_hotkey)가 꺼내 토글한다
        self.app.hotkey._presses.put(True)
        self.app._poll_hotkey()
        self.assertFalse(self.app.eval_on)
        self.app._poll_hotkey()          # 입력이 없으면 아무 일도 없다
        self.assertFalse(self.app.eval_on)

    def test_global_registration_failure_is_graceful(self):
        # 전역 등록 실패(비-Windows 또는 다른 앱이 F9 점유) — 그래도 앱은 정상 동작
        self.assertFalse(self.app.hotkey.registered)
        self.assertIn("F9", self.app.hotkey.error)
        self.app.open_options_window()
        self.assertEqual(self.app.hotkey_label.options["text"], "⌨ F9 창 안")
        self.assertIn("F9 창 안", self.app.status_var.get())
        # 등록이 안 돼도 창 안 F9 로 켜고 끌 수 있다
        self.root.event_generate("<F9>")
        self.assertFalse(self.app.eval_on)

    def test_global_hotkey_success_shows_ready_and_toggles(self):
        class OkApi:
            def __init__(self):
                self.unregistered = []

            def register(self, hotkey_id, vk):
                return True

            def poll(self, hotkey_id):
                return False

            def unregister(self, hotkey_id):
                self.unregistered.append(hotkey_id)

        api = OkApi()
        self.patch_hotkey(platform="win32", api_factory=lambda: api)
        root = ui_fixture.new_root()
        app = self.ui.DuelistHelperApp(root)
        try:
            self.assertTrue(app.hotkey.registered)
            app.open_options_window()
            self.assertEqual(app.hotkey_label.options["text"], "⌨ F9 전역")
            self.assertIn("F9 전역", app.status_var.get())
            # 전역 감지 → after() 폴링 경로로 토글
            app.hotkey._presses.put(True)
            app._poll_hotkey()
            self.assertFalse(app.eval_on)
        finally:
            app.on_close()
        self.assertEqual(api.unregistered, [app.hotkey.hotkey_id])   # 종료 시 해제

    def test_hotkey_poll_reschedules_and_stops_on_close(self):
        before = len(self.root._after)
        self.app._poll_hotkey()
        self.assertEqual(len(self.root._after), before + 1)
        self.app.on_close()
        count = len(self.root._after)
        self.app._poll_hotkey()          # 종료 뒤에는 다시 예약하지 않는다
        self.assertEqual(len(self.root._after), count)

    # ---------------------------------------------------------------- 설정 저장
    def test_off_state_saved_and_restored(self):
        self.app.set_eval_enabled(False)
        self.app.on_close()

        saved = self.settings_file()
        self.assertFalse(saved["eval_on"])
        self.assertFalse(saved["auto_clip"])

        root2 = ui_fixture.new_root()
        app2 = self.ui.DuelistHelperApp(root2)
        try:
            self.assertFalse(app2.eval_on)
            self.assertFalse(app2.auto_clip_var.get())
            self.assertFalse(app2.item_panel.winfo_ismapped())
            self.assertEqual(app2.eval_toggle_btn.options["text"], "🔍 감별 OFF (F9)")
            self.assertIn("액트", app2.content_text.get())   # 가이드는 보인다
        finally:
            app2.on_close()

    def test_on_state_saved_and_auto_clip_setting_kept(self):
        # 사용자가 자동 감지만 꺼 둔 경우(기존 설정 호환) — 감별은 켜진 채로 복원
        self.app.auto_clip_var.set(False)
        self.app.on_close()
        saved = self.settings_file()
        self.assertTrue(saved["eval_on"])
        self.assertFalse(saved["auto_clip"])

        root2 = ui_fixture.new_root()
        app2 = self.ui.DuelistHelperApp(root2)
        try:
            self.assertTrue(app2.eval_on)
            self.assertFalse(app2.auto_clip_var.get())
            self.assertTrue(app2.item_panel.winfo_ismapped())
        finally:
            app2.on_close()


if __name__ == "__main__":
    unittest.main()
