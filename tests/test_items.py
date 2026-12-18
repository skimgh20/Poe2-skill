# -*- coding: utf-8 -*-
"""Ctrl+C 아이템 파서 테스트 (한글판 + 영문판)."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from poe2_helper import samples
from poe2_helper.items import looks_like_item, parse_item


class KoreanItemParsingTest(unittest.TestCase):
    def setUp(self):
        self.item = parse_item(samples.KO_WEAPON_2H)

    def test_slot_and_meta(self):
        self.assertEqual(self.item.slot, "weapon_2h")
        self.assertEqual(self.item.slot_label, "양손 검")
        self.assertEqual(self.item.rarity, "rare")
        self.assertEqual(self.item.rarity_label, "희귀")
        self.assertEqual(self.item.name, "불꽃의 경계")
        self.assertEqual(self.item.base, "대형 검")
        self.assertEqual(self.item.item_level, 82)
        self.assertEqual(self.item.quality, 20)
        self.assertEqual(self.item.lang, "kr")

    def test_requirements(self):
        self.assertEqual(self.item.req_level, 65)
        self.assertEqual(self.item.req_str, 62)
        self.assertEqual(self.item.req_dex, 62)
        self.assertIsNone(self.item.req_int)

    def test_base_damage_and_dps(self):
        self.assertEqual(self.item.base_stats["phys_min"], 180)
        self.assertEqual(self.item.base_stats["phys_max"], 260)
        self.assertAlmostEqual(self.item.base_stats["aps"], 1.45)
        self.assertAlmostEqual(self.item.phys_dps, 319.0, places=1)

    def test_mods(self):
        self.assertTrue(self.item.has("phys_pct"))
        self.assertAlmostEqual(self.item.value("phys_pct"), 145)
        self.assertTrue(self.item.has("adds_phys"))
        self.assertAlmostEqual(self.item.value("adds_phys"), 30.0)  # 22~38 평균
        self.assertAlmostEqual(self.item.value("attack_speed"), 13)
        self.assertAlmostEqual(self.item.value("melee_skills"), 2)
        self.assertAlmostEqual(self.item.value("fire_res"), 25)
        self.assertAlmostEqual(self.item.value("str"), 18)
        self.assertEqual(self.item.unknown_lines, [])

    def test_base_damage_line_not_treated_as_mod(self):
        # '물리 피해: 180-260' 은 아이템 자체 수치이고, '물리 피해 22~38 추가'만 속성이다.
        keys = [m.key for m in self.item.mods]
        self.assertEqual(keys.count("adds_phys"), 1)
        self.assertAlmostEqual(self.item.base_stats["phys_min"], 180)

    def test_boots(self):
        item = parse_item(samples.KO_BOOTS)
        self.assertEqual(item.slot, "boots")
        self.assertAlmostEqual(item.value("move_speed"), 30)
        self.assertAlmostEqual(item.value("life"), 85)
        self.assertAlmostEqual(item.value("fire_res"), 40)
        self.assertAlmostEqual(item.value("cold_res"), 38)
        self.assertEqual(item.base_stats["armour"], 210)

    def test_ring(self):
        item = parse_item(samples.KO_RING)
        self.assertEqual(item.slot, "ring")
        self.assertAlmostEqual(item.value("adds_phys"), 12.5)
        self.assertAlmostEqual(item.value("life"), 70)
        self.assertAlmostEqual(item.value("lightning_res"), 35)
        self.assertAlmostEqual(item.value("all_res"), 12)
        self.assertTrue(item.has("leech_mana"))

    def test_body_armour_percent_not_flat(self):
        item = parse_item(samples.KO_BODY)
        self.assertEqual(item.slot, "body")
        self.assertAlmostEqual(item.value("armour_pct"), 68)
        self.assertEqual(item.base_stats["armour"], 620)  # 68% 증가가 기본 방어도를 덮어쓰지 않는다
        self.assertAlmostEqual(item.value("life"), 95)

    def test_advanced_copy(self):
        item = parse_item(samples.KO_ADVANCED_WEAPON)
        self.assertEqual(item.slot, "weapon_2h")
        self.assertEqual(item.rarity, "rare")
        self.assertAlmostEqual(item.value("phys_pct"), 172)
        self.assertAlmostEqual(item.value("attack_speed"), 15)
        self.assertAlmostEqual(item.value("melee_skills"), 3)
        self.assertAlmostEqual(item.value("adds_phys"), 24.5)  # (18..31) 범위 표기 평균
        self.assertTrue(item.has("bleed"))
        self.assertEqual(item.req_str, 64)  # (augmented) 표기 제거
        self.assertIsNotNone(item.phys_dps)


class EnglishItemParsingTest(unittest.TestCase):
    def test_boots(self):
        item = parse_item(samples.EN_BOOTS)
        self.assertEqual(item.lang, "en")
        self.assertEqual(item.slot, "boots")
        self.assertEqual(item.rarity, "rare")
        self.assertEqual(item.name, "Doom Stride")
        self.assertEqual(item.base, "Slink Boots")
        self.assertEqual(item.item_level, 80)
        self.assertEqual(item.req_level, 65)
        self.assertAlmostEqual(item.value("move_speed"), 30)
        self.assertAlmostEqual(item.value("life"), 90)
        self.assertAlmostEqual(item.value("cold_res"), 42)
        self.assertAlmostEqual(item.value("chaos_res"), 15)
        self.assertEqual(item.base_stats["evasion"], 260)

    def test_weapon(self):
        item = parse_item(samples.EN_WEAPON)
        self.assertEqual(item.slot, "weapon_2h")
        self.assertAlmostEqual(item.value("phys_pct"), 168)
        self.assertAlmostEqual(item.value("adds_phys"), 32.5)
        self.assertAlmostEqual(item.value("attack_speed"), 13)
        self.assertAlmostEqual(item.value("crit_damage"), 30)
        self.assertAlmostEqual(item.value("accuracy"), 220)
        self.assertAlmostEqual(item.value("melee_skills"), 2)
        self.assertAlmostEqual(item.phys_dps, 371.0, places=1)

    def test_helmet(self):
        item = parse_item(samples.EN_HELMET)
        self.assertEqual(item.slot, "helmet")
        self.assertAlmostEqual(item.value("life"), 72)
        self.assertAlmostEqual(item.value("fire_res"), 38)
        self.assertAlmostEqual(item.value("all_res"), 12)
        self.assertAlmostEqual(item.value("crit_chance"), 25)


class FlaskParsingTest(unittest.TestCase):
    def test_korean_life_flask(self):
        item = parse_item("""아이템 종류: 생명력 플라스크
