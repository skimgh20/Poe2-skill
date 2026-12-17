# -*- coding: utf-8 -*-
"""아이템 평가 엔진 — 선택한 빌드 기준으로 Ctrl+C 아이템을 채점한다.

점수는 (속성 기여 + 기본 수치 기여) / (슬롯 최대치) 로 정규화하고,
빌드별 가중치와 '핵심 옵션 누락' 개수로 등급을 보정한다.

가중치 표는 직업별로 나뉜다.
* ``WEIGHTS``        — 듀얼리스트(검·방패·근접 방어구 중심)
* ``CASTER_WEIGHTS`` — 위치·소서리스(마법봉·셉터·지팡이·집중구·주문/소환수 속성)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Tuple

from . import data
from .items import Item

VERDICTS = [
    "🔴 버림",
    "🟡 임시",
    "🟢 확정",
    "🟢 확정",
]

# 플라스크는 빌드별 선호보다 회복량·충전·즉시 회복이 핵심이라 공용 표를 쓴다.
# 회복량%·회복 속도%·충전 소모%는 기본 회복 줄 최종값에 이미 반영되지만,
# 기본값이 빠진 텍스트에서도 최소한 옵션 자체는 보이게 가볍게 넣는다.
FLASK_WEIGHTS: Dict[str, Tuple[float, float]] = {
    "flask_instant_pct": (7, 100), "flask_low_recovery_pct": (6, 100),
    "flask_charges_per_second": (6, 0.25), "flask_charges_gained_pct": (5, 70),
    "flask_charge_on_kill_pct": (4, 35), "flask_recovery_pct": (4, 80),
    "flask_recovery_rate_pct": (3, 70), "flask_charge_cost_reduced_pct": (4, 32),
    "flask_max_charges_pct": (3, 70), "flask_duration_pct": (3, 50),
    "flask_minion_recovery_pct": (3, 80), "move_speed": (5, 40),
    "armour_flat": (4, 1500), "fire_res": (4, 40), "cold_res": (4, 40),
    "lightning_res": (4, 40), "chaos_res": (4, 30), "rarity": (2, 20),
    "flask": (2, 0),
}

# (가중치, 기준 수치) — 기준 수치 대비 실제 값으로 0.2~1.6배 보정
WEIGHTS: Dict[str, Dict[str, Tuple[float, float]]] = {
    "weapon_2h": {
        "phys_pct": (12, 120), "adds_phys": (10, 18), "attack_speed": (9, 12),
        "melee_skills": (12, 2), "crit_chance": (6, 25), "crit_damage": (5, 30),
        "ele_pct": (7, 40), "cold_pct": (5, 30), "fire_pct": (4, 30), "lightning_pct": (4, 30),
        "adds_cold": (7, 25), "adds_fire": (5, 25), "adds_lightning": (5, 25),
        "accuracy": (4, 250), "bleed": (7, 0), "freeze": (5, 0), "leech_mana": (4, 3),
        "spirit": (3, 30), "rarity": (2, 20), "str": (2, 20), "dex": (2, 20),
    },
    "weapon_1h": {
        "phys_pct": (12, 110), "adds_phys": (10, 15), "attack_speed": (9, 11),
        "melee_skills": (12, 2), "crit_chance": (6, 25), "crit_damage": (5, 30),
        "ele_pct": (7, 40), "cold_pct": (5, 30), "fire_pct": (4, 30), "lightning_pct": (4, 30),
        "adds_cold": (7, 22), "adds_fire": (5, 22), "adds_lightning": (5, 22),
        "accuracy": (4, 250), "bleed": (7, 0), "leech_mana": (4, 3),
        "spirit": (3, 30), "rarity": (2, 20), "str": (2, 20), "dex": (2, 20),
    },
    "helmet": {
        "minion_skills": (8, 2), "companion": (5, 0), 
        "life": (12, 90), "all_res": (8, 15), "fire_res": (5, 35), "cold_res": (5, 35),
        "lightning_res": (5, 35), "chaos_res": (3, 20), "armour_pct": (4, 60),
        "evasion_pct": (4, 60), "es_pct": (3, 60), "armour_flat": (3, 80),
        "evasion_flat": (3, 80), "str": (3, 20), "dex": (3, 20),
        "accuracy": (3, 200), "rarity": (3, 20), "spirit": (3, 30), "crit_chance": (3, 20),
    },
    "body": {
        "companion": (5, 0), "minion_life": (4, 40), 
        "life": (14, 100), "all_res": (8, 15), "fire_res": (5, 40), "cold_res": (5, 40),
        "lightning_res": (5, 40), "chaos_res": (3, 20), "armour_pct": (6, 80),
        "evasion_pct": (6, 80), "es_pct": (5, 80), "armour_flat": (5, 150),
        "evasion_flat": (5, 150), "str": (3, 20), "spirit": (4, 30),
        "flask": (2, 0),
    },
    "gloves": {
        "adds_chaos": (5, 15), "chaos_pct": (4, 25), "dot_pct": (4, 15), 
        "attack_speed": (10, 12), "adds_phys": (8, 15), "life": (8, 70),
        "all_res": (6, 12), "fire_res": (4, 30), "cold_res": (4, 30), "lightning_res": (4, 30),
        "accuracy": (4, 200), "crit_chance": (4, 20), "str": (3, 20), "dex": (3, 20),
        "armour_pct": (3, 50), "evasion_pct": (3, 50), "armour_flat": (3, 60),
        "evasion_flat": (3, 60), "rarity": (3, 20),
        "adds_cold": (5, 18), "adds_lightning": (4, 18),
    },
    "boots": {
        "move_speed": (18, 25), "life": (10, 80), "all_res": (6, 12),
        "fire_res": (4, 35), "cold_res": (4, 35), "lightning_res": (4, 35),
        "armour_pct": (3, 50), "evasion_pct": (3, 50), "armour_flat": (3, 60),
        "evasion_flat": (3, 60), "str": (3, 20), "dex": (3, 20),
        "flask": (2, 0),
    },
    "ring": {
        "adds_chaos": (6, 15), "chaos_pct": (5, 25), "dot_pct": (4, 15), "companion": (4, 0), 
        "life": (10, 70), "adds_phys": (9, 12), "all_res": (7, 12),
        "fire_res": (5, 30), "cold_res": (5, 30), "lightning_res": (5, 30),
        "chaos_res": (3, 15), "str": (4, 20), "dex": (4, 20), "int": (3, 20),
        "accuracy": (4, 200), "rarity": (4, 20), "leech_mana": (5, 3),
        "crit_chance": (3, 20), "ele_pct": (3, 25), "spirit": (3, 30),
        "adds_cold": (5, 15), "adds_lightning": (4, 15),
    },
    "amulet": {
        "adds_chaos": (5, 15), "chaos_pct": (5, 25), "dot_pct": (4, 15), "minion_skills": (8, 2), 
        "life": (9, 70), "melee_skills": (12, 2), "str": (6, 20), "dex": (6, 20),
        "int": (5, 20), "all_res": (6, 12), "fire_res": (4, 30), "cold_res": (4, 30),
        "lightning_res": (4, 30), "crit_chance": (4, 20), "crit_damage": (4, 30),
        "spirit": (5, 30), "adds_phys": (6, 12), "ele_pct": (4, 25), "rarity": (4, 20),
        "companion": (4, 0),
    },
    "belt": {
        "life": (12, 90), "all_res": (6, 12), "fire_res": (5, 35), "cold_res": (5, 35),
        "lightning_res": (5, 35), "chaos_res": (3, 20), "flask": (8, 0),
        "str": (4, 20), "armour_pct": (3, 50), "armour_flat": (3, 80), "spirit": (3, 30),
    },
    "shield": {
        "block": (12, 20), "life": (8, 80), "all_res": (6, 12),
        "fire_res": (4, 35), "cold_res": (4, 35), "lightning_res": (4, 35),
        "armour_pct": (5, 60), "evasion_pct": (5, 60), "es_pct": (4, 60),
        "armour_flat": (10, 200), "evasion_flat": (5, 120),
        "spirit": (4, 30), "str": (3, 20), "life_regen": (3, 0),
    },
    "jewel": {
        "chaos_pct": (5, 20), "dot_pct": (5, 12), "companion": (5, 0), "minion_damage": (5, 15), 
        "life": (8, 50), "crit_chance": (5, 15), "crit_damage": (5, 20),
        "phys_pct": (6, 30), "cold_pct": (5, 25), "ele_pct": (5, 25),
        "attack_speed": (6, 8), "all_res": (5, 10), "str": (4, 15), "dex": (4, 15),
    },
    # 활·석궁·창·단검·철퇴·육척봉·탈리스만 등 검 이외 무기 공용.
    # 빌드별 선호는 BUILD_BIAS/빌드 데이터의 bias 배수로 가른다.
    "other_weapon": {
        "phys_pct": (11, 120), "adds_phys": (10, 18), "attack_speed": (9, 12),
        "melee_skills": (10, 2), "crit_chance": (6, 25), "crit_damage": (5, 30),
        "ele_pct": (7, 40), "cold_pct": (6, 30), "fire_pct": (6, 30),
        "lightning_pct": (6, 30), "chaos_pct": (6, 30), "dot_pct": (5, 15),
        "adds_cold": (7, 25), "adds_fire": (7, 25), "adds_lightning": (7, 25),
        "adds_chaos": (7, 25), "accuracy": (5, 250), "bleed": (6, 0),
        "freeze": (6, 0), "stun": (5, 0), "leech_mana": (4, 3),
        "leech_life": (4, 0), "spirit": (4, 30), "minion_skills": (8, 2),
        "minion_damage": (6, 25), "companion": (6, 0),
        "life": (5, 70), "str": (3, 20), "dex": (3, 20), "int": (3, 20),
    },
    "quiver": {
        "adds_phys": (9, 15), "adds_cold": (8, 20), "adds_fire": (8, 20),
        "adds_lightning": (8, 20), "adds_chaos": (8, 20),
        "attack_speed": (8, 10), "crit_chance": (6, 25), "crit_damage": (5, 30),
        "accuracy": (5, 250), "life": (7, 70), "dex": (4, 20),
        "ele_pct": (5, 25), "chaos_pct": (5, 25), "dot_pct": (4, 15),
        "all_res": (4, 12), "fire_res": (3, 30), "cold_res": (3, 30),
        "lightning_res": (3, 30), "spirit": (3, 30),
    },
    # 부적은 발동 조건이 종류마다 달라 수치만으로 우열을 단정하기 어렵다.
    # 저항 버프·지속 시간·회복만 가볍게 본다.
    "charm": {
        "fire_res": (6, 25), "cold_res": (6, 25), "lightning_res": (6, 25),
        "chaos_res": (6, 18), "charm_duration_pct": (8, 30),
        "charm_life_recovery": (6, 100), "charm_mana_recovery": (4, 60),
        "rarity": (4, 20), "flask": (3, 0), "freeze": (4, 0),
        "bleed": (4, 0), "stun": (4, 0),
    },
    "flask": FLASK_WEIGHTS,
    "unknown": {
        "life": (8, 70), "all_res": (6, 12), "fire_res": (4, 30), "cold_res": (4, 30),
        "lightning_res": (4, 30), "move_speed": (6, 25), "attack_speed": (5, 12),
        "phys_pct": (5, 100), "adds_phys": (5, 15), "melee_skills": (5, 2),
        "str": (3, 20), "dex": (3, 20), "spirit": (3, 30), "rarity": (3, 20),
    },
}

# ---------------------------------------------------------------------------
# 마법 사용자(위치·소서리스) 가중치
# ---------------------------------------------------------------------------
CASTER_WEIGHTS: Dict[str, Dict[str, Tuple[float, float]]] = {
    "wand": {
        "spell_pct": (10, 25), "spell_chaos_pct": (9, 20), "spell_phys_pct": (9, 25),
        "spell_fire_pct": (7, 20), "spell_cold_pct": (7, 20), "spell_lightning_pct": (7, 20),
        "cast_speed": (8, 12), "spell_skills": (11, 1), "chaos_spell_skills": (11, 1),
        "phys_spell_skills": (10, 1), "fire_spell_skills": (11, 1),
        "cold_spell_skills": (11, 1), "lightning_spell_skills": (11, 1),
        "ele_pct": (7, 25), "cold_pct": (6, 25), "fire_pct": (6, 25), "lightning_pct": (6, 25),
        "adds_cold": (5, 20), "adds_fire": (5, 20), "adds_lightning": (5, 20),
        "chaos_pct": (7, 25), "dot_pct": (7, 15),
        "adds_chaos": (6, 20), "spell_crit": (5, 20), "mana": (4, 60), "life": (3, 70),
    },
    "sceptre": {
        "minion_skills": (14, 2), "minion_damage": (9, 25), "minion_life": (6, 40),
        "minion_speed": (5, 10), "minion_command": (5, 20), "spirit": (7, 30),
        "spirit_pct": (6, 20), "spell_pct": (8, 25), "cast_speed": (7, 12),
        "life": (3, 70), "all_res": (4, 12),
    },
    "staff": {
        "spell_phys_pct": (10, 25), "spell_pct": (10, 25), "phys_spell_skills": (11, 1),
        "spell_fire_pct": (10, 25), "spell_cold_pct": (10, 25), "spell_lightning_pct": (10, 25),
        "fire_spell_skills": (11, 1), "cold_spell_skills": (11, 1),
        "lightning_spell_skills": (11, 1),
        "ele_pct": (8, 25), "cold_pct": (7, 25), "fire_pct": (7, 25), "lightning_pct": (7, 25),
        "adds_cold": (6, 20), "adds_fire": (6, 20), "adds_lightning": (6, 20),
        "freeze": (5, 0),
        "spell_skills": (11, 1), "cast_speed": (8, 12), "spell_chaos_pct": (9, 20),
        "chaos_pct": (7, 25), "dot_pct": (7, 15), "spell_crit": (5, 20),
        "life": (3, 70), "mana": (3, 60),
    },
    "focus": {
        "es_flat": (10, 200), "es_pct": (10, 80), "spell_pct": (8, 25), "cast_speed": (7, 12),
        "chaos_spell_skills": (9, 1), "spell_skills": (9, 1), "phys_spell_skills": (9, 1),
        "fire_spell_skills": (9, 1), "cold_spell_skills": (9, 1), "lightning_spell_skills": (9, 1),
        "spell_fire_pct": (7, 20), "spell_cold_pct": (7, 20), "spell_lightning_pct": (7, 20),
        "minion_skills": (9, 2), "spirit": (5, 30), "chaos_pct": (5, 25), "dot_pct": (5, 15),
        "all_res": (5, 12), "fire_res": (4, 30), "cold_res": (4, 30), "lightning_res": (4, 30),
        "int": (3, 20),
    },
    "helmet": {
        "life": (12, 90), "minion_skills": (12, 2), "minion_damage": (5, 25), "minion_life": (5, 40),
        "es_flat": (8, 80), "es_pct": (8, 80), "spirit": (4, 30), "spirit_pct": (4, 20),
        "all_res": (7, 15), "fire_res": (4, 35), "cold_res": (4, 35), "lightning_res": (4, 35),
        "chaos_res": (3, 20), "int": (3, 20), "armour_pct": (3, 60),
        "spell_pct": (4, 25), "cast_speed": (3, 12), "rarity": (3, 20),
    },
    "body": {
        "life": (12, 100), "es_flat": (10, 300), "es_pct": (10, 80),
        "spirit": (6, 30), "spirit_pct": (6, 20),
        "all_res": (7, 15), "fire_res": (4, 40), "cold_res": (4, 40), "lightning_res": (4, 40),
        "chaos_res": (3, 20), "armour_pct": (4, 80), "evasion_pct": (4, 80), "flask": (2, 0),
    },
    "gloves": {
        "life": (10, 80), "es_flat": (6, 60), "es_pct": (6, 60), "cast_speed": (8, 12),
        "minion_speed": (4, 10), "all_res": (6, 12), "fire_res": (4, 30), "cold_res": (4, 30),
        "lightning_res": (4, 30), "int": (3, 20), "spell_pct": (4, 25), "pin": (3, 30),
    },
    "boots": {
        "move_speed": (18, 25), "life": (10, 80), "es_flat": (5, 60), "es_pct": (5, 60),
        "all_res": (6, 12), "fire_res": (4, 35), "cold_res": (4, 35), "lightning_res": (4, 35),
        "armour_pct": (3, 50), "flask": (2, 0), "int": (2, 20),
    },
    "ring": {
        "life": (8, 70), "mana": (5, 60), "mana_regen": (5, 30), "cast_speed": (7, 12),
        "spell_pct": (5, 25), "minion_damage": (5, 25), "chaos_pct": (5, 25), "dot_pct": (4, 15),
        "all_res": (7, 12), "fire_res": (5, 30), "cold_res": (5, 30), "lightning_res": (5, 30),
        "chaos_res": (3, 15), "int": (3, 20), "adds_chaos": (5, 15), "spirit": (3, 30),
        "pin": (4, 30), "spell_crit": (3, 20),
    },
    "amulet": {
        "life": (8, 70), "minion_skills": (12, 2), "spell_skills": (11, 1),
        "chaos_spell_skills": (11, 1), "phys_spell_skills": (11, 1),
        "fire_spell_skills": (11, 1), "cold_spell_skills": (11, 1), "lightning_spell_skills": (11, 1),
        "spirit": (6, 30), "spirit_pct": (6, 20), "cast_speed": (7, 12),
        "spell_pct": (6, 25), "dot_pct": (5, 15), "all_res": (6, 12),
        "fire_res": (4, 30), "cold_res": (4, 30), "lightning_res": (4, 30),
        "int": (4, 20), "spell_crit": (3, 20), "rarity": (3, 20),
    },
    "belt": {
        "life": (12, 90), "all_res": (6, 12), "fire_res": (5, 35), "cold_res": (5, 35),
        "lightning_res": (5, 35), "chaos_res": (3, 20), "flask": (8, 0),
        "es_flat": (6, 80), "es_pct": (5, 80), "spirit": (3, 30), "minion_life": (3, 40),
    },
    "jewel": {
        "life": (8, 50), "es_pct": (5, 30), "minion_damage": (7, 15), "minion_life": (4, 20),
        "minion_speed": (4, 6), "chaos_pct": (6, 15), "dot_pct": (6, 10), "cast_speed": (5, 6),
        "spell_pct": (6, 15), "spell_crit": (4, 10), "all_res": (5, 10), "int": (3, 15),
    },
    "shield": {
        "block": (10, 20), "life": (8, 80), "es_flat": (8, 80), "es_pct": (8, 80),
        "spirit": (5, 30), "all_res": (6, 12), "fire_res": (4, 35), "cold_res": (4, 35),
        "lightning_res": (4, 35), "int": (3, 20),
    },
    "other_weapon": {
        "spell_pct": (8, 25), "minion_skills": (10, 2), "cast_speed": (6, 12),
        "life": (4, 70), "all_res": (4, 12), "chaos_pct": (5, 25), "dot_pct": (5, 15),
    },
    "charm": {
        "fire_res": (6, 25), "cold_res": (6, 25), "lightning_res": (6, 25),
        "chaos_res": (6, 18), "charm_duration_pct": (8, 30),
        "charm_life_recovery": (6, 100), "charm_mana_recovery": (4, 60),
        "rarity": (4, 20), "flask": (3, 0), "freeze": (4, 0),
        "bleed": (4, 0), "stun": (4, 0),
    },
    "flask": FLASK_WEIGHTS,
    "unknown": {
        "life": (8, 70), "all_res": (6, 12), "fire_res": (4, 30), "cold_res": (4, 30),
        "lightning_res": (4, 30), "es_flat": (5, 80), "es_pct": (5, 80),
        "spell_pct": (5, 25), "cast_speed": (4, 12), "minion_damage": (5, 25),
        "minion_skills": (6, 2), "spirit": (4, 30), "int": (3, 20),
    },
}

WITCH_WEIGHTS = CASTER_WEIGHTS  # 기존 이름 호환

# 빌드별 가중치 배수
BUILD_BIAS: Dict[str, Dict[str, float]] = {
    "arctic_cyclone": {
        "adds_cold": 1.6, "cold_pct": 1.4, "ele_pct": 1.3, "freeze": 1.5,
        "crit_chance": 1.15, "phys_pct": 0.85, "adds_phys": 0.85,
        "bleed": 0.4, "melee_skills": 1.1,
    },
    "bleed_cyclone": {
        "bleed": 1.7, "phys_pct": 1.35, "adds_phys": 1.25, "attack_speed": 1.1,
        "melee_skills": 1.15, "adds_cold": 0.4, "cold_pct": 0.4, "ele_pct": 0.7,
        "fire_pct": 0.5, "lightning_pct": 0.5, "adds_fire": 0.5, "adds_lightning": 0.5,
    },
    "knight_squire": {
        "life": 1.25, "str": 1.4, "armour_pct": 1.2, "armour_flat": 1.2,
        "block": 1.5, "spirit": 1.35, "companion": 1.6, "minion_damage": 1.4,
        "es_pct": 1.1,
        "adds_cold": 0.8, "cold_pct": 0.8, "adds_fire": 0.8, "adds_lightning": 0.8,
    },
    # --- 위치: 소환수 스택 ---
    "minion_infernalist": {
        "minion_skills": 2.2, "minion_damage": 1.9, "minion_life": 1.6,
        "minion_speed": 1.5, "minion_command": 1.7, "minion_res": 1.4,
        "spirit": 1.7, "spirit_pct": 1.6, "es_pct": 1.3, "es_flat": 1.3, "int": 1.3,
        "spell_pct": 0.5, "spell_skills": 0.6, "cast_speed": 0.5, "spell_crit": 0.3,
        "chaos_pct": 0.3, "dot_pct": 0.3, "spell_phys_pct": 0.2, "phys_spell_skills": 0.2,
        "spell_chaos_pct": 0.2, "pin": 0.4,
    },
    # --- 위치: 카오스 지속 피해 ---
    "ed_contagion_lich": {
        "chaos_pct": 1.8, "dot_pct": 1.7, "spell_chaos_pct": 1.9, "chaos_spell_skills": 2.0,
        "spell_skills": 1.5, "spell_pct": 1.4, "cast_speed": 1.35,
        "es_pct": 1.5, "es_flat": 1.45, "mana": 1.2, "mana_regen": 1.25,
        "spell_crit": 0.6, "minion_damage": 0.3, "minion_skills": 0.3,
        "spell_phys_pct": 0.4, "phys_spell_skills": 0.4,
    },
    # --- 위치: 물리 주문 ---
    "exsang_bloodmage": {
        "spell_phys_pct": 2.0, "phys_spell_skills": 2.2, "spell_skills": 1.4,
        "spell_pct": 1.3, "cast_speed": 1.3, "life": 1.4, "es_pct": 1.25,
        "spell_crit": 1.3, "crit_chance": 1.2, "pin": 1.5,
        "minion_damage": 0.3, "minion_skills": 0.3, "chaos_pct": 0.4, "spell_chaos_pct": 0.4,
    },
    # --- 소서리스: 냉기 빙결 ---
    "ice_nova_chronomancer": {
        "spell_cold_pct": 2.0, "cold_pct": 1.7, "cold_spell_skills": 2.2,
        "spell_skills": 1.6, "spell_pct": 1.5, "ele_pct": 1.5, "cast_speed": 1.3,
        "freeze": 1.6, "adds_cold": 1.4, "es_pct": 1.3, "es_flat": 1.3,
        "spell_fire_pct": 0.4, "fire_spell_skills": 0.4, "spell_lightning_pct": 0.5,
        "minion_damage": 0.2, "minion_skills": 0.2, "chaos_pct": 0.2,
    },
    # --- 소서리스: 화염·마나 ---
    "ember_firestorm_stormweaver": {
        "spell_fire_pct": 2.0, "fire_pct": 1.7, "fire_spell_skills": 2.2,
        "spell_skills": 1.6, "spell_pct": 1.5, "ele_pct": 1.5, "cast_speed": 1.35,
        "adds_fire": 1.4, "mana": 1.3, "mana_regen": 1.2, "es_pct": 1.25, "es_flat": 1.25,
        "spell_cold_pct": 0.5, "cold_spell_skills": 0.4, "spell_lightning_pct": 0.7,
        "minion_damage": 0.2, "minion_skills": 0.2, "chaos_pct": 0.2,
    },
    # --- 소서리스: 번개 스파크·혜성 ---
    "spark_comet_stormweaver": {
        "spell_lightning_pct": 2.0, "lightning_pct": 1.7, "lightning_spell_skills": 2.2,
        "spell_skills": 1.6, "spell_pct": 1.5, "ele_pct": 1.5, "cast_speed": 1.4,
        "adds_lightning": 1.4, "mana": 1.25, "mana_regen": 1.2,
        "es_pct": 1.25, "es_flat": 1.25,
        "spell_cold_pct": 0.5, "cold_spell_skills": 0.4, "spell_fire_pct": 0.5,
        "fire_spell_skills": 0.4, "minion_damage": 0.2, "minion_skills": 0.2,
        "chaos_pct": 0.2,
    },
    # --- 소서리스: 진 소환수 ---
    "djinn_varashta": {
        "minion_skills": 2.2, "minion_damage": 1.9, "minion_life": 1.6,
        "minion_speed": 1.5, "minion_command": 1.6, "minion_res": 1.4,
        "spirit": 1.6, "spirit_pct": 1.5, "es_pct": 1.4, "es_flat": 1.4, "int": 1.3,
        "spell_pct": 0.4, "spell_skills": 0.4, "cast_speed": 0.4, "chaos_pct": 0.2,
    },
}

RES_KEYS = ["fire_res", "cold_res", "lightning_res", "chaos_res", "all_res"]
DAMAGE_KEYS = ["phys_pct", "adds_phys", "ele_pct", "cold_pct", "fire_pct",
               "lightning_pct", "adds_cold", "adds_fire", "adds_lightning", "bleed"]
SPELL_DAMAGE_KEYS = ["spell_pct", "spell_phys_pct", "spell_fire_pct", "spell_cold_pct",
                     "spell_lightning_pct", "spell_chaos_pct", "chaos_pct", "dot_pct",
                     "spell_skills", "chaos_spell_skills", "phys_spell_skills",
                     "fire_spell_skills", "cold_spell_skills", "lightning_spell_skills"]
MINION_DAMAGE_KEYS = ["minion_skills", "minion_damage", "minion_speed", "minion_command"]
CASTER_SLOTS = ("wand", "sceptre", "staff", "focus")


def _caster_key_mods(build_id: str, slot: str) -> List[Tuple[str, List[str]]]:
    """위치·소서리스 빌드의 핵심 옵션 — 마법 장비와 방어구를 빌드 목적에 맞게 본다."""
    minion = build_id in ("minion_infernalist", "djinn_varashta")
    lich = build_id == "ed_contagion_lich"
    base: List[Tuple[str, List[str]]] = []

    if slot in CASTER_SLOTS or slot in ("weapon_1h", "weapon_2h", "other_weapon"):
        if minion:
            base.append(("소환수 스킬 레벨", ["minion_skills"]))
            base.append(("소환수 피해", ["minion_damage", "minion_speed", "minion_command"]))
        elif lich:
            base.append(("카오스·주문 피해", ["spell_pct", "spell_chaos_pct", "chaos_pct", "dot_pct"]))
            base.append(("카오스·주문 스킬 레벨", ["chaos_spell_skills", "spell_skills"]))
        elif build_id == "ice_nova_chronomancer":
            base.append(("냉기·주문 피해", ["spell_pct", "spell_cold_pct", "cold_pct", "ele_pct"]))
            base.append(("냉기·주문 스킬 레벨", ["cold_spell_skills", "spell_skills"]))
        elif build_id == "ember_firestorm_stormweaver":
            base.append(("화염·주문 피해", ["spell_pct", "spell_fire_pct", "fire_pct", "ele_pct"]))
            base.append(("화염·주문 스킬 레벨", ["fire_spell_skills", "spell_skills"]))
        elif build_id == "spark_comet_stormweaver":
            base.append(("번개·주문 피해", ["spell_pct", "spell_lightning_pct", "lightning_pct", "ele_pct"]))
            base.append(("번개·주문 스킬 레벨", ["lightning_spell_skills", "spell_skills"]))
        else:
            base.append(("주문 물리 피해", ["spell_phys_pct", "spell_pct"]))
            base.append(("물리 주문 스킬 레벨", ["phys_spell_skills", "spell_skills"]))
        return base

    if lich or data.build_class(build_id) == "sorceress":
        if slot in ("body", "helmet", "focus", "shield"):
            base.append(("에너지 보호막", ["es_pct", "es_flat"]))
        base.append(("생명력/저항", ["life"] + RES_KEYS))
    else:
        base.append(("최대 생명력", ["life"]))
        base.append(("저항", RES_KEYS))
    if slot == "boots":
        base.append(("이동 속도", ["move_speed"]))
    if minion and slot in ("helmet", "amulet", "belt"):
        base.append(("소환수 스킬 레벨", ["minion_skills"]))
    if minion and slot in ("body", "amulet", "belt"):
        base.append(("정신력", ["spirit", "spirit_pct"]))
    if slot == "amulet" and not minion:
        base.append(("주문 스킬 레벨", ["spell_skills", "chaos_spell_skills", "phys_spell_skills",
                                      "fire_spell_skills", "cold_spell_skills", "lightning_spell_skills"]))
    if slot == "focus":
        base.append(("에너지 보호막", ["es_pct", "es_flat"]))
    return base


def _weight_kind(build) -> str:
    """가중치 표 종류. 새 빌드는 데이터의 weight_kind 로 정한다."""
    kind = build.get("weight_kind")
    if kind:
        return kind
    return "caster" if build.get("class") in ("witch", "sorceress") else "attack"


def _build_bias(build_id: str, build) -> Dict[str, float]:
    bias = dict(BUILD_BIAS.get(build_id, {}))
    bias.update(build.get("bias", {}))
    return bias


def _key_mods(build_id: str, slot: str) -> List[Tuple[str, List[str]]]:
    """빌드/슬롯별 '핵심 옵션' 목록. 하나도 없으면 누락으로 센다."""
    if slot in ("charm", "flask"):
        # 부적·플라스크는 생명력·저항 상시 옵션이 붙는 슬롯이 아니라 누락으로 세지 않는다.
        return []
    build = data.get_build(build_id)
    if build.get("key_damage"):
        # 새 직업 빌드: 데이터에 적힌 핵심 피해/스킬 레벨 옵션으로 본다.
        label, keys = build["key_damage"]
        base: List[Tuple[str, List[str]]] = []
        if slot in ("weapon_1h", "weapon_2h", "other_weapon", "wand",
                    "sceptre", "staff", "focus", "quiver"):
            base.append((label, list(keys)))
            if slot != "quiver":
                base.append(("공격/시전 속도", ["attack_speed", "cast_speed"]))
            return base
        if slot == "boots":
            base.append(("이동 속도", ["move_speed"]))
        base.append(("최대 생명력", ["life"]))
        base.append(("저항", RES_KEYS))
        if slot == "shield" and build.get("key_block"):
            base.append(("막기 확률", ["block"]))
        if slot in ("helmet", "amulet") and build.get("key_minion"):
            base.append(("소환수/동반자 옵션", ["minion_skills", "companion",
                                               "minion_damage"]))
        if slot == "amulet" and build.get("key_skill_level"):
            lvl_label, lvl_keys = build["key_skill_level"]
            base.append((lvl_label, list(lvl_keys)))
        return base
    if data.build_class(build_id) in ("witch", "sorceress"):
        return _caster_key_mods(build_id, slot)
    base: List[Tuple[str, List[str]]] = []
    if slot in ("weapon_1h", "weapon_2h", "other_weapon"):
        base.append(("피해 증가/추가", DAMAGE_KEYS))
        base.append(("공격 속도", ["attack_speed"]))
        return base
    if slot == "boots":
        base.append(("이동 속도", ["move_speed"]))
        base.append(("최대 생명력", ["life"]))
        base.append(("저항", RES_KEYS))
        return base
    base.append(("최대 생명력", ["life"]))
    base.append(("저항", RES_KEYS))
    if slot in ("gloves", "jewel") and build_id in ("arctic_cyclone", "bleed_cyclone"):
        base.append(("공격 속도", ["attack_speed"]))
    if slot == "amulet" and build_id in ("arctic_cyclone", "bleed_cyclone"):
        base.append(("근접 스킬 레벨", ["melee_skills"]))
    if slot == "shield" and build_id == "knight_squire":
        base.append(("막기 확률", ["block"]))
    return base


@dataclass
class Evaluation:
    item: Item
    build_id: str
    build_name: str
    class_id: str = ""
    score: float = 0.0
    max_score: float = 0.0
    ratio: float = 0.0
    rank: int = 0
    matched: List[Tuple[str, float]] = field(default_factory=list)
    missing: List[str] = field(default_factory=list)
    notes: List[str] = field(default_factory=list)

    @property
    def verdict(self) -> str:
        return VERDICTS[self.rank]

    @property
    def verdict_short(self) -> str:
        return self.verdict

    def verdict_line(self) -> str:
        return f"{self.verdict}  ·  적합도 {int(round(self.ratio * 100))}%"

    @property
    def action(self) -> str:
        """게임 중 바로 판단할 행동은 셋뿐: 확정 / 임시 / 버림."""
        if self.rank >= 2:
            return "🟢 확정 · 바로 착용"
        if self.item.rarity == "unique":
            return "🟡 임시 · 고유 효과 확인"
        if self.rank == 1:
            if self.item.rarity == "rare" and (self.item.item_level or 0) >= 65:
                return "🟡 임시 · 제작/거래 베이스"
            return "🟡 임시 · 곧 교체"
        if len(self.item.unknown_lines) >= 2:
            # 인식 못한 옵션이 많으면 버리라고 단정하지 않고 임시로 둔다.
            return "🟡 임시 · 옵션 확인"
        return "🔴 버림 · 상점/분해"

    @property
    def action_short(self) -> str:
        return self.action.split(" · ")[0]

    @property
    def action_reason(self) -> str:
        if self.rank >= 2:
            matched = ", ".join(label for label, _score in self.matched[:3])
            return f"핵심 옵션이 맞습니다: {matched}" if matched else "현재 빌드에 잘 맞습니다."
        if self.item.rarity == "unique":
            return "고유 효과와 거래 가치를 먼저 확인하세요."
        if self.rank == 0 and len(self.item.unknown_lines) >= 2:
            return f"인식 못한 옵션 {len(self.item.unknown_lines)}개가 있어 일단 임시로 둡니다."
        if self.missing:
            return "빠진 핵심 옵션: " + ", ".join(self.missing[:3])
        return "현재 빌드에 필요한 옵션이 부족합니다."


def _scale(value: float, typical: float) -> float:
    if typical <= 0:
        return 1.0
    ratio = value / typical
    return max(0.2, min(1.6, ratio))


def evaluate(item: Item, build_id: str) -> Evaluation:
    build = data.get_build(build_id)
    class_id = data.build_class(build_id)
    ev = Evaluation(item=item, build_id=build_id, build_name=build["name"], class_id=class_id)

    weights = CASTER_WEIGHTS if _weight_kind(build) == "caster" else WEIGHTS
    table = weights.get(item.slot, weights["unknown"])
    bias = _build_bias(build_id, build)

    contributions: List[Tuple[str, float]] = []
    # 고정 속성과 일반 속성처럼 같은 키가 여러 줄이면 수치를 합산한다.
    totals: Dict[str, Tuple[str, float]] = {}
    for mod in item.mods:
        if mod.key == "rarity" and item.is_weapon:
            continue
        label, total = totals.get(mod.key, (mod.label, 0.0))
        totals[mod.key] = (label, total + mod.value)
    for key, (label, value) in totals.items():
        weight, typical = table.get(key, (0.0, 0.0))
        if weight <= 0:
            continue
        mult = bias.get(key, 1.0)
        contribution = weight * mult * _scale(value, typical)
        contributions.append((label, round(contribution, 2)))

    mod_score = sum(c[1] for c in contributions)
    # 현실적인 상한: 레어 6줄, 마법 4줄, 고유 6줄까지만 최대로 본다.
    # 비선호 옵션의 가중치를 낮출 때 최대 점수까지 같이 낮추면, 다른 빌드용
    # 아이템도 적합도가 부풀어 오른다. 상한은 선호 배수만 반영한다.
    adjusted = sorted((w * max(1.0, bias.get(k, 1.0)) for k, (w, _t) in table.items()),
                      reverse=True)
    if item.slot == "flask":
        # 플라스크는 일반/마법/고유만 있고 옵션 수도 적다. 기본 회복량이 핵심이라
        # 일반 장비처럼 4~6줄을 상한으로 잡으면 좋은 플라스크도 낮게 나온다.
        slots = {"normal": 1, "magic": 2, "unique": 4}.get(item.rarity, 2)
    else:
        slots = {"rare": 6, "magic": 4, "unique": 6}.get(item.rarity, 4)
    ev.max_score = sum(adjusted[:slots]) or 1.0
    ev.score = mod_score
    ev.matched = sorted(contributions, key=lambda c: -c[1])

    # --- 기본 수치 기여 ---
    # 얻을 수 없는 기본 수치까지 최대 점수에 넣으면 마법봉·반지 등이
    # 구조적으로 낮은 등급을 받으므로, 해당 슬롯에만 상한을 더한다.
    base_score = 0.0
    if item.slot in ("weapon_1h", "weapon_2h", "other_weapon"):
        dps = item.phys_dps
        if dps:
            base_score = min(15.0, dps / 40.0)
            ev.max_score += 15.0
            ev.notes.append(f"기본 물리 DPS 약 {dps:.0f} (아이템 자체 수치 기준)")
    elif item.slot in ("helmet", "body", "gloves", "boots", "shield", "focus"):
        total_def = (item.base_stats.get("armour", 0) + item.base_stats.get("evasion", 0)
                     + item.base_stats.get("es", 0))
        if total_def > 0:
            base_score = min(8.0, total_def / 200.0)
            ev.max_score += 8.0
    elif item.slot == "charm":
        duration = item.base_stats.get("charm_duration", 0)
        if duration > 0:
            base_score = min(8.0, duration * 2.0)
            ev.max_score += 8.0
            ev.notes.append(f"부적 지속 시간 {duration:.1f}초 (발동 조건은 종류마다 달라)")
    elif item.slot == "flask":
        duration = item.base_stats.get("flask_duration", 0)
        used = item.base_stats.get("flask_charges_used", 0)
        maximum = item.base_stats.get("flask_charges_max", 0)
        if item.flask_type == "utility":
            base_score = min(12.0, 3.0 + duration * 1.5) if duration else 0
            ev.max_score += 12.0
            ev.notes.append(
                f"유틸리티 플라스크: {duration:.1f}초 지속 · 충전 {used:.0f}/{maximum:.0f} "
                "(회복이 아니라 지속 효과용이라 같은 종류끼리만 비교해)")
        else:
            # 생명력 최대 베이스 920, 마나 최대 베이스 310을 같은 만점으로 맞춘다.
            # 캠페인 중반 베이스까지 무조건 버림으로 뜨지 않게 기본점을 조금 둔다.
            life_amount = item.base_stats.get("flask_life_recovery", 0)
            mana_amount = item.base_stats.get("flask_mana_recovery", 0)
            base_score = min(18.0, 5.0 + life_amount / 70.0 + mana_amount / 24.0) \
                if life_amount or mana_amount else 0
            ev.max_score += 18.0
            amount = life_amount or mana_amount or item.base_stats.get("flask_recovery_amount", 0)
            rate = amount / duration if duration else 0
            ev.notes.append(
                f"{item.slot_label}: {amount:.0f} 회복 / {duration:.1f}초 "
                f"(초당 {rate:.0f}) · 충전 {used:.0f}/{maximum:.0f}")
        penalty = item.value("flask_recovery_penalty_pct")
        if penalty:
            ev.score -= min(4.0, penalty * 0.1)
            ev.notes.append("회복할 때 다른 자원을 제거하는 페널티가 있어 점수를 깎았어.")
    ev.score += base_score

    ev.ratio = min(1.0, ev.score / ev.max_score) if ev.max_score else 0.0

    # --- 핵심 옵션 누락 ---
    ev.missing = [label for label, keys in _key_mods(build_id, item.slot)
                  if not any(item.has(k) for k in keys)]

    # --- 등급 ---
    ratio = ev.ratio
    if ratio >= 0.70:
        rank = 3
    elif ratio >= 0.50:
        rank = 2
    elif ratio >= 0.28:
        rank = 1
    else:
        rank = 0

    # 누락 보정: 2개 누락 → 쓸만함 상한, 3개 이상 → 임시용 상한
    if len(ev.missing) >= 3:
        rank = min(rank, 1)
    elif len(ev.missing) == 2:
        rank = min(rank, 2)

    # 무기인데 피해 옵션이 하나도 없으면 상점
    if item.is_weapon:
        if build.get("key_damage"):
            label, keys = build["key_damage"]
            if not any(item.has(k) for k in keys):
                rank = min(rank, 1)
                ev.notes.append(f"무기에 {label} 옵션이 없습니다 — 이 빌드에서는 딜 상승이 거의 없습니다.")
        elif class_id in ("witch", "sorceress"):
            minion_build = build_id in ("minion_infernalist", "djinn_varashta")
            need = MINION_DAMAGE_KEYS if minion_build else SPELL_DAMAGE_KEYS
            label = "소환수" if minion_build else "주문"
            if not any(item.has(k) for k in need):
                rank = min(rank, 1)
                ev.notes.append(f"무기에 {label} 딜 옵션이 없습니다 — 이 빌드에서는 딜 상승이 거의 없습니다.")
        elif not any(item.has(k) for k in DAMAGE_KEYS):
            rank = min(rank, 1)
            ev.notes.append("무기에 피해 옵션이 없습니다 — 이 빌드에서는 딜 상승이 거의 없습니다.")

    ev.rank = rank
    ev.notes.extend(_build_notes(item, build_id, ev))
    return ev


def _build_notes(item: Item, build_id: str, ev: Evaluation) -> List[str]:
    notes: List[str] = []
    build = data.get_build(build_id)
    if build.get("key_damage"):
        if item.is_weapon and build.get("gear_note"):
            notes.append(build["gear_note"])
        if item.slot == "boots" and item.has("move_speed") and item.value("move_speed") < 20:
            notes.append("장화 이동 속도가 20% 미만 — 액트 진행 중에는 25% 이상을 노리세요.")
        if ev.missing:
            notes.append("핵심 옵션 누락: " + ", ".join(ev.missing))
        return notes
    if data.build_class(build_id) in ("witch", "sorceress"):
        return _caster_notes(item, build_id, ev, notes)
    if item.is_weapon:
        if build_id == "arctic_cyclone":
            if not (item.has("adds_cold") or item.has("cold_pct") or item.has("ele_pct")):
                notes.append("아크틱 사이클론은 냉기/원소 배율이 핵심 — 물리 위주 무기는 딜 이득이 적습니다.")
        elif build_id == "bleed_cyclone":
            if not (item.has("phys_pct") or item.has("adds_phys")):
                notes.append("출혈 빌드는 물리 피해 배율이 핵심입니다.")
            if item.has("bleed"):
                notes.append("출혈 관련 옵션이 붙어 출혈 빌드에 특히 잘 맞습니다.")
        elif build_id == "knight_squire":
            if item.has("companion"):
                notes.append("소환수/종자 옵션은 나이트 종자 빌드에 직접 이득입니다.")
    if item.slot == "boots" and item.has("move_speed") and item.value("move_speed") < 20:
        notes.append("장화 이동 속도가 20% 미만 — 액트 진행 중에는 25% 이상을 노리세요.")
    if item.slot == "amulet" and item.has("melee_skills"):
        notes.append("근접 스킬 레벨은 무기 다음으로 가장 큰 딜 상승입니다.")
    if ev.missing:
        notes.append("핵심 옵션 누락: " + ", ".join(ev.missing))
    return notes


def _caster_notes(item: Item, build_id: str, ev: Evaluation, notes: List[str]) -> List[str]:
    minion = build_id in ("minion_infernalist", "djinn_varashta")
    lich = build_id == "ed_contagion_lich"
    if item.slot in CASTER_SLOTS:
        if minion:
            if not item.has("minion_skills"):
                notes.append("소환수 빌드는 '모든 소환수 스킬 레벨 +'가 가장 큰 딜 상승입니다. 없으면 교체를 고려하세요.")
            if item.slot == "sceptre" and not (item.has("spirit") or item.has("spirit_pct")):
                notes.append("셉터에 정신력이 없으면 소환수를 더 부를 수 없습니다.")
        elif lich:
            if not (item.has("chaos_spell_skills") or item.has("spell_skills")):
                notes.append("카오스 빌드는 카오스/주문 스킬 레벨이 가장 큰 업그레이드입니다.")
            if item.slot == "staff" and item.has("spell_phys_pct"):
                notes.append("물리 주문 옵션은 이 빌드(카오스 지속 피해)에 이득이 없습니다.")
        elif build_id == "ice_nova_chronomancer":
            if not (item.has("cold_spell_skills") or item.has("spell_skills")):
                notes.append("아이스 노바 빌드는 냉기/모든 주문 스킬 레벨이 가장 큰 업그레이드입니다.")
            if item.has("freeze"):
                notes.append("동결 관련 옵션은 빙결→스냅 순환을 직접 강화합니다.")
        elif build_id == "ember_firestorm_stormweaver":
            if not (item.has("fire_spell_skills") or item.has("spell_skills")):
                notes.append("잿불·화염 폭풍 빌드는 화염/모든 주문 스킬 레벨이 가장 큰 업그레이드입니다.")
        elif build_id == "spark_comet_stormweaver":
            if not (item.has("lightning_spell_skills") or item.has("spell_skills")):
                notes.append("스파크·혜성 빌드는 번개/모든 주문 스킬 레벨이 가장 큰 업그레이드입니다.")
        else:
            if not (item.has("phys_spell_skills") or item.has("spell_phys_pct")):
                notes.append("방혈 빌드는 물리 주문 스킬 레벨·주문 물리 피해가 핵심입니다.")
            if item.has("pin"):
                notes.append("고정 축적은 영원한 비명 순환을 직접 강화합니다.")
    if item.is_weapon and build_id == "minion_infernalist" and item.slot != "sceptre":
        notes.append("소환수 빌드는 셉터(덜컹대는 셉터)를 씁니다. 다른 무기는 해골 전사를 부여하지 못합니다.")
    if item.is_weapon and build_id == "djinn_varashta" and item.slot != "sceptre":
        notes.append("진 소환수 빌드는 소환수 레벨·정신력이 붙은 셉터를 우선합니다.")
    if (lich or data.build_class(build_id) == "sorceress") and item.slot in ("body", "helmet", "focus"):
        if not (item.has("es_pct") or item.has("es_flat")):
            notes.append("이 빌드는 에너지 보호막이 곧 생존력입니다 — ES가 붙은 베이스를 우선하세요.")
    if item.slot == "boots" and item.has("move_speed") and item.value("move_speed") < 20:
        notes.append("장화 이동 속도가 20% 미만 — 액트 진행 중에는 25% 이상을 노리세요.")
    if ev.missing:
        notes.append("핵심 옵션 누락: " + ", ".join(ev.missing))
    return notes
