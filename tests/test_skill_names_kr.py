# -*- coding: utf-8 -*-
"""스킬·보조 젬 한글명이 실제 게임(카카오 한국어판 1.0) 이름인지 고정한다.

출처: poe2way 스킬/보조 젬 목록(게임 1.0.0, 한글+영문 병기),
poe2db.tw/kr, 사용자 게임 화면 캡처(지진·뼈 박살·몰려오는 강타·
녹아내린 용광로).
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from poe2_helper import builds_extra, data, present


def _all_text(build):
    parts = [build["name"], build["short"], build["tagline"],
             build["focus"], build.get("gear_note", "")]
    for stage in build["stages"].values():
        parts.append(stage["headline"])
        for skill in stage["skills"]:
            parts.append(skill["name"])
            parts.extend(skill["supports"])
            parts.append(skill.get("note", ""))
        for key in ("spirit", "combo", "passives", "ascendancy",
                    "gear", "notes"):
            parts.extend(stage[key])
    return "\n".join(parts)


class WarriorSkillNamesTest(unittest.TestCase):
    def test_capture_names_are_official(self):
        # 사용자 캡처 확정: 지진 / 뼈 박살 / 몰려오는 강타 / 녹아내린 용광로
        text = "\n".join(_all_text(b) for b in builds_extra.WARRIOR_BUILDS)
        self.assertIn("몰려오는 강타 (Rolling Slam)", text)
        self.assertIn("뼈 박살 (Boneshatter)", text)
        self.assertIn("지진 (Earthquake)", text)
        for wrong in ("구르는 강타", "굴러오는 강타", "뼈 분쇄"):
            self.assertNotIn(wrong, text)

    def test_warrior_skill_and_support_names(self):
        expected = {
            "산산조각 (Sunder)", "지면 분쇄 (Earthshatter)",
            "대장간 망치 (Forge Hammer)", "방어구 파괴자 (Armour Breaker)",
            "방패의 벽 (Shield Wall)", "보강하는 함성 (Fortifying Cry)",
            "도약 강타 (Leap Slam)",
            "방패 돌진 (Shield Charge)", "충격파 토템 (Shockwave Totem)",
            "완벽한 타격 (Perfect Strike)", "지옥불 함성 (Infernal Cry)",
            "범위 확대 II (Magnified Area II)",
            "전쟁의 주먹 II (Fist of War II)", "여진 II (Aftershock II)",
        }
        seen = set()
        for build in builds_extra.WARRIOR_BUILDS:
            for stage in build["stages"].values():
                for skill in stage["skills"]:
                    seen.add(skill["name"])
                    seen.update(skill["supports"])
                    # 확인 불가로 * 표시한 것만 허용한다.
                    allowed = {"긴급 토템 I* (Urgent Totems I)",
                               "튼튼한 토템 I* (Hardy Totems I)",
                               "메아리치는 함성* (Echoing Cry)",
                               "위협* (Intimidate)",
                               "카옴의 광기* (Kaom's Madness)",
                               "리그왈드의 흉포* (Rigwald's Ferocity)",
                               "덮치기* (Pounce)", "사나운 포효* (Ferocious Roar)", "조상의 함성* (Ancestral Cry)",
                               "Close Combat II* → 카옴의 광기* (Kaom's Madness)",
                               "Defy II*", "Close Combat II*", "Rage III*",
                               "Efficiency II*", "Lifetap*", "Prolonged Duration II*",
                               "Seismic Upheaval* → Vorana's Siege* 추가"}
                    if skill["name"] not in allowed:
                        self.assertNotIn("*", skill["name"], skill["name"])
                    for support in skill["supports"]:
                        if support not in allowed:
                            self.assertNotIn("*", support, support)
        self.assertTrue(expected <= seen, expected - seen)

    def test_main_skill_line_uses_official_names(self):
        self.assertIn("몰려오는 강타",
                      present.main_skill_line("sunder_titan", "act1"))
        self.assertIn("산산조각",
                      present.main_skill_line("sunder_titan", "act3_4"))
        self.assertIn("방패의 벽",
                      present.main_skill_line("shield_wall_warbringer",
                                              "act3_4"))


class ExtraBuildSkillNamesTest(unittest.TestCase):
    # 예전에 틀렸던 표기가 신규 빌드 어디에도 남아 있으면 안 된다.
    WRONG = ("갈바닉", "스톰블라스트", "아이스 샷", "소이탄", "동토 볼트",
             "파쇄 탄환", "번개 막대", "얼음 사격", "토네이도 사격",
             "감전 화살", "전압 표식", "독성 성장", "야생 수호자",
             "야수 길들이기", "저격수의 표식", "폭풍 창", "동결 일제사격",
             "소용돌이 강습", "죽음의 손바닥", "빙하 균열", "폭풍 종",
             "독사 일격", "에테르 칼날", "역병 일제사격", "그림자 강습",
             "얽힘", "난동", "맹렬한 강타", "재앙 보행", "조상 전사 토템",
             "잔혹함 I", "잔혹함 II", "조상 부름", "광란의 먹이", "소환수 확산",
             "신경 자극", "집중 범위", "얼음 이빨", "빠른 탄창",
             "바람 무용수", "유령 무용수", "시드는 존재감", "마나 잔재")

    def test_no_wrong_names_in_extra_builds(self):
        for build in builds_extra.EXTRA_BUILDS:
            text = _all_text(build)
            for wrong in self.WRONG:
                self.assertNotIn(wrong, text, f"{build['id']}: {wrong}")

    def test_only_unconfirmed_names_keep_star(self):
        # 정식 한글명을 확인 못 한 스킬·보조만 * 표시를 유지한다.
        # 짧은 퓨즈 II (Short Fuse II)는 정식명 확인 완료라 *가 없어야 한다.
        starred = []
        for build in builds_extra.EXTRA_BUILDS:
            for stage in build["stages"].values():
                for skill in stage["skills"]:
                    if "*" in skill["name"]:
                        starred.append(skill["name"])
                    starred.extend(s for s in skill["supports"] if "*" in s)
        self.assertEqual(set(starred), {
            "Brambleslam*", "Seismic Upheaval*",
            "긴급 토템 I* (Urgent Totems I)",
            "리그왈드의 흉포* (Rigwald's Ferocity)",
            "메아리치는 함성* (Echoing Cry)",
            "박격포 대포* (Mortar Cannon)", "위협* (Intimidate)",
            "지원 사격* (Supporting Fire)",
            "충전 조절* (Charge Regulation)",
            "카옴의 광기* (Kaom's Madness)",
            "투영된 신기루* (Projected Mirage)",
            "튼튼한 토템 I* (Hardy Totems I)",
            "덮치기* (Pounce)", "사나운 포효* (Ferocious Roar)", "조상의 함성* (Ancestral Cry)",
            "Close Combat II* → 카옴의 광기* (Kaom's Madness)",
            "Defy II*", "Close Combat II*", "Rage III*",
            "Efficiency II*", "Lifetap*", "Prolonged Duration II*",
            "Seismic Upheaval* → Vorana's Siege* 추가",
        })
        text = "\n".join(_all_text(b) for b in builds_extra.EXTRA_BUILDS)
        self.assertIn("짧은 퓨즈 II (Short Fuse II)", text)
        self.assertNotIn("짧은 도화선", text)

    def test_build_names_use_official_skill_names(self):
        names = {b["id"]: b["name"] for b in data.BUILDS}
        self.assertIn("산산조각", names["sunder_titan"])
        self.assertIn("방패의 벽", names["shield_wall_warbringer"])
        self.assertIn("태풍 파열", names["stormblast_tactician"])
        self.assertIn("얼음 화살", names["ice_shot_deadeye"])
        self.assertIn("선회 공격", names["whirling_martial_artist"])
        self.assertIn("맹독 타격", names["viper_strike_infiltrator"])


if __name__ == "__main__":
    unittest.main()
