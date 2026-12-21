# -*- coding: utf-8 -*-
"""워리어 보조 젬이 원본 가이드의 스킬에 붙어 있는지 고정한다.

산산조각 타이탄 출처: ConquestCapped Sunder Titan 가이드
(https://conquestcapped.com/guides/path-of-exile-2/sunder-titan-build/).
원소 병기 II는 몰려오는 강타가 아니라 대장간 망치 보조다.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from poe2_helper import builds_extra


def _skills(build, stage):
    return {s["name"]: s["supports"]
            for s in build["stages"][stage]["skills"]}


class SunderTitanSupportsTest(unittest.TestCase):
    def test_early_stages_match_guide(self):
        for stage in ("act1", "act2"):
            skills = _skills(builds_extra.SUNDER_TITAN, stage)
            self.assertEqual(skills["몰려오는 강타 (Rolling Slam)"],
                             ["목전 I (Brink I)", "빠른 공격 I (Rapid Attacks I)"])
            self.assertEqual(skills["뼈 박살 (Boneshatter)"],
                             ["충돌 충격파 (Impact Shockwave)",
                              "범위 확대 I (Magnified Area I)"])
            self.assertEqual(skills["메이스 타격 (Mace Strike)"],
                             ["범위 집중 (Concentrated Area)",
                              "빠른 공격 I (Rapid Attacks I)"])
            self.assertEqual(
                skills["완벽한 타격 (Perfect Strike)"],
                ["빠른 공격 I (Rapid Attacks I)",
                 "기회의 창 I (Window of Opportunity I)"])
            self.assertEqual(
                skills["지옥불 함성 (Infernal Cry)"],
                ["끈기 (Tireless)", "격노하는 함성 (Raging Cry)"])

    def test_sunder_and_forge_hammer_links(self):
        for stage in ("act3_4",):
            skills = _skills(builds_extra.SUNDER_TITAN, stage)
            self.assertEqual(
                skills["산산조각 (Sunder)"],
                ["범위 확대 II (Magnified Area II)",
                 "전쟁의 주먹 II (Fist of War II)",
                 "여진 II (Aftershock II)",
                 "빠른 공격 II (Rapid Attacks II)",
                 "묵직한 휘두르기 (Heavy Swing)"])
            self.assertEqual(
                skills["대장간 망치 (Forge Hammer)"],
                ["원소 병기 II (Elemental Armament II)",
                 "전쟁의 주먹 II (Fist of War II)",
                 "화염 조율 (Fire Attunement)",
                 "원소 집중 (Elemental Focus)",
                 "원소 관통 (Elemental Penetration)"])


class OtherWarriorSupportsTest(unittest.TestCase):
    def test_no_elemental_armament_on_rolling_slam(self):
        for build in builds_extra.WARRIOR_BUILDS:
            for stage in build["stages"].values():
                for skill in stage["skills"]:
                    if "Rolling Slam" in skill["name"]:
                        self.assertFalse(
                            any("Elemental Armament" in s
                                for s in skill["supports"]),
                            f"{build['id']}: {skill['supports']}")

    def test_shield_builds_supports_match_guides(self):
        war = _skills(builds_extra.SHIELD_WALL_WARBRINGER, "act1")
        self.assertEqual(war["몰려오는 강타 (Rolling Slam)"],
                         ["목전 I (Brink I)"])
        self.assertEqual(war["뼈 박살 (Boneshatter)"],
                         ["충돌 충격파 (Impact Shockwave)"])
        smith = _skills(builds_extra.SHIELD_WALL_SMITH, "act1")
        self.assertEqual(smith["몰려오는 강타 (Rolling Slam)"],
                         ["빠른 공격 I (Rapid Attacks I)",
                          "목전 I (Brink I)"])
        self.assertEqual(smith["뼈 박살 (Boneshatter)"],
                         ["충돌 충격파 (Impact Shockwave)",
                          "범위 확대 I (Magnified Area I)"])
        # 산산조각은 엔드게임 합류 스킬이다. 전쟁의 주먹 II는 출처가 없어 금지.
        war_end = _skills(builds_extra.SHIELD_WALL_WARBRINGER, "act5_6")
        self.assertEqual(war_end["산산조각 (Sunder)"],
                         ["리그왈드의 흉포* (Rigwald's Ferocity)"])
        smith_end = _skills(builds_extra.SHIELD_WALL_SMITH, "act5_6")
        self.assertEqual(smith_end["산산조각 (Sunder)"],
                         ["지속시간 연장 II (Prolonged Duration II)",
                          "빠른 공격 II (Rapid Attacks II)",
                          "격노 III (Rage III)"])
        for build in (builds_extra.SHIELD_WALL_WARBRINGER,
                      builds_extra.SHIELD_WALL_SMITH):
            for stage in ("act1", "act2", "act3_4"):
                self.assertNotIn("산산조각 (Sunder)",
                                 _skills(build, stage))


if __name__ == "__main__":
    unittest.main()
