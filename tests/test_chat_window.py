# -*- coding: utf-8 -*-
"""💬 대화 창 분리 테스트 — 별도 창이 메인 탭과 연결·메시지를 공유하는지."""

import os
import sys
import threading
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from poe2_helper import chat, decor  # noqa: E402
from test_chat import FakeResponse  # noqa: E402
from ui_fixture import FakeTkUiTest  # noqa: E402


class ChatWindowTest(FakeTkUiTest):
    def _fake_connected_client(self):
        client = chat.ChatClient(
            opener=lambda r, timeout: FakeResponse(body=b"{}"))
        client._thread = threading.current_thread()  # running 으로 보이게
        self.app.chat_client = client
        return client

    def test_detach_button_opens_single_window(self):
        self.app.set_view("chat")
        self.assertEqual(self.app.chat_detach_btn.options["text"], "🪟 창 분리")
        self.app.chat_detach_btn.invoke()
        window = self.app.chat_window
        self.assertIsNotNone(window)
        self.assertIn("대화", window.title())
        # 다시 눌러도 중복으로 열리지 않고 같은 창을 앞으로 가져온다.
        self.app.chat_detach_btn.invoke()
        self.assertIs(self.app.chat_window, window)
        self.app.open_chat_window()
        self.assertIs(self.app.chat_window, window)
        self.assertEqual(len(self.app._chat_views), 2)

    def test_detached_window_has_full_chat_controls(self):
        self.app.open_chat_window()
        self.assertIsNotNone(self.app.chat_win_nick_entry)
        self.assertIsNotNone(self.app.chat_win_input)
        self.assertEqual(self.app.chat_win_connect_btn.options["text"], "🔌 연결")
        # 닉네임·입력값은 메인 탭과 같은 변수를 공유한다.
        self.app.chat_nick_var.set("까망이")
        self.assertEqual(self.app.chat_win_nick_entry.get(), "까망이")
        self.app.chat_win_input.insert(0, "분리 창에서 입력")
        self.assertEqual(self.app.chat_input_var.get(), "분리 창에서 입력")
        self.assertEqual(self.app.chat_input.get(), "분리 창에서 입력")

    def test_messages_shared_both_ways(self):
        self._fake_connected_client()
        self.app.open_chat_window()
        # 분리 창에서 보내면 메인 탭에도 보인다.
        self.app.chat_nick_var.set("까망이")
        self.app.chat_input_var.set("분리 창 메시지")
        self.app.chat_win_send_btn.invoke()
        self.assertIn("까망이: 분리 창 메시지", self.app.chat_win_text.get())
        self.assertIn("까망이: 분리 창 메시지", self.app.chat_text.get())
        self.assertEqual(self.app.chat_input_var.get(), "")
        # 새 메시지가 오면 양쪽 다 바로 표시된다.
        self.app._append_chat_message(chat.ChatMessage("친구", "반가워", "w1"))
        self.assertIn("친구: 반가워", self.app.chat_win_text.get())
        self.assertIn("친구: 반가워", self.app.chat_text.get())

    def test_single_shared_connection(self):
        made = []

        class FakeClient:
            def __init__(self):
                self.running = False
                made.append(self)

            def start(self):
                self.running = True
                return True

            def stop(self):
                self.running = False

        orig = self.ui.chat.ChatClient
        self.ui.chat.ChatClient = FakeClient
        try:
            self.app.open_chat_window()
            # 분리 창에서 연결하면 메인 탭 버튼도 끊기로 바뀐다.
            self.app.chat_win_connect_btn.invoke()
            self.assertEqual(len(made), 1)
            self.assertEqual(self.app.chat_connect_btn.options["text"], "🔌 끊기")
            self.assertEqual(self.app.chat_win_connect_btn.options["text"], "🔌 끊기")
            # 메인 탭에서 끊으면 분리 창도 같이 끊긴다. 연결은 하나뿐이다.
            self.app.chat_connect_btn.invoke()
            self.assertIsNone(self.app.chat_client)
            self.assertEqual(self.app.chat_win_connect_btn.options["text"], "🔌 연결")
            self.assertEqual(len(made), 1)
        finally:
            self.ui.chat.ChatClient = orig

    def test_close_returns_to_chat_tab_and_keeps_messages(self):
        self.app.set_view("build")
        window = self.app.open_chat_window()
        self.app._append_chat_message(chat.ChatMessage("친구", "남아 있어", "w2"))
        # 창 닫기(X) 프로토콜로 닫아도 메인 대화 탭으로 돌아온다.
        window.protocols["WM_DELETE_WINDOW"]()
        self.assertIsNone(self.app.chat_window)
        self.assertTrue(window._destroyed)
        self.assertEqual(self.app.view_mode, "chat")
        self.assertTrue(self.app.chat_panel._mapped)
        self.assertIn("친구: 남아 있어", self.app.chat_text.get())
        self.assertEqual(len(self.app._chat_views), 1)
        # 다시 열면 기존 메시지가 그대로 보인다.
        self.app.open_chat_window()
        self.assertIn("친구: 남아 있어", self.app.chat_win_text.get())

    def test_mini_mode_chat_button_and_window_survives(self):
        self.app.toggle_mini()
        self.assertTrue(self.app.mini)
        self.assertEqual(self.app.mini_chat_btn.options["text"], "💬")
        self.app.mini_chat_btn.invoke()
        window = self.app.chat_window
        self.assertIsNotNone(window)
        # 메인 창을 펼쳤다 다시 미니로 줄여도 분리 창은 그대로다.
        self.app.toggle_mini()
        self.assertIs(self.app.chat_window, window)
        self.assertFalse(window._destroyed)
        self.app.toggle_mini()
        self.assertTrue(self.app.mini)
        self.assertIs(self.app.chat_window, window)
        # 미니인 채로 분리 창을 닫아도 메인 창이 펼쳐지지 않는다.
        self.app.close_chat_window()
        self.assertIsNone(self.app.chat_window)
        self.assertTrue(self.app.mini)

    def test_window_geometry_saved_and_restored(self):
        self.app.settings["chat_window_geometry"] = "430x570+11+22"
        window = self.app.open_chat_window()
        self.assertEqual(window.geometry(), "430x570+11+22")
        window.geometry("460x600+30+40")
        self.app.close_chat_window()
        self.assertEqual(self.settings_file()["chat_window_geometry"],
                         "460x600+30+40")
        # 다시 열면 저장된 위치/크기로 열린다.
        window = self.app.open_chat_window()
        self.assertEqual(window.geometry(), "460x600+30+40")

    def test_detached_window_follows_theme(self):
        self.app.open_chat_window()
        self.app.set_theme("white")
        white = decor.theme_colors("white")
        self.assertEqual(self.app.chat_window.options["bg"], white["bg"])
        self.assertEqual(self.app.chat_win_input.options["bg"], white["alt"])
        self.assertEqual(self.app.chat_win_input.options["fg"], white["text"])
        self.assertEqual(
            self.app.chat_win_text.tags["chat_other"]["foreground"],
            white["text"])
        self.assertEqual(
            self.app.chat_win_text.tags["chat_mine"]["foreground"],
            white["accent"])
        # 전 테마에서 분리 창 글자 대비가 읽을 만한지
        for theme_id in decor.THEME_IDS:
            colors = decor.theme_colors(theme_id)
            self.assertGreaterEqual(
                decor.contrast_ratio(colors["text"], colors["alt"]), 4.5,
                theme_id)
            self.assertGreaterEqual(
                decor.contrast_ratio(colors["accent"], colors["panel"]), 3.0,
                theme_id)

    def test_app_close_destroys_detached_window(self):
        self.write_settings({})
        app = self.ui.DuelistHelperApp(self.ui.tk.Tk())
        window = app.open_chat_window()
        window.geometry("440x580+5+6")
        app.on_close()
        self.assertTrue(window._destroyed)
        self.assertIsNone(app.chat_window)
        self.assertEqual(self.settings_file()["chat_window_geometry"],
                         "440x580+5+6")


if __name__ == "__main__":
    unittest.main()
