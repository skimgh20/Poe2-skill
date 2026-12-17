# -*- coding: utf-8 -*-
"""최종 판정 하나만 표시하는지, 빌드 적합도+비교 합성 규칙 테스트.

예전에는 위쪽 행동 판정과 아래쪽 적합도 판정이 따로 떠서, 고유 아이템이나
인식 못한 옵션이 있으면 위는 임시인데 아래는 버림으로 뜨는 일이 있었다.
이제 화면 판정은 present.final_verdict 하나뿐이어야 한다.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from poe2_helper import compare, present, samples
from poe2_helper.compare import Comparison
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

# STRONG_BODY 보다 조금만 나쁜 갑옷 (비슷함 구간)
SIMILAR_BODY = STRONG_BODY.replace("최대 생명력 +90", "최대 생명력 +85")

# STRONG_BODY 가 확정이어도 훨씬 나빠 보이게 만드는 아주 강한 갑옷
SUPER_BODY = """아이템 종류: 갑옷
아이템 희귀도: 희귀
전설의 흉갑
강철 흉갑
--------
요구사항:
레벨: 65
--------
아이템 레벨: 75
--------
방어도: 900
--------
최대 생명력 +150
화염 저항 +45%
냉기 저항 +45%
번개 저항 +45%
"""

# WEAK_BODY 보다도 약한 갑옷 (새 아이템이 빌드엔 안 맞아도 업그레이드인 경우)
TRASH_BODY = """아이템 종류: 갑옷
아이템 희귀도: 희귀
헤진 흉갑
천 흉갑
--------
요구사항:
레벨: 20
--------
아이템 레벨: 25
--------
방어도: 50
--------
최대 생명력 +10
"""


def final_for(current_text, new_text, build="charged_slash"):
    gear, _key, _item = compare.register_gear({}, current_text)
    item = parse_item(new_text)
    ev = evaluate(item, build)
    comp = compare.find_comparison(gear, item)
    return ev, comp, present.final_verdict(ev, comp)


def verdict_lines(ev, comp=None):
    lines = present.evaluation_lines(ev, comparison=comp)
    return [t for _s, t in lines if t.startswith(("🟢", "🟡", "🔴"))]


class SingleVerdictDisplayTest(unittest.TestCase):
    def test_screenshot_sceptre_shows_one_verdict(self):
        # 사용자 캡처 케이스: 셉터 확정 + 적합도 100% 가 두 번 뜨던 화면.
        ev = evaluate(parse_item(samples.KO_WITCH_SCEPTRE), "djinn_varashta")
        lines = present.evaluation_lines(ev, comparison=None)
        text = "\n".join(t for _s, t in lines)
        self.assertEqual(verdict_lines(ev), ["🟢 확정 · 바로 착용"])
        self.assertNotIn("확정 · 적합도", text)
        # 적합도는 작은 글씨(dim) 한 줄로만 남는다.
        dim = [t for s, t in lines if s == "dim" and "적합도" in t]
        self.assertEqual(len(dim), 1)
        self.assertIn("빌드 적합도 100%", dim[0])
        # 미등록이면 적합도만으로 판정했다는 사실을 알린다.
        self.assertIn("현재 장비 미등록이라 빌드 적합도만으로 판정", text)

    def test_comparison_block_has_no_second_verdict(self):
        _ev, comp, _final = final_for(WEAK_BODY, STRONG_BODY)
        ev = evaluate(parse_item(STRONG_BODY), "charged_slash")
        text = "\n".join(t for _s, t in present.evaluation_lines(ev, comparison=comp))
        self.assertEqual(len(verdict_lines(ev, comp)), 1)
        self.assertNotIn("교체 추천", text)
        self.assertNotIn("교체 비추천", text)
        self.assertIn("생명 +50", text)  # 근거 수치는 그대로 보여준다

    def test_unknown_mods_no_longer_split_verdict(self):
        # 옛 화면: 위 임시 / 아래 버림으로 갈리던 케이스.
        text_item = samples.KO_TRASH_RING + "알 수 없는 신규 옵션 +10\n또 다른 신규 옵션 +20\n"
        ev = evaluate(parse_item(text_item), "bleed_cyclone")
        self.assertEqual(ev.verdict, "🔴 버림")  # 적합도만 보면 버림이지만
        self.assertEqual(verdict_lines(ev), ["🟡 임시 · 옵션 확인"])


class FinalVerdictRuleTest(unittest.TestCase):
    def test_better_and_fits_build_is_confirmed(self):
        _ev, comp, final = final_for(WEAK_BODY, STRONG_BODY)
        self.assertEqual(comp.outcome, "better")
        self.assertEqual(final.level, "확정")

    def test_worse_than_current_never_confirmed(self):
        # 빌드에는 맞아도(확정) 지금 것보다 조금 나쁘면 임시로 내려간다.
        ev, comp, final = final_for(samples.KO_BODY, STRONG_BODY)
        self.assertTrue(ev.action.startswith("🟢 확정"))
        self.assertEqual(comp.outcome, "worse")
        self.assertEqual(final.level, "임시")
        self.assertIn("보관", final.label)

    def test_much_worse_than_current_is_discard(self):
        ev, comp, final = final_for(SUPER_BODY, STRONG_BODY)
        self.assertTrue(ev.action.startswith("🟢 확정"))
        self.assertEqual(comp.outcome, "worse")
        self.assertLessEqual(comp.points, -20)
        self.assertEqual(final.level, "버림")

    def test_similar_to_current_keeps_current(self):
        ev, comp, final = final_for(STRONG_BODY, SIMILAR_BODY)
        self.assertTrue(ev.action.startswith("🟢 확정"))
        self.assertEqual(comp.outcome, "similar")
        self.assertEqual(final.label, "🟡 임시 · 지금 거 유지")

    def test_upgrade_with_low_fit_is_temporary_wear(self):
        # 빌드 적합도는 낮아도 지금 것보다 나으면 버리지 않고 일단 착용.
        ev, comp, final = final_for(TRASH_BODY, WEAK_BODY)
        self.assertEqual(comp.outcome, "better")
        self.assertNotEqual(ev.action_short, "🟢 확정")
        self.assertEqual(final.label, "🟡 임시 · 일단 착용")

    def test_same_item_is_not_discard(self):
        _ev, comp, final = final_for(WEAK_BODY, WEAK_BODY)
        self.assertTrue(comp.same_item)
        self.assertEqual(final.level, "임시")
        self.assertIn("지금 낀 장비", final.label)

    def test_unique_capped_at_temporary_even_if_better(self):
        unique = samples.KO_WITCH_SCEPTRE.replace("아이템 희귀도: 희귀",
                                                   "아이템 희귀도: 고유")
        ev = evaluate(parse_item(unique), "djinn_varashta")
        comp = Comparison(current=parse_item(samples.KO_WITCH_WAND),
                          new=ev.item, verdict="✅ 교체 추천", points=30.0)
        final = present.final_verdict(ev, comp)
        self.assertEqual(final.label, "🟡 임시 · 고유 효과 확인")

    def test_survival_blocked_upgrade_kept_as_temporary(self):
        # 딜은 오르는데 생명·저항이 무너져 비교에서 막힌 경우(points 양수).
        mid_body = WEAK_BODY.replace("최대 생명력 +40", "최대 생명력 +70") \
            .replace("화염 저항 +20%", "화염 저항 +25%") \
            .replace("방어도: 300", "방어도: 400")
        ev = evaluate(parse_item(mid_body), "charged_slash")
        self.assertTrue(ev.action.startswith("🟡 임시"))
        comp = Comparison(current=parse_item(STRONG_BODY), new=ev.item,
                          verdict="❌ 교체 비추천", points=5.0)
        final = present.final_verdict(ev, comp)
        self.assertEqual(final.level, "임시")
        self.assertIn("보관", final.label)

    def test_unregistered_uses_build_fit_only(self):
        ev = evaluate(parse_item(samples.KO_TRASH_RING), "bleed_cyclone")
        final = present.final_verdict(ev, None)
        self.assertEqual(final.level, "버림")
        self.assertIn("빌드 적합도만으로 판정", final.reason)


if __name__ == "__main__":
    unittest.main()
