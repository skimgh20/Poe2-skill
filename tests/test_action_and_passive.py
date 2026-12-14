# -*- coding: utf-8 -*-
"""확정/임시/버림 판정과 패시브 순서 표시 테스트."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from poe2_helper import present, samples
from poe2_helper.evaluate import evaluate
from poe2_helper.items import parse_item


class ItemActionTest(unittest.TestCase):
    def test_good_item_says_pick_up(self):
        ev = evaluate(parse_item(samples.KO_BOOTS), "arctic_cyclone")
        self.assertTrue(ev.action.startswith("🟢 확정"))
        self.assertEqual(ev.action_short, "🟢 확정")
        self.assertIn("확정", present.evaluation_text(ev))

    def test_trash_item_says_discard(self):
        ev = evaluate(parse_item(samples.KO_TRASH_RING), "bleed_cyclone")
        self.assertTrue(ev.action.startswith("🔴 버림"))
        self.assertIn("버림", present.evaluation_text(ev))

    def test_unknown_mods_become_temporary(self):
        text = samples.KO_TRASH_RING + "알 수 없는 신규 옵션 +10\n또 다른 신규 옵션 +20\n"
        ev = evaluate(parse_item(text), "bleed_cyclone")
        self.assertTrue(ev.action.startswith("🟡 임시"))
        rendered = present.evaluation_text(ev)
        self.assertIn("인식 못한 옵션 3개", rendered)
        self.assertIn("알 수 없는 신규 옵션", rendered)

    def test_screenshot_sword_parses_base_cold_and_requirements(self):
        # 실제 게임 표기: "냉기 피해: 13-18 (cold)" 기본 수치와 한 줄 요구 사항.
        text = """아이템 종류: 양손 검
아이템 희귀도: 마법
얼음 같은 파문 장검
--------
물리 피해: 20-40
냉기 피해: 13-18 (cold)
초당 공격 횟수: 1.40
--------
요구 사항: 레벨 16, 16 힘, 16 민첩
--------
아이템 레벨: 20
--------
출혈 확률 +7%
공격 속도 6.8% 증가
냉기 피해 4.3% 증가
"""
        item = parse_item(text)
        self.assertEqual(item.unknown_lines, [])
        self.assertEqual(item.req_level, 16)
        self.assertEqual(item.req_str, 16)
        self.assertEqual(item.req_dex, 16)
        ev = evaluate(item, "arctic_cyclone")
        self.assertTrue(ev.action_short in ("🟢 확정", "🟡 임시", "🔴 버림"))

    def test_duplicate_mods_are_summed(self):
        item = parse_item(samples.KO_BOOTS + "최대 생명력 +20\n")
        base = parse_item(samples.KO_BOOTS)
        self.assertEqual(item.value("life"), base.value("life") + 20)


class PassiveOrderTest(unittest.TestCase):
    def test_stage_starts_with_now_and_numbered_passives(self):
        text = present.stage_text("bleed_cyclone", "act1")
        self.assertIn("🎯 지금 할 것", text)
        self.assertIn("패시브 1순위", text)
        self.assertIn("찍는 순서", text)
        self.assertIn("1. [1순위]", text)
        self.assertIn("2. [2순위]", text)


class SkillLevelGuideTest(unittest.TestCase):
    def test_every_stage_shows_skill_level_guide(self):
        for stage in ("act1", "act2", "act3_4", "act5_6"):
            text = present.stage_text("charged_slash", stage)
            self.assertIn("스킬 레벨은 몇까지?", text)
        self.assertIn("젬 5레벨", present.stage_text("charged_slash", "act1"))
        self.assertIn("20레벨이 목표", present.stage_text("charged_slash", "act5_6"))


if __name__ == "__main__":
    unittest.main()
