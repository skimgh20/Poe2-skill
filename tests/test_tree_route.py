# -*- coding: utf-8 -*-
"""패시브 길잡이 검수 — 시작점·구간별 길·전직 시작 노드.

워리어 산산조각 타이탄 캡처에서 드러난 문제들을 고정한다:
- 근사 빌드 길이 액트 구간을 무시하고 엔드게임 전체를 그렸다.
- 최단 길 동률일 때 능력치 이동 노드로 돌아가는 길이 나왔다.
- 집합 순회 순서 때문에 실행할 때마다 길이 달라졌다.
"""
import unittest

from poe2_helper import data, tree

APPROX_IDS = [b["id"] for b in data.BUILDS if b["id"] not in tree.EXACT_TREES]


class ClassStartTest(unittest.TestCase):
    def test_every_class_start_is_a_real_class_node(self):
        nodes = tree.load_tree()["nodes"]
        adj = tree._adjacency()
        self.assertEqual(set(tree.CLASS_START), set(data.CLASS_IDS))
        for class_id, start in tree.CLASS_START.items():
            node = nodes[start]
            self.assertFalse(node[5], f"{class_id}: 시작점이 전직 노드")
            # 본 트리로 이어지는 첫 노드가 있어야 한다.
            main_next = [o for o in adj[start] if not nodes[o][5]]
            self.assertTrue(main_next, f"{class_id}: 시작점에서 본 트리로 못 감")

    def test_warrior_start_is_marauder_node(self):
        nodes = tree.load_tree()["nodes"]
        self.assertEqual(tree.CLASS_START["warrior"], "47175")
        self.assertEqual(nodes["47175"][2], "MARAUDER")

    def test_warrior_start_area_matches_official_export(self):
        # GGG 공식 poe2-skilltree-export 1.0.0 (73854d1) data.json 좌표.
        # 시작점·첫 노드 두 개·Brutal 위치가 게임과 같은지 고정한다.
        # 첫 노드: 서쪽 Melee Damage, 남서쪽 Armour.
        nodes = tree.load_tree()["nodes"]
        expected = {
            "47175": (-1271, 733),    # MARAUDER 시작점
            "3936": (-1526, 733),     # Melee Damage (서쪽)
            "38646": (-1398, 957),    # Armour (남서쪽)
            "5710": (-2864, 1160),    # Brutal
        }
        for nid, (x, y) in expected.items():
            self.assertEqual((nodes[nid][0], nodes[nid][1]), (x, y), nid)
        adj = tree._adjacency()
        main_next = {o for o in adj["47175"] if not nodes[o][5]}
        self.assertEqual(main_next, {"3936", "38646"})

    def test_route_bounds_is_start_area_not_whole_tree(self):
        min_x, min_y, max_x, max_y = tree.route_bounds("sunder_titan", "act1")
        nodes = tree.load_tree()["nodes"]
        for nid in ("47175", "5710", "7721"):  # 시작점, Brutal, Relentless
            self.assertTrue(min_x <= nodes[nid][0] <= max_x, nid)
            self.assertTrue(min_y <= nodes[nid][1] <= max_y, nid)
        whole = tree.main_bounds()
        self.assertLess(max_x - min_x, (whole[2] - whole[0]) / 4)
        self.assertLess(max_y - min_y, (whole[3] - whole[1]) / 4)