아이템 희귀도: 마법
튼튼한 거대 생명력 플라스크
거대 생명력 플라스크
--------
5초 동안 260 생명력 회복
사용 시 충전 75 중 10 소모
현재 충전량: 75
--------
요구 사항: 레벨 16
--------
아이템 레벨: 30
--------
회복량 40% 증가
적 처치 시 25%의 확률로 충전 획득
마시려면 우클릭하십시오. 허리띠에 장착 중일 때만 충전이 유지됩니다.
""")
        self.assertEqual(item.slot, "flask")
        self.assertEqual(item.flask_type, "life")
        self.assertEqual(item.slot_label, "생명력 플라스크")
        self.assertEqual(item.base_stats["flask_life_recovery"], 260)
        self.assertEqual(item.base_stats["flask_duration"], 5)
        self.assertEqual(item.base_stats["flask_charges_max"], 75)
        self.assertEqual(item.base_stats["flask_charges_used"], 10)
        self.assertAlmostEqual(item.value("flask_recovery_pct"), 40)
        self.assertAlmostEqual(item.value("flask_charge_on_kill_pct"), 25)
        self.assertEqual(item.unknown_lines, [])

    def test_english_mana_flask_is_not_charm(self):
        item = parse_item("""Item Class: Mana Flasks
Rarity: Magic
Saturated Grand Mana Flask
Grand Mana Flask
--------
Recovers 110 Mana over 2.50 Seconds
Consumes 10 of 75 Charges on use
Currently has 75 Charges
--------
Requires Level 16
--------
Item Level: 30
--------
50% increased Amount Recovered
Gains 0.25 Charges per Second
Right click to drink. Can only hold charges while in belt.
""")
        self.assertEqual(item.slot, "flask")
        self.assertEqual(item.flask_type, "mana")
        self.assertEqual(item.slot_label, "마나 플라스크")
        self.assertEqual(item.req_level, 16)
        self.assertEqual(item.base_stats["flask_mana_recovery"], 110)
        self.assertEqual(item.base_stats["flask_charges_used"], 10)
        self.assertNotIn("charm_charges_used", item.base_stats)
        self.assertAlmostEqual(item.value("flask_charges_per_second"), 0.25)
        self.assertEqual(item.unknown_lines, [])

    def test_utility_flask_type(self):
        item = parse_item("""아이템 종류: 유틸리티 플라스크
