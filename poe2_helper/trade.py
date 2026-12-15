# -*- coding: utf-8 -*-
"""거래소 시세 조회 (카카오 호스트 trade2 API, 표준 라이브러리만).

버튼을 눌렀을 때만 조회한다. 403/429 면 거래 사이트 링크를 돌려준다.
"""
from __future__ import annotations

import json
import re
import urllib.error
import urllib.parse
import urllib.request
from typing import List, Optional, Tuple

BASE = "https://poe.kakaogames.com/api/trade2"
SITE = "https://poe.kakaogames.com/trade2/search/poe2"
HEADERS = {
    "Content-Type": "application/json",
    "User-Agent": "Poe2-skill/1.0 (github.com/skimgh20/Poe2-skill)",
}
CURRENCY_KR = {"exalted": "엑잘티드", "chaos": "카오스", "divine": "디바인",
               "regal": "리갈", "alch": "연금술", "vaal": "바알"}

_league: Optional[str] = None
_stats: Optional[dict] = None


def _call(method: str, path: str, body=None):
    data = json.dumps(body).encode() if body is not None else None
    for attempt in range(2):
        req = urllib.request.Request(BASE + path, data=data, headers=HEADERS,
                                     method=method)
        try:
            with urllib.request.urlopen(req, timeout=12) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError:
            raise
        except Exception:
            if attempt:
                raise


def league() -> str:
    global _league
    if _league is None:
        result = _call("GET", "/data/leagues")["result"]
        _league = result[0]["id"]
    return _league


def stat_ids() -> dict:
    """옵션 템플릿 텍스트(# 치환) → stat id."""
    global _stats
    if _stats is None:
        out = {}
        for group in _call("GET", "/data/stats")["result"]:
            for entry in group.get("entries", []):
                # explicit 우선 — 먼저 넣은 것을 유지하되 explicit 로 덮는다
                if entry["text"] not in out or group["id"] == "explicit":
                    out[entry["text"]] = entry["id"]
        _stats = out
    return _stats


def _template(text: str) -> str:
    text = re.sub(r"\d+(?:\.\d+)?\s*-\s*\d+(?:\.\d+)?", "#~#", text)
    return re.sub(r"\d+(?:\.\d+)?", "#", text).strip()


def build_query(item) -> dict:
    query = {"status": {"option": "available"}}
    if item.rarity == "unique" and item.name:
        query["name"] = item.name
        if item.base:
            query["type"] = item.base
    else:
        if item.base:
            query["type"] = item.base
        rarity = {"rare": "rare", "magic": "magic"}.get(item.rarity)
        if rarity:
            query["filters"] = {"type_filters": {"filters": {
                "rarity": {"option": rarity}}}}
        try:
            ids = stat_ids()
        except Exception:
            ids = {}
        filters = []
        for mod in item.mods[:6]:
            sid = ids.get(_template(mod.text))
            if sid and all(f["id"] != sid for f in filters):
                filters.append({"id": sid,
                                "value": {"min": round(mod.value * 0.8, 1)}})
            if len(filters) >= 3:
                break
        if filters:
            query["stats"] = [{"type": "and", "filters": filters}]
    return {"query": query, "sort": {"price": "asc"}}


def search_link(item) -> str:
    body = build_query(item)
    q = urllib.parse.quote(json.dumps(body, ensure_ascii=False), safe="")
    return f"{SITE}/{urllib.parse.quote(league(), safe='')}?q={q}"


def price_check(item) -> Tuple[List[str], str]:
    """(화면에 보여줄 줄들, 거래 사이트 링크). 실패하면 예외 대신 안내 줄."""
    body = build_query(item)
    lg = urllib.parse.quote(league(), safe="")
    link = (f"{SITE}/{lg}?q="
            + urllib.parse.quote(json.dumps(body, ensure_ascii=False), safe=""))
    try:
        found = _call("POST", f"/search/poe2/{lg}", body)
        ids = found.get("result", [])[:10]
        if not ids:
            return ["💰 거래소: 비교 매물 없음 (옵션 조건이 빡셀 수 있어)"], link
        detail = _call("GET", f"/fetch/{','.join(ids)}?query={found['id']}")
    except urllib.error.HTTPError as exc:
        if exc.code == 429:
            return ["💰 거래소: 조회 제한에 걸렸어. 잠시 뒤 다시 눌러줘"], link
        return [f"💰 거래소 조회 실패({exc.code}) — 링크로 직접 확인해줘"], link
    except Exception:
        return ["💰 거래소 조회 실패 — 링크로 직접 확인해줘"], link
    prices = []
    for entry in detail.get("result", []):
        price = (entry.get("listing") or {}).get("price")
        if price:
            cur = CURRENCY_KR.get(price.get("currency"), price.get("currency"))
            prices.append(f"{price.get('amount')} {cur}")
    lines = [f"💰 거래소 매물 {found.get('total', len(ids))}개 · 싼 순: "
             + ", ".join(prices[:10])]
    return lines, link
