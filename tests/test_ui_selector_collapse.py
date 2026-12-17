# -*- coding: utf-8 -*-
"""빌드 선택 영역 접기 테스트 (가짜 tkinter).

빌드를 한 번 정하면 직업·빌드·액트 선택 칸이 화면을 많이 차지하므로,
접으면 선택 칸이 사라지고 가이드가 위로 올라와 더 많이 보여야 한다.
접힌 동안에는 선택한 직업·빌드·액트 구간이 한 줄 요약으로 남고,
접힘 상태는 설정에 저장돼 다음 실행에도 유지돼야 한다.
"""

import os
import sys
import types

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import fake_tk  # noqa: E402
from ui_fixture import FakeTkUiTest  # noqa: E402

from poe2_helper import decor  # noqa: E402


class SelectorCollapseTest(FakeTkUiTest):
    def _selector_mapped(self):
        return [bool(frame.winfo_ismapped())
                for frame in self.app._selector_frames()]

    def test_starts_expanded_with_toggle(self):
        self.assertFalse(self.app.selector_collapsed)
        self.assertTrue(self.app.selector_bar.winfo_ismapped())
        self.assertEqual(self._selector_mapped(), [True, True, True])
        self.assertTrue(self.app.content_wrap.winfo_ismapped())
        self.assertEqual(self.app.selector_toggle_btn.options["text"],
                         "▲ 선택 접기")
        self.assertEqual(self.app.selector_summary.options["text"],
                         "직업 · 빌드 · 액트 구간")

    def test_collapse_hides_selector_keeps_guide_and_item(self):
        # 둘 다 화면에서 접어도 가이드와 아이템 패널은 그대로 남는다.
        self.app.selector_toggle_btn.invoke()

        self.assertTrue(self.app.selector_collapsed)
        self.assertEqual(self._selector_mapped(), [False, False, False])
        self.assertTrue(self.app.selector_bar.winfo_ismapped())
        self.assertTrue(self.app.content_wrap.winfo_ismapped())
        self.assertTrue(self.app.item_panel.winfo_ismapped())
        self.assertEqual(self.app.selector_toggle_btn.options["text"],
                         "▼ 선택 펼치기")
        # 가이드 행이 빈 공간을 차지해 내용이 위로 올라온다.
        self.assertEqual(self.app.full.rowcfg[6]["weight"], 2)
        self.assertEqual(self.app.full.rowcfg[7]["weight"], 3)

    def test_collapsed_summary_shows_class_build_stage(self):
        self.app.build_var.set("sunder_titan")
        self.app.on_build_change()
        self.app.select_stage("act1")
        self.app.set_selector_collapsed(True)

        self.assertEqual(self.app.selector_summary.options["text"],
                         "🪓 워리어 · 🌋 산산조각 타이탄 · 액트 1 (초반)")

    def test_summary_follows_selection_changes(self):
        self.app.build_var.set("sunder_titan")
        self.app.on_build_change()
        self.app.set_selector_collapsed(True)

        self.app.select_stage("act2")
        self.assertIn("액트 2", self.app.selector_summary.options["text"])

        self.app.build_var.set("shield_wall_warbringer")
        self.app.on_build_change()
        self.assertEqual(self.app.selector_summary.options["text"],
                         "🪓 워리어 · 🧱 방패의 벽 워브링어 · 액트 2")

    def test_expand_restores_selector(self):
        self.app.set_selector_collapsed(True)
        self.app.selector_toggle_btn.invoke()

        self.assertFalse(self.app.selector_collapsed)
        self.assertEqual(self._selector_mapped(), [True, True, True])
        self.assertEqual(self.app.selector_toggle_btn.options["text"],
                         "▲ 선택 접기")

    def test_collapsed_state_saved_immediately(self):
        self.app.set_selector_collapsed(True)
        self.assertTrue(self.settings_file()["selector_collapsed"])

        self.app.set_selector_collapsed(False)
        self.assertFalse(self.settings_file()["selector_collapsed"])

    def test_collapsed_survives_restart(self):
        self.write_settings({"selector_collapsed": True,
                             "build_id": "sunder_titan",
                             "class_id": "warrior",
                             "stage_key": "act1",
                             "view_mode": "build"})
        root2 = fake_tk.Tk()
        app2 = self.ui.DuelistHelperApp(root2)
        try:
            self.assertTrue(app2.selector_collapsed)
            self.assertEqual(
                [bool(f.winfo_ismapped()) for f in app2._selector_frames()],
                [False, False, False])
            self.assertTrue(app2.selector_bar.winfo_ismapped())
            self.assertTrue(app2.content_wrap.winfo_ismapped())
            self.assertFalse(app2.item_panel.winfo_ismapped())
            self.assertEqual(app2.selector_summary.options["text"],
                             "🪓 워리어 · 🌋 산산조각 타이탄 · 액트 1 (초반)")
            self.assertEqual(app2.selector_toggle_btn.options["text"],
                             "▼ 선택 펼치기")
        finally:
            app2.on_close()
        # 종료할 때도 접힘 상태가 설정에 남는다.
        self.assertTrue(self.settings_file()["selector_collapsed"])

    def test_collapsed_across_tabs(self):
        self.app.set_selector_collapsed(True)

        self.app.set_view("item")
        self.assertFalse(self.app.selector_bar.winfo_ismapped())
        self.assertFalse(self.app.content_wrap.winfo_ismapped())
        self.assertEqual(self._selector_mapped(), [False, False, False])
        self.assertTrue(self.app.item_panel.winfo_ismapped())

        self.app.set_view("tree")
        self.assertFalse(self.app.selector_bar.winfo_ismapped())
        self.assertTrue(self.app.tree_panel.winfo_ismapped())
        self.assertEqual(self._selector_mapped(), [False, False, False])

        self.app.set_view("campaign")
        self.assertFalse(self.app.selector_bar.winfo_ismapped())
        self.assertTrue(self.app.campaign_panel.winfo_ismapped())
        self.assertEqual(self._selector_mapped(), [False, False, False])

        self.app.set_view("build")
        self.assertTrue(self.app.selector_bar.winfo_ismapped())
        self.assertTrue(self.app.content_wrap.winfo_ismapped())
        self.assertFalse(self.app.item_panel.winfo_ismapped())
        self.assertEqual(self._selector_mapped(), [False, False, False])

        self.app.set_view("both")
        self.assertTrue(self.app.selector_bar.winfo_ismapped())
        self.assertTrue(self.app.content_wrap.winfo_ismapped())
        self.assertTrue(self.app.item_panel.winfo_ismapped())
        self.assertEqual(self._selector_mapped(), [False, False, False])

        # 둘 다 화면에서도 펼치면 선택 칸이 돌아온다.
        self.app.set_selector_collapsed(False)
        self.assertEqual(self._selector_mapped(), [True, True, True])

    def test_expanded_bar_hidden_on_other_tabs(self):
        for mode in ("item", "tree", "campaign"):
            self.app.set_view(mode)
            self.assertFalse(self.app.selector_bar.winfo_ismapped(), mode)
            self.assertEqual(self._selector_mapped(),
                             [False, False, False], mode)
        self.app.set_view("build")
        self.assertTrue(self.app.selector_bar.winfo_ismapped())
        self.assertEqual(self._selector_mapped(), [True, True, True])

    def test_guide_frames_exclude_hidden_selector(self):
        # 창 축소 높이 계산에 숨은 선택 칸이 끼지 않아야 한다.
        expanded = self.app._guide_frames()
        self.assertIn(self.app.selector_bar, expanded)
        for frame in self.app._selector_frames():
            self.assertIn(frame, expanded)
        self.assertIn(self.app.content_wrap, expanded)

        self.app.set_selector_collapsed(True)
        collapsed = self.app._guide_frames()
        self.assertEqual(collapsed,
                         [self.app.selector_bar, self.app.content_wrap])

    def test_eval_toggle_does_not_resurrect_selector(self):
        self.app.set_selector_collapsed(True)
        self.app.toggle_eval()
        self.assertEqual(self._selector_mapped(), [False, False, False])
        self.app.toggle_eval()
        self.assertEqual(self._selector_mapped(), [False, False, False])
        self.assertTrue(self.app.item_panel.winfo_ismapped())

    def test_mini_roundtrip_keeps_collapsed(self):
        self.app.set_selector_collapsed(True)
        self.app.toggle_mini()
        self.app.toggle_mini()
        self.assertTrue(self.app.selector_collapsed)
        self.assertEqual(self._selector_mapped(), [False, False, False])
        self.assertTrue(self.app.selector_bar.winfo_ismapped())

    def test_summary_wrap_follows_bar_width(self):
        self.app._on_selector_bar_configure(types.SimpleNamespace(width=440))
        self.assertEqual(self.app.selector_summary.options["wraplength"], 308)
        # 너비를 모르는 이벤트는 무시한다.
        self.app._on_selector_bar_configure(types.SimpleNamespace(width=0))
        self.assertEqual(self.app.selector_summary.options["wraplength"], 308)


