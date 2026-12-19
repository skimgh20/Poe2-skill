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
                  "weapon1": "무기 1", "weapon2": "무기 2",
                  "offhand1": "보조 장비 1", "offhand2": "보조 장비 2",
                  "ring1": "반지 1", "ring2": "반지 2",
                  "charm1": "부적 1", "charm2": "부적 2", "charm3": "부적 3",
                  "flask1": "플라스크 1", "flask2": "플라스크 2"}

# 한 번에 여러 개 끼는 슬롯. 반지는 2개, 부적은 최대 3개까지.
# 플라스크는 생명력 1칸·마나 1칸이 기본이라 2칸으로 둔다.
# 새 아이템은 등록된 전부와 비교해서 더 약한 쪽과 교체하는 기준으로 본다.
# 단, 플라스크는 생명력↔마나처럼 종류가 다르면 직접 교체 대상이 아니다.
MULTI_SLOT_KEYS = {
    "ring": ("ring1", "ring2"),
    "charm": ("charm1", "charm2", "charm3"),
    "flask": ("flask1", "flask2"),
}

# 무기 세트 1/2 — 주무기와 보조 장비를 세트별로 따로 등록한다.
# 새 무기는 두 세트 전부 비교해서 더 약한 세트와 교체하는 기준으로 본다.
SET_SLOT_KEYS = {
    "weapon": ("weapon1", "weapon2"),
    "offhand": ("offhand1", "offhand2"),
}


def slot_group(slot: str) -> str:
    """등록·비교 단위. 반지·부적·플라스크는 여러 개라 번호를 붙여 따로 둔다."""
    if slot in WEAPON_SLOTS:
        return "weapon"
    if slot in OFFHAND_SLOTS:
        return "offhand"
    return slot


def allowed_gear_keys(item: Item) -> Tuple[str, ...]:
    """이 아이템이 들어갈 수 있는 등록 칸 전부.

    반지·부적·플라스크는 번호 칸, 무기·보조 장비는 세트 1/2 칸,
    나머지는 자기 슬롯 한 칸이다.
    """
    if item.slot in MULTI_SLOT_KEYS:
        return MULTI_SLOT_KEYS[item.slot]
    group = slot_group(item.slot)
    if group in SET_SLOT_KEYS:
        return SET_SLOT_KEYS[group]
    return (group,)


def bulk_target_key(item: Item, counts: Dict[str, int],
                    weapon_set: int = 1) -> Optional[str]:
    """일괄 등록 모드에서 복사한 아이템이 들어갈 칸.

    반지·부적은 복사한 순서대로 1번 칸부터 채운다(counts 가 그 순서를
    기억한다). 플라스크는 종류로 가르고, 무기·보조는 지금 보는 세트에
    넣는다. 장비가 아니면 None.
    """
    if item.slot == "unknown":
        return None
    if item.slot == "flask":
        return "flask2" if item.flask_type == "mana" else "flask1"
    if item.slot in MULTI_SLOT_KEYS:
        keys = MULTI_SLOT_KEYS[item.slot]
        seen = counts.get(item.slot, 0)
        counts[item.slot] = seen + 1
        return keys[seen % len(keys)]
    group = slot_group(item.slot)
    if group in SET_SLOT_KEYS:
        return f"{group}{2 if weapon_set == 2 else 1}"
    return group


def gear_label(key: str, item: Optional[Item] = None) -> str:
    if key in GEAR_KEY_LABEL:
        base = GEAR_KEY_LABEL[key]
        if item is not None and key in ("weapon", "offhand",
                                         "weapon1", "weapon2",
                                         "offhand1", "offhand2"):
            return f"{base}({item.slot_label})"
        if item is not None and key in MULTI_SLOT_KEYS["flask"] and item.slot == "flask":
            # 생명력/마나를 한눈에 구분하되, 같은 종류가 둘이어도 칸 번호로 가른다.
            return f"{item.slot_label} {key[-1]}"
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
    # 무기 세트 분리 전 설정(weapon/offhand 단일 키)은 세트 1로 옮긴다.
    for old, new in (("weapon", "weapon1"), ("offhand", "offhand1")):
        if old in gear:
            gear.setdefault(new, gear.pop(old))
            gear.pop(old, None)
    # 부적은 최대 3개다. 예전에 4~6칸에 등록한 건 빈 부적 칸으로 옮긴다.
    for old in ("charm4", "charm5", "charm6"):
        if old in gear:
            text = gear.pop(old)
            for key in MULTI_SLOT_KEYS["charm"]:
                if key not in gear:
                    gear[key] = text
                    break
    return gear


