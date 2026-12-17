# -*- coding: utf-8 -*-
"""화면에 넣을 텍스트 조립(순수 함수). tkinter 없이 테스트 가능."""

from __future__ import annotations

from typing import List, Optional, Tuple

from . import data
from .compare import Comparison, gear_label
from .evaluate import Evaluation
from .items import Item

# (스타일 태그, 문자열)
Line = Tuple[str, str]


def class_choices() -> List[Tuple[str, str]]:
    """직업 선택 버튼: (키, 화면 라벨)."""
    return [(key, label) for key, label, _en in data.CLASSES]


def build_choices(class_id: Optional[str] = None) -> List[Tuple[str, str]]:
    """빌드 목록: (키, '이름 · 전직'). class_id 를 주면 그 직업 것만."""
    builds = data.builds_for_class(class_id) if class_id else data.BUILDS
    return [(b["id"], f"{b['name']} · {b['ascendancy']}") for b in builds]


def stage_choices() -> List[Tuple[str, str, str]]:
    return [(k, label, rng) for k, label, rng in data.STAGES]


def header_text(build_id: str, stage_key: str) -> str:
    b = data.get_build(build_id)
    return f"{b['name']} · {data.stage_label(stage_key)} ({data.stage_range(stage_key)})"


# 액트 구간별 스킬 젬 레벨 안내 — 주력은 가능한 최대, 보조는 그다음.
SKILL_LEVEL_GUIDE = {
    "act1": [
        "주력 스킬은 미가공 젬이 떨어질 때마다 올려라. 캐릭터 15레벨쯤이면 젬 5레벨이 목표다.",
        "보조 스킬은 여유 젬이 있을 때만 올려라.",
        "준비 태세만 만드는 스킬은 레벨을 올리지 마라. 마나만 늘어난다.",
    ],
    "act2": [
        "주력 스킬은 계속 가능한 최대 레벨로 올려라. 미가공 젬은 주력부터 쓴다.",
        "보조 스킬은 주력을 올리고 남는 젬으로 올려라.",
        "마나가 모자라서 스킬을 못 돌리면 한 단계 낮춰라. 못 쓰는 고레벨보다 계속 쓰는 저레벨이 세다.",
    ],
    "act3_4": [
        "주력 스킬은 가능한 최대 레벨을 유지해라.",
        "보조 스킬도 주력 다음으로 올려라. 보스용 스킬을 먼저 올리면 좋다.",
        "레벨을 올렸는데 마나가 막히면 한 단계 낮춰라.",
    ],
    "act5_6": [
        "주력 스킬 젬 20레벨이 목표다. 20레벨 젬은 캐릭터 레벨 90이 필요하다.",
        "장비의 +스킬 레벨 옵션으로 21레벨 이상을 노려라.",
        "보조 스킬도 20레벨까지 올려라. 마나가 막히면 주력부터 챙겨라.",
    ],
}


def stage_lines(build_id: str, stage_key: str) -> List[Line]:
    b = data.get_build(build_id)
    st = data.get_stage(build_id, stage_key)
    labels = data.class_labels(b["class"])
    out: List[Line] = []

    out.append(("h1", f"{b['name']}"))
    out.append(("sub", f"{data.class_label(b['class'])} · {b['ascendancy']} · {b['tagline']}"))
    out.append(("dim", f"패치 {data.PATCH}"))
    out.append(("gap", ""))
    out.append(("h2", f"{data.stage_label(stage_key)}  ({st['level']})"))
    out.append(("body", st["headline"]))
    out.append(("gap", ""))
    out.append(("h3", "🎯 지금 할 것"))
    if st["passives"]:
        out.append(("body_bullet", f"• 패시브 1순위: {st['passives'][0]}"))
    if st["ascendancy"]:
        out.append(("body_bullet", f"• 승천: {st['ascendancy'][0]}"))
    if st["gear"]:
        out.append(("body_bullet", f"• 장비: {st['gear'][0]}"))
    out.append(("gap", ""))

    out.append(("h3", "주력 스킬 & 보조 젬 (우선순위 순)"))
    for sk in st["skills"]:
        out.append(("skill", f"• {sk['name']}  —  {sk['role']}"))
        if sk["supports"]:
            out.append(("supp", "   보조: " + " → ".join(sk["supports"])))
        if sk.get("note"):
            out.append(("note", "   " + sk["note"]))
    out.append(("gap", ""))

    out.append(("h3", "스킬 레벨은 몇까지?"))
    for line in SKILL_LEVEL_GUIDE.get(stage_key, []):
        out.append(("body_bullet", f"• {line}"))
    out.append(("gap", ""))

    out.append(("h3", labels["spirit"]))
    for s in st["spirit"]:
        out.append(("body_bullet", f"• {s}"))
    out.append(("gap", ""))

    out.append(("h3", labels["combo"]))
    for c in st["combo"]:
        out.append(("body_bullet", f"• {c}"))
    out.append(("gap", ""))

    out.append(("h3", labels["attr"] + " · 찍는 순서"))
    for i, p in enumerate(st["passives"], start=1):
        priority = f"{i}순위" if i <= 2 else "그다음"
        out.append(("body_bullet", f"{i}. [{priority}] {p}"))
    out.append(("note", "위에서부터 순서대로 찍으면 됩니다. 괄호 안 영문은 게임 패시브 트리 검색창에 넣을 이름입니다."))
    out.append(("gap", ""))

    out.append(("h3", "승천 순서"))
    for i, a in enumerate(st["ascendancy"], start=1):
        out.append(("body_bullet", f"{i}. {a}"))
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


