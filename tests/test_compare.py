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


def charm(name, duration, used, extra="화염 저항 +25%"):
    return f"""아이템 종류: 호신부
아이템 희귀도: 마법
{name}
루비 호신부
--------
요구사항:
레벨: 5
--------
아이템 레벨: 30
--------
{duration:.2f}초 지속
사용 시 충전 40 중 {used} 소모
{extra}
"""


def flask(name, kind, amount, duration, mods=""):
    return f"""아이템 종류: {kind} 플라스크
아이템 희귀도: 마법
{name}
{name}
--------
{duration}초 동안 {amount} {kind} 회복
사용 시 충전 75 중 10 소모
--------
요구 사항: 레벨 16
--------
아이템 레벨: 30
--------
{mods}"""


class RegisterGearTest(unittest.TestCase):
    def test_register_and_persist_roundtrip(self):
        gear, key, item = compare.register_gear({}, samples.KO_BODY)
        self.assertEqual(key, "body")
        gear, key, _ = compare.register_gear(gear, samples.KO_WEAPON_2H)
        self.assertEqual(key, "weapon1")
        # 설정 파일(JSON)에 저장했다 읽어도 그대로여야 한다.
        loaded = compare.normalize_gear(json.loads(json.dumps(gear, ensure_ascii=False)))
        self.assertEqual(set(loaded), {"body", "weapon1"})
        self.assertIn("갑옷", compare.gear_summary(loaded))
        self.assertIn("무기 1(양손 검)", compare.gear_summary(loaded))
        # 세트 분리 전 옛 설정의 weapon 단일 키는 세트 1로 옮겨진다.
        legacy = compare.normalize_gear({"weapon": samples.KO_WEAPON_2H})
        self.assertEqual(set(legacy), {"weapon1"})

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

    def test_full_ring_slots_rotate_oldest_first(self):
        # 칸이 다 찬 뒤 재등록하면 반지 1만 계속 덮어쓰면 안 된다.
        gear, _, _ = compare.register_gear({}, ring("A 반지", 10, 1))
        gear, _, _ = compare.register_gear(gear, ring("B 반지", 10, 1))
        gear, key, _ = compare.register_gear(gear, ring("C 반지", 10, 1))
        self.assertEqual(key, "ring1")
        gear, key, _ = compare.register_gear(gear, ring("D 반지", 10, 1))
        self.assertEqual(key, "ring2")
        self.assertEqual(parse_item(gear["ring1"]).name, "C 반지")
        self.assertEqual(parse_item(gear["ring2"]).name, "D 반지")

    def test_explicit_ring_slot_never_moves_other_ring(self):
        # 사용자가 고른 칸에만 등록한다. 순서를 바꿔 다시 등록해도
        # 반지 1/2 가 서로 바뀌거나 밀려나면 안 된다.
        gear, key, _ = compare.register_gear(
            {}, ring("왼쪽 반지", 30, 10), target_key="ring1")
        self.assertEqual(key, "ring1")
        gear, key, _ = compare.register_gear(
            gear, ring("오른쪽 반지", 60, 30), target_key="ring2")
        self.assertEqual(key, "ring2")
        # 오른쪽부터 다시 등록해도 왼쪽은 그대로다.
        gear, key, _ = compare.register_gear(
            gear, ring("오른쪽 반지", 65, 30), target_key="ring2")
        self.assertEqual(key, "ring2")
        self.assertEqual(parse_item(gear["ring1"]).name, "왼쪽 반지")
        self.assertAlmostEqual(parse_item(gear["ring1"]).value("life"), 30)
        gear, key, _ = compare.register_gear(
            gear, ring("새 왼쪽 반지", 40, 10), target_key="ring1")
        self.assertEqual(key, "ring1")
        self.assertEqual(parse_item(gear["ring2"]).name, "오른쪽 반지")
        self.assertIn("반지 1(새 왼쪽 반지)", compare.gear_summary(gear))
        self.assertIn("반지 2(오른쪽 반지)", compare.gear_summary(gear))
        with self.assertRaises(ValueError):
            compare.register_gear(gear, ring("엉뚱한 반지", 1, 1),
                                  target_key="charm1")

    def test_charms_registered_separately_up_to_three(self):
        gear = {}
        keys = []
        for i in range(3):
            gear, key, item = compare.register_gear(
                gear, charm(f"부적{i + 1}", 3.0, 20))
            keys.append(key)
            self.assertEqual(item.slot, "charm")
        self.assertEqual(keys, [f"charm{i + 1}" for i in range(3)])
        self.assertIn("부적 3", compare.gear_summary(gear))
        # 네 번째는 가장 오래된 부적 1을 교체한다.
        gear, key, _ = compare.register_gear(gear, charm("새 부적", 4.0, 20))
        self.assertEqual(key, "charm1")
        # 예전 설정의 부적 4~6칸은 빈 부적 칸으로 옮겨진다.
        legacy = compare.normalize_gear({"charm5": charm("옛 부적", 3.0, 20)})
        self.assertEqual(set(legacy), {"charm1"})

    def test_life_and_mana_flasks_registered_separately(self):
        gear, key1, life = compare.register_gear(
            {}, flask("거대 생명력 플라스크", "생명력", 260, 5))
        gear, key2, mana = compare.register_gear(
            gear, flask("거대 마나 플라스크", "마나", 110, 2.5))
        self.assertEqual((key1, key2), ("flask1", "flask2"))
        self.assertEqual((life.flask_type, mana.flask_type), ("life", "mana"))
        self.assertIn("생명력 플라스크 1", compare.gear_summary(gear))
        self.assertIn("마나 플라스크 2", compare.gear_summary(gear))
        # 새 생명력 플라스크를 현재 장비로 등록하면 마나 칸이 아니라 생명력 칸을 갱신한다.
        gear, key, _ = compare.register_gear(
            gear, flask("초대형 생명력 플라스크", "생명력", 450, 4))
        self.assertEqual(key, "flask1")
        self.assertEqual(parse_item(gear["flask1"]).name, "초대형 생명력 플라스크")
        self.assertEqual(parse_item(gear["flask2"]).name, "거대 마나 플라스크")

    def test_weapon_group_compares_across_types(self):
        gear, _, _ = compare.register_gear({}, samples.KO_WITCH_WAND)
        comp = compare.find_comparison(gear, parse_item(samples.KO_WITCH_STAFF))
        self.assertIsNotNone(comp)
        self.assertEqual(comp.gear_key, "weapon1")

    def test_weapon_sets_registered_and_compared_separately(self):
        # 무기 세트 1/2 는 따로 등록되고, 새 무기는 두 세트 전부 비교한다.
        gear, key, _ = compare.register_gear(
            {}, samples.KO_WEAPON_2H, target_key="weapon1")
        self.assertEqual(key, "weapon1")
        gear, key, _ = compare.register_gear(
            gear, samples.KO_WITCH_WAND, target_key="weapon2")
        self.assertEqual(key, "weapon2")
        self.assertIn("weapon1", gear)
        comp = compare.find_comparison(gear, parse_item(samples.KO_WITCH_STAFF))
        self.assertEqual(comp.compared_keys, ["weapon1", "weapon2"])
        with self.assertRaises(ValueError):
            compare.register_gear(gear, samples.KO_WEAPON_2H,
                                  target_key="ring1")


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

    def test_ring2_weaker_is_replacement_target(self):
        # 약한 쪽이 반지 2면 반지 2와 비교·교체 기준으로 판정해야 한다.
        gear, _, _ = compare.register_gear({}, ring("강한 반지", 80, 40))
        gear, _, _ = compare.register_gear(gear, ring("약한 반지", 20, 5))
        item = parse_item(ring("새 반지", 60, 30))
        comp = compare.find_comparison(gear, item)
        self.assertEqual(comp.gear_key, "ring2")
        self.assertEqual(comp.compared_keys, ["ring1", "ring2"])
        self.assertEqual(comp.outcome, "better")
        text = "\n".join(t for _s, t in present.evaluation_lines(
            evaluate(item, "charged_slash"), comparison=comp))
        self.assertIn("교체 대상: 반지 2 · 약한 반지", text)
        self.assertIn("등록된 반지 2개 전부 비교", text)
        self.assertIn("반지 2와 교체해", text)

    def test_ring_survival_crash_does_not_block_other_ring(self):
        # 반지 1과는 생명 급락으로 막혀도, 반지 2와 바꾸면 나으면 그쪽이 대상.
        gear, _, _ = compare.register_gear({}, """아이템 종류: 반지
아이템 희귀도: 희귀
생명 반지
금 반지
--------
아이템 레벨: 50
--------
최대 생명력 +150
""")
        gear, _, _ = compare.register_gear(
            gear, ring("균형 반지", 50, 20) + "냉기 저항 +20%\n번개 저항 +20%\n")
        item = parse_item(ring("새 반지", 60, 20)
                          + "냉기 저항 +20%\n번개 저항 +20%\n물리 피해 3-7 추가\n")
        comp = compare.find_comparison(gear, item)
        self.assertEqual(comp.gear_key, "ring2")
        self.assertEqual(comp.outcome, "better")

    def test_charm_compares_against_weakest_of_all(self):
        gear = {}
        gear, _, _ = compare.register_gear(gear, charm("강한 부적", 4.0, 20))
        gear, _, _ = compare.register_gear(gear, charm("약한 부적", 3.0, 40))
        gear, _, _ = compare.register_gear(gear, charm("중간 부적", 3.5, 30))
        item = parse_item(charm("새 부적", 4.0, 20,
                                "화염 저항 +25%\n부적 지속 시간 30% 증가"))
        self.assertEqual(item.slot, "charm")
        self.assertEqual(item.base_stats["charm_duration"], 4.0)
        self.assertEqual(item.base_stats["charm_charges_used"], 20)
        comp = compare.find_comparison(gear, item)
        self.assertEqual(comp.gear_key, "charm2")
        self.assertEqual(comp.compared_keys, ["charm1", "charm2", "charm3"])
        self.assertEqual(comp.outcome, "better")
        self.assertIn("소모 충전 -20", comp.summary)
        text = "\n".join(t for _s, t in present.evaluation_lines(
            evaluate(item, "charged_slash"), comparison=comp))
        self.assertIn("교체 대상: 부적 2 · 약한 부적", text)
        self.assertIn("등록된 부적 3개 전부 비교", text)
        self.assertIn("부적 2와 교체해", text)
        self.assertNotIn("빠진 핵심 옵션", text)

    def test_charm_resistance_buff_is_not_survival_crash(self):
        # 부적 저항은 임시 버프라, 다른 종류 부적으로 바꿔도 생존 급락이 아니다.
        gear, _, _ = compare.register_gear({}, charm("루비 부적", 4.0, 20))
        item = parse_item(charm("새 부적", 4.0, 20,
                                "부적 지속 시간 30% 증가\n사용 시 생명력 100 회복"))
        comp = compare.find_comparison(gear, item)
        self.assertNotIn("더 죽어", comp.reason)
        self.assertGreater(comp.points, 0)


    def test_flask_compares_all_but_targets_same_type(self):
        gear, _, _ = compare.register_gear(
            {}, flask("거대 생명력 플라스크", "생명력", 260, 5))
        gear, _, _ = compare.register_gear(
            gear, flask("거대 마나 플라스크", "마나", 110, 2.5))
        item = parse_item(flask("초대형 생명력 플라스크", "생명력", 450, 4,
                                "회복량의 30%를 즉시 회복\n"))
        comp = compare.find_comparison(gear, item)
        self.assertEqual(comp.gear_key, "flask1")
        self.assertEqual(comp.compared_keys, ["flask1", "flask2"])
        self.assertEqual(comp.outcome, "better")
        self.assertIn("생명력 회복량 +190", comp.summary)
        self.assertIn("초당 생명력 회복 +60", comp.summary)
        self.assertIn("즉시 회복 비율 +30%", comp.summary)
        text = "\n".join(t for _s, t in present.evaluation_lines(
            evaluate(item, "charged_slash"), comparison=comp))
        self.assertIn("교체 대상: 생명력 플라스크 1", text)
        self.assertIn("등록된 플라스크 2개 전부 확인", text)
        self.assertIn("같은 종류인 생명력 플라스크 쪽과 비교", text)
        self.assertIn("생명력 플라스크 1과 교체해", text)
        self.assertNotIn("빠진 핵심 옵션", text)
        self.assertIn("즉시 회복 비율", text)

    def test_flask_type_mismatch_is_not_replacement_target(self):
        gear, _, _ = compare.register_gear(
            {}, flask("거대 마나 플라스크", "마나", 110, 2.5))
        item = parse_item(flask("초대형 생명력 플라스크", "생명력", 450, 4))
        comp = compare.find_comparison(gear, item)
        self.assertEqual(comp.outcome, "similar")
        self.assertIn("종류가 달라 직접 교체 대상이 아니야", comp.reason)
        self.assertNotIn("생명력 회복량 +450", comp.summary)
        text = "\n".join(t for _s, t in present.evaluation_lines(
            evaluate(item, "charged_slash"), comparison=comp))
        self.assertIn("확인한 등록 플라스크: 마나 플라스크 1", text)
        self.assertIn("같은 종류가 없어 직접 교체 대상은 아니야", text)
        self.assertNotIn("교체 대상: 마나 플라스크", text)

    def test_utility_flask_compares_duration_and_charges(self):
        current = """아이템 종류: 유틸리티 플라스크
아이템 희귀도: 마법
수은 플라스크
수은 플라스크
--------
4초 지속
사용 시 충전 60 중 30 소모
--------
아이템 레벨: 20
--------
이동 속도 25% 증가
"""
        new = current.replace("4초 지속", "6초 지속").replace(
            "이동 속도 25% 증가", "이동 속도 40% 증가")
        gear, key, _ = compare.register_gear({}, current)
        comp = compare.find_comparison(gear, parse_item(new))
        self.assertEqual(key, "flask1")
        self.assertEqual(comp.current.flask_type, "utility")
        self.assertEqual(comp.outcome, "better")
        self.assertIn("지속 시간 +2초", comp.summary)
        self.assertIn("이동 속도 +15%", comp.summary)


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


