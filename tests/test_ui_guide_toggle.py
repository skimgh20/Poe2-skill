# -*- coding: utf-8 -*-
"""빌드 가이드 접기/펼치기 테스트 (가짜 tkinter).

빌드는 한 번 정하면 그대로 가고 아이템 감정은 계속 쓰므로,
직업·빌드·액트·가이드 패널을 접어 감정 패널만 남길 수 있어야 한다.
"""

import json
import os
import unittest

import ui_fixture


class GuideToggleTest(ui_fixture.FakeTkUiTest):
    def test_starts_open(self):
        self.assertTrue(self.app.guide_open)
        self.assertIn("빌드 접기", self.app.guide_toggle_btn.options["text"])
        for frame in self.app._guide_frames():
            self.assertTrue(frame.winfo_ismapped())
        self.assertTrue(self.app.item_panel.winfo_ismapped())

    def test_collapse_hides_guide_keeps_item_panel(self):
        self.app.guide_toggle_btn.invoke()

        self.assertFalse(self.app.guide_open)
        self.assertIn("빌드 펼치기", self.app.guide_toggle_btn.options["text"])
        for frame in self.app._guide_frames():
            self.assertFalse(frame.winfo_ismapped())
        # 아이템 감정 패널과 자동 감지는 그대로 살아 있다
        self.assertTrue(self.app.item_panel.winfo_ismapped())
        self.assertTrue(self.app.eval_on)
        self.assertTrue(self.app.auto_clip_var.get())
        self.assertEqual(self.app.full.rowcfg[5]["weight"], 0)

    def test_expand_restores_guide(self):
        self.app.toggle_guide()
        self.app.toggle_guide()

        self.assertTrue(self.app.guide_open)
        for frame in self.app._guide_frames():
            self.assertTrue(frame.winfo_ismapped())
        self.assertEqual(self.app.full.rowcfg[5]["weight"], 2)

    def test_evaluation_still_works_while_collapsed(self):
        self.app.toggle_guide()
        self.app.on_sample()
        self.assertIsNotNone(self.app.last_eval)
        self.assertIn("먹어", self.app.status_var.get() + self.app.item_text.get())

    def test_collapse_shrinks_window_less_than_guide_height(self):
        # 접을 때 창은 가이드 높이의 60%만 줄어서 감정 패널이 커진다.
        class Frame:
            def winfo_height(self):
                return 100
        self.root.geometry("500x900+10+10")
        self.app.guide_open = False
        self.app._resize_for_guide([Frame()] * 4)
        self.assertEqual(self.root.geometry(), "500x660+10+10")
        self.app.guide_open = True
        self.app._resize_for_guide([Frame()] * 4)
        self.assertEqual(self.root.geometry(), "500x900+10+10")

    def test_collapsed_state_saved(self):
        self.app.toggle_guide()
        self.app.on_close()
        path = os.path.join(self.appdata, "PoE2DuelistHelper", "settings.json")
        with open(path, encoding="utf-8") as fh:
            saved = json.load(fh)
        self.assertFalse(saved["guide_open"])


if __name__ == "__main__":
    unittest.main()