class ApproxRouteStageTest(unittest.TestCase):
    def test_sunder_act1_route_only_act1_targets(self):
        taken, edges, marks = tree.route("sunder_titan", "act1")
        self.assertEqual([m[0] for m in marks],
                         ["Brutal", "Smash", "Relentless"])
        self.assertEqual([m[2] for m in marks], [5, 7, 11])
        self.assertEqual(len(taken) - 1, 11)

    def test_sunder_act1_path_uses_cluster_nodes_not_attributes(self):
        taken, _edges, _marks = tree.route("sunder_titan", "act1")
        nodes = tree.load_tree()["nodes"]
        # Brutal 가는 길은 Melee Damage·Stun Buildup 클러스터 안쪽이어야 한다.
        self.assertTrue({"46325", "39581", "6839"} <= taken)
        self.assertFalse(any(nodes[n][2] == "Attribute" for n in taken))

    def test_sunder_act2_includes_act2_targets(self):
        _taken, _edges, marks = tree.route("sunder_titan", "act2")
        names = [m[0] for m in marks]
        self.assertIn("Singular Purpose", names)
        self.assertIn("Sturdy Metal", names)
        self.assertNotIn("Devastation", names)
        # Sturdy Metal은 Relentless 가는 길에서 이미 지나쳐 찍는다.
        points = {name: pts for name, _nid, pts in marks}
        self.assertEqual(points["Sturdy Metal"], 9)
        self.assertEqual(points["Singular Purpose"], 20)

    def test_devastation_is_fissure_notable(self):
        # 같은 이름이 두 개다. 산산조각용은 균열(Fissure) 쪽 1155여야 한다.
        targets = dict((name, nid)
                       for name, nid, _s in tree.target_nodes("sunder_titan"))
        self.assertEqual(targets["Devastation"], "1155")

    def test_approx_routes_grow_by_stage_and_stay_connected(self):
        nodes = tree.load_tree()["nodes"]
        adj = tree._adjacency()
        for build_id in APPROX_IDS:
            prev_taken = set()
            for stage in data.STAGE_KEYS:
                taken, edges, marks = tree.route(build_id, stage)
                start = tree.CLASS_START[data.build_class(build_id)]
                self.assertIn(start, taken, f"{build_id}/{stage}")
                self.assertTrue(prev_taken <= taken,
                                f"{build_id}/{stage}: 앞 구간 길이 사라짐")
                prev_taken = taken
                # 전직 노드는 본 트리 길에 섞이면 안 된다.
                self.assertFalse(any(nodes[n][5] for n in taken),
                                 f"{build_id}/{stage}")
                # 간선은 실제 연결만, 길은 시작점에서 전부 이어져야 한다.
                self.assertTrue(all(b in adj[a] for a, b in edges),
                                f"{build_id}/{stage}")
                seen = {start}
                stack = [start]
                edge_adj = {}
                for a, b in edges:
                    edge_adj.setdefault(a, set()).add(b)
                    edge_adj.setdefault(b, set()).add(a)
                while stack:
                    cur = stack.pop()
                    for nxt in edge_adj.get(cur, ()):
                        if nxt not in seen:
                            seen.add(nxt)
                            stack.append(nxt)
                self.assertEqual(seen, taken, f"{build_id}/{stage}: 끊긴 길")
                # 목표는 선택 구간까지만, 누적 포인트는 오름차순.
                upto = data.STAGE_KEYS.index(stage)
                target_stage = {name: s for name, _n, s
                                in tree.target_nodes(build_id)}
                for name, _nid, _pts in marks:
                    self.assertLessEqual(
                        data.STAGE_KEYS.index(target_stage[name]), upto,
                        f"{build_id}/{stage}: {name}")
                pts = [m[2] for m in marks]
                self.assertEqual(pts, sorted(pts), f"{build_id}/{stage}")

    def test_approx_full_route_within_budget(self):
        for build_id in APPROX_IDS:
            _taken, _edges, marks = tree.route(build_id, "act5_6")
            self.assertTrue(marks, build_id)
            self.assertLessEqual(marks[-1][2], 90, build_id)

    def test_route_is_deterministic(self):
        for build_id in APPROX_IDS:
            first = tree.route(build_id, "act5_6")
            second = tree.route(build_id, "act5_6")
            self.assertEqual(first[0], second[0], build_id)
            self.assertEqual(sorted(first[1]), sorted(second[1]), build_id)
            self.assertEqual(first[2], second[2], build_id)


class AscendancyTreeTest(unittest.TestCase):
    def test_titan_start_and_taken_by_stage(self):
        nodes = tree.load_tree()["nodes"]
        self.assertEqual(tree.ascendancy_start("Warrior1"), "32534")
        self.assertEqual(nodes["32534"][2], "Titan")
        all_ids, taken = tree.ascendancy_nodes("sunder_titan", "act1")
        self.assertEqual(len(all_ids), 17)
        self.assertEqual(taken, set())  # 전직 전
        _all, taken = tree.ascendancy_nodes("sunder_titan", "act2")
        self.assertIn("Earthbreaker",
                      {nodes[n][2] for n in taken})
        self.assertIn("32534", taken)  # 시작점부터 이어진다

    def test_every_build_ascendancy_has_start(self):
        for build in data.BUILDS:
            for stage in data.STAGE_KEYS:
                asc = tree.build_ascendancy_id(build["id"], stage)
                self.assertIsNotNone(tree.ascendancy_start(asc),
                                     f"{build['id']}/{stage}: {asc}")


class MainBoundsTest(unittest.TestCase):
    def test_main_bounds_exclude_ascendancy_trees(self):
        min_x, min_y, max_x, max_y = tree.main_bounds()
        nodes = tree.load_tree()["nodes"]
        for node in nodes.values():
            if not node[5]:
                self.assertTrue(min_x <= node[0] <= max_x)
                self.assertTrue(min_y <= node[1] <= max_y)
        # 전직 트리까지 포함한 전체 범위보다 확실히 좁아야 한다.
        bounds = tree.load_tree()["bounds"]
        self.assertLess(max_x - min_x, bounds[2] - bounds[0])
        self.assertLess(max_y - min_y, bounds[3] - bounds[1])


if __name__ == "__main__":
    unittest.main()