def register_gear(gear: Dict[str, str], text: str,
                  target_key: Optional[str] = None) -> Tuple[Dict[str, str], str, Item]:
    """아이템 원문을 현재 장비로 등록한 새 dict 와 등록 키를 돌려준다.

    반지·부적·플라스크는 Ctrl+C 텍스트에 왼쪽/오른쪽 같은 칸 정보가 없어서
    프로그램이 칸을 스스로 정확히 나눌 수 없다. 그래서 화면에서 사용자가
    고른 칸(target_key)이 있으면 그 칸에만 등록하고, 다른 칸은 건드리지 않는다.
    target_key 가 없을 때만 예전 자동 배정을 쓴다: 같은 이름이면 그 칸을
    덮어쓰고, 아니면 빈 칸부터 채운다. 플라스크는 같은 종류(생명력/마나)가
    이미 있으면 그 칸을 갱신한다. 칸이 다 차 있으면 가장 먼저 등록한 칸을
    교체하는데, 이 자동 교체가 "등록할수록 자리가 바뀐다"는 혼란의 원인이었다.
    """
    item = parse_item(text)
    gear = dict(normalize_gear(gear))
    keys = allowed_gear_keys(item)
    if target_key is not None and target_key not in keys:
        raise ValueError(f"{item.slot} 슬롯에 {target_key} 칸은 없다")
    if len(keys) > 1:
        target = target_key
        if target is None and item.name:
            for key in keys:
                if key in gear and parse_item(gear[key]).name == item.name:
                    target = key
                    break
        if target is None and item.slot == "flask":
            same_type = [key for key in keys if key in gear and
                         parse_item(gear[key]).flask_type == item.flask_type]
            if len(same_type) == 1:
                target = same_type[0]
            elif len(same_type) > 1:
                # 특수 허리띠로 같은 종류를 둘 끼는 경우: 오래된 같은 종류부터 교체.
                target = next(k for k in gear if k in same_type)
        if target is None:
            for key in keys:
                if key not in gear:
                    target = key
                    break
        if target is None:
            # dict 순서 = 등록 순서. 이 슬롯에서 가장 오래된 칸을 교체한다.
            target = next(k for k in gear if k in keys)
        if target_key is None:
            # 자동 배정에서만 등록 순서를 갱신한다. 사용자가 고른 칸은
            # 자리도 순서도 그대로 둬서 반지 1/2 가 흔들리지 않게 한다.
            gear.pop(target, None)
        gear[target] = text
        return gear, target, item
    key = keys[0]
    gear[key] = text
    return gear, key, item


def registered_items(gear: Dict[str, str]) -> List[Tuple[str, Item]]:
    """등록된 장비를 (키, 아이템) 목록으로. 표시 순서 고정."""
    order = ["weapon1", "offhand1", "weapon2", "offhand2",
             "helmet", "body", "gloves", "boots",
             "amulet", "ring1", "ring2", "belt",
             "charm1", "charm2", "charm3",
             "flask1", "flask2", "jewel"]
    gear = normalize_gear(gear)
    keys = [k for k in order if k in gear] + [k for k in gear if k not in order]
    return [(k, parse_item(gear[k])) for k in keys]


_summary_cache: Dict[tuple, str] = {}


def gear_summary(gear: Dict[str, str]) -> str:
    # 등록 장비가 안 바뀌었으면 다시 파싱하지 않는다(화면 갱신 렉 방지).
    cache_key = tuple(sorted(normalize_gear(gear).items()))
    cached = _summary_cache.get(cache_key)
    if cached is not None:
        return cached
    items = registered_items(gear)
    if not items:
        return "등록된 현재 장비 없음"
    # (아래에서 만든 요약을 캐시에 넣는다)
    parts = []
    for key, item in items:
        label = gear_label(key, item)
        # 반지·부적·플라스크는 칸 번호만으로는 어느 아이템인지 알 수 없어
        # 이름까지 붙인다. (예: 반지 1(첫 반지) · 반지 2(둘째 반지))
        if any(key in keys for keys in
               list(MULTI_SLOT_KEYS.values()) + list(SET_SLOT_KEYS.values())):
            name = item.name or item.base
            if name:
                label = f"{label}({name})"
        parts.append(label)
    summary = " · ".join(parts)
    _summary_cache.clear()
    _summary_cache[cache_key] = summary
    return summary


