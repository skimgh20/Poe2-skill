# -*- coding: utf-8 -*-
"""분리 대화창 미니 모드 테스트 — 막대로 접기/펼치기·배지·상태 저장."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from poe2_helper import chat, decor  # noqa: E402
from ui_fixture import FakeTkUiTest  # noqa: E402


class ChatWindowMiniTest(FakeTkUiTest):
    def test_mini_button_collapses_to_bar_and_expands_back(self):
        self.app.settings["chat_window_geometry"] = "430x570+11+22"
        window = self.app.open_chat_window()
        self.assertEqual(self.app.chat_win_mini_btn.options["text"], "◻ 미니")
        self.assertFalse(self.app.chat_win_mini_bar._mapped)

        self.app.chat_win_mini_btn.invoke()
        self.assertTrue(self.app.chat_window_mini)
        self.assertTrue(self.app.chat_win_mini_bar._mapped)
        self.assertFalse(self.app._chat_detached_view["wrap"]._mapped)
        self.assertEqual(self.app.chat_win_mini_label.options["text"], "💬 대화")
        self.assertEqual(
            self.app.chat_win_expand_btn.options["text"], "▣ 펼치기")
        # 막대 크기로 줄고 위치는 그대로다.
        self.assertEqual(window.geometry(), "300x44+11+22")

        self.app.chat_win_expand_btn.invoke()
        self.assertFalse(self.app.chat_window_mini)
        self.assertFalse(self.app.chat_win_mini_bar._mapped)
        self.assertTrue(self.app._chat_detached_view["wrap"]._mapped)
        # 원래 크기로 돌아온다.
        self.assertEqual(window.geometry(), "430x570+11+22")

    def test_unread_badge_on_mini_bar_cleared_on_expand(self):
        self.app.set_view("build")
        self.app.open_chat_window()
        self.app.toggle_chat_window_mini()
        # 미니 상태에선 포커스가 있어도 새 메시지가 배지로 쌓인다.
        self.app._on_chat_window_focus_in()
        self.app._append_chat_message(chat.ChatMessage("친구", "야", "m1"))
        self.app._append_chat_message(chat.ChatMessage("친구", "있어?", "m2"))
        self.assertEqual(self.app.chat_unread, 2)
        self.assertEqual(
            self.app.chat_win_mini_label.options["text"], "💬 대화 2")
        # 펼치면 배지가 지워진다.
        self.app.toggle_chat_window_mini()
        self.assertEqual(self.app.chat_unread, 0)
        self.assertEqual(
            self.app.chat_win_mini_label.options["text"], "💬 대화")

    def test_mini_state_and_position_saved_and_restored(self):
        window = self.app.open_chat_window()
        window.geometry("460x600+30+40")
        self.app.toggle_chat_window_mini()
        # 막대를 옮긴 뒤 닫아도 미니 상태·위치가 저장된다.
        window.geometry("300x44+90+100")
        self.app.close_chat_window()
        saved = self.settings_file()
        self.assertTrue(saved["chat_window_mini"])
        self.assertEqual(saved["chat_window_mini_geometry"], "300x44+90+100")
        # 펼친 크기는 미니 크기로 덮이지 않는다.
        self.assertEqual(saved["chat_window_geometry"], "460x600+30+40")

        window = self.app.open_chat_window()
        self.assertTrue(self.app.chat_window_mini)
        self.assertTrue(self.app.chat_win_mini_bar._mapped)
        self.assertEqual(window.geometry(), "300x44+90+100")
        # 펼치면 기억한 크기로, 위치는 막대가 있던 자리로.
        self.app.toggle_chat_window_mini()
        self.assertEqual(window.geometry(), "460x600+90+100")
        self.assertFalse(self.settings_file()["chat_window_mini"])

    def test_saved_mini_state_restored_on_new_app(self):
        self.write_settings({
            "chat_window_mini": True,
            "chat_window_geometry": "440x580+5+6",
            "chat_window_mini_geometry": "300x44+7+8",
        })
        app = self.ui.DuelistHelperApp(self.ui.tk.Tk())
        window = app.open_chat_window()
        self.assertTrue(app.chat_window_mini)
        self.assertEqual(window.geometry(), "300x44+7+8")
        app.on_close()

    def test_independent_from_main_mini_mode(self):
        self.app.open_chat_window()
        self.app.toggle_chat_window_mini()
        # 메인 창 미니를 켰다 꺼도 분리 창 미니 상태는 그대로다.
        self.app.toggle_mini()
        self.assertTrue(self.app.mini)
        self.assertTrue(self.app.chat_window_mini)
        self.app.toggle_mini()
        self.assertFalse(self.app.mini)
        self.assertTrue(self.app.chat_window_mini)
        # 분리 창을 펼쳐도 메인 창은 안 건드린다.
        self.app.toggle_mini()
        self.app.toggle_chat_window_mini()
        self.assertFalse(self.app.chat_window_mini)
        self.assertTrue(self.app.mini)

    def test_mini_bar_follows_theme(self):
        self.app.open_chat_window()
        self.app.toggle_chat_window_mini()
        self.app.set_theme("white")
        white = decor.theme_colors("white")
        self.assertEqual(self.app.chat_win_mini_bar.options["bg"],
                         white["panel"])
        self.assertEqual(self.app.chat_win_mini_label.options["bg"],
                         white["panel"])
        self.assertEqual(self.app.chat_win_mini_label.options["fg"],
                         white["text"])
        # 배지가 뜬 상태에서도 전 테마 대비가 읽을 만하다.
        self.app.chat_unread = 3
        self.app._paint_chat_badges()
        self.assertEqual(self.app.chat_win_mini_label.options["bg"],
                         white["accent"])
        self.assertEqual(self.app.chat_win_mini_label.options["fg"],
                         white["bg"])
        for theme_id in decor.THEME_IDS:
            colors = decor.theme_colors(theme_id)
            self.assertGreaterEqual(
                decor.contrast_ratio(colors["text"], colors["panel"]), 4.5,
                theme_id)
            self.assertGreaterEqual(
                decor.contrast_ratio(colors["bg"], colors["accent"]), 3.0,
                theme_id)


if __name__ == "__main__":
    unittest.main()
