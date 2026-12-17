# -*- coding: utf-8 -*-
"""패시브 본 트리·전직 트리 줌/이동 검사 (가짜 tkinter)."""
import types
import unittest

from ui_fixture import FakeTkUiTest


def _event(x=240, y=80, delta=120):
    return types.SimpleNamespace(x=x, y=y, delta=delta)


class TreeZoomTest(FakeTkUiTest):
    def setUp(self):
        super().setUp()
        self.app.set_view("tree")
        self.app._draw_tree()
        self.app._draw_ascendancy()

    def _capture_asc_texts(self):
        texts = []
        orig = self.app.asc_canvas.create_text

        def capture(*args, **kw):
            if kw.get("text"):
                texts.append(kw["text"])
            return orig(*args, **kw)

        self.app.asc_canvas.create_text = capture
        return texts

    # --- 전직 트리 -------------------------------------------------------
    def test_asc_canvas_has_wheel_drag_and_double_click_bindings(self):
        for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>",
                    "<ButtonPress-1>", "<B1-Motion>", "<ButtonRelease-1>",
                    "<Double-Button-1>"):
            self.assertIn(seq, self.app.asc_canvas.bindings, seq)

    def test_asc_buttons_zoom_and_reset(self):
        self.assertEqual(self.app._asc_zoom, 1.0)
        self.app.asc_zoom_in_btn.invoke()
        self.assertGreater(self.app._asc_zoom, 1.0)
        zoomed = self.app._asc_zoom
        self.app.asc_zoom_out_btn.invoke()
        self.assertLess(self.app._asc_zoom, zoomed)
        self.app.asc_zoom_in_btn.invoke()
        self.app.asc_reset_btn.invoke()
        self.assertEqual(self.app._asc_zoom, 1.0)
        self.assertIsNotNone(self.app._asc_cx)  # 전체 보기 중심으로 다시 그림

    def test_asc_wheel_zooms_toward_cursor(self):
        cx_before = self.app._asc_cx
        # 중심보다 오른쪽에서 휠을 올리면 그쪽으로 중심이 이동해야 한다.
        result = self.app._asc_wheel(_event(x=440, y=80, delta=120))
        self.assertEqual(result, "break")
        self.assertGreater(self.app._asc_zoom, 1.0)
        self.assertGreater(self.app._asc_cx, cx_before)
        self.app._asc_wheel(_event(x=440, y=80, delta=-120))
        self.assertAlmostEqual(self.app._asc_zoom, 1.0)

    def test_asc_drag_pans_and_release_stops(self):
        cx_before, cy_before = self.app._asc_cx, self.app._asc_cy
        self.app.asc_canvas.bindings["<ButtonPress-1>"](_event(x=100, y=80))
        self.app._asc_drag_move(_event(x=150, y=110))
        # 오른쪽·아래로 끌면 트리가 따라오므로 중심 좌표는 반대로 간다.
        self.assertLess(self.app._asc_cx, cx_before)
        self.assertLess(self.app._asc_cy, cy_before)
        self.app.asc_canvas.bindings["<ButtonRelease-1>"](_event(x=150, y=110))
        self.assertIsNone(self.app._asc_drag)

    def test_asc_zoom_is_clamped(self):
        for _ in range(30):
            self.app._asc_zoom_by(1.4)
        self.assertEqual(self.app._asc_zoom, 6.0)
        for _ in range(30):
            self.app._asc_zoom_by(1 / 1.4)
        self.assertEqual(self.app._asc_zoom, 0.6)

    def test_asc_labels_expand_when_zoomed(self):
        # 찍은 전직 노드가 있는 구간에서는 전체 보기에 찍은 이름만 보인다.
        self.app.stage_key = "act2"
        texts = self._capture_asc_texts()
        self.app._draw_ascendancy()
        fit_texts = set(texts)
        texts.clear()
        self.app._asc_zoom_by(2.0)
        zoom_texts = set(texts)
        # 확대하면 안 찍은 큰 노드 이름까지 보여서 선택지를 읽을 수 있다.
        self.assertGreater(len(zoom_texts), len(fit_texts))
        self.assertIn("2.0×", zoom_texts)

    def test_asc_view_resets_when_ascendancy_changes(self):
        self.app._asc_zoom_by(2.0)
        self.assertEqual(self.app._asc_zoom, 2.0)
        # 다른 전직(나이트)으로 바꾸면 옛 확대 위치를 버리고 전체 보기.
        self.app.build_id = "knight_squire"
        self.app._draw_ascendancy()
        self.assertEqual(self.app._asc_zoom, 1.0)

    def test_asc_view_resets_between_new_builds(self):
        # 새 직업 빌드는 BUILD_ASCENDANCY에 없어서 예전에는 전직이 바뀌어도
        # 옛 확대 위치가 남았다. 실제 전직 ID로 판단해야 한다.
        self.app.build_id = "sunder_titan"
        self.app._draw_ascendancy()
        self.app._asc_zoom_by(2.0)
        self.assertEqual(self.app._asc_zoom, 2.0)
        self.app.build_id = "shield_wall_warbringer"
        self.app._draw_ascendancy()
        self.assertEqual(self.app._asc_zoom, 1.0)

    def test_titan_asc_labels_visible_before_ascendancy(self):
        # 액트 1(전직 전)에도 타이탄 큰 노드 이름이 보여야 한다.
        # 흰 점만 보이면 게임 전직 트리와 대조할 수 없다.
        self.app.build_id = "sunder_titan"
        self.app.stage_key = "act1"
        texts = self._capture_asc_texts()
        self.app._draw_ascendancy()
        for name in ("Titan", "Earthbreaker", "Hulking Form",
                     "Ancestral Empowerment"):
            self.assertIn(name, texts)

    # --- 본 트리 ---------------------------------------------------------
    def test_tree_buttons_zoom_and_reset(self):
        # 처음에는 시작 구역 길이 확대돼 보인다(게임처럼).
        fit_scale = self.app._tree_scale
        self.assertIsNotNone(fit_scale)
        self.app.tree_zoom_in_btn.invoke()
        self.assertGreater(self.app._tree_scale, fit_scale)
        self.app.tree_zoom_out_btn.invoke()
        self.assertAlmostEqual(self.app._tree_scale, fit_scale)
        self.app.tree_zoom_in_btn.invoke()
        # "전체 보기"는 본 트리 전체라 시작 구역보다 훨씬 작게 보인다.
        self.app.tree_reset_btn.invoke()
        self.assertIsNotNone(self.app._tree_scale)
        self.assertLess(self.app._tree_scale, fit_scale / 3)

    def test_tree_view_recenters_on_build_change(self):
        # 빌드를 바꾸면 옛 직업 구역이 아니라 새 빌드 시작 구역으로 연다.
        self.app.build_id = "sunder_titan"
        self.app.stage_key = "act1"
        self.app._draw_tree()
        # 워리어 시작점(-1271, 733) 근처가 화면 중심이어야 한다.
        self.assertLess(abs(self.app._tree_cx - (-1271)), 2500)
        self.assertLess(abs(self.app._tree_cy - 733), 2500)
        self.assertGreater(self.app._tree_scale, 0.03)

    def test_tree_wheel_zooms_toward_cursor(self):
        scale_before = self.app._tree_scale
        cx_before = self.app._tree_cx
        result = self.app._tree_wheel(_event(x=440, y=400, delta=120))
        self.assertEqual(result, "break")
        self.assertGreater(self.app._tree_scale, scale_before)
        self.assertGreater(self.app._tree_cx, cx_before)


if __name__ == "__main__":
    unittest.main()
