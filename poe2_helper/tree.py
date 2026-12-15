# -*- coding: utf-8 -*-
"""패시브 트리 데이터 로딩과 빌드 목표 노드 추출.

tree_data.py 는 GGG 공식 poe2-skilltree-export 의 data.json 을
좌표·이름·연결만 남기고 줄인 것이다.
"""
from __future__ import annotations

import base64
import json
import re
import zlib
from typing import Dict, List, Tuple

from . import data

_cache = None


def load_tree() -> dict:
    global _cache
    if _cache is None:
        from . import tree_data
        raw = zlib.decompress(base64.b85decode(tree_data.DATA))
        _cache = json.loads(raw.decode("utf-8"))
    return _cache


def nodes_by_name() -> Dict[str, List[str]]:
    out: Dict[str, List[str]] = {}
    for nid, node in load_tree()["nodes"].items():
        if node[2]:
            out.setdefault(node[2], []).append(nid)
    return out


_EN = re.compile(r"\(([A-Za-z][A-Za-z'’\- ]{2,})\)")


def target_nodes(build_id: str) -> List[Tuple[str, str, str]]:
    """빌드 패시브 설명에서 목표 노드 (영문명, 노드id, 액트구간) 목록."""
    build = data.get_build(build_id)
    by_name = nodes_by_name()
    seen = set()
    out = []
    for stage_key, stage in build["stages"].items():
        for text in stage["passives"]:
            for name in _EN.findall(text):
                name = name.strip()
                if name in seen or name not in by_name:
                    continue
                # 전직 노드(ascendancyId 있음)는 본 트리에서 제외
                ids = [i for i in by_name[name]
                       if not load_tree()["nodes"][i][5]]
                if not ids:
                    continue
                seen.add(name)
                out.append((name, ids[0], stage_key))
    return out

CLASS_START = {"duelist": "50986", "witch": "54447", "sorceress": "54447"}


def _adjacency():
    nodes = load_tree()["nodes"]
    adj = {nid: set(node[4]) for nid, node in nodes.items()}
    for nid, node in nodes.items():
        for other in node[4]:
            if other in adj:
                adj[other].add(nid)
    return adj


def _bfs(adj, start, goal):
    from collections import deque
    prev = {start: None}
    queue = deque([start])
    while queue:
        cur = queue.popleft()
        if cur == goal:
            break
        for nxt in adj.get(cur, ()):
            if nxt not in prev and not load_tree()["nodes"][nxt][5]:
                prev[nxt] = cur
                queue.append(nxt)
    if goal not in prev:
        return []
    path = []
    cur = goal
    while cur is not None:
        path.append(cur)
        cur = prev[cur]
    return path[::-1]


