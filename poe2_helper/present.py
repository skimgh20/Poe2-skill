# -*- coding: utf-8 -*-
"""화면에 넣을 텍스트 조립(순수 함수). tkinter 없이 테스트 가능."""

from __future__ import annotations

from dataclasses import dataclass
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


# 빌드·액트 구간별 주력 스킬 — 화면 맨 위에 한 줄로 크게 보여준다.
# 값: (화면 표시 문구, 스킬 목록에서 ⭐를 붙일 정확한 스킬 이름들)
# 구간마다 주력이 바뀌는 빌드(아크틱·출혈·나이트·방혈·진 등)는 구간별로 적었다.
# 무리용과 보스용이 갈리는 빌드는 둘 다 적어 보조 스킬과 헷갈리지 않게 했다.
# 한글명 미확인(*) 표시는 원본 데이터 표기를 그대로 따른다.
MAIN_SKILLS = {
    "arctic_cyclone": {
        "act1": ("충전 베기 (Charged Slash)", ["충전 베기 (Charged Slash)"]),
        "act2": ("회오리바람 (Cyclone)", ["회오리바람 (Cyclone)"]),
        "act3_4": ("아크틱 사이클론 (Arctic Cyclone)", ["아크틱 사이클론 (Arctic Cyclone)"]),
        "act5_6": ("아크틱 사이클론 (Arctic Cyclone)", ["아크틱 사이클론 (Arctic Cyclone)"]),
    },
    "bleed_cyclone": {
        "act1": ("천공 (Perforate) — 14레벨부터, 그전엔 교전 (Engage)",
                 ["천공 (Perforate)"]),
        "act2": ("천공 (Perforate)", ["천공 (Perforate)"]),
        "act3_4": ("회오리바람 (Cyclone) (보스는 세계절단자 (Worldcutter))",
                   ["회오리바람 (Cyclone)"]),
        "act5_6": ("회오리바람 (Cyclone) + 검투사의 기량 (Gladiator's Prowess)",
                   ["회오리바람 (Cyclone) + 검투사의 기량 (Gladiator's Prowess)"]),
    },
    "knight_squire": {
        "act1": ("충전 베기 (Charged Slash)", ["충전 베기 (Charged Slash)"]),
        "act2": ("회오리바람 (Cyclone) (본인) + 종자 소환 (Summon Squire) (동반자 딜)",
                 ["회오리바람 (Cyclone)", "종자 소환 (Summon Squire)"]),
        "act3_4": ("회오리바람 (Cyclone) + 종자 소환 (Summon Squire)",
                   ["회오리바람 (Cyclone)", "종자 소환 (Summon Squire)"]),
        "act5_6": ("종자 소환 (Summon Squire) — 종자가 딜, 본인은 지원",
                   ["종자 소환 (Summon Squire)"]),
    },
    "charged_slash": {
        "act1": ("충전 베기 (Charged Slash)", ["충전 베기 (Charged Slash)"]),
        "act2": ("충전 베기 (Charged Slash)", ["충전 베기 (Charged Slash)"]),
        "act3_4": ("충전 베기 (Charged Slash)", ["충전 베기 (Charged Slash)"]),
        "act5_6": ("충전 베기 (Charged Slash) (회오리바람은 선택 전환)",
                   ["충전 베기 (Charged Slash)"]),
    },
    "minion_infernalist": {
        "act1": ("해골 저격수 (Skeletal Sniper)", ["해골 저격수 (Skeletal Sniper)"]),
        "act2": ("해골 저격수 (Skeletal Sniper)", ["해골 저격수 (Skeletal Sniper)"]),
        "act3_4": ("해골 저격수 (Skeletal Sniper)", ["해골 저격수 (Skeletal Sniper)"]),
        "act5_6": ("해골 저격수 (Skeletal Sniper)", ["해골 저격수 (Skeletal Sniper)"]),
    },
    "ed_contagion_lich": {
        "act1": ("전염 (Contagion) (무리) + 정수 흡수 (Essence Drain) (지속 피해), 보스는 뼈 폭풍 (Bonestorm)",
                 ["전염 (Contagion)", "정수 흡수 (Essence Drain)", "뼈 폭풍 (Bonestorm)"]),
        "act2": ("정수 흡수 (Essence Drain) + 전염 (Contagion) (확산)",
                 ["정수 흡수 (Essence Drain)"]),
        "act3_4": ("정수 흡수 (Essence Drain) + 전염 (Contagion) (확산)",
                   ["정수 흡수 (Essence Drain)"]),
        "act5_6": ("정수 흡수 (Essence Drain) — 엔드게임에선 영혼 분리 (Soulrend)로 교체",
                   ["정수 흡수 (Essence Drain)", "영혼 분리 (Soulrend)"]),
    },
    "exsang_bloodmage": {
        "act1": ("전염 (Contagion) (무리) + 뼈 폭풍 (Bonestorm) (보스) — 방혈 받기 전 임시 주력",
                 ["전염 (Contagion)", "뼈 폭풍 (Bonestorm)"]),
        "act2": ("방혈 (Exsanguinate) (무리) + 뼈 폭풍 (Bonestorm) (보스)",
                 ["방혈 (Exsanguinate)", "뼈 폭풍 (Bonestorm)"]),
        "act3_4": ("방혈 (Exsanguinate) (무리) + 뼈 폭풍 (Bonestorm) (보스)",
                   ["방혈 (Exsanguinate)", "뼈 폭풍 (Bonestorm)"]),
        "act5_6": ("방혈 (Exsanguinate) (무리) + 뼈 폭풍 (Bonestorm) (보스)",
                   ["방혈 (Exsanguinate)", "뼈 폭풍 (Bonestorm)"]),
    },
    "ice_nova_chronomancer": {
        "act1": ("얼음 신성* (Ice Nova)", ["얼음 신성* (Ice Nova)"]),
        "act2": ("얼음 신성* (Ice Nova)", ["얼음 신성* (Ice Nova)"]),
        "act3_4": ("얼음 신성* (Ice Nova)", ["얼음 신성* (Ice Nova)"]),
        "act5_6": ("얼음 신성* (Ice Nova)", ["얼음 신성* (Ice Nova)"]),
    },
    "ember_firestorm_stormweaver": {
        "act1": ("잿불 연사* (Ember Fusillade) — 액트 1 초반은 번개 화살* (Spark)",
                 ["잿불 연사* (Ember Fusillade)"]),
        "act2": ("잿불 연사* (Ember Fusillade)", ["잿불 연사* (Ember Fusillade)"]),
        "act3_4": ("잿불 연사* (Ember Fusillade) (사냥) + 화염 폭풍* (Firestorm) (보스)",
                   ["잿불 연사* (Ember Fusillade)", "화염 폭풍* (Firestorm)"]),
        "act5_6": ("잿불 연사* (Ember Fusillade) (사냥) + 화염 폭풍* (Firestorm) (보스)",
                   ["잿불 연사* (Ember Fusillade)", "화염 폭풍* (Firestorm)"]),
    },
    "spark_comet_stormweaver": {
        "act1": ("번개 화살* (Spark)", ["번개 화살* (Spark)"]),
        "act2": ("번개 화살* (Spark) (보스 보조는 잿불 연사* (Ember Fusillade))",
                 ["번개 화살* (Spark)"]),
        "act3_4": ("번개 화살* (Spark)", ["번개 화살* (Spark)"]),
        "act5_6": ("번개 화살* (Spark) (맵) — 후반엔 혜성* (Comet)으로 전환",
                   ["번개 화살* (Spark)", "혜성* (Comet)"]),
    },
    "djinn_varashta": {
        "act1": ("해골 방화범 (Skeletal Arsonist) + 격노의 유령 (Raging Spirits) — 진 받기 전 임시 주력",
                 ["해골 방화범 (Skeletal Arsonist)"]),
        "act2": ("오염된 모래 켈라리* (Kelari, the Tainted Sands)",
                 ["오염된 모래 켈라리* (Kelari, the Tainted Sands)"]),
        "act3_4": ("오염된 모래 켈라리* (Kelari, the Tainted Sands) + 불타는 검 루잔* (Ruzhan, the Blazing Sword)",
                   ["오염된 모래 켈라리* (Kelari, the Tainted Sands)",
                    "불타는 검 루잔* (Ruzhan, the Blazing Sword)"]),
        "act5_6": ("오염된 모래 켈라리* (Kelari, the Tainted Sands) + 불타는 검 루잔* (Ruzhan, the Blazing Sword)",
                   ["오염된 모래 켈라리* (Kelari, the Tainted Sands)",
                    "불타는 검 루잔* (Ruzhan, the Blazing Sword)"]),
    },
}


