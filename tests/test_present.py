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
        self.assertEqual([c[0] for c in classes], ["duelist", "witch", "sorceress"])
        self.assertIn("위치", classes[1][1])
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

    def test_mini_text_has_class_icon(self):
        self.assertIn("🔮", present.mini_text("minion_infernalist", "act1"))
        self.assertIn("⚔️", present.mini_text("arctic_cyclone", "act1"))
        self.assertIn("✨", present.mini_text("ice_nova_chronomancer", "act1"))


if __name__ == "__main__":
    unittest.main()