def comparison_lines(comp: Optional[Comparison], slot_label: str = "") -> List[Line]:
    """현재 장비 비교 블록. 확정/임시/버림 바로 아래에 붙는다."""
    out: List[Line] = [("h3", "⚖️ 지금 낀 장비와 비교")]
    if comp is None:
        where = f"{slot_label} " if slot_label else ""
        out.append(("warn", f"• {where}현재 장비가 등록 안 됐어. 착용 장비를 게임에서 "
                            "Ctrl+C 한 뒤 '📌 현재 장비로 등록'을 눌러줘."))
        return out
    if comp.same_item:
        out.append(("body_bullet", f"• {comp.verdict} — {comp.reason}"))
        return out
    tag = "verdict_good" if comp.verdict.startswith("✅") else (
        "verdict_bad" if comp.verdict.startswith("❌") else "verdict_mid")
    cur_name = comp.current.name or comp.current.base or "현재 장비"
    out.append((tag, comp.verdict))
    out.append(("body_bullet", f"• {comp.summary}"))
    out.append(("note", comp.reason))
    out.append(("dim", f"비교 대상: {gear_label(comp.gear_key, comp.current)} · {cur_name}"))
    return out


def evaluation_lines(ev: Evaluation, limit_matched: int = 6,
                     comparison: Optional[Comparison] = None,
                     show_comparison: bool = True) -> List[Line]:
    it = ev.item
    out: List[Line] = []
    out.append(("h2", "🎯 아이템 감정 결과"))
    action_tag = "verdict_good" if ev.action.startswith("🟢") else (
        "verdict_mid" if ev.action.startswith("🟡") else "verdict_bad")
    out.append((action_tag, ev.action))
    out.append(("note", ev.action_reason))
    if show_comparison:
        out.extend(comparison_lines(comparison, it.slot_label))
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
    if it.unknown_lines:
        out.append(("h3", f"인식 못한 옵션 {len(it.unknown_lines)}개"))
        for line in it.unknown_lines[:4]:
            out.append(("warn", "• " + line))
        if len(it.unknown_lines) > 4:
            out.append(("warn", f"• 외 {len(it.unknown_lines) - 4}개"))
        out.append(("note", "이 옵션들은 점수에 반영되지 않았습니다."))
    out.append(("gap", ""))
    out.append(("footer", data.NAME_LEGEND))
    return out


def evaluation_text(ev: Evaluation) -> str:
    return "\n".join(t for _s, t in evaluation_lines(ev))


def mini_text(build_id: str, stage_key: str, last_verdict: Optional[str] = None) -> str:
    b = data.get_build(build_id)
    base = f"{data.class_icon(b['class'])} {b['short']} · {data.stage_label(stage_key)}"
    if last_verdict:
        return f"{base}  |  {last_verdict}"
    return base


def empty_item_hint() -> str:
    return ("게임에서 아이템에 마우스를 올리고 Ctrl+C → 여기에 붙여넣기.\n"
            "또는 '자동 감지'를 켜 두면 클립보드가 바뀔 때 자동으로 감정합니다.\n"
            "착용 장비를 Ctrl+C 한 뒤 '📌 현재 장비로 등록'을 누르면, "
            "다음부터 새 아이템이 지금 것보다 나은지 같이 알려줍니다.")
