# -*- coding: utf-8 -*-
"""⚫ 까망이 분리 창 테스트 — 큰 판정·말풍선 동기화·드래그·ON/OFF 연동."""

import os
import sys
import types

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from poe2_helper import decor, present  # noqa: E402
from ui_fixture import FakeTkUiTest  # noqa: E402


class KkamangWindowTest(FakeTkUiTest):
    def test_detach_button_opens_single_topmost_window(self):
        self.assertEqual(self.app.kkamang_detach_btn.options["text"], "🪟 분리")
        self.app.kkamang_detach_btn.invoke()
        window = self.app.kkamang_window
        self.assertIsNotNone(window)
        self.assertIn("까망이", window.title())
        self.assertTrue(window._attributes["-topmost"])
        # 분리되면 감정 칸 구석은 비워진다(한 곳에만 뜬다).
        self.assertFalse(self.app.kkamang_strip.winfo_ismapped())
        # 다시 열어도 중복으로 안 열린다.
        self.app.open_kkamang_window()
        self.assertIs(self.app.kkamang_window, window)

    def test_verdict_big_and_synced_with_bubble(self):
        self.app.open_kkamang_window()
        self.assertEqual(self.app.kkamang_win_verdict.options["text"],
                         "⚫ 판정 대기")
        self.app.on_sample()
        final = present.final_verdict(
            self.app.last_eval,
            self.app._comparison_for(self.app.last_eval.item))
        label = self.app.kkamang_win_verdict
        self.assertIn(final.level, label.options["text"])
        colors = {"확정": "good", "임시": "mid", "버림": "bad"}
        self.assertEqual(label.options["bg"],
                         self.app.c[colors[final.level]])
        # 큰 글자로 보인다.
        self.assertGreaterEqual(label.options["font"][1], 16)
        # 아이템 이름과 말풍선이 같이 보인다.
        item = self.app.last_eval.item
        self.assertIn(item.name or item.base,
                      self.app.kkamang_win_item.options["text"])
        self.assertEqual(self.app.kkamang_win_bubble.options["text"],
                         self.app.kkamang_bubble.options["text"])
        self.assertNotEqual(self.app.kkamang_win_bubble.options["text"],
                            decor.KKAMANG_IDLE)

    def test_verdict_updates_while_main_mini(self):
        self.app.open_kkamang_window()
        self.app.toggle_mini()
        self.assertTrue(self.app.mini)
        self.app.on_sample()
        final = present.final_verdict(
            self.app.last_eval,
            self.app._comparison_for(self.app.last_eval.item))
        self.assertIn(final.level,
                      self.app.kkamang_win_verdict.options["text"])
        # 지우면 대기 상태로 돌아간다.
        self.app.on_clear()
        self.assertEqual(self.app.kkamang_win_verdict.options["text"],
                         "⚫ 판정 대기")

    def test_drag_moves_and_saves_position(self):
        self.app.open_kkamang_window()
        window = self.app.kkamang_window
        window.geometry("340x132+100+100")
        self.app._on_kkamang_drag_start(
            types.SimpleNamespace(x_root=110, y_root=120))
        self.app._on_kkamang_drag_move(
            types.SimpleNamespace(x_root=210, y_root=270))
        self.app._on_kkamang_drag_end()
        self.assertEqual(window.geometry(), "340x132+200+250")
        self.assertEqual(self.settings_file()["kkamang_window_geometry"],
                         "340x132+200+250")

    def test_close_returns_to_strip_and_restores_position(self):
        self.app.open_kkamang_window()
        self.app.kkamang_window.geometry("340x132+200+250")
        self.app.kkamang_win_close_btn.invoke()
        self.assertIsNone(self.app.kkamang_window)
        self.assertTrue(self.app.kkamang_strip.winfo_ismapped())
        # 다시 열면 저장된 위치로 열린다.
        self.app.open_kkamang_window()
        self.assertEqual(self.app.kkamang_window.geometry(),
                         "340x132+200+250")

    def test_off_hides_window_on_shows_again(self):
        self.app.open_kkamang_window()
        self.app.set_kkamang(False)
        self.assertFalse(self.app.kkamang_window.winfo_ismapped())
        self.assertFalse(self.app.kkamang_strip.winfo_ismapped())
        self.app.set_kkamang(True)
        self.assertTrue(self.app.kkamang_window.winfo_ismapped())
        # 분리 상태라 구석 칸은 여전히 비어 있다.
        self.assertFalse(self.app.kkamang_strip.winfo_ismapped())

    def test_all_themes_verdict_contrast(self):
        self.app.open_kkamang_window()
        self.app.on_sample()
        for theme_id in decor.THEME_IDS:
            self.app.set_theme(theme_id)
            colors = decor.theme_colors(theme_id)
            label = self.app.kkamang_win_verdict
            self.assertGreaterEqual(
                decor.contrast_ratio(label.options["fg"],
                                     label.options["bg"]), 3.0, theme_id)
            bubble = self.app.kkamang_win_bubble
            self.assertEqual(bubble.options["bg"], colors["text"])
            self.assertEqual(bubble.options["fg"], colors["bg"])
            self.assertEqual(self.app.kkamang_window.options["bg"],
                             colors["bg"])