def gear_report(gear: Dict[str, str], build_name: str = "") -> str:
    """등록 장비 전체를 한눈에 보는 텍스트. AI에게 붙여넣어 물어보기 좋다.

    합계는 장비 옵션만 더한 값이라 패시브·레벨 기본값은 빠져 있다.
    호신부 저항은 조건부라 합계에서 빼고 따로 적는다.
    """
    items = registered_items(gear)
    if not items:
        return "등록된 현재 장비 없음"
    totals = {"life": 0.0, "mana": 0.0, "str": 0.0, "dex": 0.0, "int": 0.0,
              "fire_res": 0.0, "cold_res": 0.0, "lightning_res": 0.0,
              "chaos_res": 0.0, "move_speed": 0.0}
    defence = {"armour": 0.0, "evasion": 0.0, "energy_shield": 0.0}
    for key, item in items:
        if key.startswith(("charm", "flask")):
            continue
        for name in totals:
            totals[name] += (_res(item, name) if name.endswith("_res")
                             else item.value(name))
        for name in defence:
            defence[name] += item.base_stats.get(name, 0.0)
    lines = ["[PoE2 현재 장비]"]
    if build_name:
        lines.append(f"빌드: {build_name}")
    lines.append(
        f"장비 합계(패시브 제외): 생명력 +{totals['life']:.0f} · "
        f"마나 +{totals['mana']:.0f} · 힘 +{totals['str']:.0f} · "
        f"민첩 +{totals['dex']:.0f} · 지능 +{totals['int']:.0f}")
    lines.append(
        f"저항 합계(호신부 제외): 화염 {totals['fire_res']:.0f}% · "
        f"냉기 {totals['cold_res']:.0f}% · 번개 {totals['lightning_res']:.0f}% · "
        f"카오스 {totals['chaos_res']:.0f}%")
    lines.append(
        f"방어 합계: 방어도 {defence['armour']:.0f} · 회피 {defence['evasion']:.0f} · "
        f"에너지 보호막 {defence['energy_shield']:.0f} · "
        f"이동 속도 +{totals['move_speed']:.0f}%")
    lines.append("")
    for key, item in items:
        name = item.name or item.base or "(이름 없음)"
        lines.append(f"[{gear_label(key, item)}] {name} ({item.base})")
        stats = []
        if item.phys_dps:
            stats.append(f"물리 DPS {item.phys_dps:.0f}")
        for stat_key, label in (("armour", "방어도"), ("evasion", "회피"),
                                ("energy_shield", "에너지 보호막")):
            if item.base_stats.get(stat_key):
                stats.append(f"{label} {item.base_stats[stat_key]:.0f}")
        sockets = item.base_stats.get("sockets")
        if sockets:
            rune_mods = [m for m in item.mods if m.text.endswith("(룬)")]
            stats.append(f"소켓 {sockets:.0f}개"
                         + (" (룬 박힘)" if rune_mods
                            else " (비어 있음)"))
        if stats:
            lines.append("  " + " · ".join(stats))
        for mod in item.mods:
            lines.append(f"  - {mod.text}")
        for line in item.unknown_lines:
            lines.append(f"  - {line}")
    return "\n".join(lines)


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
    # 플라스크 옵션 중 기본 회복량·지속 시간·충전 최종값에 안 잡히는 것들.
    # 회복량%·회복 속도%·충전 소모%는 기본값에 이미 반영돼 여기서 또 세지 않는다.
    ("flask_instant_pct", "즉시 회복 비율", "%", 0.15),
    ("flask_low_recovery_pct", "낮은 상태 회복 증폭", "%", 0.05),
    ("flask_charges_gained_pct", "충전량 증가", "%", 0.05),
    ("flask_charge_on_kill_pct", "처치 시 충전 획득 확률", "%", 0.10),
    ("flask_charges_per_second", "초당 충전 획득", "", 8.0),
    ("flask_minion_recovery_pct", "소환수 생명력 회복", "%", 0.03),
    ("flask_recovery_penalty_pct", "회복 시 다른 자원 제거", "%", -0.05),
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
    # 반지·부적·플라스크처럼 여러 개와 비교했을 때 비교한 칸 전부 (표시용).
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
            # 부적·플라스크 저항은 임시 버프라 상시 저항보다 가볍게 본다.
            if new.slot in ("charm", "flask") and key.endswith("_res"):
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

    # --- 플라스크 기본 수치 ---
    # 회복량·지속 시간·충전은 옵션까지 반영된 최종값이라 이걸 중심으로 본다.
    flask_type_mismatch = False
    if new.slot == "flask" or current.slot == "flask":
        new_type, cur_type = new.flask_type, current.flask_type
        flask_type_mismatch = bool(new_type and cur_type and new_type != cur_type and
                                   "hybrid" not in (new_type, cur_type))
        recovery_specs = []
        if flask_type_mismatch:
            # 종류가 다르면 회복량 숫자를 서로 빼는 것 자체가 의미가 없다.
            recovery_specs = []
        elif "hybrid" in (new_type, cur_type):
            recovery_specs = [("life", "생명력 회복량", 25.0, 10.0),
                              ("mana", "마나 회복량", 10.0, 4.0)]
        elif new_type == "life" or cur_type == "life":
            recovery_specs = [("life", "생명력 회복량", 25.0, 10.0)]
        elif new_type == "mana" or cur_type == "mana":
            recovery_specs = [("mana", "마나 회복량", 10.0, 4.0)]
        for kind, label, amount_scale, rate_scale in recovery_specs:
            key = f"flask_{kind}_recovery"
            new_amount = new.base_stats.get(key, 0) or 0
            cur_amount = current.base_stats.get(key, 0) or 0
            diff = new_amount - cur_amount
            if diff:
                deltas.append(Delta(key, label, diff))
                points += diff / amount_scale
            new_duration = new.base_stats.get("flask_duration", 0) or 0
            cur_duration = current.base_stats.get("flask_duration", 0) or 0
            new_rate = new_amount / new_duration if new_duration else 0
            cur_rate = cur_amount / cur_duration if cur_duration else 0
            rate_diff = new_rate - cur_rate
            if abs(rate_diff) >= 0.5:
                deltas.append(Delta(f"flask_{kind}_recovery_rate",
                                    f"초당 {'생명력' if kind == 'life' else '마나'} 회복", rate_diff))
                points += rate_diff / rate_scale
        duration_diff = (new.base_stats.get("flask_duration", 0) or 0) - \
                        (current.base_stats.get("flask_duration", 0) or 0)
        if duration_diff and not flask_type_mismatch:
            deltas.append(Delta("flask_duration", "지속 시간", duration_diff, "초"))
            if new_type == "utility" and cur_type == "utility":
                points += duration_diff * 2.0
        for key, label, weight in (
                ("flask_charges_max", "최대 충전", 0.10),
                ("flask_charges_used", "소모 충전", -0.50)):
            diff = (new.base_stats.get(key, 0) or 0) - \
                   (current.base_stats.get(key, 0) or 0)
            if diff and not flask_type_mismatch:
                deltas.append(Delta(key, label, diff))
                points += diff * weight
        def _uses(item: Item) -> float:
            used = item.base_stats.get("flask_charges_used", 0) or 0
            maximum = item.base_stats.get("flask_charges_max", 0) or 0
            return maximum / used if used else 0
        uses_diff = _uses(new) - _uses(current)
        if abs(uses_diff) >= 0.1 and not flask_type_mismatch:
            deltas.append(Delta("flask_uses", "가득 찼을 때 사용 횟수", uses_diff, "회"))
            points += uses_diff * 1.5

    comp.deltas = deltas
    comp.points = round(points, 1)

    # --- 판정: 생존 급락은 딜 이득으로 못 덮는다 ---
    ele_res_loss = sum(min(0.0, diffs[k]) for k in
                       ("fire_res", "cold_res", "lightning_res"))
    worst_res = min(diffs[k] for k in ("fire_res", "cold_res", "lightning_res"))
    danger = []
    # 부적·플라스크 저항은 임시 버프라 상시 생존 급락으로 보지 않는다.
    if new.slot not in ("charm", "flask"):
        if diffs["life"] <= -50:
            danger.append(f"생명이 {abs(diffs['life']):.0f}나 떨어져")
        if worst_res <= -30:
            danger.append("원소 저항 하나가 30% 넘게 떨어져")
        elif ele_res_loss <= -45:
            danger.append("원소 저항 합이 크게 떨어져")
        if diffs["move_speed"] <= -10:
            danger.append("이동 속도가 크게 느려져")

    def _is_gain(d: Delta) -> bool:
        # 소모 충전과 회복 페널티는 적을수록 좋다. 회복 플라스크는 짧을수록
        # 초당 회복이 빠르지만, 유틸리티는 길수록 좋다.
        if d.key in ("charm_charges_used", "flask_charges_used",
                     "flask_recovery_penalty_pct"):
            return d.diff < 0
        if d.key == "flask_duration" and new.flask_type in ("life", "mana"):
            return d.diff < 0
        return d.diff > 0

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

    if flask_type_mismatch:
        # 생명력 플라스크를 마나 칸에 끼는 식의 교체는 안 된다. 수치 우열보다
        # 용도 차이가 먼저라, 등록된 전부를 확인해도 직접 교체로 판정하지 않는다.
        comp.verdict = "➖ 비슷함 · 지금 거 유지"
        comp.reason = (f"종류가 달라 직접 교체 대상이 아니야. 새 건 {new.slot_label}, "
                       f"등록된 건 {current.slot_label}라 용도가 달라. "
                       "같은 종류 플라스크가 등록돼 있으면 그쪽과 비교해.")
    if "unique" in (new.rarity, current.rarity) and not comp.same_item:
        comp.reason += " 고유 효과는 수치에 안 잡히니 그것만 따로 확인해."
    if new.slot == "charm" and current.base and new.base and \
            current.base != new.base:
        comp.reason += " 부적 종류가 달라 발동 조건이 다르니 그건 따로 봐."
    if new.slot == "flask" and current.slot == "flask" and not flask_type_mismatch:
        comp.reason += f" 같은 {new.slot_label}끼리 비교했어."
    return comp


