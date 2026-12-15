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


def route(build_id: str):
    """시작점부터 목표 노드를 순서대로 찍는 길.

    이미 찍은 길 전체에서 갈라지는 최단 분기를 붙이므로, 되돌아가는
    구간을 새 포인트로 세지 않는다.
    반환: (찍을 노드 집합, 간선 목록, [(목표명, 노드id, 누적 포인트)])
    """
    from collections import deque
    start = CLASS_START[data.build_class(build_id)]
    adj = _adjacency()
    nodes = load_tree()["nodes"]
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