def main_skill(build_id: str, stage_key: str):
    """(표시 문구, ⭐ 붙일 스킬 이름 목록). 없으면 (None, []).

    MAIN_SKILLS 표에 없는 빌드(신규 직업)는 스킬 역할에 '주력'이라고
    적힌 스킬을 그대로 주력으로 본다. 데이터와 표시가 어긋날 수 없다.
    """
    entry = MAIN_SKILLS.get(build_id, {}).get(stage_key)
    if entry:
        return entry[0], list(entry[1])
    stage = data.get_stage(build_id, stage_key)
    names = [sk["name"] for sk in stage["skills"] if "주력" in sk["role"]]
    if not names:
        return None, []
    return " + ".join(names), names


def main_skill_line(build_id: str, stage_key: str) -> Optional[str]:
    text, _names = main_skill(build_id, stage_key)
    return f"⭐ 주력 스킬: {text}" if text else None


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
    main_line = main_skill_line(build_id, stage_key)
    if main_line:
        out.append(("skill", main_line))
    out.append(("gap", ""))
    out.append(("h3", "🎯 지금 할 것"))
    if st["passives"]:
        out.append(("body_bullet", f"• 패시브 1순위: {st['passives'][0]}"))
    if st["ascendancy"]:
        out.append(("body_bullet", f"• 승천: {st['ascendancy'][0]}"))
    if st["gear"]:
        out.append(("body_bullet", f"• 장비: {st['gear'][0]}"))
    out.append(("gap", ""))

    out.append(("h3", "스킬 구성 — ⭐ 주력 스킬, 나머지는 보조·지원 (우선순위 순)"))
    _main_text, main_names = main_skill(build_id, stage_key)
    for sk in st["skills"]:
        mark = "⭐" if sk["name"] in main_names else "•"
        out.append(("skill", f"{mark} {sk['name']}  —  {sk['role']}"))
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


