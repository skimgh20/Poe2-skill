# -*- coding: utf-8 -*-
"""현재 착용 장비와 새 아이템 비교.

설정 파일에는 슬롯별로 아이템 원문(Ctrl+C 텍스트)을 그대로 저장한다.
파싱 결과를 저장하지 않으므로 파서가 좋아지면 옛 등록 장비도 같이 좋아진다.

이 모듈은 "지금 낀 것보다 나은가"만 본다. 화면에 뜨는 확정/임시/버림은
하나뿐이며, present.final_verdict 가 빌드 적합도와 이 비교 결과를 합쳐 정한다.
특히 생명력·저항이 크게 떨어지면 딜이 올라도 비추천으로 막는다.
사용자가 금방 죽는다고 했으니 생존 급락이 딜 이득보다 먼저다.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from .items import Item, parse_item

# 주무기는 종류가 달라도(양손 검 ↔ 한손 검, 마법봉 ↔ 지팡이) 서로 비교한다.
WEAPON_SLOTS = ("weapon_1h", "weapon_2h", "other_weapon", "wand", "sceptre", "staff")
OFFHAND_SLOTS = ("shield", "focus", "quiver")
GEAR_KEY_LABEL = {"weapon": "무기", "offhand": "보조 장비",
                  "ring1": "반지 1", "ring2": "반지 2",
                  "charm1": "부적 1", "charm2": "부적 2", "charm3": "부적 3",
                  "charm4": "부적 4", "charm5": "부적 5", "charm6": "부적 6"}

# 한 번에 여러 개 끼는 슬롯. 반지는 2개, 부적은 1.0 기준 최대 6개까지.
# 새 아이템은 등록된 전부와 비교해서 더 약한 쪽과 교체하는 기준으로 본다.
MULTI_SLOT_KEYS = {
    "ring": ("ring1", "ring2"),
    "charm": ("charm1", "charm2", "charm3", "charm4", "charm5", "charm6"),
}


def slot_group(slot: str) -> str:
    """등록·비교 단위. 반지·부적은 여러 개라 번호를 붙여 따로 둔다."""
    if slot in WEAPON_SLOTS:
        return "weapon"
    if slot in OFFHAND_SLOTS:
        return "offhand"
    return slot


def gear_label(key: str, item: Optional[Item] = None) -> str:
    if key in GEAR_KEY_LABEL:
        base = GEAR_KEY_LABEL[key]
        if item is not None and key in ("weapon", "offhand"):
            return f"{base}({item.slot_label})"
        return base
    return item.slot_label if item is not None else key


def normalize_gear(raw) -> Dict[str, str]:
    """설정에서 읽은 값을 {슬롯키: 원문} 으로 정리한다. 깨진 값은 버린다."""
    if not isinstance(raw, dict):
        return {}
    gear: Dict[str, str] = {}
    for key, text in raw.items():
        if isinstance(key, str) and isinstance(text, str) and text.strip():
            gear[key] = text
    return gear


def register_gear(gear: Dict[str, str], text: str) -> Tuple[Dict[str, str], str, Item]:
    """아이템 원문을 현재 장비로 등록한 새 dict 와 등록 키를 돌려준다.

    반지·부적은 같은 이름이면 그 칸을 덮어쓰고, 아니면 빈 칸부터 채운다.
    칸이 다 차 있으면 가장 먼저 등록한 칸을 교체한다. 교체한 칸은
    dict 맨 뒤로 보내서 다음 등록 때는 그다음으로 오래된 칸이 교체된다
    (예전 코드는 항상 ring1 만 덮어써서 ring2 가 영영 안 바뀌었다).
    """
    item = parse_item(text)
    gear = dict(normalize_gear(gear))
    if item.slot in MULTI_SLOT_KEYS:
        keys = MULTI_SLOT_KEYS[item.slot]
        target = None
        if item.name:
            for key in keys:
                if key in gear and parse_item(gear[key]).name == item.name:
                    target = key
                    break
        if target is None:
            for key in keys:
                if key not in gear:
                    target = key
                    break
        if target is None:
            # dict 순서 = 등록 순서. 이 슬롯에서 가장 오래된 칸을 교체한다.
            target = next(k for k in gear if k in keys)
        gear.pop(target, None)
        gear[target] = text
        return gear, target, item
    key = slot_group(item.slot)
    gear[key] = text
    return gear, key, item


def registered_items(gear: Dict[str, str]) -> List[Tuple[str, Item]]:
    """등록된 장비를 (키, 아이템) 목록으로. 표시 순서 고정."""
    order = ["weapon", "offhand", "helmet", "body", "gloves", "boots",
             "amulet", "ring1", "ring2", "belt",
             "charm1", "charm2", "charm3", "charm4", "charm5", "charm6",
             "jewel"]
    gear = normalize_gear(gear)
    keys = [k for k in order if k in gear] + [k for k in gear if k not in order]
    return [(k, parse_item(gear[k])) for k in keys]


def gear_summary(gear: Dict[str, str]) -> str:
    items = registered_items(gear)
    if not items:
        return "등록된 현재 장비 없음"
    return " · ".join(gear_label(k, it) for k, it in items)


# ---------------------------------------------------------------------------
# 수치 뽑기
# ---------------------------------------------------------------------------
def _res(item: Item, key: str) -> float:
    """개별 저항 + 모든 원소 저항. 카오스는 all_res 가 안 붙는다."""
    value = item.value(key)
    if key != "chaos_res":
        value += item.value("all_res")
    return value


def _defence(item: Item, base_key: str, flat_key: str) -> float:
    # '방어도: 620' 같은 기본 수치는 속성까지 반영된 최종값이라
    # 고정 속성을 또 더하면 이중 계산이다. 기본 수치가 없을 때만 속성값 사용.
    base = item.base_stats.get(base_key)
    if base:
        return base
    return item.value(flat_key)


def ele_dps(item: Item) -> Optional[float]:
    lo, hi = item.base_stats.get("ele_min"), item.base_stats.get("ele_max")
    aps = item.base_stats.get("aps") or 1.0
    if lo is not None and hi is not None:
        return (lo + hi) / 2.0 * aps
    adds = sum(item.value(k) for k in
               ("adds_cold", "adds_fire", "adds_lightning", "adds_chaos"))
    if adds and item.is_weapon:
        return adds * aps
    return None


def total_dps(item: Item) -> Optional[float]:
    phys, ele = item.phys_dps, ele_dps(item)
    if phys is None and ele is None:
        return None
    return (phys or 0.0) + (ele or 0.0)


_SKILL_KEYS = [
    ("melee_skills", "근접 스킬 레벨"), ("spell_skills", "주문 스킬 레벨"),
    ("minion_skills", "소환수 스킬 레벨"),
    ("fire_spell_skills", "화염 주문 레벨"), ("cold_spell_skills", "냉기 주문 레벨"),
    ("lightning_spell_skills", "번개 주문 레벨"),
    ("chaos_spell_skills", "카오스 주문 레벨"),
    ("phys_spell_skills", "물리 주문 레벨"),
]

# (키, 라벨, 단위, 값 뽑는 함수, 점수 가중치)
_METRICS = [
    ("life", "생명", "", lambda it: it.value("life"), 0.15),
    ("fire_res", "화염저항", "%", lambda it: _res(it, "fire_res"), 0.35),
    ("cold_res", "냉기저항", "%", lambda it: _res(it, "cold_res"), 0.35),
    ("lightning_res", "번개저항", "%", lambda it: _res(it, "lightning_res"), 0.35),
    ("chaos_res", "카오스저항", "%", lambda it: _res(it, "chaos_res"), 0.20),
    ("armour", "방어도", "", lambda it: _defence(it, "armour", "armour_flat"), 0.01),
    ("evasion", "회피", "", lambda it: _defence(it, "evasion", "evasion_flat"), 0.01),
    ("es", "에너지 보호막", "", lambda it: _defence(it, "es", "es_flat"), 0.05),
    ("block", "막기", "%", lambda it: it.base_stats.get("block", 0) or it.value("block"), 1.5),
    ("move_speed", "이동 속도", "%", lambda it: it.value("move_speed"), 1.5),
    ("mana", "마나", "", lambda it: it.value("mana"), 0.03),
    ("spirit", "정신력", "", lambda it: (it.base_stats.get("spirit", 0) + it.value("spirit")), 0.20),
    ("str", "힘", "", lambda it: it.value("str"), 0.10),
    ("dex", "민첩", "", lambda it: it.value("dex"), 0.10),
    ("int", "지능", "", lambda it: it.value("int"), 0.10),
]

# 무기/장신구 딜 옵션 (DPS 로 안 잡히는 것들)
_DAMAGE_METRICS = [
    ("adds_phys", "물리 피해 추가", "", 0.8),
    ("attack_speed", "공격 속도", "%", 0.5),
    ("cast_speed", "시전 속도", "%", 0.8),
    ("crit_chance", "치명타 확률", "%", 0.3),
    ("crit_damage", "치명타 피해", "%", 0.15),
    ("spell_pct", "주문 피해", "%", 0.3),
    ("spell_fire_pct", "주문 화염 피해", "%", 0.3),
    ("spell_cold_pct", "주문 냉기 피해", "%", 0.3),
    ("spell_lightning_pct", "주문 번개 피해", "%", 0.3),
    ("spell_phys_pct", "주문 물리 피해", "%", 0.3),
    ("spell_chaos_pct", "주문 카오스 피해", "%", 0.3),
    ("minion_damage", "소환수 피해", "%", 0.3),
    ("phys_pct", "물리 피해", "%", 0.15),
    ("ele_pct", "원소 피해", "%", 0.2),
    # 부적 전용 옵션 (다른 슬롯에는 안 붙는다)
    ("charm_duration_pct", "부적 지속 시간 증가", "%", 0.15),
    ("charm_life_recovery", "사용 시 생명력 회복", "", 0.02),
    ("charm_mana_recovery", "사용 시 마나 회복", "", 0.01),
]


@dataclass
class Delta:
    key: str
    label: str
    diff: float
    unit: str = ""

    @property
    def text(self) -> str:
        sign = "+" if self.diff > 0 else ""
        value = f"{self.diff:.0f}" if abs(self.diff) >= 10 or self.diff == int(self.diff) \
            else f"{self.diff:.1f}"
        return f"{self.label} {sign}{value}{self.unit}"


@dataclass
class Comparison:
    current: Item
    new: Item
    gear_key: str = ""
    deltas: List[Delta] = field(default_factory=list)
    points: float = 0.0
    verdict: str = "➖ 비슷함 · 지금 거 유지"
    reason: str = ""
    same_item: bool = False
    # 반지·부적처럼 여러 개와 비교했을 때 비교한 칸 전부 (표시용).
    compared_keys: List[str] = field(default_factory=list)
    phys_dps_diff_pct: Optional[float] = None
    total_dps_diff_pct: Optional[float] = None

    @property
    def outcome(self) -> str:
        """최종 판정 합성에 쓰는 비교 결과: same/better/worse/similar."""
        if self.same_item:
            return "same"
        if self.verdict.startswith("✅"):
            return "better"
        if self.verdict.startswith("❌"):
            return "worse"
        return "similar"

    @property
    def summary(self) -> str:
        if self.same_item:
            return "지금 등록된 장비와 같은 아이템이야."
        if not self.deltas:
            return "핵심 수치 차이가 없어."
        return ", ".join(d.text for d in self.deltas[:8])


def _pct_diff(new: Optional[float], cur: Optional[float]) -> Optional[float]:
    if new is None or cur is None or cur <= 0:
        return None
    return (new - cur) / cur * 100.0


def compare_items(current: Item, new: Item, gear_key: str = "") -> Comparison:
    comp = Comparison(current=current, new=new, gear_key=gear_key)
    if current.raw.strip() and current.raw.strip() == new.raw.strip():
        comp.same_item = True
        comp.verdict = "📌 지금 낀 장비"
        comp.reason = "비교 대상이 아니라 현재 장비로 등록된 그 아이템이야."
        return comp

    points = 0.0
    deltas: List[Delta] = []

    # --- 무기 DPS ---
    comp.phys_dps_diff_pct = _pct_diff(new.phys_dps, current.phys_dps)
    comp.total_dps_diff_pct = _pct_diff(total_dps(new), total_dps(current))
    if new.is_weapon or current.is_weapon:
        if comp.phys_dps_diff_pct is not None and abs(comp.phys_dps_diff_pct) >= 1:
            deltas.append(Delta("phys_dps", "물리 DPS", comp.phys_dps_diff_pct, "%"))
        if comp.total_dps_diff_pct is not None and abs(comp.total_dps_diff_pct) >= 1:
            # 물리 DPS 와 거의 같으면 한 줄만 보여준다.
            if comp.phys_dps_diff_pct is None or \
                    abs(comp.total_dps_diff_pct - comp.phys_dps_diff_pct) >= 3:
                deltas.append(Delta("total_dps", "총 DPS", comp.total_dps_diff_pct, "%"))
            points += comp.total_dps_diff_pct * 1.0

    # --- 스킬 레벨 (딜에 제일 크게 먹는다) ---
    for key, label in _SKILL_KEYS:
        diff = new.value(key) - current.value(key)
        if diff:
            deltas.append(Delta(key, label, diff))
            points += diff * 12.0

    # --- 생존·기본 수치 ---
    diffs: Dict[str, float] = {}
    for key, label, unit, getter, weight in _METRICS:
        diff = getter(new) - getter(current)
        diffs[key] = diff
        if diff:
            deltas.append(Delta(key, label, diff, unit))
            # 부적 저항은 발동 중 임시 버프라 상시 저항보다 가볍게 본다.
            if new.slot == "charm" and key.endswith("_res"):
                weight *= 0.3
            points += diff * weight

    # --- DPS 에 안 잡히는 딜 옵션 ---
    # 무기 물리/원소 % 와 공격 속도는 이미 DPS 에 반영됐으니 무기끼리는 뺀다.
    weapon_pair = new.is_weapon and current.is_weapon
    for key, label, unit, weight in _DAMAGE_METRICS:
        if weapon_pair and key in ("phys_pct", "ele_pct", "attack_speed", "adds_phys"):
            continue
        diff = new.value(key) - current.value(key)
        if diff:
            deltas.append(Delta(key, label, diff, unit))
            points += diff * weight

    # --- 부적 기본 수치 (지속 시간 길수록, 소모 충전 적을수록 좋다) ---
    if new.slot == "charm" or current.slot == "charm":
        for key, label, unit, weight in (
                ("charm_duration", "부적 지속 시간", "초", 3.0),
                ("charm_charges_max", "최대 충전", "", 0.1),
                ("charm_charges_used", "소모 충전", "", -0.2)):
            diff = (new.base_stats.get(key, 0) or 0) - \
                   (current.base_stats.get(key, 0) or 0)
            if diff:
                deltas.append(Delta(key, label, diff, unit))
                points += diff * weight

    comp.deltas = deltas
    comp.points = round(points, 1)

    # --- 판정: 생존 급락은 딜 이득으로 못 덮는다 ---
    ele_res_loss = sum(min(0.0, diffs[k]) for k in
                       ("fire_res", "cold_res", "lightning_res"))
    worst_res = min(diffs[k] for k in ("fire_res", "cold_res", "lightning_res"))
    danger = []
    # 부적 저항은 발동 중에만 붙는 임시 버프라 상시 생존 급락으로 보지 않는다.
    if new.slot != "charm":
        if diffs["life"] <= -50:
            danger.append(f"생명이 {abs(diffs['life']):.0f}나 떨어져")
        if worst_res <= -30:
            danger.append("원소 저항 하나가 30% 넘게 떨어져")
        elif ele_res_loss <= -45:
            danger.append("원소 저항 합이 크게 떨어져")
        if diffs["move_speed"] <= -10:
            danger.append("이동 속도가 크게 느려져")

    def _is_gain(d: Delta) -> bool:
        # 소모 충전은 적을수록 좋다.
        return d.diff < 0 if d.key == "charm_charges_used" else d.diff > 0

    gains = [d.text for d in deltas if _is_gain(d)][:3]
    losses = [d.text for d in deltas if not _is_gain(d)][:3]

    if danger and points < 15:
        comp.verdict = "❌ 교체 비추천"
        comp.reason = " · ".join(danger) + " — 지금 죽는 게 문제라 이건 바꾸면 더 죽어."
    elif points >= 4:
        comp.verdict = "✅ 교체 추천"
        comp.reason = ("좋아지는 것: " + ", ".join(gains)) if gains else "전체적으로 지금 것보다 나아."
        if losses:
            comp.reason += " / 나빠지는 것: " + ", ".join(losses)
    elif points <= -4:
        comp.verdict = "❌ 교체 비추천"
        comp.reason = ("나빠지는 것: " + ", ".join(losses)) if losses else "전체적으로 지금 것이 나아."
    else:
        comp.verdict = "➖ 비슷함 · 지금 거 유지"
        comp.reason = "차이가 작아. 굳이 바꿀 이유가 없어."
        if gains and losses:
            comp.reason = f"좋아지는 것({', '.join(gains)})과 나빠지는 것({', '.join(losses)})이 비슷해."

    if "unique" in (new.rarity, current.rarity) and not comp.same_item:
        comp.reason += " 고유 효과는 수치에 안 잡히니 그것만 따로 확인해."
    if new.slot == "charm" and current.base and new.base and \
            current.base != new.base:
        comp.reason += " 부적 종류가 달라 발동 조건이 다르니 그건 따로 봐."
    return comp


def find_comparison(gear: Dict[str, str], new: Item) -> Optional[Comparison]:
    """새 아이템과 비교할 현재 장비를 찾아 비교 결과를 돌려준다.

    반지·부적은 등록된 전부와 비교해서 더 약한 쪽(교체 대상)을 고른다.
    고르는 기준은 판정 결과(교체 추천 > 비슷함 > 비추천)를 먼저 보고,
    그다음 점수 차가 큰 쪽이다. 점수만 보면 생명 급락으로 막힌 쪽이
    점수가 높아서 골라지는 경우가 있어, 그때는 다른 쪽과 바꾸는 게 맞다.
    등록된 같은 슬롯 장비가 없으면 None.
    """
    gear = normalize_gear(gear)
    if new.slot in MULTI_SLOT_KEYS:
        keys = [k for k in MULTI_SLOT_KEYS[new.slot] if k in gear]
        if new.slot in gear:  # 옛 단일 키로 저장된 경우도 비교한다.
            keys.append(new.slot)
    else:
        key = slot_group(new.slot)
        keys = [key] if key in gear else []
    if not keys:
        return None
    comps = [compare_items(parse_item(gear[k]), new, gear_key=k) for k in keys]
    for comp in comps:
        comp.compared_keys = list(keys)
        if comp.same_item:
            return comp
    outcome_rank = {"better": 2, "similar": 1, "worse": 0}
    return max(comps, key=lambda c: (outcome_rank.get(c.outcome, 0), c.points))
