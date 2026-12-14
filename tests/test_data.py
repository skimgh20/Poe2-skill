# -*- coding: utf-8 -*-
"""빌드/액트 데이터 완전성 테스트 — 3빌드 x 4액트 구간."""

import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from poe2_helper import data


class BuildCompletenessTest(unittest.TestCase):
    def test_three_builds(self):
        self.assertEqual(len(data.BUILDS), 3)
        ids = [b["id"] for b in data.BUILDS]
        self.assertEqual(ids, ["arctic_cyclone", "bleed_cyclone", "knight_squire"])

    def test_build_meta_filled(self):
        for b in data.BUILDS:
            for key in ("id", "name", "short", "ascendancy", "tagline", "focus", "weapon", "stages"):
                self.assertTrue(b[key], f"{b['id']} 의 {key} 가 비었습니다")
            self.assertIn("Master at Arms" if b["id"] != "knight_squire" else "Knight", b["ascendancy"])

    def test_all_four_stages_per_build(self):
        for b in data.BUILDS:
            self.assertEqual(list(b["stages"].keys()), data.STAGE_KEYS,
                             f"{b['id']} 액트 구성이 STAGES 와 다릅니다")

    def test_stage_fields_filled(self):
        for b in data.BUILDS:
            for key, stage in b["stages"].items():
                where = f"{b['id']}/{key}"
                for field in ("level", "headline", "confidence"):
                    self.assertTrue(stage[field], f"{where}: {field} 비었음")
                self.assertGreaterEqual(len(stage["skills"]), 3, f"{where}: 스킬 부족")
                self.assertGreaterEqual(len(stage["spirit"]), 1, f"{where}: 정신력 젬 없음")
                self.assertGreaterEqual(len(stage["combo"]), 2, f"{where}: 콤보 설명 부족")
                self.assertGreaterEqual(len(stage["passives"]), 2, f"{where}: 패시브 설명 부족")
                self.assertGreaterEqual(len(stage["ascendancy"]), 1, f"{where}: 승천 설명 없음")
                self.assertGreaterEqual(len(stage["gear"]), 2, f"{where}: 장비 설명 부족")

    def test_skill_shape(self):
        for b in data.BUILDS:
            for key, stage in b["stages"].items():
                for sk in stage["skills"]:
                    self.assertTrue(sk["name"], f"{b['id']}/{key}: 이름 없는 스킬")
                    self.assertTrue(sk["role"], f"{b['id']}/{key}: 역할 없는 스킬")
                    self.assertIsInstance(sk["supports"], list)

    def test_korean_and_english_names_paired(self):
        """모든 주력 스킬 이름은 '한글 (English)' 형태로 병기한다."""
        pattern = re.compile(r"[가-힣].+\([A-Za-z'’\-\., ]+\)")
        for b in data.BUILDS:
            for key, stage in b["stages"].items():
                for sk in stage["skills"]:
                    self.assertRegex(sk["name"], pattern,
                                     f"{b['id']}/{key}: 한글/영문 병기 아님 → {sk['name']}")

    def test_sources_declared(self):
        for b in data.BUILDS:
            for key, stage in b["stages"].items():
                for src in stage["source"].split(","):
                    self.assertIn(src.strip(), data.SOURCES,
                                  f"{b['id']}/{key}: 알 수 없는 출처 {src}")

    def test_ascendancy_order_per_build(self):
        for b in data.BUILDS:
            order = data.ASCENDANCY_ORDER[b["id"]]
            self.assertGreaterEqual(len(order), 4)
            for line in order:
                self.assertTrue(line.strip())

    def test_stage_helpers(self):
        self.assertEqual(data.stage_label("act3_4"), "액트 3~4")
        self.assertEqual(data.stage_range("act1"), "Lv 1~15")
        self.assertEqual(data.get_stage("arctic_cyclone", "nope")["level"],
                         data.get_stage("arctic_cyclone", "act1")["level"])

    def test_patch_info_is_1_0(self):
        self.assertTrue(data.PATCH.startswith("1.0"))
        self.assertIn("2026-12-11", data.PATCH)


class KeyContentTest(unittest.TestCase):
    """가이드에서 확인한 핵심 내용이 실제로 들어 있는지 확인한다."""

    def test_arctic_build_uses_shiversting_and_sand_disks(self):
        text = " ".join(
            " ".join([sk["name"] for sk in data.get_build("arctic_cyclone")["stages"][k]["skills"]])
            for k in data.STAGE_KEYS
        )
        self.assertIn("아크틱 사이클론 (Arctic Cyclone)", text)
        self.assertIn("사구의 모래 (Sand of the Dunes)", text)
        self.assertIn("전투 격분 (Combat Frenzy)", text)

    def test_bleed_build_uses_herald_of_blood_and_worldcutter(self):
        text = " ".join(
            " ".join([sk["name"] for sk in stage["skills"]] + stage["spirit"])
            for stage in data.get_build("bleed_cyclone")["stages"].values()
        )
        self.assertIn("피의 전령", text)
        self.assertIn("세계절단자 (Worldcutter)", text)
        self.assertIn("천공 (Perforate)", text)

    def test_knight_build_uses_squire_and_banner(self):
        stages = data.get_build("knight_squire")["stages"]
        knight_text = " ".join(" ".join(sk["name"] for sk in st["skills"]) for st in stages.values())
        asc_text = " ".join(" ".join(st["ascendancy"]) for st in stages.values())
        self.assertIn("종자 소환 (Summon Squire)", knight_text)
        self.assertIn("전쟁 깃발 (War Banner)", knight_text)
        self.assertIn("바알", asc_text)

    def test_act1_supports_present(self):
        stage = data.get_stage("arctic_cyclone", "act1")
        names = [sk["name"] for sk in stage["skills"]]
        self.assertTrue(any("충전 베기" in n for n in names))


if __name__ == "__main__":
    unittest.main()
