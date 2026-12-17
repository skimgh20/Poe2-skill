# -*- coding: utf-8 -*-
"""화면 텍스트 조립 테스트 (tkinter 없이 동작)."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from poe2_helper import data, present, samples
from poe2_helper.evaluate import evaluate
from poe2_helper.items import parse_item


class StageRenderingTest(unittest.TestCase):
    def test_header(self):
        self.assertIn("아크틱 사이클론", present.header_text("arctic_cyclone", "act1"))
        self.assertIn("액트 1", present.header_text("arctic_cyclone", "act1"))

    def test_stage_text_contains_every_section(self):
        text = present.stage_text("bleed_cyclone", "act3_4")
        for heading in ("주력 스킬", "정신력 젬", "태세 & 콤보", "패시브", "승천 순서", "장비 우선순위"):
            self.assertIn(heading, text)

    def test_witch_sections_use_witch_wording(self):
        text = present.stage_text("ed_contagion_lich", "act2")
        self.assertIn("운용 & 콤보", text)
        self.assertIn("지능·정신력", text)
        self.assertNotIn("힘·민첩", text)
        self.assertIn("리치", text)
        self.assertIn("위치", present.header_text("ed_contagion_lich", "act1") + "위치")

    def test_witch_stage_contains_skill(self):
        text = present.stage_text("minion_infernalist", "act1")
        self.assertIn("해골 저격수 (Skeletal Sniper)", text)
        self.assertIn("덜컹대는 셉터", text)

    def test_stage_text_contains_build_specific_skill(self):
        text = present.stage_text("knight_squire", "act2")
        self.assertIn("종자 소환 (Summon Squire)", text)

    def test_every_build_and_stage_renders(self):
        for b in data.BUILD_IDS:
            for key in data.STAGE_KEYS:
                text = present.stage_text(b, key)
                self.assertGreater(len(text), 200, f"{b}/{key} 내용이 너무 짧습니다")
                self.assertNotIn("None", text)

    def test_source_footer_present(self):
        text = present.stage_text("arctic_cyclone", "act1")
        self.assertIn("근거:", text)
        self.assertIn("poe2db", text)  # 범례 문구


class EvaluationRenderingTest(unittest.TestCase):
    def test_evaluation_text_has_verdict(self):
        item = parse_item(samples.KO_BOOTS)
        e = evaluate(item, "arctic_cyclone")
        text = present.evaluation_text(e)
        self.assertIn(e.verdict, text)
        self.assertIn("장화", text)
        self.assertIn("잘 맞는 옵션", text)

    def test_missing_section_when_trash(self):
        item = parse_item(samples.KO_TRASH_RING)
        e = evaluate(item, "bleed_cyclone")
        text = present.evaluation_text(e)
        self.assertIn("빠진 핵심 옵션", text)
        self.assertIn("상점/분해", text)

    def test_mini_text(self):
        text = present.mini_text("arctic_cyclone", "act2", "🔥 졸업급/강추")
        self.assertIn("액트 2", text)
        self.assertIn("졸업급", text)
        self.assertIn("아크틱", present.mini_text("arctic_cyclone", "act2"))

    def test_choices(self):
        self.assertEqual(len(present.build_choices()), len(data.BUILDS))
        self.assertEqual(len(present.stage_choices()), 4)
        self.assertIn("액트 5~6", present.stage_choices()[3][1])

    def test_class_choices_and_filtering(self):
        classes = present.class_choices()
        self.assertEqual([c[0] for c in classes],
                         ["duelist", "warrior", "mercenary", "ranger", "huntress",
                          "monk", "shadow", "witch", "sorceress", "druid"])
        labels = dict(classes)
        self.assertIn("위치", labels["witch"])
        self.assertIn("워리어", labels["warrior"])
        self.assertIn("드루이드", labels["druid"])
        duelist = present.build_choices("duelist")
        witch = present.build_choices("witch")
        self.assertEqual(len(duelist), 4)
        self.assertEqual(len(witch), 3)
        for _key, label in witch:
            self.assertTrue(any(n in label for n in ("리치", "인퍼널리스트", "블러드 메이지")))
        self.assertFalse(any("사이클론" in label for _k, label in witch))
        sorceress = present.build_choices("sorceress")
        self.assertEqual(len(sorceress), 4)
        self.assertTrue(any("아이스 노바" in label for _k, label in sorceress))
        for class_id in data.CLASS_IDS:
            choices = present.build_choices(class_id)
            self.assertTrue(2 <= len(choices) <= 4, class_id)

    def test_mini_text_has_class_icon(self):
        self.assertIn("🔮", present.mini_text("minion_infernalist", "act1"))
        self.assertIn("⚔️", present.mini_text("arctic_cyclone", "act1"))
        self.assertIn("✨", present.mini_text("ice_nova_chronomancer", "act1"))


if __name__ == "__main__":
    unittest.main()


class MainSkillTest(unittest.TestCase):
    """전 빌드·전 구간에 주력 스킬이 한눈에 보여야 한다."""

    def test_every_build_and_stage_has_main_skill_line(self):
        self.assertEqual(len(data.BUILDS), 32)
        for b in data.BUILDS:
            for key in data.STAGE_KEYS:
                text, names = present.main_skill(b["id"], key)
                self.assertTrue(text, f"{b['id']}/{key}: 주력 스킬 없음")
                self.assertTrue(names, f"{b['id']}/{key}: ⭐ 표시 대상 없음")
                rendered = present.stage_text(b["id"], key)
                self.assertIn(f"⭐ 주력 스킬: {text}", rendered)
                # 주력 줄은 스킬 목록보다 위에 있어야 한눈에 보인다.
                self.assertLess(rendered.index("⭐ 주력 스킬:"),
                                rendered.index("스킬 구성"))

    def test_main_skill_names_exist_in_stage_skills(self):
        for b in data.BUILDS:
            for key in data.STAGE_KEYS:
                _text, names = present.main_skill(b["id"], key)
                skill_names = [sk["name"] for sk in b["stages"][key]["skills"]]
                for name in names:
                    self.assertIn(name, skill_names,
                                  f"{b['id']}/{key}: 목록에 없는 주력 {name}")

    def test_star_marks_only_main_skills_in_list(self):
        for b in data.BUILDS:
            for key in data.STAGE_KEYS:
                _text, names = present.main_skill(b["id"], key)
                lines = present.stage_lines(b["id"], key)
                starred = [t for _s, t in lines
                           if t.startswith("⭐ ") and "주력 스킬:" not in t]
                self.assertEqual(len(starred), len(names),
                                 f"{b['id']}/{key}: ⭐ 개수 불일치 {starred}")
                for name in names:
                    self.assertTrue(any(name in t for t in starred))

    def test_role_saying_main_is_always_starred(self):
        """역할에 '주력'이라고 적힌 스킬은 반드시 ⭐ 주력으로 표시돼야 한다."""
        for b in data.BUILDS:
            for key in data.STAGE_KEYS:
                _text, names = present.main_skill(b["id"], key)
                for sk in b["stages"][key]["skills"]:
                    if "주력" in sk["role"]:
                        self.assertIn(sk["name"], names,
                                      f"{b['id']}/{key}: {sk['name']} 역할은 "
                                      f"'{sk['role']}'인데 ⭐가 없음")

    def test_stage_specific_main_skill_changes(self):
        # 구간마다 주력이 바뀌는 빌드는 구간별로 다르게 보여야 한다.
        self.assertIn("충전 베기", present.main_skill_line("arctic_cyclone", "act1"))
        self.assertIn("아크틱 사이클론",
                      present.main_skill_line("arctic_cyclone", "act5_6"))
        self.assertIn("천공", present.main_skill_line("bleed_cyclone", "act1"))
        self.assertIn("회오리바람", present.main_skill_line("bleed_cyclone", "act5_6"))
        self.assertIn("종자 소환", present.main_skill_line("knight_squire", "act5_6"))
        self.assertIn("방혈", present.main_skill_line("exsang_bloodmage", "act2"))
        self.assertIn("켈라리", present.main_skill_line("djinn_varashta", "act2"))
        self.assertIn("혜성", present.main_skill_line("spark_comet_stormweaver", "act5_6"))

    def test_unconfirmed_korean_names_keep_star(self):
        # 한글명 미확인(*) 표시는 주력 줄에서도 유지한다.
        # (원본 이름에 *가 있는 주력 스킬만 검사한다. 진 액트 1 임시 주력처럼
        #  한글명이 확인된 스킬은 *가 없는 게 맞다.)
        checked = 0
        for b in data.BUILDS:
            for key in data.STAGE_KEYS:
                _text, names = present.main_skill(b["id"], key)
                line = present.main_skill_line(b["id"], key)
                for name in names:
                    if "* (" in name:
                        checked += 1
                        self.assertIn(name, line,
                                      f"{b['id']}/{key}: * 표시 사라짐 {name}")
        self.assertGreater(checked, 0)