# ---------------------------------------------------------------------------
# 최종 판정 — 화면에 뜨는 확정/임시/버림은 이 하나뿐이다.
# 빌드 적합도(ev.action)와 현재 장비 비교(comp)를 합쳐서 정한다.
# 예전에는 위쪽 행동 판정과 아래쪽 적합도 판정이 따로 떠서, 고유 아이템이나
# 인식 못한 옵션이 있으면 위는 임시인데 아래는 버림으로 뜨는 일이 있었다.
# ---------------------------------------------------------------------------
@dataclass
class FinalVerdict:
    level: str   # "확정" / "임시" / "버림"
    label: str   # "🟢 확정 · 바로 착용" 처럼 화면 맨 위에 크게 뜨는 한 줄
    reason: str  # 왜 그렇게 정했는지 짧은 설명

    @property
    def short(self) -> str:
        return self.label.split(" · ")[0]

    @property
    def tag(self) -> str:
        return {"확정": "verdict_good", "임시": "verdict_mid"}.get(
            self.level, "verdict_bad")


def _caution_label(ev: Evaluation) -> Optional[str]:
    """수치만으로 단정하면 안 되는 경우의 임시 라벨. 없으면 None."""
    if ev.item.rarity == "unique":
        return "🟡 임시 · 고유 효과 확인"
    if len(ev.item.unknown_lines) >= 2:
        return "🟡 임시 · 옵션 확인"
    if ev.rank == 1 and ev.item.rarity == "rare" \
            and (ev.item.item_level or 0) >= 65:
        return "🟡 임시 · 제작/거래 베이스"
    return None