def find_comparison(gear: Dict[str, str], new: Item) -> Optional[Comparison]:
    """새 아이템과 비교할 현재 장비를 찾아 비교 결과를 돌려준다.

    반지·부적·플라스크는 등록된 전부와 비교해서 더 약한 쪽(교체 대상)을 고른다.
    플라스크는 종류가 다른 칸보다 같은 종류 칸을 먼저 고른다.
    고르는 기준은 판정 결과(교체 추천 > 비슷함 > 비추천)를 먼저 보고,
    그다음 점수 차가 큰 쪽이다. 점수만 보면 생명 급락으로 막힌 쪽이
    점수가 높아서 골라지는 경우가 있어, 그때는 다른 쪽과 바꾸는 게 맞다.
    등록된 같은 슬롯 장비가 없으면 None.
    """
    gear = normalize_gear(gear)
    # 반지·부적·플라스크는 번호 칸 전부, 무기·보조 장비는 세트 1/2 전부 비교한다.
    keys = [k for k in allowed_gear_keys(new) if k in gear]
    if new.slot in MULTI_SLOT_KEYS and new.slot in gear:
        keys.append(new.slot)  # 옛 단일 키로 저장된 경우도 비교한다.
    if not keys:
        return None
    comps = [compare_items(parse_item(gear[k]), new, gear_key=k) for k in keys]
    for comp in comps:
        comp.compared_keys = list(keys)
        if comp.same_item:
            return comp
    outcome_rank = {"better": 2, "similar": 1, "worse": 0}
    def _rank(comp: Comparison):
        same_flask_type = 1
        if new.slot == "flask":
            same_flask_type = int(comp.current.flask_type == new.flask_type or
                                  "hybrid" in (comp.current.flask_type, new.flask_type))
        return (same_flask_type, outcome_rank.get(comp.outcome, 0), comp.points)
    return max(comps, key=_rank)
