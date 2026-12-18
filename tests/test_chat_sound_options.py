# -*- coding: utf-8 -*-
"""💬 대화 알림음 고르기 테스트 — 종류 순환·미리듣기·설정 저장·공유."""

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

    def test_normalize_and_cycle_helpers(self):
        self.assertEqual(self.ui.normalize_chat_sound("chime"), "chime")
        self.assertEqual(self.ui.normalize_chat_sound("없는소리"), "default")
        self.assertEqual(self.ui.normalize_chat_sound(None), "default")
        self.assertEqual(self.ui.chat_sound_label("bell"), "종소리")
        self.assertEqual(self.ui.chat_sound_label("???"), "기본")
        seen = []
        current = "default"
        for _ in range(len(self.ui.CHAT_SOUND_IDS)):
            current = self.ui.next_chat_sound(current)
            seen.append(current)
        # 한 바퀴 돌면 제자리로 돌아온다.
        self.assertEqual(seen[-1], "default")
        self.assertEqual(len(set(seen)), len(seen))

    # --- 고르기·미리듣기 -------------------------------------------------------
    def test_cycle_button_changes_saves_and_previews(self):
        self.assertEqual(self.app.chat_sound_type, "default")
        self.assertEqual(self.app.chat_sound_type_btn.options["text"],
                         "♪ 기본 ▾")
        expected = [("pop", "♪ 팝 ▾"), ("bell", "♪ 종소리 ▾"),
                    ("chime", "♪ 차임 ▾"), ("melody", "♪ 멜로디 ▾"),
                    ("default", "♪ 기본 ▾")]
        for sound_id, text in expected:
            self.app.chat_sound_type_btn.invoke()
            self.assertEqual(self.app.chat_sound_type, sound_id)
            self.assertEqual(self.app.chat_sound_type_btn.options["text"],
                             text)
            self.assertEqual(self.settings_file()["chat_sound_type"],
                             sound_id)
            # 바꿀 때마다 바로 미리듣기가 나온다.
            self.assertEqual(self.sound_calls[-1][1], sound_id)
        self.assertEqual(len(self.sound_calls), len(expected))

    def test_preview_plays_even_when_sound_off(self):
        self.assertFalse(self.app.chat_sound_on)
        self.app.set_chat_sound_type("chime")
        self.assertEqual(self.sound_calls, [])  # 고르기만으론 안 울린다
        self.app.chat_sound_preview_btn.invoke()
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
            self.assertEqual(app.chat_sound_type, "bell")
            self.assertEqual(app.chat_sound_type_btn.options["text"],
                             "♪ 종소리 ▾")
        finally:
            app.on_close()
        self.write_settings({"chat_sound_type": "망가진값"})
        app = self.ui.DuelistHelperApp(self.ui.tk.Tk())
        try:
            self.assertEqual(app.chat_sound_type, "default")
            self.assertEqual(app.chat_sound_type_btn.options["text"],
                             "♪ 기본 ▾")
        finally:
            app.on_close()

    def test_detached_window_shares_choice_and_preview(self):
        self.app.open_chat_window()
        self.assertEqual(self.app.chat_win_sound_type_btn.options["text"],
                         "♪ 기본 ▾")
        # 분리 창에서 고르면 메인 탭 버튼도 같이 바뀐다.
        self.app.chat_win_sound_type_btn.invoke()
        self.assertEqual(self.app.chat_sound_type, "pop")
        self.assertEqual(self.app.chat_sound_type_btn.options["text"],
                         "♪ 팝 ▾")
        self.assertEqual(self.app.chat_win_sound_type_btn.options["text"],
                         "♪ 팝 ▾")
        self.assertEqual(self.settings_file()["chat_sound_type"], "pop")
        # 분리 창 미리듣기도 같은 소리를 낸다.
        self.sound_calls.clear()
        self.app.chat_win_sound_preview_btn.invoke()
        self.assertEqual([c[1] for c in self.sound_calls], ["pop"])
        # 메인에서 바꿔도 분리 창이 따라간다.
        self.app.chat_sound_type_btn.invoke()
        self.assertEqual(self.app.chat_win_sound_type_btn.options["text"],
                         "♪ 종소리 ▾")

    def test_mini_hides_sound_row_and_expand_restores(self):
        self.app.open_chat_window()
        view = self.app._chat_detached_view
        self.assertTrue(view["sound_row"]._mapped)
        self.app.toggle_chat_window_mini()
        self.assertFalse(view["sound_row"]._mapped)
        self.app.toggle_chat_window_mini()
        self.assertTrue(view["sound_row"]._mapped)
        self.assertEqual(self.app.chat_win_sound_type_btn.options["text"],
                         "♪ 기본 ▾")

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
        # 흰색 테마로 바꿔도 버튼 색이 팔레트를 따라간다.
        self.app.open_chat_window()
        self.app.set_theme("white")
        white = decor.theme_colors("white")
        for btn in (self.app.chat_sound_type_btn,
                    self.app.chat_sound_preview_btn,
                    self.app.chat_win_sound_type_btn,
                    self.app.chat_win_sound_preview_btn):
            self.assertEqual(btn.options["bg"], white["alt"])
            self.assertEqual(btn.options["fg"], white["text"])


if __name__ == "__main__":
    unittest.main()
