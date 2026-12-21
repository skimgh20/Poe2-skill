# -*- coding: utf-8 -*-
"""패시브 트리 연결선 곡선 검사.

공식 데이터의 곡선 정보(connections orbitX/orbitY + 같은 그룹·같은
orbit 클러스터 원호)를 버리면 연결선이 직선으로 그어져 게임 트리와
모양이 달라진다. arcs 데이터와 edge_points, UI 그리기를 고정한다.
"""
import importlib.util
import math
import os
import unittest

from ui_fixture import FakeTkUiTest

from poe2_helper import tree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _load_generator():
    path = os.path.join(ROOT, "scripts", "make_tree_data.py")
    spec = importlib.util.spec_from_file_location("make_tree_data", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class ArcDataTest(unittest.TestCase):
    def test_arcs_cover_about_half_the_edges(self):
        loaded = tree.load_tree()
        arcs = loaded["arcs"]
        # 공식 1.0.0 기준: 전체 간선 6606개 중 원호 3128개.
        self.assertEqual(len(arcs), 3128)
        nodes = loaded["nodes"]
        edges = {(a, b) for a, n in nodes.items() for b in n[4]}
        for a, b, _cx, _cy in arcs:
            self.assertIn((str(a), str(b)), edges | {(y, x) for x, y in edges})

    def test_arc_centers_are_equidistant_from_endpoints(self):
        nodes = tree.load_tree()["nodes"]
        for a, b, cx, cy in tree.load_tree()["arcs"]:
            na, nb = nodes[str(a)], nodes[str(b)]
            ra = math.hypot(na[0] - cx, na[1] - cy)
            rb = math.hypot(nb[0] - cx, nb[1] - cy)
            # 중심·좌표를 정수로 줄인 오차만 허용한다.
            self.assertLess(abs(ra - rb), 2.0, f"{a}-{b}")

    def test_explicit_straight_overrides_group_arc(self):
        # 같은 그룹·같은 orbit 이지만 공식 데이터가 직선으로 지정한 간선.
        self.assertIsNone(tree.arc_center("11666", "13950"))
        self.assertEqual(len(tree.edge_points("11666", "13950")), 2)

    def test_warrior_start_edges_are_straight(self):
        # 시작점에서 서쪽 Melee Damage, 남서쪽 Armour 로는 직선이다.
        for other in ("3936", "38646"):
            self.assertIsNone(tree.arc_center("47175", other))
            points = tree.edge_points("47175", other)
            nodes = tree.load_tree()["nodes"]
            self.assertEqual(points[0], (nodes["47175"][0], nodes["47175"][1]))
            self.assertEqual(points[-1], (nodes[other][0], nodes[other][1]))

    def test_cluster_edge_curves_along_circle(self):
        # Brutal 클러스터 안쪽 간선은 원을 따라 휘어야 한다.
        a, b = "46325", "39581"  # Melee Damage -> Stun Buildup
        center = tree.arc_center(a, b)
        self.assertIsNotNone(center)
        self.assertEqual(center, tree.arc_center(b, a))  # 방향 무관
        points = tree.edge_points(a, b)
        self.assertGreater(len(points), 2)
        nodes = tree.load_tree()["nodes"]
        self.assertEqual(points[0], (nodes[a][0], nodes[a][1]))
        self.assertEqual(points[-1], (nodes[b][0], nodes[b][1]))
        radius = math.hypot(points[0][0] - center[0],
                            points[0][1] - center[1])
        for x, y in points[1:-1]:
            self.assertAlmostEqual(
                math.hypot(x - center[0], y - center[1]), radius, delta=2.0)
        # 중간점이 직선(현)에서 눈에 띄게 벗어나야 곡선이다.
        mid = points[len(points) // 2]
        chord_mid = ((points[0][0] + points[-1][0]) / 2,
                     (points[0][1] + points[-1][1]) / 2)
        self.assertGreater(math.hypot(mid[0] - chord_mid[0],
                                      mid[1] - chord_mid[1]), 10)

    def test_sunder_act1_route_is_mostly_arcs(self):
        _taken, edges, _marks = tree.route("sunder_titan", "act1")
        arc_edges = [e for e in edges if tree.arc_center(*e)]
        self.assertEqual(len(edges), 37)
        self.assertGreaterEqual(len(arc_edges), 20)

    def test_ascendancy_edges_have_arcs(self):
        # Oracle 전직 시작 간선은 공식 connections 원호다.
        self.assertIsNotNone(tree.arc_center("42761", "11335"))
        ids, _taken = tree.ascendancy_nodes("sunder_titan", "act2")
        id_set = set(ids)
        nodes = tree.load_tree()["nodes"]
        asc_edges = [(nid, o) for nid in ids for o in nodes[nid][4]
                     if o in id_set]
        self.assertTrue(any(tree.arc_center(a, b) for a, b in asc_edges))


class GeneratorRuleTest(unittest.TestCase):
    def test_build_applies_official_curve_rules(self):
        gen = _load_generator()
        node = lambda x, y, group, orbit, out, conn=None: {
            "x": x, "y": y, "name": "", "group": group, "orbit": orbit,
            "out": out, **({"connections": conn} if conn else {})}
        data = {
            "min_x": 0, "min_y": 0, "max_x": 0, "max_y": 0,
            "groups": {"1": {"x": 0, "y": 0}},
            "nodes": {
                # 같은 그룹·같은 orbit -> 그룹 중심 원호
                "1": node(100, 0, 1, 2, ["2"]),
                "2": node(0, 100, 1, 2, []),
                # 같은 그룹·같은 orbit 이지만 직선 지정이 우선
                "3": node(-100, 0, 1, 2, ["4"],
                          [{"to": "4", "orbit": 0}]),
                "4": node(0, -100, 1, 2, []),
                # connections 중심이 있으면 그 중심 원호
                "5": node(500, 0, 2, 0, ["6"],
                          [{"to": "6", "orbit": 3,
                            "orbitX": 550.4, "orbitY": 49.6}]),
                "6": node(600, 0, 3, 0, []),
                # 나머지는 직선
                "7": node(900, 0, 4, 0, ["8"]),
                "8": node(1000, 0, 5, 0, []),
            },
        }
        arcs = {(a, b): (cx, cy) for a, b, cx, cy in gen.build(data)["arcs"]}
        self.assertEqual(arcs, {(1, 2): (0, 0), (5, 6): (550, 50)})


class ArcDrawTest(FakeTkUiTest):
    def _capture_lines(self, canvas):
        lines = []
        orig = canvas.create_line

        def capture(*args, **kw):
            lines.append((args, kw))
            return orig(*args, **kw)

        canvas.create_line = capture
        return lines

    def test_main_tree_and_route_draw_curved_lines(self):
        self.app.build_id = "sunder_titan"
        self.app.stage_key = "act1"
        self.app.set_view("tree")
        lines = self._capture_lines(self.app.tree_canvas)
        self.app._draw_tree()
        curved = [args for args, _kw in lines if len(args) > 4]
        self.assertTrue(curved, "본 트리에 곡선 연결선이 없다")
        route_curved = [args for args, kw in lines
                        if len(args) > 4
                        and kw.get("fill") == self.app.c["route"]]
        self.assertTrue(route_curved, "하늘색 길 선이 곡선이 아니다")

    def test_ascendancy_tree_draws_curved_lines(self):
        self.app.build_id = "sunder_titan"
        self.app.stage_key = "act2"
        self.app.set_view("tree")
        lines = self._capture_lines(self.app.asc_canvas)
        self.app._draw_ascendancy()
        curved = [args for args, _kw in lines if len(args) > 4]
        self.assertTrue(curved, "전직 트리에 곡선 연결선이 없다")


if __name__ == "__main__":
    unittest.main()
