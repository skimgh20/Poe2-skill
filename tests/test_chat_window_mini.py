# -*- coding: utf-8 -*-
"""분리 대화창 미니 모드 테스트 — 작은 창에서도 채팅·배지·상태 저장."""

import os
import sys
import threading
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from poe2_helper import chat, decor  # noqa: E402
from test_chat import FakeResponse  # noqa: E402
from ui_fixture import FakeTkUiTest  # noqa: E402


class ChatWindowMiniTest(FakeTkUiTest):
    def _fake_connected_client(self):
        client = chat.ChatClient(
            opener=lambda r, timeout: FakeResponse(body=b"{}"))
        client._thread = threading.current_thread()  # running 으로 보이게
        self.app.chat_client = client
        return client

    def test_mini_button_collapses_to_small_chat_and_expands_back(self):
        self.app.settings["chat_window_geometry"] = "430x570+11+22"
        window = self.app.open_chat_window()
        view = self.app._chat_detached_view
        self.assertEqual(self.app.chat_win_mini_btn.options["text"], "◻ 미니")
        self.assertTrue(view["wrap"]._mapped)

        self.app.chat_win_mini_btn.invoke()
        self.assertTrue(self.app.chat_window_mini)
        # 아이콘만 남는 게 아니라 같은 채팅 화면이 작아진다.
        self.assertTrue(view["wrap"]._mapped)
        self.assertTrue(self.app.chat_win_text._mapped)
        self.assertTrue(self.app.chat_win_input._mapped)
        self.assertTrue(self.app.chat_win_send_btn._mapped)
        self.assertTrue(self.app.chat_win_connect_btn._mapped)
        self.assertEqual(self.app.chat_win_mini_label.options["text"], "💬 대화")
        self.assertEqual(
            self.app.chat_win_expand_btn.options["text"], "▣ 펼치기")
        # 좁은 폭에서 눌리는 닉네임·탭으로만 숨긴다.
        # 알림음 설정은 ⚙ 옵션으로 옮겨 대화 화면에 없다.
        self.assertFalse(self.app.chat_win_nick_entry._mapped)
        self.assertFalse(view["nick_label"]._mapped)
        self.assertFalse(view["window_btn"]._mapped)
        self.assertNotIn("sound_btn", view)
        self.assertNotIn("sound_row", view)
        # 네모에 가까운 미니 크기로 줄고 위치는 그대로다.
        self.assertEqual(window.geometry(), "280x340+11+22")
        self.assertEqual(window._minsize, (280, 340))
        self.assertEqual(window._maxsize, (280, 340))
        self.assertEqual(window._resizable, (False, False))

        self.app.chat_win_expand_btn.invoke()
        self.assertFalse(self.app.chat_window_mini)
        self.assertTrue(view["wrap"]._mapped)
        self.assertTrue(self.app.chat_win_nick_entry._mapped)
        self.assertTrue(view["nick_label"]._mapped)
        self.assertTrue(view["window_btn"]._mapped)
        self.assertEqual(self.app.chat_win_mini_btn.options["text"], "◻ 미니")
        # 원래 크기로 돌아오고 크기 조절도 다시 풀린다.
        self.assertEqual(window.geometry(), "430x570+11+22")
        self.assertEqual(window._resizable, (True, True))

    def test_mini_can_send_and_receive_messages(self):
        self._fake_connected_client()
        self.app.set_view("build")
        self.app.open_chat_window()
        self.app.toggle_chat_window_mini()
        self.assertTrue(self.app.chat_window_mini)

        # 미니 입력칸에서 보내면 미니 목록과 메인 탭에 바로 보인다.
        self.app.chat_nick_var.set("까망이")
        self.app.chat_input_var.set("미니에서 보낸다")
        self.app.chat_win_send_btn.invoke()
        self.assertIn("까망이: 미니에서 보낸다", self.app.chat_win_text.get())
        self.assertIn("까망이: 미니에서 보낸다", self.app.chat_text.get())
        self.assertEqual(self.app.chat_input_var.get(), "")

        # 보고 있는 동안 받은 메시지도 미니 목록에 바로 뜨고 배지는 없다.
        self.app._append_chat_message(chat.ChatMessage("친구", "보인다", "m1"))
        self.assertIn("친구: 보인다", self.app.chat_win_text.get())
        self.assertEqual(self.app.chat_unread, 0)
        self.assertEqual(
            self.app.chat_win_mini_label.options["text"], "💬 대화")

    def test_unread_badge_on_mini_cleared_when_viewing(self):
        self.app.set_view("build")
        window = self.app.open_chat_window()
        self.app.toggle_chat_window_mini()
        # 미니를 보고 있으면 새 메시지를 읽은 것으로 친다.
        self.app._append_chat_message(chat.ChatMessage("친구", "야", "m1"))
        self.assertEqual(self.app.chat_unread, 0)
        self.assertIn("친구: 야", self.app.chat_win_text.get())

        # 게임 등으로 포커스가 넘어가면 미니 제목에 배지가 쌓인다.
        window.event_generate("<FocusOut>")
        self.app._append_chat_message(chat.ChatMessage("친구", "있어?", "m2"))
        self.app._append_chat_message(chat.ChatMessage("친구", "대답해", "m3"))
        self.assertEqual(self.app.chat_unread, 2)
        self.assertEqual(
            self.app.chat_win_mini_label.options["text"], "💬 대화 2")
        self.assertIn("친구: 대답해", self.app.chat_win_text.get())

        # 미니 창으로 돌아오면(포커스) 배지가 지워진다.
        window.event_generate("<FocusIn>")
        self.assertEqual(self.app.chat_unread, 0)
        self.assertEqual(
            self.app.chat_win_mini_label.options["text"], "💬 대화")

    def test_mini_state_and_position_saved_and_restored(self):
        window = self.app.open_chat_window()
        window.geometry("460x600+30+40")
        self.app.toggle_chat_window_mini()
        # 미니 창을 옮긴 뒤 닫아도 미니 상태·위치가 저장된다.
        window.geometry("280x340+90+100")
        self.app.close_chat_window()
        saved = self.settings_file()
        self.assertTrue(saved["chat_window_mini"])
        self.assertEqual(saved["chat_window_mini_geometry"], "280x340+90+100")
        # 펼친 크기는 미니 크기로 덮이지 않는다.
        self.assertEqual(saved["chat_window_geometry"], "460x600+30+40")

        self.app.chat_unread = 2
        window = self.app.open_chat_window()
        self.assertTrue(self.app.chat_window_mini)
        self.assertTrue(self.app._chat_detached_view["wrap"]._mapped)
        self.assertTrue(self.app.chat_win_input._mapped)
        self.assertEqual(window.geometry(), "280x340+90+100")
        # 미니로 열어도 메시지가 보이니 배지는 지워진다.
        self.assertEqual(self.app.chat_unread, 0)
        # 펼치면 기억한 크기로, 위치는 미니 창이 있던 자리로.
        self.app.toggle_chat_window_mini()
        self.assertEqual(window.geometry(), "460x600+90+100")
        self.assertFalse(self.settings_file()["chat_window_mini"])

    def test_saved_mini_state_restored_on_new_app(self):
        self.write_settings({
            "chat_window_mini": True,
            "chat_window_geometry": "440x580+5+6",
            "chat_window_mini_geometry": "130x130+7+8",
        })
        app = self.ui.DuelistHelperApp(self.ui.tk.Tk())
        window = app.open_chat_window()
        self.assertTrue(app.chat_window_mini)
        # 옛 아이콘 창 크기(130x130)가 저장돼 있어도 위치만 살려
        # 채팅 가능한 미니 크기로 연다.
        self.assertEqual(window.geometry(), "280x340+7+8")
        self.assertEqual(
            app.settings["chat_window_mini_geometry"], "280x340+7+8")
        self.assertTrue(app.chat_win_text._mapped)
        self.assertTrue(app.chat_win_input._mapped)
        self.assertTrue(app.chat_win_send_btn._mapped)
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

    def test_mini_chat_follows_theme(self):
        window = self.app.open_chat_window()
        self.app.toggle_chat_window_mini()
        self.app.set_theme("white")
        white = decor.theme_colors("white")
        self.assertEqual(self.app._chat_detached_view["wrap"].options["bg"],
                         white["panel"])
        self.assertEqual(self.app.chat_win_mini_label.options["bg"],
                         white["panel"])
        self.assertEqual(self.app.chat_win_mini_label.options["fg"],
                         white["accent"])
        self.assertEqual(self.app.chat_win_input.options["bg"], white["alt"])
        self.assertEqual(self.app.chat_win_input.options["fg"], white["text"])
        self.assertEqual(self.app.chat_win_text.options["bg"], white["panel"])
        self.assertEqual(self.app.chat_win_text.options["fg"], white["text"])
        self.assertEqual(
            self.app.chat_win_text.tags["chat_other"]["foreground"],
            white["text"])
        self.assertEqual(
            self.app.chat_win_text.tags["chat_mine"]["foreground"],
            white["accent"])
        self.assertEqual(self.app.chat_win_send_btn.options["bg"],
                         white["alt"])
        self.assertEqual(self.app.chat_win_send_btn.options["fg"],
                         white["text"])
        self.assertEqual(self.app.chat_win_expand_btn.options["bg"],
                         white["alt"])
        self.assertEqual(self.app.chat_win_expand_btn.options["fg"],
                         white["text"])
        # 배지가 뜬 상태에서도 전 테마 대비가 읽을 만하다.
        window.event_generate("<FocusOut>")
        self.app._append_chat_message(chat.ChatMessage("친구", "야", "t1"))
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
                decor.contrast_ratio(colors["text"], colors["alt"]), 4.5,
                theme_id)
            self.assertGreaterEqual(
                decor.contrast_ratio(colors["bg"], colors["accent"]), 3.0,
                theme_id)


if __name__ == "__main__":
    unittest.main()
