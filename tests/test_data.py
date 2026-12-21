# -*- coding: utf-8 -*-
"""빌드/액트 데이터 완전성 테스트 — 10직업 32빌드 × 4액트 구간."""

import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from poe2_helper import data


class BuildCompletenessTest(unittest.TestCase):
    def test_thirty_two_builds_in_ten_classes(self):
        self.assertEqual(len(data.BUILDS), 32)
        self.assertEqual(data.CLASS_IDS,
                         ["duelist", "warrior", "mercenary", "ranger", "huntress",
                          "monk", "shadow", "witch", "sorceress", "druid"])
        expected = {
            "duelist": ["arctic_cyclone", "bleed_cyclone", "knight_squire", "charged_slash"],
            "warrior": ["sunder_titan", "shield_wall_warbringer", "shield_wall_smith"],
            "mercenary": ["stormblast_tactician", "galvanic_witchhunter", "incendiary_gemling"],
            "ranger": ["ice_shot_deadeye", "lightning_arrow_deadeye", "gas_arrow_pathfinder"],
            "huntress": ["companion_spirit_walker", "lightning_spear_amazon", "thorns_ritualist"],
            "monk": ["whirling_martial_artist", "ice_strike_invoker", "ice_shot_chayula"],
            "shadow": ["shrapnel_trap_infiltrator", "viper_strike_infiltrator", "dagger_assassin"],
            "witch": ["minion_infernalist", "ed_contagion_lich", "exsang_bloodmage"],
            "sorceress": ["ice_nova_chronomancer", "ember_firestorm_stormweaver",
                          "spark_comet_stormweaver", "djinn_varashta"],
            "druid": ["plant_oracle", "bear_shaman", "totem_shaman"],
        }
        for class_id, build_ids in expected.items():
            self.assertEqual([b["id"] for b in data.builds_for_class(class_id)],
                             build_ids, class_id)
            self.assertTrue(2 <= len(build_ids) <= 4, class_id)

    def test_build_meta_filled(self):
        ascendancy_words = {
            "arctic_cyclone": "Master at Arms",
            "bleed_cyclone": "Master at Arms",
            "knight_squire": "Knight",
            "charged_slash": "Master at Arms",
            "minion_infernalist": "Infernalist",
            "ed_contagion_lich": "Lich",
            "exsang_bloodmage": "Blood Mage",
            "ice_nova_chronomancer": "Chronomancer",
            "ember_firestorm_stormweaver": "Stormweaver",
            "spark_comet_stormweaver": "Stormweaver",
            "djinn_varashta": "Disciple of Varashta",
            "sunder_titan": "Titan",
            "shield_wall_warbringer": "Warbringer",
            "shield_wall_smith": "Smith of Kitava",
            "stormblast_tactician": "Tactician",
            "galvanic_witchhunter": "Witchhunter",
            "incendiary_gemling": "Gemling Legionnaire",
            "ice_shot_deadeye": "Deadeye",
            "lightning_arrow_deadeye": "Deadeye",
            "gas_arrow_pathfinder": "Pathfinder",
            "companion_spirit_walker": "Spirit Walker",
            "lightning_spear_amazon": "Amazon",
            "thorns_ritualist": "Ritualist",
            "whirling_martial_artist": "Martial Artist",
            "ice_strike_invoker": "Invoker",
            "ice_shot_chayula": "Acolyte of Chayula",
            "shrapnel_trap_infiltrator": "Infiltrator",
            "viper_strike_infiltrator": "Infiltrator",
            "dagger_assassin": "Assassin",
            "plant_oracle": "Oracle",
            "bear_shaman": "Shaman",
            "totem_shaman": "Shaman",
        }
        for b in data.BUILDS:
            for key in ("id", "name", "short", "class", "ascendancy", "tagline", "focus",
                        "weapon", "stages"):
                self.assertTrue(b[key], f"{b['id']} 의 {key} 가 비었습니다")
            self.assertIn(ascendancy_words[b["id"]], b["ascendancy"])
            self.assertEqual(b["class"], data.build_class(b["id"]))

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
            self.assertGreaterEqual(len(order), 3)  # 가이드에 전직 3개만 있는 빌드 허용
            for line in order:
                self.assertTrue(line.strip())

    def test_stage_helpers(self):
        self.assertEqual(data.stage_label("act3_4"), "액트 3~4")
        self.assertEqual(data.stage_range("act1"), "Lv 1~15")
        self.assertEqual(data.get_stage("arctic_cyclone", "nope")["level"],
                         data.get_stage("arctic_cyclone", "act1")["level"])

    def test_class_helpers(self):
        self.assertEqual(data.build_class("minion_infernalist"), "witch")
        self.assertEqual(data.build_class("knight_squire"), "duelist")
        self.assertEqual(data.build_class("없는-빌드"), "duelist")
        self.assertEqual(data.class_label("witch"), "🔮 위치")
        self.assertEqual(data.class_label("warrior"), "🪓 워리어")
        self.assertEqual(data.class_name("druid"), "Druid")
        self.assertEqual(data.build_class("plant_oracle"), "druid")
        self.assertEqual(data.class_name("witch"), "Witch")
        self.assertEqual(data.class_icon("duelist"), "⚔️")
        self.assertEqual(data.class_labels("witch")["combo"], "운용 & 콤보")
        self.assertEqual(data.class_labels("duelist")["attr"], "패시브 & 능력치 (힘·민첩)")
        self.assertEqual(data.build_class("ice_nova_chronomancer"), "sorceress")
        self.assertEqual(data.class_label("sorceress"), "✨ 소서리스")
        self.assertEqual(data.class_name("sorceress"), "Sorceress")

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

    def test_charged_slash_build_is_lightning_sword(self):
        stages = data.get_build("charged_slash")["stages"]
        text = " ".join(" ".join(sk["name"] for sk in st["skills"]) for st in stages.values())
        supports = " ".join(" ".join(sk["supports"]) for st in stages.values() for sk in st["skills"])
        self.assertIn("충전 베기 (Charged Slash)", text)
        self.assertIn("칼날 도관 (Blade Conduit)", text)
        self.assertIn("번개 조율 (Lightning Attunement)", supports)
        self.assertEqual(data.get_build("charged_slash")["ascendancy"],
                         "무기의 달인 (Master at Arms)")

    def test_minion_infernalist_core(self):
        stages = data.get_build("minion_infernalist")["stages"]
        text = " ".join(" ".join(sk["name"] for sk in st["skills"]) for st in stages.values())
        spirit = " ".join(" ".join(st["spirit"]) for st in stages.values())
        self.assertIn("해골 저격수 (Skeletal Sniper)", text)
        self.assertIn("해골 방화범 (Skeletal Arsonist)", text)
        self.assertIn("지옥불 사냥개 소환 (Summon Infernal Hound)", text)
        self.assertIn("악마 신관 (Demon Magus)", text)
        self.assertIn("크타쉬의 계약", spirit)
        self.assertIn("인퍼널리스트", data.get_build("minion_infernalist")["ascendancy"])

    def test_ed_lich_core(self):
        stages = data.get_build("ed_contagion_lich")["stages"]
        text = " ".join(" ".join(sk["name"] for sk in st["skills"]) for st in stages.values())
        asc = " ".join(" ".join(st["ascendancy"]) for st in stages.values())
        self.assertIn("정수 흡수 (Essence Drain)", text)
        self.assertIn("전염 (Contagion)", text)
        self.assertIn("영혼 추출 (Soul Extraction)", text)
        self.assertIn("어둠의 제웅 (Dark Effigy)", text)
        self.assertIn("영원한 생(Eternal Life)", asc)
        self.assertIn("멸망의 속삭임(Whispers of Doom)", asc)

    def test_blood_mage_core(self):
        stages = data.get_build("exsang_bloodmage")["stages"]
        text = " ".join(" ".join(sk["name"] for sk in st["skills"]) for st in stages.values())
        gear = " ".join(" ".join(st["gear"]) for st in stages.values())
        asc = " ".join(" ".join(st["ascendancy"]) for st in stages.values())
        self.assertIn("방혈 (Exsanguinate)", text)
        self.assertIn("뼈 창살 (Bone Cage)", text)
        self.assertIn("뼈 폭풍 (Bonestorm)", text)
        self.assertIn("비명을 잡는 그물", gear)
        self.assertIn("피 가시(Blood Barbs)", asc)
        self.assertIn("진홍색 힘(Crimson Power)", asc)


    def test_sorceress_core_skills(self):
        def skill_text(build_id):
            return " ".join(sk["name"] for st in data.get_build(build_id)["stages"].values()
                            for sk in st["skills"])
        self.assertIn("얼음 신성* (Ice Nova)", skill_text("ice_nova_chronomancer"))
        self.assertIn("서리 벽* (Frost Wall)", skill_text("ice_nova_chronomancer"))
        self.assertIn("잿불 연사* (Ember Fusillade)", skill_text("ember_firestorm_stormweaver"))
        self.assertIn("화염 폭풍* (Firestorm)", skill_text("ember_firestorm_stormweaver"))
        self.assertIn("번개 화살* (Spark)", skill_text("spark_comet_stormweaver"))
        self.assertIn("혜성* (Comet)", skill_text("spark_comet_stormweaver"))
        self.assertIn("켈라리", skill_text("djinn_varashta"))
        self.assertIn("루잔", skill_text("djinn_varashta"))


if __name__ == "__main__":
    unittest.main()