class BulkTargetKeyTest(unittest.TestCase):
    def _item(self, text):
        from poe2_helper.items import parse_item
        return parse_item(text)

    def test_rings_fill_in_copy_order(self):
        from poe2_helper.compare import bulk_target_key
        ring = self._item("아이템 종류: 반지\n아이템 희귀도: 희귀\n테스트 반지\n루비 반지\n화염 저항 +20%")
        counts = {}
        self.assertEqual(bulk_target_key(ring, counts), "ring1")
        self.assertEqual(bulk_target_key(ring, counts), "ring2")

    def test_charms_fill_three_slots(self):
        from poe2_helper.compare import bulk_target_key
        charm = self._item("아이템 종류: 호신부\n아이템 희귀도: 일반\n루비 호신부\n화염 저항 +25%")
        counts = {}
        self.assertEqual([bulk_target_key(charm, counts) for _ in range(3)],
                         ["charm1", "charm2", "charm3"])

    def test_flask_by_type_and_weapon_set(self):
        from poe2_helper.compare import bulk_target_key
        life = self._item("아이템 종류: 생명력 플라스크\n아이템 희귀도: 마법\n튼튼한 생명력 플라스크")
        mana = self._item("아이템 종류: 마나 플라스크\n아이템 희귀도: 마법\n튼튼한 마나 플라스크")
        self.assertEqual(bulk_target_key(life, {}), "flask1")
        self.assertEqual(bulk_target_key(mana, {}), "flask2")
        mace = self._item("아이템 종류: 양손 철퇴\n아이템 희귀도: 희귀\n테스트 대망치\n납빛 대망치\n물리 피해: 10-20")
        self.assertEqual(bulk_target_key(mace, {}, weapon_set=1), "weapon1")
        self.assertEqual(bulk_target_key(mace, {}, weapon_set=2), "weapon2")


