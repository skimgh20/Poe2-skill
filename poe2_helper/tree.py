# -*- coding: utf-8 -*-
"""패시브 트리 데이터 로딩과 빌드 목표 노드 추출.

tree_data.json 은 GGG 공식 poe2-skilltree-export 의 data.json 을
좌표·이름·연결만 남기고 줄인 것이다.
"""
from __future__ import annotations

import json
import os
import re
import sys
from typing import Dict, List, Tuple

from . import data

_cache = None


def _data_path() -> str:
    base = getattr(sys, "_MEIPASS", None)
    if base:
        return os.path.join(base, "poe2_helper", "tree_data.json")
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "tree_data.json")


def load_tree() -> dict:
    global _cache
    if _cache is None:
        with open(_data_path(), "r", encoding="utf-8") as fh:
            _cache = json.load(fh)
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
