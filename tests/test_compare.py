# -*- coding: utf-8 -*-
"""현재 장비 등록·비교 테스트."""

import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from poe2_helper import compare, present, samples
from poe2_helper.evaluate import evaluate
from poe2_helper.items import parse_item

WEAK_BODY = """아이템 종류: 갑옷
아이템 희귀도: 희귀
낡은 흉갑
철 흉갑
--------
요구사항:
레벨: 40
--------
아이템 레벨: 45
--------
방어도: 300
--------
최대 생명력 +40
화염 저항 +20%
"""

STRONG_BODY = """아이템 종류: 갑옷
아이템 희귀도: 희귀
튼튼한 흉갑
강철 흉갑
--------
요구사항:
레벨: 55
--------
아이템 레벨: 60
--------
방어도: 550
--------
최대 생명력 +90
화염 저항 +40%
냉기 저항 +35%
번개 저항 +35%
"""

# 딜은 오르지만 생명·저항이 무너지는 갑옷 (금방 죽는 케이스)
GLASS_BODY = """아이템 종류: 갑옷
아이템 희귀도: 희귀
유리 흉갑
얇은 흉갑
--------
요구사항:
레벨: 55
--------
아이템 레벨: 60
--------
방어도: 200
--------
힘 +30
민첩 +30
"""

WEAK_SWORD = """아이템 종류: 양손 검
아이템 희귀도: 희귀
낡은 검
철 검
--------
요구사항:
레벨: 30
--------
아이템 레벨: 35
--------
물리 피해: 50-80
초당 공격 횟수: 1.30
--------
물리 피해 60% 증가
"""

ELE_SWORD = """아이템 종류: 양손 검
아이템 희귀도: 희귀
번개 검
강철 검
--------
요구사항:
레벨: 45
--------
아이템 레벨: 50
--------
물리 피해: 70-110
번개 피해: 20-90
초당 공격 횟수: 1.40
--------
물리 피해 90% 증가
공격 속도 10% 증가
"""


def ring(name, life, fire):
    return f"""아이템 종류: 반지
아이템 희귀도: 희귀
{name}
금 반지
--------
요구사항:
레벨: 40
--------
아이템 레벨: 50
--------
최대 생명력 +{life}
화염 저항 +{fire}%
"""


class RegisterGearTest(unittest.TestCase):
    def test_register_and_persist_roundtrip(self):
        gear, key, item = compare.register_gear({}, samples.KO_BODY)
        self.assertEqual(key, "body")
        gear, key, _ = compare.register_gear(gear, samples.KO_WEAPON_2H)
        self.assertEqual(key, "weapon")
        # 설정 파일(JSON)에 저장했다 읽어도 그대로여야 한다.
        loaded = compare.normalize_gear(json.loads(json.dumps(gear, ensure_ascii=False)))
        self.assertEqual(set(loaded), {"body", "weapon"})
        self.assertIn("갑옷", compare.gear_summary(loaded))
        self.assertIn("무기(양손 검)", compare.gear_summary(loaded))

    def test_broken_settings_ignored(self):
        self.assertEqual(compare.normalize_gear(None), {})
        self.assertEqual(compare.normalize_gear({"body": 3, "x": ""}), {})

    def test_two_rings_registered_separately(self):
        gear, key1, _ = compare.register_gear({}, ring("첫 반지", 30, 10))
        gear, key2, _ = compare.register_gear(gear, ring("둘째 반지", 60, 30))
        self.assertEqual((key1, key2), ("ring1", "ring2"))
        # 같은 이름 다시 등록하면 그 칸만 덮어쓴다.
        gear, key, _ = compare.register_gear(gear, ring("첫 반지", 45, 15))
        self.assertEqual(key, "ring1")
        self.assertAlmostEqual(parse_item(gear["ring1"]).value("life"), 45)

    def test_weapon_group_compares_across_types(self):
        gear, _, _ = compare.register_gear({}, samples.KO_WITCH_WAND)
        comp = compare.find_comparison(gear, parse_item(samples.KO_WITCH_STAFF))
        self.assertIsNotNone(comp)
        self.assertEqual(comp.gear_key, "weapon")


