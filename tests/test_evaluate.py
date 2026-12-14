# -*- coding: utf-8 -*-
"""아이템 평가(빌드 적합도) 테스트."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from poe2_helper import data, samples
from poe2_helper.evaluate import VERDICTS, evaluate
from poe2_helper.items import parse_item


def ev(text, build):
    return evaluate(parse_item(text), build)


class WeaponEvaluationTest(unittest.TestCase):
    def test_physical_weapon_best_for_bleed_build(self):
        e = ev(samples.KO_WEAPON_2H, "bleed_cyclone")
        self.assertEqual(e.verdict, VERDICTS[3])
        self.assertGreater(e.ratio, 0.70)

    def test_same_weapon_scores_lower_for_cold_build(self):
        bleed = ev(samples.KO_WEAPON_2H, "bleed_cyclone")
        arctic = ev(samples.KO_WEAPON_2H, "arctic_cyclone")
        self.assertGreater(bleed.ratio, arctic.ratio)

    def test_cold_weapon_best_for_arctic_build(self):
        arctic = ev(samples.KO_WEAPON_COLD, "arctic_cyclone")
        bleed = ev(samples.KO_WEAPON_COLD, "bleed_cyclone")
        self.assertGreater(arctic.ratio, bleed.ratio)
        self.assertIn(arctic.verdict, (VERDICTS[2], VERDICTS[3]))

    def test_english_weapon_graded(self):
        e = ev(samples.EN_WEAPON, "bleed_cyclone")
        self.assertEqual(e.verdict, VERDICTS[3])
        self.assertAlmostEqual(e.ratio, 1.0, delta=0.12)

    def test_weapon_without_damage_mods_is_not_graduation(self):
        text = (
            "아이템 종류: 양손 검\n아이템 희귀도: 희귀\n빛나는 검\n대형 검\n--------\n"
            "요구사항:\n레벨: 40\n--------\n아이템 레벨: 45\n--------\n"
            "물리 피해: 40-70\n초당 공격 횟수: 1.40\n--------\n"
            "최대 생명력 +40\n화염 저항 +20%\n"
        )
        e = ev(text, "bleed_cyclone")
        self.assertLessEqual(e.rank, 1)
        self.assertIn("피해 증가/추가", e.missing)

    def test_higher_roll_scores_higher(self):
        low = samples.EN_WEAPON.replace("168% increased Physical Damage", "70% increased Physical Damage")
        high = samples.EN_WEAPON
        self.assertGreater(ev(high, "bleed_cyclone").ratio, ev(low, "bleed_cyclone").ratio)


class ArmourEvaluationTest(unittest.TestCase):
    def test_good_boots_for_all_builds(self):
        for build_id in data.BUILD_IDS:
            e = ev(samples.KO_BOOTS, build_id)
            self.assertEqual(e.verdict, VERDICTS[3], f"{build_id}: {e.verdict_line()}")
            self.assertEqual(e.missing, [])

    def test_boots_without_move_speed_capped(self):
        text = samples.KO_BOOTS.replace("이동 속도 30% 증가\n", "")
        e = ev(text, "bleed_cyclone")
        self.assertIn("이동 속도", e.missing)
        self.assertLessEqual(e.rank, 2)

    def test_body_armour_life_and_res(self):
        e = ev(samples.KO_BODY, "knight_squire")
        self.assertGreaterEqual(e.rank, 2)
        self.assertAlmostEqual(e.item.value("life"), 95)

    def test_trash_item_is_shop_food(self):
        for build_id in data.BUILD_IDS:
            e = ev(samples.KO_TRASH_RING, build_id)
            self.assertEqual(e.verdict, VERDICTS[0])
            self.assertLess(e.ratio, 0.28)
            self.assertTrue(e.missing)


class RingAndBuildBiasTest(unittest.TestCase):
    def test_physical_ring_favours_bleed(self):
        bleed = ev(samples.KO_RING, "bleed_cyclone")
        arctic = ev(samples.KO_RING, "arctic_cyclone")
        self.assertGreater(bleed.ratio, arctic.ratio)

    def test_companion_mod_favours_knight(self):
        text = (
            "아이템 종류: 목걸이\n아이템 희귀도: 희귀\n종자의 인장\n금 목걸이\n--------\n"
            "요구사항:\n레벨: 60\n--------\n아이템 레벨: 75\n--------\n"
            "최대 생명력 +60\n소환수 피해 30% 증가\n모든 원소 저항 +10%\n"
        )
        knight = ev(text, "knight_squire")
        bleed = ev(text, "bleed_cyclone")
        self.assertGreater(knight.ratio, bleed.ratio)

    def test_evaluation_reports_matched_and_missing(self):
        e = ev(samples.KO_BOOTS, "arctic_cyclone")
        labels = [label for label, _score in e.matched]
        self.assertIn("이동 속도", labels)
        self.assertIn("최대 생명력", labels)
        self.assertEqual(e.missing, [])

    def test_max_score_never_zero(self):
        e = ev(samples.KO_TRASH_RING, "arctic_cyclone")
        self.assertGreater(e.max_score, 0)
        self.assertGreaterEqual(e.ratio, 0.0)

    def test_unknown_build_falls_back(self):
        e = ev(samples.KO_BOOTS, "does-not-exist")
        self.assertIn(e.verdict, VERDICTS)


if __name__ == "__main__":
    unittest.main()
