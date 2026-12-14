# -*- coding: utf-8 -*-
"""화면에 넣을 텍스트 조립(순수 함수). tkinter 없이 테스트 가능."""

from __future__ import annotations

from typing import List, Optional, Tuple

from . import data
from .evaluate import Evaluation
from .items import Item

# (스타일 태그, 문자열)
Line = Tuple[str, str]


def build_choices() -> List[Tuple[str, str]]:
    return [(b["id"], f"{b['name']} · {b['ascendancy']}") for b in data.BUILDS]


def stage_choices() -> List[Tuple[str, str, str]]:
    return [(k, label, rng) for k, label, rng in data.STAGES]


def header_text(build_id: str, stage_key: str) -> str:
    b = data.get_build(build_id)
    return f"{b['name']} · {data.stage_label(stage_key)} ({data.stage_range(stage_key)})"


def stage_lines(build_id: str, stage_key: str) -> List[Line]:
    b = data.get_build(build_id)
    st = data.get_stage(build_id, stage_key)
    out: List[Line] = []

    out.append(("h1", f"{b['name']}"))
    out.append(("sub", f"{b['ascendancy']} · {b['tagline']}"))
    out.append(("dim", f"패치 {data.PATCH}"))
    out.append(("gap", ""))
    out.append(("h2", f"{data.stage_label(stage_key)}  ({st['level']})"))
    out.append(("body", st["headline"]))
    out.append(("gap", ""))

    out.append(("h3", "주력 스킬 & 보조 젬 (우선순위 순)"))
    for sk in st["skills"]:
        out.append(("skill", f"• {sk['name']}  —  {sk['role']}"))
        if sk["supports"]:
            out.append(("supp", "   보조: " + " → ".join(sk["supports"])))
        if sk.get("note"):
            out.append(("note", "   " + sk["note"]))
    out.append(("gap", ""))

    out.append(("h3", "정신력 젬 (Spirit)"))
    for s in st["spirit"]:
        out.append(("body_bullet", f"• {s}"))
    out.append(("gap", ""))

    out.append(("h3", "태세 & 콤보"))
    for c in st["combo"]:
        out.append(("body_bullet", f"• {c}"))
    out.append(("gap", ""))

    out.append(("h3", "패시브 & 능력치 (힘/민첩)"))
    for p in st["passives"]:
        out.append(("body_bullet", f"• {p}"))
    out.append(("gap", ""))

    out.append(("h3", "승천 순서"))
    for a in st["ascendancy"]:
        out.append(("body_bullet", f"• {a}"))
    out.append(("gap", ""))

    out.append(("h3", "장비 우선순위"))
    for g in st["gear"]:
        out.append(("body_bullet", f"• {g}"))
    out.append(("gap", ""))

    if st.get("notes"):
        out.append(("h3", "메모"))
        for n in st["notes"]:
            out.append(("note", "• " + n))
        out.append(("gap", ""))

    srcs = ", ".join(data.SOURCES.get(s, s) for s in st["source"].split(", "))
    out.append(("footer", f"근거: {st['confidence']} · {srcs}"))
    out.append(("footer", data.NAME_LEGEND))
    return out


def stage_text(build_id: str, stage_key: str) -> str:
    return "\n".join(t for _s, t in stage_lines(build_id, stage_key))


def evaluation_lines(ev: Evaluation, limit_matched: int = 6) -> List[Line]:
    it = ev.item
    out: List[Line] = []
    out.append(("h2", "🎯 아이템 감정 결과"))
    out.append(("body", it.summary_line()))
    if it.base and it.base != it.name:
        out.append(("dim", f"베이스: {it.base}"))
    req = []
    if it.req_level:
        req.append(f"레벨 {it.req_level}")
    if it.req_str:
        req.append(f"힘 {it.req_str}")
    if it.req_dex:
        req.append(f"민첩 {it.req_dex}")
    if it.req_int:
        req.append(f"지능 {it.req_int}")
    if req:
        out.append(("dim", "요구: " + " / ".join(req)))
    out.append(("gap", ""))

    tag = "verdict_good" if ev.rank >= 3 else ("verdict_ok" if ev.rank == 2 else
                                               ("verdict_mid" if ev.rank == 1 else "verdict_bad"))
    out.append((tag, ev.verdict_line()))
    out.append(("dim", f"평가 빌드: {ev.build_name} · {it.slot_label} 기준"))
    out.append(("gap", ""))

    if ev.matched:
        out.append(("h3", "잘 맞는 옵션"))
        for label, score in ev.matched[:limit_matched]:
            out.append(("body_bullet", f"• {label}  (+{score:.1f})"))
    if ev.missing:
        out.append(("h3", "빠진 핵심 옵션"))
        out.append(("warn", "• " + ", ".join(ev.missing)))
    if ev.notes:
        out.append(("h3", "메모"))
        for n in ev.notes:
            out.append(("note", "• " + n))
    out.append(("gap", ""))
    out.append(("footer", data.NAME_LEGEND))
    return out


def evaluation_text(ev: Evaluation) -> str:
    return "\n".join(t for _s, t in evaluation_lines(ev))


def mini_text(build_id: str, stage_key: str, last_verdict: Optional[str] = None) -> str:
    b = data.get_build(build_id)
    base = f"{b['name']} · {data.stage_label(stage_key)}"
    if last_verdict:
        return f"{base}  |  {last_verdict}"
    return base


def empty_item_hint() -> str:
    return ("게임에서 아이템에 마우스를 올리고 Ctrl+C → 여기에 붙여넣기.\n"
            "또는 '자동 감지'를 켜 두면 클립보드가 바뀔 때 자동으로 감정합니다.")