class GearReportTest(unittest.TestCase):
    def test_report_totals_and_slots(self):
        from poe2_helper.compare import gear_report
        gear = {
            "helmet": "아이템 종류: 투구\n아이템 희귀도: 희귀\n테스트 투구\n구슬 관\n--------\n최대 생명력 +80\n화염 저항 +20%",
            "ring1": "아이템 종류: 반지\n아이템 희귀도: 희귀\n테스트 반지\n루비 반지\n--------\n최대 생명력 +40\n모든 원소 저항 +10%",
            "charm1": "아이템 종류: 호신부\n아이템 희귀도: 일반\n루비 호신부\n--------\n화염 저항 +25%",
        }
        report = gear_report(gear, build_name="산산조각 타이탄")
        self.assertIn("산산조각 타이탄", report)
        self.assertIn("생명력 +120", report)
        self.assertIn("화염 30%", report)  # 호신부 25%는 합계 제외
        self.assertIn("[투구] 테스트 투구", report)
        self.assertIn("[부적 1] 루비 호신부", report)


class RuneMarkTest(unittest.TestCase):
    def test_rune_mod_marked_and_sockets_counted(self):
        from poe2_helper.compare import gear_report
        weapon = ("아이템 종류: 양손 철퇴\n아이템 희귀도: 희귀\n테스트 포효\n납빛 대망치\n"
                  "--------\n물리 피해: 103-147 (augmented)\n초당 공격 횟수: 1.10\n"
                  "--------\n홈: S S\n--------\n물리 피해 30% 증가 (rune)\n")
        report = gear_report({"weapon1": weapon})
        self.assertIn("물리 피해 30% 증가 (룬)", report)
        self.assertIn("소켓 2개 (룬 박힘)", report)
        self.assertNotIn("홈: S S", report)


