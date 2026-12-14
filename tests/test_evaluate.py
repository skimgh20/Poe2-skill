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


class WitchEvaluationTest(unittest.TestCase):
    """위치 빌드: 소환수(인퍼널리스트) · 카오스 지속(리치) · 물리 주문(블러드 메이지)."""

    def test_minion_sceptre_best_for_infernalist(self):
        sceptre = ev(samples.KO_WITCH_SCEPTRE, "minion_infernalist")
        lich = ev(samples.KO_WITCH_SCEPTRE, "ed_contagion_lich")
        blood = ev(samples.KO_WITCH_SCEPTRE, "exsang_bloodmage")
        self.assertEqual(sceptre.verdict, VERDICTS[3])
        self.assertGreater(sceptre.ratio, 0.85)
        self.assertGreater(sceptre.ratio, lich.ratio)
        self.assertGreater(sceptre.ratio, blood.ratio)
        self.assertEqual(sceptre.missing, [])
        self.assertEqual(sceptre.class_id, "witch")

    def test_chaos_wand_best_for_lich(self):
        lich = ev(samples.KO_WITCH_WAND, "ed_contagion_lich")
        blood = ev(samples.KO_WITCH_WAND, "exsang_bloodmage")
        minion = ev(samples.KO_WITCH_WAND, "minion_infernalist")
        self.assertEqual(lich.verdict, VERDICTS[3])
        self.assertGreater(lich.ratio, blood.ratio)
        self.assertGreater(lich.ratio, minion.ratio)

    def test_english_chaos_wand_matches_korean(self):
        ko = ev(samples.KO_WITCH_WAND, "ed_contagion_lich")
        en = ev(samples.EN_WITCH_WAND, "ed_contagion_lich")
        self.assertAlmostEqual(ko.ratio, en.ratio, delta=0.05)
        self.assertEqual(en.verdict, VERDICTS[3])

    def test_physical_spell_staff_best_for_blood_mage(self):
        blood = ev(samples.KO_WITCH_STAFF, "exsang_bloodmage")
        lich = ev(samples.KO_WITCH_STAFF, "ed_contagion_lich")
        self.assertEqual(blood.verdict, VERDICTS[3])
        self.assertGreater(blood.ratio, lich.ratio)
        notes = " ".join(blood.notes)
        self.assertIn("고정", notes)  # 핀 축적 옵션을 짚어 준다

    def test_minion_helmet_best_for_infernalist(self):
        minion = ev(samples.EN_WITCH_HELMET, "minion_infernalist")
        lich = ev(samples.EN_WITCH_HELMET, "ed_contagion_lich")
        self.assertEqual(minion.verdict, VERDICTS[3])
        self.assertGreater(minion.ratio, lich.ratio)
        self.assertEqual(minion.missing, [])

    def test_focus_good_for_lich(self):
        focus = ev(samples.KO_WITCH_FOCUS, "ed_contagion_lich")
        self.assertGreaterEqual(focus.rank, 2)
        self.assertIn(focus.verdict, (VERDICTS[2], VERDICTS[3]))

    def test_duelist_sword_is_junk_for_witch(self):
        for build_id in ("minion_infernalist", "ed_contagion_lich", "exsang_bloodmage"):
            e = ev(samples.KO_WEAPON_2H, build_id)
            self.assertEqual(e.rank, 0, f"{build_id}: {e.verdict_line()}")
            self.assertIn("딜 옵션이 없습니다", " ".join(e.notes))

    def test_witch_wand_is_junk_for_duelist(self):
        for build_id in ("arctic_cyclone", "bleed_cyclone", "knight_squire", "charged_slash"):
            e = ev(samples.KO_WITCH_WAND, build_id)
            self.assertLessEqual(e.rank, 1, f"{build_id}: {e.verdict_line()}")

    def test_minion_weapon_without_minion_mods_loses_keys(self):
        e = ev(samples.KO_WITCH_FOCUS, "minion_infernalist")
        self.assertIn("소환수 스킬 레벨", e.missing)

    def test_witch_notes_explain_es_for_lich(self):
        plain_body = samples.KO_BODY  # 방어도 갑옷, ES 없음
        e = ev(plain_body, "ed_contagion_lich")
        self.assertIn("에너지 보호막", " ".join(e.notes))

    def test_build_switch_reevaluates_witch_item(self):
        boots = ev(samples.KO_BOOTS, "minion_infernalist")
        self.assertEqual(boots.verdict, VERDICTS[3])
        self.assertEqual(boots.missing, [])


if __name__ == "__main__":
    unittest.main()