# 원본 가이드(Ronarray, Mobalytics)의 실제 트리 노드 — 충전 베기만 확보됨.
EXACT_TREES = {"charged_slash": {'act1': ['59915', '13081', '44605', '8092', '59028', '41210', '2455', '48588', '59779', '55478', '48006', '38779', '44836', '48670', '64995', '17924', '51867', '28370', '14997', '47856', '32561', '51825', '9164', '25513', '47363', '43578', '49657', '63526', '7628', '41646', '13241', '55746', '51921', '5920', '52574', '13708', '34463', '50042', '46444', '56608', '54282', '52125', '2847', '54099', '53589', '48670', '51299', '37258', '31903', '35265', '49657', '63526', '7628', '41646', '51921'], 'act2': ['59915', '13081', '44605', '8092', '59028', '41210', '28370', '14997', '47856', '32561', '51825', '9164', '25513', '47363', '13708', '2455', '48588', '3608', '57619', '15435', '58827', '27240', '8493', '45824', '61441', '54138', '37963', '15855', '46565', '20091', '59263', '23643', '18221', '28304', '52556', '16347', '52373', '37276', '37258', '55478', '48006', '48670', '64995', '17924', '51867', '31903', '35265', '51299', '7922', '45962', '48589', '15617', '38564', '13241', '55746', '61935', '4624', '43578', '49657', '63526', '7628', '41646', '52574', '5920', '51921', '43461', '25990', '25753', '34463', '50042', '46444', '8493', '54099', '2847', '52125', '54282', '64471', '28175', '21762', '37258', '31903', '35265', '51299', '63526', '7628', '41646', '51921'], 'act3_4': ['59915', '13081', '44605', '8092', '59028', '41210', '28370', '14997', '47856', '32561', '51825', '9164', '25513', '47363', '13708', '2455', '48588', '3608', '57619', '15435', '58827', '27240', '8493', '54099', '36522', '3999', '37665', '35739', '45824', '61441', '54138', '37963', '15855', '46565', '59263', '23643', '18221', '28304', '52556', '16347', '52373', '37276', '21762', '37258', '38779', '44836', '31903', '35265', '51299', '48670', '51561', '62498', '7716', '11786', '29447', '18157', '64995', '17924', '51867', '7922', '45962', '48589', '15617', '13241', '55746', '61935', '4624', '63526', '49657', '43578', '7628', '41646', '40321', '40121', '60598', '44424', '43461', '25990', '25753', '62640', '38501', '24880', '27108', '51921', '5920', '52574', '55478', '48006', '20091', '38564', '27290', '34463', '50042', '46444', '45394', '30726', '27144', '34566', '8493', '54099', '2847', '52125', '54282', '64471', '28175', '21762', '37258', '31903', '35265', '51299', '48670', '53589', '63526', '49657', '7628', '41646'], 'act5_6': ['59915', '13081', '44605', '8092', '59028', '41210', '28370', '14997', '47856', '32561', '51825', '9164', '25513', '47363', '13708', '2455', '48588', '3608', '57619', '15435', '58827', '27240', '8493', '54099', '36522', '3999', '37665', '35739', '45824', '61441', '54138', '37963', '59263', '23643', '18221', '28304', '52556', '16347', '52373', '37276', '21762', '37258', '31903', '35265', '51299', '48670', '51561', '62498', '7716', '11786', '29447', '18157', '64995', '17924', '51867', '13241', '55746', '63526', '49657', '43578', '7628', '41646', '40321', '40121', '60598', '44424', '43461', '25990', '25753', '62640', '38501', '24880', '27108', '51921', '5920', '52574', '55478', '48006', '2491', '38564', '27290', '4577', '20397', '36629', '16725', '27373', '64284', '19011', '45363', '58528', '5710', '6529', '32416', '26532', '46023', '26324', '27950', '14091', '23993', '42981', '11753', '26520', '37190', '35855', '44419', '7251', '29270', '46060', '14205', '19598', '28492', '34463', '50042', '45394', '30726', '46444', '1276', '57008', '27144', '34566', '8493', '54099', '2847', '52125', '54282', '64471', '28175', '21762', '37258', '31903', '35265', '51299', '48670', '53589', '63526', '49657', '7628', '41646']}}


def route(build_id: str, stage_key: str = "act1"):
    """시작점부터 목표 노드를 순서대로 찍는 길.

    이미 찍은 길 전체에서 갈라지는 최단 분기를 붙이므로, 되돌아가는
    구간을 새 포인트로 세지 않는다.
    반환: (찍을 노드 집합, 간선 목록, [(목표명, 노드id, 누적 포인트)])
    """
    from collections import deque
    start = CLASS_START[data.build_class(build_id)]
    adj = _adjacency()
    nodes = load_tree()["nodes"]
    exact = EXACT_TREES.get(build_id, {}).get(stage_key)
    if exact:
        taken = {start} | {n for n in exact if n in nodes and not nodes[n][5]}
        edges = [(a, b) for a in taken for b in adj.get(a, ())
                 if b in taken and a < b]
        # 목표 목록은 시작점에서 가까운 notable 순
        from collections import deque
        dist = {start: 0}
        queue = deque([start])
        while queue:
            cur = queue.popleft()
            for nxt in adj.get(cur, ()):
                if nxt in taken and nxt not in dist:
                    dist[nxt] = dist[cur] + 1
                    queue.append(nxt)
        marks = [(nodes[n][2], n, dist[n]) for n in taken
                 if nodes[n][3] and n in dist]
        marks.sort(key=lambda m: m[2])
        return taken, edges, marks
    taken = {start}
    edges = []
    marks = []
    for name, nid, _stage in target_nodes(build_id):
        prev = {s: None for s in taken}
        queue = deque(taken)
        while queue:
            cur = queue.popleft()
            if cur == nid:
                break
            for nxt in adj.get(cur, ()):
                if nxt not in prev and not nodes[nxt][5]:
                    prev[nxt] = cur
                    queue.append(nxt)
        if nid not in prev:
            continue
        path = []
        cur = nid
        while cur is not None:
            path.append(cur)
            cur = prev[cur]
        path = path[::-1]
        edges.extend(zip(path, path[1:]))
        taken.update(path)
        marks.append((name, nid, len(taken) - 1))
    return taken, edges, marks
