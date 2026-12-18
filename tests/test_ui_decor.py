# -*- coding: utf-8 -*-
"""꾸미기 UI 테스트 — 테마 전환, 까망이 토글/말풍선, 설정 저장."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import fake_tk  # noqa: E402
from ui_fixture import FakeTkUiTest  # noqa: E402

from poe2_helper import decor  # noqa: E402


class KkamangUiTest(FakeTkUiTest):
    def setUp(self):
        super().setUp()
        self.app.open_options_window()

    def test_kkamang_on_by_default_and_toggle_hides_strip(self):
        self.assertTrue(self.app.kkamang_on)
        self.assertTrue(self.app.kkamang_strip.winfo_ismapped())
        self.assertEqual(self.app.kkamang_btn.options["text"], "⚫ 까망이 ON")

        self.app.toggle_kkamang()
        self.assertFalse(self.app.kkamang_on)
        self.assertFalse(self.app.kkamang_strip.winfo_ismapped())
        self.assertEqual(self.app.kkamang_btn.options["text"], "⚫ 까망이 OFF")
        # 토글 즉시 설정 파일에 저장된다.
        self.assertFalse(self.settings_file()["kkamang_on"])

        self.app.toggle_kkamang()
        self.assertTrue(self.app.kkamang_strip.winfo_ismapped())
        self.assertTrue(self.settings_file()["kkamang_on"])

    def test_bubble_speaks_verdict_line(self):
        self.assertEqual(self.app.kkamang_bubble.options["text"],
                         decor.KKAMANG_IDLE)
        self.app.on_sample()
        all_lines = {line for lines in decor.KKAMANG_LINES.values()
                     for line in lines}
        self.assertIn(self.app.kkamang_bubble.options["text"], all_lines)

    def test_bubble_silent_when_off(self):
        self.app.set_kkamang(False)
        before = self.app.kkamang_bubble.options["text"]
        self.app.on_sample()
        self.assertEqual(self.app.kkamang_bubble.options["text"], before)

    def test_clear_resets_bubble(self):
        self.app.on_sample()
        self.app.on_clear()
        self.assertEqual(self.app.kkamang_bubble.options["text"],
                         decor.KKAMANG_IDLE)


class ThemeUiTest(FakeTkUiTest):
    def setUp(self):
        super().setUp()
        self.app.open_options_window()

    def test_default_theme_is_dark(self):
        self.assertEqual(self.app.theme_id, "dark")
        self.assertEqual(self.app.full.options["bg"],
                         decor.theme_colors("dark")["bg"])

    def test_set_theme_repaints_and_saves(self):
        self.app.set_theme("purple")
        colors = decor.theme_colors("purple")
        self.assertEqual(self.app.theme_id, "purple")
        self.assertEqual(self.app.full.options["bg"], colors["bg"])
        self.assertEqual(self.app.eval_toggle_btn.options["bg"],
                         colors["accent"])
        # 선택된 테마 버튼이 강조색으로 칠해진다.
        self.assertEqual(self.app.theme_buttons["purple"].options["bg"],
                         colors["accent"])
        self.assertEqual(self.settings_file()["theme"], "purple")

    def test_set_theme_back_and_forth(self):
        self.app.set_theme("blue")
        self.app.set_theme("green")
        self.app.set_theme("dark")
        self.assertEqual(self.app.full.options["bg"],
                         decor.theme_colors("dark")["bg"])
        self.assertEqual(self.app.eval_toggle_btn.options["bg"],
                         decor.theme_colors("dark")["accent"])

    def test_theme_and_kkamang_survive_restart(self):
        self.write_settings({"theme": "blue", "kkamang_on": False})
        root2 = fake_tk.Tk()
        app2 = self.ui.DuelistHelperApp(root2)
        try:
            self.assertEqual(app2.theme_id, "blue")
            self.assertFalse(app2.kkamang_on)
            self.assertFalse(app2.kkamang_strip.winfo_ismapped())
            self.assertEqual(app2.full.options["bg"],
                             decor.theme_colors("blue")["bg"])
        finally:
            app2.on_close()

    def test_invalid_saved_theme_falls_back(self):
        self.write_settings({"theme": "무지개"})
        root2 = fake_tk.Tk()
        app2 = self.ui.DuelistHelperApp(root2)
        try:
            self.assertEqual(app2.theme_id, "dark")
        finally:
            app2.on_close()


class WhiteThemeUiTest(FakeTkUiTest):
    def setUp(self):
        super().setUp()
        self.app.open_options_window()

    def test_white_theme_button_exists(self):
        self.assertIn("white", self.app.theme_buttons)

    def test_set_white_theme_repaints_bubble_and_saves(self):
        self.app.set_theme("white")
        colors = decor.theme_colors("white")
        self.assertEqual(self.app.theme_id, "white")
        self.assertEqual(self.app.full.options["bg"], colors["bg"])
        self.assertEqual(self.app.theme_buttons["white"].options["bg"],
                         colors["accent"])
        # 말풍선은 검은 바탕에 흰 글자 — 흰 배경에서도 읽힌다.
        self.assertEqual(self.app.kkamang_bubble.options["bg"],
                         colors["text"])
        self.assertEqual(self.app.kkamang_bubble.options["fg"],
                         colors["bg"])
        self.assertEqual(self.settings_file()["theme"], "white")
        # 다시 어두운 테마로 돌아오면 말풍선도 밝은 바탕으로 복귀한다.
        self.app.set_theme("dark")
        dark = decor.theme_colors("dark")
        self.assertEqual(self.app.kkamang_bubble.options["bg"], dark["text"])
        self.assertEqual(self.app.kkamang_bubble.options["fg"], dark["bg"])

    def test_white_theme_survives_restart(self):
        self.write_settings({"theme": "white"})
        root2 = fake_tk.Tk()
        app2 = self.ui.DuelistHelperApp(root2)
        try:
            self.assertEqual(app2.theme_id, "white")
            self.assertEqual(app2.full.options["bg"],
                             decor.theme_colors("white")["bg"])
            self.assertEqual(app2.kkamang_bubble.options["bg"],
                             decor.theme_colors("white")["text"])
        finally:
            app2.on_close()
