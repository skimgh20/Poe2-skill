# -*- coding: utf-8 -*-
"""⚙ 옵션 창 테스트 — 흩어진 설정을 한곳에 모아 즉시 반영·저장."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from poe2_helper import decor  # noqa: E402
from ui_fixture import FakeTkUiTest  # noqa: E402


class OptionsWindowTest(FakeTkUiTest):
    def setUp(self):
        super().setUp()
        self.sound_calls = []
        self._orig_sound = self.ui._play_notification_sound
        self.ui._play_notification_sound = (
            lambda root=None, sound_id="default":
            self.sound_calls.append((root, sound_id)) or True)

    def tearDown(self):
        self.ui._play_notification_sound = self._orig_sound
        super().tearDown()

    def test_options_button_opens_single_window_with_all_controls(self):
        self.assertEqual(self.app.options_btn.options["text"], "⚙ 옵션")
        # 열기 전에는 테마/까망이/알림음 버튼이 메인 화면에 없다.
        self.assertEqual(self.app.theme_buttons, {})
        self.assertIsNone(self.app.kkamang_btn)
        self.assertIsNone(self.app.options_sound_btn)
        self.assertNotIn("sound_btn", self.app._chat_views[0])
        self.assertNotIn("sound_row", self.app._chat_views[0])

        window = self.app.open_options_window()
        self.assertIsNotNone(window)
        self.assertEqual(window.title(), "⚙ PoE2-Helper 옵션")
        # 다시 눌러도 중복으로 열리지 않는다.
        self.assertIs(self.app.open_options_window(), window)
        self.app.options_btn.invoke()
        self.assertIs(self.app.options_window, window)

        # 모을 것 전부: 테마·투명도·항상 위·까망이·알림음(종류/미리듣기/ON·OFF)
        self.assertEqual(set(self.app.theme_buttons), set(decor.THEME_IDS))
        self.assertIsNotNone(self.app.opacity_scale)
        self.assertIsNotNone(self.app.opacity_label)
        self.assertIsNotNone(self.app.options_topmost_check)
        self.assertIsNotNone(self.app.kkamang_btn)
        self.assertIsNotNone(self.app.options_sound_btn)
        self.assertIsNotNone(self.app.options_sound_menu)
        self.assertIsNotNone(self.app.options_sound_preview_btn)

    def test_mini_options_button_opens_window(self):
        self.app.toggle_mini()
        self.assertTrue(self.app.mini)
        self.app.mini_options_btn.invoke()
        self.assertIsNotNone(self.app.options_window)

    def test_theme_change_applies_immediately_and_saves(self):
        self.app.open_options_window()
        self.app.theme_buttons["white"].invoke()
        white = decor.theme_colors("white")
        self.assertEqual(self.app.theme_id, "white")
        self.assertEqual(self.app.full.options["bg"], white["bg"])
        self.assertEqual(self.app.options_window.options["bg"], white["bg"])
        self.assertEqual(self.app.theme_buttons["white"].options["bg"],
                         white["accent"])
        self.assertEqual(self.settings_file()["theme"], "white")

    def test_opacity_and_topmost_apply_to_all_windows_and_save(self):
        self.app.open_chat_window()
        window = self.app.open_options_window()
        self.app.opacity_scale.set(75)
        self.assertEqual(self.app.opacity_label.options["text"], "75%")
        self.assertEqual(self.settings_file()["opacity"], 75)
        self.assertAlmostEqual(window._attributes["-alpha"], 0.75)
        self.assertAlmostEqual(
            self.app.chat_window._attributes["-alpha"], 0.75)

        self.assertTrue(self.app.topmost_var.get())
        self.app.options_topmost_check.invoke()
        self.assertFalse(self.app.topmost_var.get())
        self.assertFalse(self.settings_file()["topmost"])
        self.assertFalse(window._attributes["-topmost"])
        self.assertFalse(self.app.chat_window._attributes["-topmost"])
        self.app.options_topmost_check.invoke()
        self.assertTrue(self.settings_file()["topmost"])
        self.assertTrue(window._attributes["-topmost"])

    def test_kkamang_and_sound_controls_apply_and_save(self):
        self.app.open_options_window()
        self.assertEqual(self.app.kkamang_btn.options["text"],
                         "⚫ 까망이 ON")
        self.app.kkamang_btn.invoke()
        self.assertFalse(self.app.kkamang_on)
        self.assertFalse(self.app.kkamang_strip.winfo_ismapped())
        self.assertFalse(self.settings_file()["kkamang_on"])
        self.app.kkamang_btn.invoke()
        self.assertTrue(self.app.kkamang_strip.winfo_ismapped())

        self.assertEqual(self.app.options_sound_btn.options["text"],
                         "🔕 소리 OFF")
        self.app.options_sound_btn.invoke()
        self.assertTrue(self.app.chat_sound_on)
        self.assertTrue(self.settings_file()["chat_sound"])
        self.app.options_sound_menu.select("팝")
        self.assertEqual(self.app.chat_sound_type, "pop")
        self.assertEqual(self.settings_file()["chat_sound_type"], "pop")
        self.assertEqual([c[1] for c in self.sound_calls], ["pop"])
        self.sound_calls.clear()
        self.app.options_sound_preview_btn.invoke()
        self.assertEqual([c[1] for c in self.sound_calls], ["pop"])

    def test_close_and_reopen_restores_values_and_geometry(self):
        window = self.app.open_options_window()
        self.app.theme_buttons["blue"].invoke()
        self.app.opacity_scale.set(80)
        self.app.options_sound_menu.select("팝")
        window.geometry("410x570+15+25")
        self.app.close_options_window()
        self.assertIsNone(self.app.options_window)
        self.assertEqual(self.app.theme_buttons, {})
        self.assertEqual(
            self.settings_file()["options_window_geometry"],
            "410x570+15+25")

        reopened = self.app.open_options_window()
        self.assertEqual(reopened.geometry(), "410x570+15+25")
        self.assertEqual(self.app.theme_id, "blue")
        self.assertEqual(self.app.opacity_label.options["text"], "80%")
        self.assertEqual(self.app.options_sound_var.get(), "팝")
        blue = decor.theme_colors("blue")
        self.assertEqual(self.app.theme_buttons["blue"].options["bg"],
                         blue["accent"])

    def test_options_visible_in_all_themes(self):
        self.app.open_options_window()
        for theme_id in decor.THEME_IDS:
            colors = decor.theme_colors(theme_id)
            # 본문/보조 글자가 옵션 창 배경 위에서 읽히는지
            self.assertGreaterEqual(
                decor.contrast_ratio(colors["text"], colors["bg"]), 4.5,
                theme_id)
            self.assertGreaterEqual(
                decor.contrast_ratio(colors["dim"], colors["bg"]), 4.5,
                theme_id)
            # 버튼 글자가 버튼 배경 위에서, 선택 표시가 강조색 위에서 읽히는지
            self.assertGreaterEqual(
                decor.contrast_ratio(colors["text"], colors["alt"]), 4.5,
                theme_id)
            self.assertGreaterEqual(
                decor.contrast_ratio(colors["bg"], colors["accent"]), 4.5,
                theme_id)
        # 흰색 테마로 바꿔도 옵션 위젯 색이 팔레트를 따라간다.
        self.app.set_theme("white")
        white = decor.theme_colors("white")
        self.assertEqual(self.app.options_window.options["bg"], white["bg"])
        self.assertEqual(self.app.options_topmost_check.options["bg"],
                         white["bg"])
        self.assertEqual(self.app.options_topmost_check.options["fg"],
                         white["text"])
        self.assertEqual(self.app.opacity_scale.options["bg"], white["bg"])
        self.assertEqual(self.app.opacity_scale.options["troughcolor"],
                         white["alt"])


if __name__ == "__main__":
    unittest.main()