class SelectorCollapseThemeTest(FakeTkUiTest):
    def test_toggle_and_summary_visible_in_all_themes(self):
        for theme_id in decor.THEME_IDS:
            colors = decor.theme_colors(theme_id)
            self.app.set_theme(theme_id)

            # 펼친 상태: 버튼은 alt 바탕에 본문 글자, 요약 제목은 흐린 글자.
            self.app.set_selector_collapsed(False)
            btn = self.app.selector_toggle_btn.options
            self.assertEqual(btn["bg"], colors["alt"], theme_id)
            self.assertEqual(btn["fg"], colors["text"], theme_id)
            self.assertEqual(btn["highlightbackground"],
                             colors["border"], theme_id)
            self.assertGreaterEqual(
                decor.contrast_ratio(btn["fg"], btn["bg"]), 4.5, theme_id)
            label = self.app.selector_summary.options
            self.assertEqual(label["bg"], colors["panel"], theme_id)
            self.assertEqual(label["fg"], colors["dim"], theme_id)
            self.assertGreaterEqual(
                decor.contrast_ratio(label["fg"], label["bg"]), 4.5, theme_id)
            self.assertEqual(self.app.selector_bar.options["bg"],
                             colors["panel"], theme_id)
            self.assertEqual(
                self.app.selector_bar.options["highlightbackground"],
                colors["border"], theme_id)

            # 접힌 상태: 펼치기 버튼은 강조색, 요약은 본문 글자(굵게).
            self.app.set_selector_collapsed(True)
            btn = self.app.selector_toggle_btn.options
            self.assertEqual(btn["bg"], colors["accent"], theme_id)
            self.assertEqual(btn["fg"], colors["bg"], theme_id)
            self.assertGreaterEqual(
                decor.contrast_ratio(btn["fg"], btn["bg"]), 4.5, theme_id)
            label = self.app.selector_summary.options
            self.assertEqual(label["fg"], colors["text"], theme_id)
            self.assertGreaterEqual(
                decor.contrast_ratio(label["fg"], label["bg"]), 7.0, theme_id)


if __name__ == "__main__":
    import unittest
    unittest.main()
