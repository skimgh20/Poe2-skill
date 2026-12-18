# -*- coding: utf-8 -*-
"""💬 대화 알림음 고르기 테스트 — ⚙ 옵션에서 드롭다운 고르기·미리듣기·설정 저장."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from poe2_helper import chat, decor  # noqa: E402
from ui_fixture import FakeTkUiTest  # noqa: E402


class ChatSoundOptionsTest(FakeTkUiTest):
    def setUp(self):
        super().setUp()
        self.sound_calls = []
        self._orig_sound = self.ui._play_notification_sound
        self.ui._play_notification_sound = (
            lambda root=None, sound_id="default":
            self.sound_calls.append((root, sound_id)) or True)
        self.app.open_options_window()

    def tearDown(self):
        self.ui._play_notification_sound = self._orig_sound
        super().tearDown()

    # --- 종류 정의 -----------------------------------------------------------
    def test_sound_options_are_distinct_and_valid(self):
        ids = self.ui.CHAT_SOUND_IDS
        self.assertEqual(
            ids, ("default", "pop", "bell", "chime", "melody"))
        labels = [label for _id, label in self.ui.CHAT_SOUND_OPTIONS]
        self.assertEqual(labels, ["기본", "팝", "종소리", "차임", "멜로디"])
        # 기본음만 시스템음이고, 나머지는 짧은 음 조합이 정의돼 있다.
        self.assertNotIn("default", self.ui.CHAT_SOUND_TONES)
        for sound_id in ids[1:]:
            tones = self.ui.CHAT_SOUND_TONES[sound_id]
            self.assertTrue(tones, sound_id)
            self.assertLessEqual(sum(d for _f, d in tones), 600, sound_id)
            for frequency, duration in tones:
                # winsound.Beep 허용 범위
                self.assertTrue(37 <= frequency <= 32767, sound_id)
                self.assertGreater(duration, 0, sound_id)

    def test_normalize_and_label_helpers(self):
        self.assertEqual(self.ui.normalize_chat_sound("chime"), "chime")
        self.assertEqual(self.ui.normalize_chat_sound("없는소리"), "default")
        self.assertEqual(self.ui.normalize_chat_sound(None), "default")
        self.assertEqual(self.ui.chat_sound_label("bell"), "종소리")
        self.assertEqual(self.ui.chat_sound_label("???"), "기본")

    # --- 고르기·미리듣기 -------------------------------------------------------
    def test_dropdown_select_changes_saves_and_previews(self):
        self.assertEqual(self.app.chat_sound_type, "default")
        # 순환 버튼이 아니라 드롭다운 목록에서 고른다.
        self.assertEqual(self.app.options_sound_menu.values,
                         ["기본", "팝", "종소리", "차임", "멜로디"])
        self.assertEqual(self.app.options_sound_var.get(), "기본")
        expected = [("melody", "멜로디"), ("pop", "팝"), ("bell", "종소리"),
                    ("chime", "차임"), ("default", "기본")]
        for sound_id, label in expected:
            self.app.options_sound_menu.select(label)
            self.assertEqual(self.app.chat_sound_type, sound_id)
            self.assertEqual(self.app.options_sound_var.get(), label)
            self.assertEqual(self.settings_file()["chat_sound_type"],
                             sound_id)
            # 고를 때마다 바로 미리듣기가 나온다.
            self.assertEqual(self.sound_calls[-1][1], sound_id)
        self.assertEqual(len(self.sound_calls), len(expected))

    def test_preview_plays_even_when_sound_off(self):
        self.assertFalse(self.app.chat_sound_on)
        self.app.set_chat_sound_type("chime")
        self.assertEqual(self.sound_calls, [])  # 고르기만으론 안 울린다
        self.app.options_sound_preview_btn.invoke()
        self.assertEqual([c[1] for c in self.sound_calls], ["chime"])
        # 미리듣기가 토글을 켜 버리지는 않는다.
        self.assertFalse(self.app.chat_sound_on)
        self.assertIn("미리듣기", self.app.chat_status_var.get())

    def test_incoming_message_uses_selected_sound(self):
        self.app.set_view("build")
        self.app.set_chat_sound_type("melody")
        self.app.toggle_chat_sound()
        self.app._append_chat_message(
            chat.ChatMessage("친구", "하이", "snd-1"))
        self.assertEqual([c[1] for c in self.sound_calls], ["melody"])

    # --- 설정 복원·분리 창 공유 -------------------------------------------------
    def test_sound_type_restored_and_invalid_falls_back(self):
        self.write_settings({"chat_sound": True, "chat_sound_type": "bell"})
        app = self.ui.DuelistHelperApp(self.ui.tk.Tk())
        try:
            app.open_options_window()
            self.assertEqual(app.chat_sound_type, "bell")
            self.assertEqual(app.options_sound_var.get(), "종소리")
        finally:
            app.on_close()
        self.write_settings({"chat_sound_type": "망가진값"})
        app = self.ui.DuelistHelperApp(self.ui.tk.Tk())
        try:
            app.open_options_window()
            self.assertEqual(app.chat_sound_type, "default")
            self.assertEqual(app.options_sound_var.get(), "기본")
        finally:
            app.on_close()

    def test_detached_window_uses_options_choice_and_preview(self):
        # 분리 대화창에는 알림음 버튼이 없고, 옵션에서 고른 소리를 쓴다.
        self.app.open_chat_window()
        self.assertNotIn("sound_type_btn", self.app._chat_detached_view)
        self.assertEqual(self.app.options_sound_var.get(), "기본")
        self.app.options_sound_menu.select("팝")
        self.assertEqual(self.app.chat_sound_type, "pop")
        self.assertEqual(self.app.options_sound_var.get(), "팝")
        self.assertEqual(self.settings_file()["chat_sound_type"], "pop")
        self.sound_calls.clear()
        self.app.options_sound_preview_btn.invoke()
        self.assertEqual([c[1] for c in self.sound_calls], ["pop"])

    def test_mini_chat_has_no_sound_row_but_options_still_work(self):
        self.app.open_chat_window()
        view = self.app._chat_detached_view
        self.assertNotIn("sound_row", view)
        self.app.toggle_chat_window_mini()
        self.assertTrue(self.app.chat_window_mini)
        self.assertNotIn("sound_row", view)
        # 미니 채팅 중에도 옵션에서 알림음을 바꿀 수 있다.
        self.app.options_sound_menu.select("팝")
        self.assertEqual(self.app.chat_sound_type, "pop")
        self.app.toggle_chat_window_mini()
        self.assertEqual(self.app.options_sound_var.get(), "팝")

    # --- 테마 가시성 ------------------------------------------------------------
    def test_sound_controls_visible_in_all_themes(self):
        for theme_id in decor.THEME_IDS:
            colors = decor.theme_colors(theme_id)
            # 종류·미리듣기 버튼 글자(text)가 버튼 배경(alt) 위에서 읽히는지
            self.assertGreaterEqual(
                decor.contrast_ratio(colors["text"], colors["alt"]), 4.5,
                theme_id)
            # "알림음" 라벨(dim)이 패널 배경 위에서 읽히는지
            self.assertGreaterEqual(
                decor.contrast_ratio(colors["dim"], colors["panel"]), 4.5,
                theme_id)
        # 흰색 테마로 바꿔도 옵션 버튼 색이 팔레트를 따라간다.
        self.app.set_theme("white")
        white = decor.theme_colors("white")
        for btn in (self.app.options_sound_btn,
                    self.app.options_sound_menu,
                    self.app.options_sound_preview_btn):
            self.assertEqual(btn.options["bg"], white["alt"])
            self.assertEqual(btn.options["fg"], white["text"])
        # 드롭다운 목록 색도 흰색 테마를 따라간다.
        menu = self.app.options_sound_menu["menu"]
        self.assertEqual(menu.options["bg"], white["alt"])
        self.assertEqual(menu.options["fg"], white["text"])


if __name__ == "__main__":
    unittest.main()
