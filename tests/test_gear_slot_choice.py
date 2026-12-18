# -*- coding: utf-8 -*-
"""반지 등록 시 칸을 직접 고르는지 검사한다.

Ctrl+C 텍스트에는 왼쪽/오른쪽 정보가 없어서, 자동 배정하면 등록할수록
반지 1/2 자리가 바뀐다. 등록 버튼을 누르면 칸 선택 메뉴가 뜨고,
고른 칸만 바뀌어야 한다.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ui_fixture import FakeTkUiTest  # noqa: E402


def ring(name, life):
    return f"""아이템 종류: 반지
아이템 희귀도: 희귀
{name}
금 반지
--------
아이템 레벨: 50
--------
최대 생명력 +{life}
화염 저항 +10%
"""


class GearSlotChoiceTest(FakeTkUiTest):
    def register_via_menu(self, text, menu_index):
        self.app.last_item_text = text
        self.app.on_register_gear()
        menu = self.app.gear_slot_menu
        self.assertIsNotNone(menu.popup_at)
        labels = [c["label"] for c in menu.commands]
        menu.commands[menu_index]["command"]()
        return labels

    def test_ring_registration_asks_slot_and_only_changes_it(self):
        labels = self.register_via_menu(ring("왼쪽 반지", 30), 0)
        self.assertIn("반지 1에 등록", labels[0])
        self.assertIn("빈 칸", labels[0])
        self.assertIn("반지 2에 등록", labels[1])

        labels = self.register_via_menu(ring("오른쪽 반지", 60), 1)
        self.assertIn("지금: 왼쪽 반지", labels[0])

        # 오른쪽 반지를 다시 등록해도 왼쪽은 그대로여야 한다.
        self.register_via_menu(ring("오른쪽 반지", 65), 1)
        gear = self.app.current_gear
        self.assertIn("왼쪽 반지", gear["ring1"])
        self.assertIn("최대 생명력 +30", gear["ring1"])
        self.assertIn("최대 생명력 +65", gear["ring2"])
        self.assertIn("반지 1(왼쪽 반지)", self.app.gear_label.cget("text"))
        self.assertIn("반지 2(오른쪽 반지)", self.app.gear_label.cget("text"))

    def test_gear_grid_toggle_and_slot_click(self):
        app = self.app
        self.assertTrue(app.gear_grid_on)
        self.assertIn("끄기", app.gear_grid_toggle_btn.cget("text"))
        app.on_toggle_gear_grid()
        self.assertFalse(app.gear_grid_on)
        self.assertFalse(app.gear_grid_panel.winfo_ismapped())
        self.assertIn("켜기", app.gear_grid_toggle_btn.cget("text"))
        app.on_toggle_gear_grid()
        self.assertTrue(app.gear_grid_panel.winfo_ismapped())

        # 장비 칸을 직접 눌러 그 칸에만 등록한다.
        app.last_item_text = ring("왼쪽 반지", 30)
        app.on_gear_slot_click("ring1")
        app.last_item_text = ring("오른쪽 반지", 60)
        app.on_gear_slot_click("ring2")
        self.assertIn("왼쪽 반지", app.current_gear["ring1"])
        self.assertIn("오른쪽 반지", app.current_gear["ring2"])
        self.assertIn("반지 1", app.gear_grid_buttons["ring1"].cget("text"))
        self.assertIn("왼쪽 반지", app.gear_grid_buttons["ring1"].cget("text"))

        # 종류가 다른 칸을 누르면 등록하지 않는다.
        app.last_item_text = ring("엉뚱한 반지", 99)
        app.on_gear_slot_click("helmet")
        self.assertNotIn("helmet", app.current_gear)

    def test_weapon_set_tabs_switch_weapon_slots(self):
        app = self.app
        weapon = """아이템 종류: 양손 철퇴
아이템 희귀도: 희귀
첫 세트 망치
참나무 대망치
--------
물리 피해: 30-50
초당 공격 횟수: 1.00
--------
아이템 레벨: 25
--------
물리 피해 50% 증가
"""
        app.last_item_text = weapon
        app.on_gear_slot_click("weapon")
        self.assertIn("첫 세트 망치", app.current_gear["weapon1"])

        app.on_gear_weapon_set(2)
        self.assertIn("무기 2", app.gear_grid_buttons["weapon"].cget("text"))
        self.assertIn("빈 칸", app.gear_grid_buttons["weapon"].cget("text"))
        app.last_item_text = weapon.replace("첫 세트 망치", "둘째 세트 망치")
        app.on_gear_slot_click("weapon")
        self.assertIn("둘째 세트 망치", app.current_gear["weapon2"])
        self.assertIn("첫 세트 망치", app.current_gear["weapon1"])

    def test_gear_grid_detach_and_reattach(self):
        app = self.app
        app.open_gear_window()
        self.assertIsNotNone(app.gear_window)
        self.assertFalse(app.gear_grid_panel.winfo_ismapped())
        # 분리 창에서도 칸 등록이 된다.
        app.last_item_text = ring("분리 반지", 30)
        app.on_gear_slot_click("ring1")
        self.assertIn("분리 반지", app.current_gear["ring1"])
        app.close_gear_window()
        self.assertIsNone(app.gear_window)
        self.assertTrue(app.gear_grid_panel.winfo_ismapped())
        self.assertIn("분리 반지", app.gear_grid_buttons["ring1"].cget("text"))


if __name__ == "__main__":
    unittest.main()
