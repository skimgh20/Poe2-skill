# -*- coding: utf-8 -*-
"""GGG 공식 poe2-skilltree-export data.json -> poe2_helper/tree_data.py 축소본.

사용법: python3 scripts/make_tree_data.py <data.json 경로>

남기는 것: 좌표·이름·종류(노터블/키스톤)·연결(out)·전직 id, 그리고
연결선 곡선의 원 중심(arcs). 게임 연결선 규칙은 이렇다.

- connections 에 orbitX/orbitY 가 있으면 그 점을 중심으로 한 원호.
- connections 에 orbit 만 있고 중심이 없으면 직선 지정(아래 규칙보다 우선).
- 그 외에는 같은 그룹·같은 orbit(0 제외)인 노드끼리 그룹 중심 원호.
- 나머지는 직선.

원호 간선은 중심 좌표만 미리 계산해 넣으므로, 그릴 때는 그룹/orbit
정보가 따로 필요 없다.
"""
from __future__ import annotations

import base64
import json
import sys
import zlib
from pathlib import Path


def build(data: dict) -> dict:
    nodes = {nid: n for nid, n in data["nodes"].items() if nid != "root"}
    groups = data["groups"]

    reduced = {}
    for nid, n in nodes.items():
        kind = 2 if n.get("isKeystone") else 1 if n.get("isNotable") else 0
        reduced[nid] = [
            round(n["x"]), round(n["y"]), n.get("name") or "", kind,
            list(n.get("out") or []), n.get("ascendancyId") or "",
        ]

    # 명시적 연결 정보: 중심이 있으면 원호, 없으면 직선 지정.
    explicit = {}
    for nid, n in nodes.items():
        for conn in n.get("connections") or []:
            edge = tuple(sorted((nid, str(conn["to"])), key=int))
            explicit[edge] = conn

    arcs = []
    seen = set()
    for nid, n in nodes.items():
        for other in n.get("out") or []:
            if other not in nodes:
                continue
            edge = tuple(sorted((nid, other), key=int))
            if edge in seen:
                continue
            seen.add(edge)
            a, b = nodes[edge[0]], nodes[edge[1]]
            conn = explicit.get(edge)
            if conn is not None:
                if "orbitX" not in conn:
                    continue  # 직선 지정
                cx, cy = conn["orbitX"], conn["orbitY"]
            elif (a["group"] == b["group"] and a["orbit"] == b["orbit"]
                    and a["orbit"] != 0):
                group = groups[str(a["group"])]
                cx, cy = group["x"], group["y"]
            else:
                continue  # 직선
            arcs.append([int(edge[0]), int(edge[1]), round(cx), round(cy)])
    arcs.sort()

    return {
        "bounds": [data["min_x"], data["min_y"],
                   data["max_x"], data["max_y"]],
        "nodes": reduced,
        "arcs": arcs,
    }


def main() -> None:
    src = Path(sys.argv[1])
    reduced = build(json.loads(src.read_text(encoding="utf-8")))
    raw = json.dumps(reduced, ensure_ascii=False,
                     separators=(",", ":")).encode("utf-8")
    encoded = base64.b85encode(zlib.compress(raw, 9)).decode("ascii")
    lines = [encoded[i:i + 100] for i in range(0, len(encoded), 100)]
    out = Path(__file__).resolve().parent.parent / "poe2_helper" / "tree_data.py"
    body = "\n".join(f'    "{line}"' for line in lines)
    out.write_text(
        '# -*- coding: utf-8 -*-\n'
        '"""GGG 공식 트리 export 축소본 (zlib+base85).\n\n'
        '좌표·이름·연결·전직 id와 연결선 곡선 중심(arcs)만 남겼다.\n'
        '재생성: python3 scripts/make_tree_data.py <data.json>\n'
        '"""\n'
        f"DATA = (\n{body}\n)\n",
        encoding="utf-8")
    print(f"{out}: nodes={len(reduced['nodes'])} arcs={len(reduced['arcs'])} "
          f"bytes={out.stat().st_size}")


if __name__ == "__main__":
    main()