아이템 희귀도: 마법
수은 플라스크
수은 플라스크
--------
6초 지속
사용 시 충전 60 중 30 소모
--------
아이템 레벨: 20
--------
이동 속도 40% 증가
""")
        self.assertEqual(item.slot, "flask")
        self.assertEqual(item.flask_type, "utility")
        self.assertEqual(item.slot_label, "유틸리티 플라스크")
        self.assertEqual(item.base_stats["flask_duration"], 6)
        self.assertAlmostEqual(item.value("move_speed"), 40)


class DetectAndEdgeCaseTest(unittest.TestCase):
    def test_looks_like_item(self):
        self.assertTrue(looks_like_item(samples.KO_WEAPON_2H))
        self.assertTrue(looks_like_item(samples.EN_WEAPON))
        self.assertFalse(looks_like_item("https://example.com"))
        self.assertFalse(looks_like_item(""))
        self.assertFalse(looks_like_item("그냥 메모입니다. 아이템 희귀도: 같은 말이 없음"))

    def test_trash_item_has_no_mods(self):
        item = parse_item(samples.KO_TRASH_RING)
        self.assertEqual(item.rarity, "normal")
        self.assertEqual(item.mods, [])
        self.assertEqual(item.slot, "ring")

    def test_empty_text_does_not_raise(self):
        item = parse_item("")
        self.assertEqual(item.slot, "unknown")
        self.assertEqual(item.mods, [])

    def test_garbage_text_does_not_raise(self):
        item = parse_item("hello world\n--------\n???")
        self.assertEqual(item.slot, "unknown")

    def test_single_language_pattern_fallback(self):
        # 영문 희귀도 표기인데 본문이 한글인 섞인 경우도 최소한 파싱된다
        mixed = "Item Class: Boots\nRarity: Rare\n테스트 장화\n--------\n이동 속도 25% 증가\n"
        item = parse_item(mixed)
        self.assertEqual(item.slot, "boots")
        self.assertAlmostEqual(item.value("move_speed"), 25)


class WitchItemParsingTest(unittest.TestCase):
    """위치 장비: 마법봉·셉터·지팡이·집중구 (한글/영문)."""

    def test_korean_sceptre(self):
        item = parse_item(samples.KO_WITCH_SCEPTRE)
        self.assertEqual(item.slot, "sceptre")
        self.assertEqual(item.slot_label, "셉터")
        self.assertEqual(item.rarity, "rare")
        self.assertEqual(item.base_stats["spirit"], 100)     # '정신력: 100' 은 기본 수치
        self.assertAlmostEqual(item.value("minion_skills"), 3)
        self.assertAlmostEqual(item.value("minion_damage"), 38)
        self.assertAlmostEqual(item.value("minion_life"), 45)
        self.assertAlmostEqual(item.value("spirit_pct"), 22)  # '정신력 22% 증가'
        self.assertFalse(item.has("spirit"))                  # 퍼센트를 고정치로 읽지 않는다
        self.assertAlmostEqual(item.value("int"), 18)
        self.assertAlmostEqual(item.value("fire_res"), 25)
        self.assertEqual(item.unknown_lines, [])

    def test_korean_chaos_wand(self):
        item = parse_item(samples.KO_WITCH_WAND)
        self.assertEqual(item.slot, "wand")
        self.assertEqual(item.slot_label, "마법봉")
        self.assertAlmostEqual(item.value("spell_pct"), 41)
        self.assertAlmostEqual(item.value("chaos_spell_skills"), 2)
        self.assertAlmostEqual(item.value("cast_speed"), 17)
        self.assertAlmostEqual(item.value("adds_chaos"), 19.0)  # 12~26 평균
        self.assertAlmostEqual(item.value("mana"), 68)
        self.assertEqual(item.unknown_lines, [])

    def test_korean_physical_spell_staff(self):
        item = parse_item(samples.KO_WITCH_STAFF)
        self.assertEqual(item.slot, "staff")
        self.assertEqual(item.slot_label, "지팡이")
        self.assertAlmostEqual(item.value("phys_spell_skills"), 3)
        self.assertAlmostEqual(item.value("spell_phys_pct"), 85)
        self.assertAlmostEqual(item.value("pin"), 40)
        self.assertAlmostEqual(item.value("cast_speed"), 14)
        self.assertAlmostEqual(item.value("life"), 60)
        self.assertAlmostEqual(item.phys_dps, 102.0, places=1)  # (60+110)/2 * 1.2
        self.assertEqual(item.unknown_lines, [])

    def test_korean_focus_energy_shield(self):
        item = parse_item(samples.KO_WITCH_FOCUS)
        self.assertEqual(item.slot, "focus")
        self.assertEqual(item.slot_label, "집중구")
        self.assertEqual(item.base_stats["es"], 180)
        self.assertAlmostEqual(item.value("es_flat"), 35)   # '에너지 보호막 최대치 +35'
        self.assertAlmostEqual(item.value("es_pct"), 65)
        self.assertAlmostEqual(item.value("spell_pct"), 25)
        self.assertAlmostEqual(item.value("chaos_spell_skills"), 1)
        self.assertEqual(item.unknown_lines, [])

    def test_english_chaos_wand(self):
        item = parse_item(samples.EN_WITCH_WAND)
        self.assertEqual(item.lang, "en")
        self.assertEqual(item.slot, "wand")
        self.assertAlmostEqual(item.value("spell_pct"), 40)
        self.assertAlmostEqual(item.value("adds_chaos"), 19.0)
        self.assertAlmostEqual(item.value("cast_speed"), 18)
        self.assertAlmostEqual(item.value("chaos_spell_skills"), 2)
        self.assertEqual(item.unknown_lines, [])

    def test_english_minion_helmet(self):
        item = parse_item(samples.EN_WITCH_HELMET)
        self.assertEqual(item.slot, "helmet")
        self.assertEqual(item.base_stats["es"], 320)
        self.assertAlmostEqual(item.value("minion_skills"), 2)
        self.assertAlmostEqual(item.value("minion_damage"), 28)
        self.assertAlmostEqual(item.value("minion_life"), 40)
        self.assertAlmostEqual(item.value("life"), 72)      # 소환수 생명력을 섞지 않는다
        self.assertAlmostEqual(item.value("es_pct"), 40)

    def test_staff_is_not_two_hand_sword(self):
        self.assertEqual(parse_item("Item Class: Staves\nRarity: Rare\nX\nY\n").slot, "staff")
        self.assertEqual(parse_item("아이템 종류: 지팡이\n아이템 희귀도: 희귀\nX\n").slot, "staff")
        self.assertEqual(parse_item(samples.KO_WEAPON_2H).slot, "weapon_2h")

    def test_old_slot_names_still_work(self):
        self.assertEqual(parse_item("아이템 종류: 홀\n아이템 희귀도: 마법\nX\n").slot, "sceptre")
        self.assertEqual(parse_item("Item Class: Sceptres\nRarity: Magic\nX\n").slot, "sceptre")
        self.assertEqual(parse_item("Item Class: Wands\nRarity: Magic\nX\n").slot, "wand")

    def test_all_known_item_classes_are_recognised(self):
        # 호신부(부적)처럼 게임 표기와 흔한 이름이 다른 종류를 전부 받는다.
        cases = {
            "호신부": "charm", "부적": "charm", "쇠뇌": "other_weapon",
            "석궁": "other_weapon", "덫": "other_weapon",
            "도리깨": "other_weapon", "버클러": "shield", "타지": "shield",
            "거대 방패": "shield", "문양 방패": "shield",
            "신발": "boots", "장화": "boots", "벨트": "belt",
            "허리띠": "belt", "육척봉": "other_weapon",
            "탈리스만": "other_weapon", "집중구": "focus",
            "Bucklers": "shield", "Targes": "shield",
            "Tower Shields": "shield", "Crest Shields": "shield",
            "Foci": "focus", "Flails": "other_weapon",
            "Traps": "other_weapon", "Quarterstaves": "other_weapon",
            "Crossbows": "other_weapon", "Charms": "charm",
        }
        for class_name, slot in cases.items():
            with self.subTest(class_name=class_name):
                item = parse_item(
                    f"아이템 종류: {class_name}\n아이템 희귀도: 희귀\nX\n")
                self.assertEqual(item.slot, slot)

    def test_minion_mods_do_not_hijack_plain_damage(self):
        text = ("아이템 종류: 목걸이\n아이템 희귀도: 희귀\n청동 목걸이\n금 목걸이\n--------\n"
                "최대 생명력 +60\n화염 저항 +30%\n주문 피해 20% 증가\n")
        item = parse_item(text)
        self.assertAlmostEqual(item.value("life"), 60)
        self.assertAlmostEqual(item.value("spell_pct"), 20)
        self.assertFalse(item.has("minion_damage"))


if __name__ == "__main__":
    unittest.main()
