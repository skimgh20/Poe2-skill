# -*- coding: utf-8 -*-
"""회귀 테스트: 빌드 목록 다시 그리기가 tkinter 의 frame.children 을 깨지 않아야 한다.

예전 `_clear_children` 은 `frame.children = []` 로 내부 dict 를 list 로 덮어썼다.
실제 tkinter 에서는 다음 `tk.Radiobutton(box, ...)` 생성 시 `_setup` 안에서
`TypeError: list indices must be integers or slices, not str` 로 앱이 죽었다
(Windows .exe 실행 중 직업을 바꾸면 바로 크래시).

여기서는 tests/fake_tk.py 스텁(master.children = dict)으로 같은 조건을 재현해
- build_box.children 이 dict 로 유지되는지
- 다시 그릴 때 이전 버튼이 실제로 destroy 되어 쌓이지 않는지
- 직업을 여러 번 바꿔도 dict/위젯 수가 일관적인지
를 확인한다.
"""

import os
import unittest

import ui_fixture
from ui_fixture import FakeTkUiTest


class ClearChildrenRegressionTest(FakeTkUiTest):
    def test_build_box_children_is_dict_before_and_after(self):
        box = self.app.build_box
        self.assertIsInstance(box.children, dict,
                              "fake tkinter 가 실제와 같은 dict 여야 회귀를 잡을 수 있다")

        # 직업을 바꿔 빌드 목록을 다시 그린다(크래시 지점).
        for class_id in self.ui.data.CLASS_IDS:
            self.app.class_var.set(class_id)
            self.app.on_class_change()
            self.assertIsInstance(
                box.children, dict,
                f"on_class_change({class_id}) 후 build_box.children 이 dict 가 아님: "
                f"{type(box.children).__name__}")

        # 다시 그리기를 한 번 더(같은 직업 재선택 경로).
        self.app._render_build_options()
        self.assertIsInstance(box.children, dict,
                              "_render_build_options 후 build_box.children 이 dict 가 아님")

    def test_render_does_not_accumulate_stale_children(self):
        box = self.app.build_box
        self.app.class_var.set(self.ui.data.CLASS_IDS[0])
        self.app.on_class_change()
        first = list(box.winfo_children())
        first_count = len(first)

        self.app.on_class_change()
        second = list(box.winfo_children())

        self.assertEqual(len(second), first_count,
                         "다시 그린 뒤에도 이전 버튼이 남아 쌓였다")
        self.assertEqual(len(box.children), first_count)
        for old in first:
            self.assertNotIn(old, second, "이전 빌드 버튼이 destroy 되지 않았다")

    def test_render_buttons_match_current_class_builds(self):
        box = self.app.build_box
        for class_id in self.ui.data.CLASS_IDS:
            self.app.class_var.set(class_id)
            self.app.on_class_change()
            builds = self.ui.data.builds_for_class(class_id)
            self.assertEqual(len(box.winfo_children()), len(builds),
                             f"{class_id}: 빌드 버튼 수가 빌드 수와 다르다")
            self.assertEqual(len(self.app.build_buttons), len(builds))
            for build in builds:
                self.assertIn(build["id"], self.app.build_buttons)

    def test_clear_children_does_not_reassign_children_attribute(self):
        """소스 수준 확인 — frame.children 에 값을 대입하지 않는다."""
        import inspect
        source = inspect.getsource(self.ui.DuelistHelperApp._clear_children)
        self.assertNotIn(".children =", source,
                         "_clear_children 이 frame.children 을 덮어쓰면 안 된다")
        self.assertIn("winfo_children", source,
                      "_clear_children 은 winfo_children 으로 자식을 찾아야 한다")

    def test_eval_toggle_and_class_change_together(self):
        """감별 패널 갱신과 직업 변경을 번갈아 해도 죽지 않는다."""
        for class_id in self.ui.data.CLASS_IDS:
            self.app.class_var.set(class_id)
            self.app.on_class_change()
            self.app.set_eval_enabled(False)
            self.app.set_eval_enabled(True)
        self.assertIsInstance(self.app.build_box.children, dict)


if __name__ == "__main__":
    unittest.main()
