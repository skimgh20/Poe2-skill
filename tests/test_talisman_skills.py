# -*- coding: utf-8 -*-
"""탈리스만 요구 스킬에는 무기 세트 지시가 명시돼 있는지 검사.

2026-12-25 Lee 지적: 산산조각 타이탄 액트 구간 사나운 포효·덮치기는
원본 가이드대로 무기 세트 II에 탈리스만을 끼워 쓰는 세팅인데, 헬퍼
안내에 그 지시가 빠져 있어 메이스만 들고는 스킬이 안 써졌다.
"""
import unittest

from poe2_helper.data import BUILDS

# 탈리스만 무기가 있어야 쓸 수 있는 변신 스킬 (영문명 기준)
TALISMAN_SKILLS = ("(Pounce)", "(Ferocious Roar)", "(Maul)",
                   "(Furious Slam)", "(Rampage)")


class TalismanSkillPlacementTest(unittest.TestCase):
    def test_talisman_skills_state_requirement(self):
        for build in BUILDS:
            for key, stage in build["stages"].items():
                for skill in stage["skills"]:
                    if any(tal in skill["name"] for tal in TALISMAN_SKILLS):
                        text = skill["role"] + skill.get("note", "")
                        self.assertIn(
                            "탈리스만", text,
                            f"{build['id']} {key}: {skill['name']} "
                            "스킬 줄에 탈리스만 요구 명시가 없다")

    def test_sunder_titan_talisman_set_instruction(self):
        build = next(b for b in BUILDS if b["id"] == "sunder_titan")
        for key in ("act1", "act2", "act3_4"):
            stage = build["stages"][key]
            talisman_skills = [
                s for s in stage["skills"]
                if any(tal in s["name"] for tal in TALISMAN_SKILLS)]
            self.assertTrue(talisman_skills, key)
            for skill in talisman_skills:
                self.assertIn("무기 세트 II", skill["role"] + skill["note"],
                              f"{key}: {skill['name']}")
            gear_text = " ".join(stage["gear"])
            self.assertIn("탈리스만", gear_text, f"{key} 장비 안내")
        # 탈리스만이 없을 때 대안(지옥불 함성 직접 사용)도 적혀 있어야 한다
        roar = next(s for s in build["stages"]["act3_4"]["skills"]
                    if "Ferocious Roar" in s["name"])
        self.assertIn("지옥불 함성을 직접", roar["note"])


if __name__ == "__main__":
    unittest.main()
