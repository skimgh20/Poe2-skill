# -*- coding: utf-8 -*-
"""꾸미기(decor) 테스트 — 테마 대비와 까망이 문구."""

import os
import random
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from poe2_helper import decor  # noqa: E402


class ThemeTest(unittest.TestCase):
    def test_at_least_four_dark_themes(self):
        self.assertGreaterEqual(len(decor.THEMES), 4)
        for theme_id in ("dark", "purple", "blue", "green"):
            self.assertIn(theme_id, decor.THEMES)

    def test_white_theme_exists(self):
        self.assertIn("white", decor.THEMES)
        self.assertEqual(decor.theme_label("white"), "흰색")
        self.assertEqual(decor.normalize_theme("white"), "white")
        # 흰색 테마는 실제로 밝은 배경이다.
        self.assertGreater(
            decor.contrast_ratio("#000000",
                                 decor.theme_colors("white")["bg"]), 15.0)

    def test_all_themes_have_same_color_keys(self):
        key_sets = {frozenset(t["colors"]) for t in decor.THEMES.values()}
        self.assertEqual(len(key_sets), 1)

    def test_text_is_readable_on_every_theme(self):
        # 가시성이 가장 중요 — 본문 7:1, 보조/흐린 글자/강조 4.5:1 이상.
        for theme_id, theme in decor.THEMES.items():
            c = theme["colors"]
            for bg_key in ("bg", "panel", "alt", "deep"):
                self.assertGreaterEqual(
                    decor.contrast_ratio(c["text"], c[bg_key]), 7.0,
                    f"{theme_id} text on {bg_key}")
                for fg_key in ("soft", "dim", "accent", "accent_light",
                               "good", "mid", "bad", "warn", "supp"):
                    self.assertGreaterEqual(
                        decor.contrast_ratio(c[fg_key], c[bg_key]), 4.5,
                        f"{theme_id} {fg_key} on {bg_key}")

    def test_accent_button_text_is_readable(self):
        # 강조색 버튼 위에 배경색 글자가 올라간다.
        for theme_id, theme in decor.THEMES.items():
            c = theme["colors"]
            self.assertGreaterEqual(
                decor.contrast_ratio(c["bg"], c["accent"]), 4.5, theme_id)

    def test_normalize_theme_falls_back_to_dark(self):
        self.assertEqual(decor.normalize_theme("purple"), "purple")
        self.assertEqual(decor.normalize_theme("없는테마"), "dark")
        self.assertEqual(decor.normalize_theme(None), "dark")
        self.assertEqual(decor.normalize_theme(123), "dark")


class KkamangLineTest(unittest.TestCase):
    def test_each_verdict_has_several_lines(self):
        for level in ("확정", "임시", "버림"):
            self.assertGreaterEqual(len(decor.KKAMANG_LINES[level]), 4)

    def test_pick_returns_line_for_level(self):
        rng = random.Random(42)
        for level in ("확정", "임시", "버림"):
            for _ in range(20):
                self.assertIn(decor.pick_kkamang_line(level, rng),
                              decor.KKAMANG_LINES[level])

    def test_pick_unknown_level_falls_back(self):
        line = decor.pick_kkamang_line("모름", random.Random(1))
        self.assertIn(line, decor.KKAMANG_LINES["임시"])


if __name__ == "__main__":
    unittest.main()
