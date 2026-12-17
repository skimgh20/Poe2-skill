# -*- coding: utf-8 -*-
"""전직업(10직업 32빌드) 검수 — 주력 스킬·판정·트리가 깨지지 않는지."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from poe2_helper import data, present, samples, tree
from poe2_helper.evaluate import CASTER_WEIGHTS, WEIGHTS, evaluate
from poe2_helper.items import parse_item

NEW_BUILD_IDS = [b["id"] for b in data.BUILDS if b.get("ascendancy_id")]


class AllClassesTest(unittest.TestCase):
    def test_ten_classes_each_with_two_to_four_builds(self):
        self.assertEqual(len(data.CLASS_IDS), 10)
        self.assertEqual(len(data.BUILDS), 32)
        self.assertEqual(len(NEW_BUILD_IDS), 21)
        for class_id in data.CLASS_IDS:
            builds = data.builds_for_class(class_id)
            self.assertTrue(2 <= len(builds) <= 4, class_id)
            # 직업 라벨/문구가 전부 채워져 있어야 화면이 안 깨진다.
            self.assertTrue(data.class_label(class_id))
            labels = data.class_labels(class_id)
            for key in ("title", "combo", "attr", "spirit"):
                self.assertTrue(labels[key], f"{class_id}/{key}")

    def test_every_build_renders_with_main_skill_and_skill_levels(self):
        for b in data.BUILDS:
            for key in data.STAGE_KEYS:
                text = present.stage_text(b["id"], key)
                self.assertIn("⭐ 주력 스킬:", text, f"{b['id']}/{key}")
                self.assertIn("스킬 레벨은 몇까지?", text, f"{b['id']}/{key}")
                self.assertIn("근거:", text, f"{b['id']}/{key}")
                self.assertNotIn("None", text, f"{b['id']}/{key}")

    def test_new_builds_mark_approximate_tree_and_sources(self):
        for build_id in NEW_BUILD_IDS:
            b = data.get_build(build_id)
            for key, stage in b["stages"].items():
                self.assertIn("근사", stage["confidence"],
                              f"{build_id}/{key}: 근사 트리 표시 없음")
                for src in stage["source"].split(","):
                    self.assertIn(src.strip(), data.SOURCES,
                                  f"{build_id}/{key}: 알 수 없는 출처 {src}")

    def test_ascendancy_id_exists_in_tree_data(self):
        nodes = tree.load_tree()["nodes"]
        asc_ids_in_tree = {n[5] for n in nodes.values() if n[5]}
        for b in data.BUILDS:
            for key in data.STAGE_KEYS:
                asc = tree.build_ascendancy_id(b["id"], key)
                self.assertIn(asc, asc_ids_in_tree, f"{b['id']}/{key}: {asc}")
                self.assertIn(asc, tree.ASCENDANCY_NAMES, f"{b['id']}/{key}")
            # 전직 설명에 적힌 노드가 액트 2부터 찍힌 것으로 보여야 한다.
            _all, taken = tree.ascendancy_nodes(b["id"], "act2")
            self.assertTrue(taken, f"{b['id']}: 액트 2 전직 노드 표시 없음")
            _all, taken = tree.ascendancy_nodes(b["id"], "act5_6")
            self.assertTrue(taken, f"{b['id']}: 액트 5~6 전직 노드 표시 없음")

    def test_passive_route_within_point_budget(self):
        for b in data.BUILDS:
            taken, edges, marks = tree.route(b["id"])
            self.assertTrue(marks, b["id"])
            self.assertLessEqual(marks[-1][2], 90, b["id"])
            adj = tree._adjacency()
            self.assertTrue(all(y in adj[x] for x, y in edges), b["id"])

    def test_new_build_bias_keys_are_real_weight_keys(self):
        all_keys = set()
        for table in (WEIGHTS, CASTER_WEIGHTS):
            for mods in table.values():
                all_keys.update(mods)
        for build_id in NEW_BUILD_IDS:
            b = data.get_build(build_id)
            self.assertIn(b["weight_kind"], ("attack", "caster"), build_id)
            self.assertTrue(b["bias"], f"{build_id}: 판정 선호(bias) 없음")
            for key in b["bias"]:
                self.assertIn(key, all_keys, f"{build_id}: 없는 가중치 키 {key}")
            label, keys = b["key_damage"]
            self.assertTrue(label and keys, build_id)
            for key in keys:
                self.assertIn(key, all_keys, f"{build_id}: 없는 핵심 키 {key}")

    def test_evaluation_runs_for_every_build_and_sample(self):
        for _label, text in samples.SAMPLES:
            item = parse_item(text)
            for b in data.BUILDS:
                ev = evaluate(item, b["id"])
                self.assertTrue(ev.verdict, b["id"])
                self.assertIn(ev.action_short.split(" ")[-1],
                              ("확정", "임시", "버림"), b["id"])

    def test_shield_wall_prefers_high_armour_shield(self):
        high = parse_item(
            "아이템 종류: 방패\n희귀도: 희귀\n튼튼한 탑 방패\n방어도: 900\n"
            "--------\n방어도 +180\n최대 생명력 +80\n화염 저항 +30%\n막기 확률 25%")
        low = parse_item(
            "아이템 종류: 방패\n희귀도: 희귀\n낡은 방패\n방어도: 200\n"
            "--------\n최대 생명력 +80\n화염 저항 +30%\n막기 확률 25%")
        for build_id in ("shield_wall_warbringer", "shield_wall_smith"):
            self.assertGreater(evaluate(high, build_id).ratio,
                               evaluate(low, build_id).ratio, build_id)

    def test_sample_by_build_covers_every_build(self):
        for b in data.BUILDS:
            self.assertIn(b["id"], samples.SAMPLE_BY_BUILD, b["id"])


if __name__ == "__main__":
    unittest.main()