class RuneAuditTest(unittest.TestCase):
    def test_all_rune_mod_lines_recognised(self):
        from poe2_helper.items import parse_item
        lines = [
            "화염 저항 +12% (rune)", "냉기 저항 +12% (rune)",
            "번개 저항 +12% (rune)", "카오스 저항 +7% (rune)",
            "생명력 최대치 +20 (rune)", "마나 최대치 +25 (rune)",
            "방어도 15% 증가 (rune)", "회피 15% 증가 (rune)",
            "에너지 보호막 15% 증가 (rune)", "물리 피해 15% 증가 (rune)",
            "이동 속도 5% 증가 (rune)", "힘 +5 (rune)",
            "민첩 +5 (rune)", "지능 +5 (rune)",
            "기절 한계치 15% 증가 (rune)", "원소 저항 +8% (rune)",
            "모든 원소 저항 +8% (rune)",
        ]
        for line in lines:
            text = ("아이템 종류: 투구\n아이템 희귀도: 희귀\n테스트\n구슬 관\n"
                    f"--------\n홈: S\n--------\n{line}\n")
            item = parse_item(text)
            self.assertTrue(item.mods, line)
            self.assertEqual(item.unknown_lines, [], line)
            self.assertTrue(item.mods[0].text.endswith("(룬)"), line)


class ConcatenatedItemsTest(unittest.TestCase):
    def test_two_items_concatenated_takes_last(self):
        from poe2_helper.items import parse_item
        weapon = ("아이템 종류: 양손 철퇴\n아이템 희귀도: 희귀\n소름 끼치는 포효\n납빛 대망치\n"
                  "--------\n물리 피해: 103-147 (augmented)\n초당 공격 횟수: 1.10\n")
        boots = ("아이템 종류: 장화\n아이템 희귀도: 희귀\n해골 리그\n털가죽 레깅스\n"
                 "--------\n방어도: 73\n--------\n생명력 최대치 +78\n이동 속도 20% 증가\n")
        item = parse_item(weapon + "\n" + boots)
        self.assertEqual(item.name, "해골 리그")
        self.assertEqual(item.slot, "boots")
        self.assertNotIn("phys_min", item.base_stats)
