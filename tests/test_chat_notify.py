# -*- coding: utf-8 -*-
"""💬 대화 새 메시지 알림 테스트 — 배지·읽음 지우기·알림음 토글."""

import json
import os
import sys
import time
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from poe2_helper import chat, decor  # noqa: E402
from ui_fixture import FakeTkUiTest  # noqa: E402


class ChatNotifyTest(FakeTkUiTest):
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

    def _incoming(self, text="새 메시지", msg_id=None, **kw):
        msg = chat.ChatMessage("친구", text, msg_id or f"n-{text}", **kw)
        self.app._append_chat_message(msg)
        return msg

    def _tab_text(self):
        return self.app.view_buttons["chat"].options["text"]

    def _mini_text(self):
        return self.app.mini_chat_btn.options["text"]

    # --- 배지 ---------------------------------------------------------------
    def test_badge_counts_unread_on_tab_and_mini(self):
        self.app.set_view("build")
        self.assertEqual(self._tab_text(), "💬 대화")
        self.assertEqual(self._mini_text(), "💬")
        self._incoming("하나", "b1")
        self.assertEqual(self.app.chat_unread, 1)
        self.assertEqual(self._tab_text(), "💬 대화 1")
        self.assertEqual(self._mini_text(), "💬 1")
        self._incoming("둘", "b2")
        self.assertEqual(self._tab_text(), "💬 대화 2")
        self.assertEqual(self._mini_text(), "💬 2")
        # 배지는 강조색 배경으로 눈에 띄게 칠해진다.
        tab = self.app.view_buttons["chat"]
        self.assertEqual(tab.options["bg"], self.app.c["accent"])
        self.assertEqual(tab.options["fg"], self.app.c["bg"])
        self.assertEqual(self.app.mini_chat_btn.options["bg"],
                         self.app.c["accent"])

    def test_badge_caps_at_99_plus(self):
        self.app.set_view("build")
        for i in range(105):
            self._incoming(f"메시지{i}", f"cap-{i}")
        self.assertEqual(self.app.chat_unread, 105)
        self.assertEqual(self._tab_text(), "💬 대화 99+")
        self.assertEqual(self._mini_text(), "💬 99+")

    def test_my_message_and_echo_do_not_count(self):
        self.app.set_view("build")
        mine = chat.ChatMessage("나", "내 말", "mine-1", mine=True)
        self.app._chat_seen_ids.add("mine-1")
        self.app._append_chat_message(mine)
        self.assertEqual(self.app.chat_unread, 0)
        # 구독으로 되돌아온 내 메시지(같은 id)도 세지 않는다.
        self.app._append_chat_message(
            chat.ChatMessage("나", "내 말", "mine-1"))
        self.assertEqual(self.app.chat_unread, 0)
        self.assertEqual(self._tab_text(), "💬 대화")

    def test_viewing_chat_tab_clears_and_does_not_count(self):
        self.app.set_view("build")
        self._incoming("하나", "v1")
        self.assertEqual(self.app.chat_unread, 1)
        # 대화 탭을 열면 배지가 지워진다.
        self.app.set_view("chat")
        self.assertEqual(self.app.chat_unread, 0)
        self.assertEqual(self._tab_text(), "💬 대화")
        self.assertEqual(self._mini_text(), "💬")
        # 보고 있는 동안 온 메시지는 세지 않는다.
        self._incoming("둘", "v2")
        self.assertEqual(self.app.chat_unread, 0)
        # 다른 탭으로 가면 다시 센다.
        self.app.set_view("item")
        self._incoming("셋", "v3")
        self.assertEqual(self.app.chat_unread, 1)

    def test_mini_mode_badge_and_expand_to_chat_clears(self):
        self.app.set_view("chat")
        self.app.toggle_mini()
        self.assertTrue(self.app.mini)
        # 미니에서는 대화 탭이 안 보이니 배지가 쌓인다.
        self._incoming("미니 중", "m1")
        self.assertEqual(self._mini_text(), "💬 1")
        self.assertEqual(self._tab_text(), "💬 대화 1")
        # 펼쳐서 대화 탭이 보이면 지워진다.
        self.app.toggle_mini()
        self.assertFalse(self.app.mini)
        self.assertEqual(self.app.chat_unread, 0)
        self.assertEqual(self._mini_text(), "💬")

    def test_detached_window_focus_clears_unfocused_counts(self):
        self.app.set_view("build")
        self._incoming("하나", "d1")
        self.assertEqual(self.app.chat_unread, 1)
        # 분리 창을 열면 보고 있는 것으로 배지가 지워진다.
        window = self.app.open_chat_window()
        self.assertEqual(self.app.chat_unread, 0)
        # 포커스가 있는 동안 온 메시지는 세지 않는다.
        self._incoming("둘", "d2")
        self.assertEqual(self.app.chat_unread, 0)
        # 게임 등으로 포커스가 넘어가면 메인 창 배지가 같이 동작한다.
        window.event_generate("<FocusOut>")
        self._incoming("셋", "d3")
        self.assertEqual(self.app.chat_unread, 1)
        self.assertEqual(self._tab_text(), "💬 대화 1")
        self.assertEqual(self._mini_text(), "💬 1")
        # 분리 창으로 돌아오면(포커스) 지워진다.
        window.event_generate("<FocusIn>")
        self.assertEqual(self.app.chat_unread, 0)
        self.assertEqual(self._tab_text(), "💬 대화")
        self.assertEqual(self._mini_text(), "💬")

    def test_close_detached_in_mini_then_badge_counts(self):
        self.app.toggle_mini()
        self.app.open_chat_window()
        self.app.close_chat_window()
        self.assertTrue(self.app.mini)
        self._incoming("닫은 뒤", "d4")
        self.assertEqual(self._mini_text(), "💬 1")

    def test_history_messages_do_not_notify(self):
        # 연결할 때 불러오는 지난 메시지는 새 메시지 알림으로 세지 않는다.
        self.app.set_view("build")
        self.app.chat_sound_on = True
        self.app._chat_connected_at = time.time()
        old = chat.ChatMessage("친구", "지난 말", "old-1",
                               time=self.app._chat_connected_at - 600)
        self.app._append_chat_message(old)
        self.assertEqual(self.app.chat_unread, 0)
        self.assertEqual(self.sound_calls, [])
        # 연결 뒤에 온 메시지는 센다.
        new = chat.ChatMessage("친구", "새 말", "new-1", time=time.time())
        self.app._append_chat_message(new)
        self.assertEqual(self.app.chat_unread, 1)

    def test_decode_keeps_event_time(self):
        event = {"event": "message", "time": 1797500000,
                 "message": json.dumps(
                     {"v": 1, "id": "t1", "n": "친구", "t": "하이"},
                     ensure_ascii=False)}
        msg = chat.decode_payload(json.dumps(event, ensure_ascii=False))
        self.assertIsNotNone(msg)
        self.assertEqual(msg.time, 1797500000.0)

    # --- 알림음 ---------------------------------------------------------------
    def test_sound_default_off_and_toggle_saves(self):
        self.app.open_options_window()
        self.assertFalse(self.app.chat_sound_on)
        self.assertEqual(self.app.options_sound_btn.options["text"],
                         "🔕 소리 OFF")
        self.app.set_view("build")
        self._incoming("조용히", "s1")
        self.assertEqual(self.sound_calls, [])  # 기본 꺼짐이라 소리 없음

        self.app.options_sound_btn.invoke()
        self.assertTrue(self.app.chat_sound_on)
        self.assertEqual(self.app.options_sound_btn.options["text"],
                         "🔔 소리 ON")
        self.assertTrue(self.settings_file()["chat_sound"])

        self.app.options_sound_btn.invoke()
        self.assertFalse(self.app.chat_sound_on)
        self.assertFalse(self.settings_file()["chat_sound"])

    def test_sound_plays_for_unread_only(self):
        self.app.set_view("build")
        self.app.toggle_chat_sound()
        self._incoming("하나", "s2")
        self.assertEqual(len(self.sound_calls), 1)
        # 몰려 와도 소리가 겹치지 않게 최소 간격이 있다.
        self._incoming("둘", "s3")
        self.assertEqual(len(self.sound_calls), 1)
        self.assertEqual(self.app.chat_unread, 2)
        # 내 메시지는 소리도 배지도 없다.
        self.app._last_chat_sound_at = 0.0
        self.app._append_chat_message(
            chat.ChatMessage("나", "내 말", "s-mine", mine=True))
        self.assertEqual(len(self.sound_calls), 1)
        # 보고 있는 동안 온 메시지도 소리가 안 난다.
        self.app.set_view("chat")
        self._incoming("셋", "s4")
        self.assertEqual(len(self.sound_calls), 1)

    def test_sound_setting_restored_and_shared_with_detached(self):
        self.write_settings({"chat_sound": True})
        app = self.ui.DuelistHelperApp(self.ui.tk.Tk())
        try:
            self.assertTrue(app.chat_sound_on)
            app.open_options_window()
            self.assertEqual(app.options_sound_btn.options["text"],
                             "🔔 소리 ON")
            # 분리 대화창을 열어도 소리 설정은 옵션 한곳에서만 바꾼다.
            app.open_chat_window()
            self.assertNotIn("sound_btn", app._chat_detached_view)
            app.options_sound_btn.invoke()
            self.assertFalse(app.chat_sound_on)
            self.assertEqual(app.options_sound_btn.options["text"],
                             "🔕 소리 OFF")
            self.assertFalse(self.settings_file()["chat_sound"])
        finally:
            app.on_close()

    # --- 테마 가시성 ------------------------------------------------------------
    def test_badge_visible_in_all_themes(self):
        for theme_id in decor.THEME_IDS:
            colors = decor.theme_colors(theme_id)
            # 배지 글자(창 배경색)가 강조색 배경 위에서 읽히는지
            self.assertGreaterEqual(
                decor.contrast_ratio(colors["bg"], colors["accent"]), 4.5,
                theme_id)
            self.assertGreaterEqual(
                decor.contrast_ratio(colors["text"], colors["alt"]), 4.5,
                theme_id)
        # 흰색 테마로 바꿔도 배지가 팔레트를 따라간다.
        self.app.set_view("build")
        self._incoming("하나", "t1")
        self.app.set_theme("white")
        white = decor.theme_colors("white")
        tab = self.app.view_buttons["chat"]
        self.assertEqual(tab.options["text"], "💬 대화 1")
        self.assertEqual(tab.options["bg"], white["accent"])
        self.assertEqual(tab.options["fg"], white["bg"])
        self.assertEqual(self.app.mini_chat_btn.options["bg"],
                         white["accent"])
        self.app.open_options_window()
        self.assertEqual(self.app.options_sound_btn.options["bg"],
                         white["alt"])


if __name__ == "__main__":
    unittest.main()
