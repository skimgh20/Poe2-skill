# -*- coding: utf-8 -*-
"""먹어/보관/버려 판정과 패시브 순서 표시 테스트."""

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
        self.assertTrue(ev.action.startswith("🟢 먹어"))
        self.assertEqual(ev.action_short, "🟢 먹어")
        self.assertIn("먹어", present.evaluation_text(ev))

    def test_trash_item_says_discard(self):
        ev = evaluate(parse_item(samples.KO_TRASH_RING), "bleed_cyclone")
        self.assertTrue(ev.action.startswith("🔴 버려"))
        self.assertIn("버려", present.evaluation_text(ev))

    def test_unknown_mods_hold_judgement(self):
        text = samples.KO_TRASH_RING + "알 수 없는 신규 옵션 +10\n또 다른 신규 옵션 +20\n"
        ev = evaluate(parse_item(text), "bleed_cyclone")
        self.assertIn("판단 보류", ev.action)
        rendered = present.evaluation_text(ev)
        self.assertIn("인식 못한 옵션 3개", rendered)
        self.assertIn("알 수 없는 신규 옵션", rendered)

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


if __name__ == "__main__":
    unittest.main()