def _swap_target(comp: Optional[Comparison]) -> str:
    """반지·부적·플라스크처럼 여러 칸이면 교체할 칸 이름. 아니면 빈 문자열."""
    if comp is not None and len(comp.compared_keys) > 1 and comp.gear_key:
        return gear_label(comp.gear_key, comp.current)
    return ""


def final_verdict(ev: Evaluation, comp: Optional[Comparison] = None,
                  notify_unregistered: bool = True) -> FinalVerdict:
    """빌드 적합도 + 현재 장비 비교를 합친 최종 판정 하나.

    규칙
    - 비교에서 지금 것보다 나쁘면(교체 비추천) 확정은 절대 안 뜬다.
      빌드에 잘 맞아도 임시(보관)로, 훨씬 나쁘면 버림으로 내려간다.
    - 지금 것과 비슷하면 굳이 교체할 이유가 없어 임시(지금 거 유지).
    - 지금 것보다 나아도 빌드 적합도가 낮으면 확정 대신 임시(일단 착용).
    - 고유 효과·인식 못한 옵션·제작 베이스는 수치로 단정하지 않고 임시.
    - 현재 장비가 등록 안 됐으면 빌드 적합도만으로 정하고 그 사실을 알린다.
    """
    base = ev.action_short.split(" ", 1)[-1]  # 빌드 적합도만 본 판정
    caution = _caution_label(ev)

    if comp is None:
        reason = ev.action_reason
        if notify_unregistered:
            reason += " (현재 장비 미등록이라 빌드 적합도만으로 판정했어.)"
        return FinalVerdict(base, ev.action, reason)

    if comp.outcome == "same":
        if base == "확정":
            return FinalVerdict("확정", "🟢 확정 · 지금 낀 장비",
                                "지금 등록된 착용 장비 그 자체야. 잘 쓰고 있어.")
        return FinalVerdict("임시", "🟡 임시 · 지금 낀 장비",
                            "지금 낀 장비야. 더 좋은 게 나오면 그때 교체해.")

    if comp.outcome == "better":
        target = _swap_target(comp)
        particle = "과" if target.endswith(("1", "번", "칸")) else "와"
        swap = f"{target}{particle} 교체해." if target else "바로 교체해."
        if caution:
            return FinalVerdict("임시", caution,
                                "지금 장비보다 수치상 나아 보여도, "
                                "확인할 게 남아 있어.")
        if base == "확정":
            return FinalVerdict("확정", "🟢 확정 · 바로 착용",
                                f"빌드에도 맞고 지금 장비보다 나아. {swap}")
        return FinalVerdict("임시", "🟡 임시 · 일단 착용",
                            "빌드 적합도는 낮지만 지금 장비보다 나아서 "
                            f"일단 쓰는 게 나아. {swap}")

    if comp.outcome == "similar":
        if comp.new.slot == "flask" and comp.current.slot == "flask" and \
                comp.current.flask_type != comp.new.flask_type and \
                "hybrid" not in (comp.current.flask_type, comp.new.flask_type):
            return FinalVerdict("임시", "🟡 임시 · 지금 거 유지", comp.reason)
        if caution:
            return FinalVerdict("임시", caution,
                                "지금 장비와 비슷해. 확인할 것만 확인해둬.")
        if base == "버림":
            return FinalVerdict("버림", "🔴 버림 · 상점/분해",
                                "지금 장비와 비슷한데 빌드에도 안 맞아.")
        return FinalVerdict("임시", "🟡 임시 · 지금 거 유지",
                            "지금 장비와 비슷해서 굳이 바꿀 이유가 없어.")

    # comp.outcome == "worse" — 지금 것보다 나쁘면 확정 금지
    if caution:
        return FinalVerdict("임시", caution,
                            "지금 장비보다 수치상 나빠. 착용은 말고 확인만 해둬.")
    if base == "확정" and comp.points > -20:
        return FinalVerdict("임시", "🟡 임시 · 착용 말고 보관",
                            "빌드에는 맞지만 지금 장비보다 나빠서 "
                            "지금 바꾸면 손해야.")
    if base == "임시" and comp.points > -4:
        # 딜은 오르는데 생명·저항이 무너져서 막힌 경우 — 나중에 쓸 수 있다.
        return FinalVerdict("임시", "🟡 임시 · 착용 말고 보관",
                            "지금 바꾸면 생존이 무너져. 저항을 채운 뒤에 다시 봐.")
    return FinalVerdict("버림", "🔴 버림 · 지금 것보다 나쁨",
                        "지금 장비보다 나빠서 바꿀 이유가 없어.")


