# -*- coding: utf-8 -*-
"""메뉴 탭(빌드/아이템/둘 다) 테스트 (가짜 tkinter).

빌드는 한 번 정하면 그대로 가고 아이템 감정은 계속 쓰므로,
메뉴를 눌러 빌드만·아이템만·둘 다 화면을 바꿔 창을 작게 쓸 수 있어야 한다.
"""

import json
import os
import unittest

import ui_fixture

GOLD = "#D4AF37"


class ViewTabTest(ui_fixture.FakeTkUiTest):
    def test_starts_both(self):
        self.assertEqual(self.app.view_mode, "both")
        self.assertEqual(self.app.view_buttons["both"].options["bg"], GOLD)
        for frame in self.app._guide_frames():
            self.assertTrue(frame.winfo_ismapped())
        self.assertTrue(self.app.item_panel.winfo_ismapped())

    def test_item_tab_hides_guide_keeps_item_panel(self):
        self.app.view_buttons["item"].invoke()

        self.assertEqual(self.app.view_mode, "item")
        self.assertEqual(self.app.view_buttons["item"].options["bg"], GOLD)
        for frame in self.app._guide_frames():
            self.assertFalse(frame.winfo_ismapped())
        # 아이템 감정 패널과 자동 감지는 그대로 살아 있다
        self.assertTrue(self.app.item_panel.winfo_ismapped())
        self.assertTrue(self.app.eval_on)
        self.assertTrue(self.app.auto_clip_var.get())
        self.assertEqual(self.app.full.rowcfg[5]["weight"], 0)
        self.assertEqual(self.app.full.rowcfg[6]["weight"], 3)

    def test_build_tab_hides_item_panel(self):
        self.app.set_view("build")

        self.assertEqual(self.app.view_mode, "build")
        for frame in self.app._guide_frames():
            self.assertTrue(frame.winfo_ismapped())
        self.assertFalse(self.app.item_panel.winfo_ismapped())
        self.assertEqual(self.app.full.rowcfg[6]["weight"], 0)

    def test_back_to_both_restores_all(self):
        self.app.set_view("item")
        self.app.set_view("both")

        self.assertEqual(self.app.view_mode, "both")
        for frame in self.app._guide_frames():
            self.assertTrue(frame.winfo_ismapped())
        self.assertTrue(self.app.item_panel.winfo_ismapped())
        self.assertEqual(self.app.full.rowcfg[5]["weight"], 2)

    def test_evaluation_still_works_on_item_tab(self):
        self.app.set_view("item")
        self.app.on_sample()
        self.assertIsNotNone(self.app.last_eval)
        self.assertIn("확정", self.app.status_var.get() + self.app.item_text.get())

    def test_item_tab_shrinks_window_less_than_guide_height(self):
        # 아이템 화면으로 갈 때 창은 가이드 높이의 60%만 줄어서 감정 패널이 커진다.
        class Frame:
            def winfo_height(self):
                return 100
        self.root.geometry("500x900+10+10")
        self.app.view_mode = "item"
        self.app._resize_for_view([Frame()] * 4, was_item_only=False)
        self.assertEqual(self.root.geometry(), "500x660+10+10")
        self.app.view_mode = "both"
        self.app._resize_for_view([Frame()] * 4, was_item_only=True)
        self.assertEqual(self.root.geometry(), "500x900+10+10")

    def test_view_mode_saved(self):
        self.app.set_view("item")
        self.app.on_close()
        path = os.path.join(self.appdata, "PoE2DuelistHelper", "settings.json")
        with open(path, encoding="utf-8") as fh:
            saved = json.load(fh)
        self.assertEqual(saved["view_mode"], "item")
        self.assertFalse(saved["guide_open"])


if __name__ == "__main__":
    unittest.main()