class CompareItemsTest(unittest.TestCase):
    def test_stronger_body_recommended_with_deltas(self):
        comp = compare.compare_items(parse_item(WEAK_BODY), parse_item(STRONG_BODY))
        self.assertTrue(comp.verdict.startswith("✅"))
        self.assertIn("생명 +50", comp.summary)
        self.assertIn("화염저항 +20%", comp.summary)
        self.assertIn("냉기저항 +35%", comp.summary)
        self.assertIn("방어도 +250", comp.summary)

    def test_weaker_body_not_recommended(self):
        comp = compare.compare_items(parse_item(STRONG_BODY), parse_item(WEAK_BODY))
        self.assertTrue(comp.verdict.startswith("❌"))
        self.assertIn("생명 -50", comp.summary)

    def test_survival_crash_blocks_swap(self):
        # 생명 -90, 저항 전부 소실이면 능력치가 올라도 비추천이어야 한다.
        comp = compare.compare_items(parse_item(STRONG_BODY), parse_item(GLASS_BODY))
        self.assertTrue(comp.verdict.startswith("❌"))
        self.assertIn("더 죽어", comp.reason)

    def test_all_res_counts_into_each_element(self):
        gear, _, _ = compare.register_gear({}, samples.KO_RING)  # 번개 35 + 모든 원소 12
        comp = compare.find_comparison(gear, parse_item(ring("새 반지", 70, 0)))
        self.assertIn("번개저항 -47%", comp.summary)
        self.assertIn("화염저항 -12%", comp.summary)

    def test_weapon_dps_compared(self):
        comp = compare.compare_items(parse_item(WEAK_SWORD), parse_item(ELE_SWORD))
        self.assertTrue(comp.verdict.startswith("✅"))
        self.assertIsNotNone(comp.phys_dps_diff_pct)
        self.assertIsNotNone(comp.total_dps_diff_pct)
        self.assertGreater(comp.total_dps_diff_pct, comp.phys_dps_diff_pct)
        self.assertIn("총 DPS", comp.summary)

    def test_same_item_detected(self):
        item = parse_item(samples.KO_BODY)
        comp = compare.compare_items(item, parse_item(samples.KO_BODY))
        self.assertTrue(comp.same_item)

    def test_no_registered_gear_returns_none(self):
        self.assertIsNone(compare.find_comparison({}, parse_item(samples.KO_BODY)))
        gear, _, _ = compare.register_gear({}, samples.KO_BODY)
        self.assertIsNone(compare.find_comparison(gear, parse_item(samples.KO_BOOTS)))

    def test_ring_compares_against_weaker_ring(self):
        gear, _, _ = compare.register_gear({}, ring("약한 반지", 20, 5))
        gear, _, _ = compare.register_gear(gear, ring("강한 반지", 80, 40))
        comp = compare.find_comparison(gear, parse_item(ring("새 반지", 60, 30)))
        self.assertEqual(comp.current.name, "약한 반지")
        self.assertTrue(comp.verdict.startswith("✅"))


class PresentComparisonTest(unittest.TestCase):
    def test_evaluation_lines_include_comparison(self):
        gear, _, _ = compare.register_gear({}, WEAK_BODY)
        item = parse_item(STRONG_BODY)
        ev = evaluate(item, "charged_slash")
        comp = compare.find_comparison(gear, item)
        text = "\n".join(t for _s, t in present.evaluation_lines(ev, comparison=comp))
        self.assertIn("⚖️ 지금 낀 장비와 비교", text)
        # 판정은 맨 위 최종 판정 하나뿐 — 비교 칸에 교체 추천을 또 띄우지 않는다.
        self.assertNotIn("교체 추천", text)
        self.assertIn("생명 +50", text)
        verdicts = [t for _s, t in present.evaluation_lines(ev, comparison=comp)
                    if t.startswith(("🟢", "🟡", "🔴"))]
        self.assertEqual(verdicts, ["🟢 확정 · 바로 착용"])

    def test_unregistered_slot_prompts_registration(self):
        item = parse_item(STRONG_BODY)
        ev = evaluate(item, "charged_slash")
        text = "\n".join(t for _s, t in present.evaluation_lines(ev, comparison=None))
        self.assertIn("현재 장비로 등록", text)


if __name__ == "__main__":
    unittest.main()