def comparison_lines(comp: Optional[Comparison], slot_label: str = "") -> List[Line]:
    """현재 장비 비교 블록. 최종 판정 아래에 증감 수치만 보여준다.

    교체 추천/비추천 같은 별도 판정은 여기 다시 띄우지 않는다.
    판정은 맨 위 최종 판정 하나뿐이고, 이 칸은 그 근거 수치다.
    """
    out: List[Line] = [("h3", "⚖️ 지금 낀 장비와 비교")]
    if comp is None:
        where = f"{slot_label} " if slot_label else ""
        out.append(("warn", f"• {where}현재 장비가 등록 안 됐어. 착용 장비를 게임에서 "
                            "Ctrl+C 한 뒤 '📌 현재 장비로 등록'을 눌러줘."))
        return out
    target = gear_label(comp.gear_key, comp.current) if comp.gear_key else ""
    if comp.same_item:
        where = f"{target}에 " if target else ""
        out.append(("body_bullet",
                    f"• 지금 등록된 {where}착용 장비와 같은 아이템이야."))
        return out
    cur_name = comp.current.name or comp.current.base or "현재 장비"
    # 반지·부적·플라스크는 어느 칸과 교체하는지가 핵심이라 맨 위에 굵게 보여준다.
    # (예전에는 맨 아래 작은 글씨라 반지 1만 비교하는 것처럼 보였다.)
    if target:
        flask_mismatch = comp.new.slot == "flask" and comp.current.slot == "flask" and \
            comp.current.flask_type != comp.new.flask_type and \
            "hybrid" not in (comp.current.flask_type, comp.new.flask_type)
        heading = "확인한 등록 플라스크" if flask_mismatch else "교체 대상"
        line = f"• {heading}: {target} · {cur_name}"
        if len(comp.compared_keys) > 1 and comp.new.slot == "flask":
            same_type = comp.current.flask_type == comp.new.flask_type or \
                "hybrid" in (comp.current.flask_type, comp.new.flask_type)
            if same_type:
                line += (f" (등록된 플라스크 {len(comp.compared_keys)}개 전부 확인해서 "
                         f"같은 종류인 {comp.new.slot_label} 쪽과 비교)")
            else:
                line += (f" (등록된 플라스크 {len(comp.compared_keys)}개 전부 확인했지만 "
                         "같은 종류가 없어 직접 교체 대상은 아니야)")
        elif flask_mismatch:
            line += " (같은 종류가 없어 직접 교체 대상은 아니야)"
        elif len(comp.compared_keys) > 1:
            line += (f" (등록된 {comp.new.slot_label} {len(comp.compared_keys)}개 "
                     "전부 비교해서 더 약한 쪽)")
        out.append(("skill", line))
    out.append(("body_bullet", f"• {comp.summary}"))
    out.append(("note", comp.reason))
    return out


def evaluation_lines(ev: Evaluation, limit_matched: int = 6,
                     comparison: Optional[Comparison] = None,
                     show_comparison: bool = True) -> List[Line]:
    it = ev.item
    out: List[Line] = []
    out.append(("h2", "🎯 아이템 감정 결과"))
    final = final_verdict(ev, comparison if show_comparison else None,
                          notify_unregistered=show_comparison)
    out.append((final.tag, final.label))
    out.append(("note", final.reason))
    out.append(("dim", f"빌드 적합도 {int(round(ev.ratio * 100))}% · "
                       f"{ev.build_name} · {it.slot_label} 기준"))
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
