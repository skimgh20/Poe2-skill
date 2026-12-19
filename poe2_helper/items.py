# -*- coding: utf-8 -*-
"""PoE2 한글/영문 Ctrl+C 아이템 텍스트 파서.

지원 형식(게임이 실제로 내보내는 형식)
------------------------------------
한글::

    아이템 종류: 허리띠
    아이템 희귀도: 희귀
    크라켄의 가죽끈
    명계의 조임쇠
    --------
    요구사항:
    레벨: 67
    --------
    아이템 레벨: 85
    --------
    화염 저항 +40%

영문::

    Item Class: Boots
    Rarity: Rare
    ...
    Requirements:
    Level: 65
    --------
    Item Level: 80

고급 아이템 정보(Ctrl+Alt+C)로 복사한 ``{ 접두어 ... }`` 줄과
``(37-42)`` 같은 수치 범위, ``(augmented)`` 표시도 함께 처리한다.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

# ---------------------------------------------------------------------------
# 슬롯 판별
# ---------------------------------------------------------------------------
SLOT_LABEL = {
    "weapon_1h": "한손 검",
    "weapon_2h": "양손 검",
    "wand": "마법봉",
    "sceptre": "셉터",
    "staff": "지팡이",
    "focus": "집중구",
    "shield": "방패",
    "helmet": "투구",
    "body": "갑옷",
    "gloves": "장갑",
    "boots": "장화",
    "amulet": "목걸이",
    "ring": "반지",
    "belt": "허리띠",
    "charm": "부적",
    "flask": "플라스크",
    "jewel": "주얼",
    "quiver": "화살통",
    "other_weapon": "기타 무기",
    "unknown": "기타",
}

# 아이템 종류 줄 값 → 슬롯(긴 키워드부터 검사)
CLASS_KEYWORDS: List[Tuple[str, str]] = [
    ("육척봉", "other_weapon"), ("quarterstaves", "other_weapon"),
    ("quarterstaff", "other_weapon"),
    ("양손 검", "weapon_2h"), ("한손 검", "weapon_1h"),
    ("two hand sword", "weapon_2h"), ("one hand sword", "weapon_1h"),
    ("two hand mace", "other_weapon"), ("one hand mace", "other_weapon"),
    ("양손 철퇴", "other_weapon"), ("한손 철퇴", "other_weapon"),
    ("양손 도끼", "other_weapon"), ("한손 도끼", "other_weapon"),
    ("방패", "shield"), ("shield", "shield"), ("targe", "shield"),
    # 1.0 방패 분할: 거대/문양 방패는 위 "방패"로 잡히고, 타지·버클러는 따로 받는다.
    ("타지", "shield"), ("버클러", "shield"), ("buckler", "shield"),
    ("투구", "helmet"), ("helmet", "helmet"),
    ("갑옷", "body"), ("body armour", "body"),
    ("장갑", "gloves"), ("gloves", "gloves"),
    ("장화", "boots"), ("신발", "boots"), ("boots", "boots"),
    ("목걸이", "amulet"), ("amulet", "amulet"),
    ("반지", "ring"), ("ring", "ring"),
    # 부적(Charm)은 허리띠 슬롯에 여러 개 낀다. 탈리스만(무기)과 다르다.
    ("호신부", "charm"), ("부적", "charm"), ("charm", "charm"),
    # PoE2 플라스크는 생명력 1칸·마나 1칸이 기본이다. 유틸리티/하이브리드는
    # 다른 버전 텍스트가 들어와도 종류를 구분할 수 있게 함께 받는다.
    ("생명력 플라스크", "flask"), ("마나 플라스크", "flask"),
    ("유틸리티 플라스크", "flask"), ("하이브리드 플라스크", "flask"),
    ("플라스크", "flask"),
    ("life flasks", "flask"), ("mana flasks", "flask"),
    ("utility flasks", "flask"), ("hybrid flasks", "flask"),
    ("life flask", "flask"), ("mana flask", "flask"),
    ("utility flask", "flask"), ("hybrid flask", "flask"),
    ("flasks", "flask"), ("flask", "flask"),
    ("허리띠", "belt"), ("벨트", "belt"), ("belt", "belt"),
    ("주얼", "jewel"), ("jewel", "jewel"),
    ("화살통", "quiver"), ("quiver", "quiver"),
    ("창", "other_weapon"), ("spear", "other_weapon"),
    ("집중구", "focus"), ("foci", "focus"), ("focus", "focus"),
    ("셉터", "sceptre"), ("sceptre", "sceptre"), ("홀", "sceptre"),
    ("마법봉", "wand"), ("wand", "wand"),
    ("지팡이", "staff"), ("stave", "staff"), ("staff", "staff"),
    ("단검", "other_weapon"), ("dagger", "other_weapon"),
    ("철퇴", "other_weapon"), ("mace", "other_weapon"),
    ("도끼", "other_weapon"), ("axe", "other_weapon"),
    ("활", "other_weapon"), ("bow", "other_weapon"),
    ("쇠뇌", "other_weapon"), ("석궁", "other_weapon"),
    ("crossbow", "other_weapon"),
    ("도리깨", "other_weapon"), ("flail", "other_weapon"),
    ("덫", "other_weapon"), ("trap", "other_weapon"),
    ("클로", "other_weapon"), ("claw", "other_weapon"),
    ("탈리스만", "other_weapon"), ("talisman", "other_weapon"),
]

RARITY_KO = {"일반": "normal", "마법": "magic", "희귀": "rare", "고유": "unique"}
RARITY_EN = {"normal": "normal", "magic": "magic", "rare": "rare", "unique": "unique",
             "unique item": "unique"}
RARITY_LABEL = {"normal": "일반", "magic": "마법", "rare": "희귀", "unique": "고유", "": "?"}

FLAG_WORDS = (
    "타락", "corrupted", "거래 불가", "cannot be traded", "미확인", "unidentified",
    "엘더 아이템", "elder item", "복제됨", "mirrored", "shaper item", "정수",
    # 플라스크·부적 도움말은 옵션이 아니다. 인식 못한 옵션으로 세면 판정이 흐려진다.
    "마시려면 우클릭", "허리띠에 장착 중일 때만 충전", "몬스터를 처치하면 충전",
    "right click to drink", "can only hold charges while in belt",
    "refill at wells", "refills as you kill monsters",
)

SEPARATOR_RE = re.compile(r"^-{4,}\s*$")

# ---------------------------------------------------------------------------
# 모드(속성) 패턴: (key, 언어, 정규식)
#   첫 숫자 그룹 = 수치, adds_* 는 두 그룹(최소/최대)
# ---------------------------------------------------------------------------
_KR = "kr"
_EN = "en"

MOD_PATTERNS: List[Tuple[str, str, re.Pattern]] = [
    # --- 추가 피해 (범위형) ---
    ("adds_phys", _KR, re.compile(r"물리 피해\s*(\d+(?:\.\d+)?)\s*[~-]\s*(\d+(?:\.\d+)?)\s*(?:추가|의 추가)")),
    ("adds_cold", _KR, re.compile(r"냉기 피해\s*(\d+(?:\.\d+)?)\s*[~-]\s*(\d+(?:\.\d+)?)\s*(?:추가|의 추가)")),
    ("adds_fire", _KR, re.compile(r"화염 피해\s*(\d+(?:\.\d+)?)\s*[~-]\s*(\d+(?:\.\d+)?)\s*(?:추가|의 추가)")),
    ("adds_lightning", _KR, re.compile(r"번개 피해\s*(\d+(?:\.\d+)?)\s*[~-]\s*(\d+(?:\.\d+)?)\s*(?:추가|의 추가)")),
    ("adds_chaos", _KR, re.compile(r"카오스 피해\s*(\d+(?:\.\d+)?)\s*[~-]\s*(\d+(?:\.\d+)?)\s*(?:추가|의 추가)")),
    ("adds_phys", _EN, re.compile(r"adds (\d+(?:\.\d+)?) to (\d+(?:\.\d+)?) physical damage", re.I)),
    ("adds_cold", _EN, re.compile(r"adds (\d+(?:\.\d+)?) to (\d+(?:\.\d+)?) cold damage", re.I)),
    ("adds_fire", _EN, re.compile(r"adds (\d+(?:\.\d+)?) to (\d+(?:\.\d+)?) fire damage", re.I)),
    ("adds_lightning", _EN, re.compile(r"adds (\d+(?:\.\d+)?) to (\d+(?:\.\d+)?) lightning damage", re.I)),
    ("adds_chaos", _EN, re.compile(r"adds (\d+(?:\.\d+)?) to (\d+(?:\.\d+)?) chaos damage", re.I)),
    # --- 위치: 소환수/주문 전용 (일반 피해 패턴보다 먼저 검사) ---
    ("minion_command", _KR, re.compile(r"소환수가 명령 스킬로 주는 피해\s*(\d+(?:\.\d+)?)\s*%")),
    ("minion_skills", _KR, re.compile(r"모든 소환수 스킬(?:의)? 레벨\s*\+?\s*(\d+)")),
    ("minion_skills", _EN, re.compile(r"\+?(\d+) to level of all minion skills", re.I)),
    ("phys_spell_skills", _KR, re.compile(r"모든 물리 주문 스킬(?:의)? 레벨\s*\+?\s*(\d+)")),
    ("phys_spell_skills", _EN, re.compile(r"\+?(\d+) to level of all physical spell skills", re.I)),
    ("fire_spell_skills", _KR, re.compile(r"모든 화염 주문 스킬(?:의)? 레벨\s*\+?\s*(\d+)")),
    ("fire_spell_skills", _EN, re.compile(r"\+?(\d+) to level of all fire spell skills", re.I)),
    ("cold_spell_skills", _KR, re.compile(r"모든 냉기 주문 스킬(?:의)? 레벨\s*\+?\s*(\d+)")),
    ("cold_spell_skills", _EN, re.compile(r"\+?(\d+) to level of all cold spell skills", re.I)),
    ("lightning_spell_skills", _KR, re.compile(r"모든 번개 주문 스킬(?:의)? 레벨\s*\+?\s*(\d+)")),
    ("lightning_spell_skills", _EN, re.compile(r"\+?(\d+) to level of all lightning spell skills", re.I)),
    ("chaos_spell_skills", _KR, re.compile(r"모든 카오스 주문 스킬(?:의)? 레벨\s*\+?\s*(\d+)")),
    ("chaos_spell_skills", _EN, re.compile(r"\+?(\d+) to level of all chaos spell skills", re.I)),
    ("spell_skills", _KR, re.compile(r"모든 주문 스킬(?:의)? 레벨\s*\+?\s*(\d+)")),
    ("spell_skills", _EN, re.compile(r"\+?(\d+) to level of all spell skills", re.I)),
    ("minion_damage", _KR, re.compile(r"소환수(?:가 주는|의) 피해\s*(\d+(?:\.\d+)?)\s*%\s*증가")),
    ("minion_damage", _EN, re.compile(r"minions deal (\d+(?:\.\d+)?)% increased damage", re.I)),
    ("minion_life", _KR, re.compile(r"소환수(?:의)? 최대 생명력\s*(\d+(?:\.\d+)?)\s*%\s*(?:증가|감소)")),
    ("minion_life", _EN, re.compile(r"minions have (\d+(?:\.\d+)?)% increased maximum life", re.I)),
    ("minion_speed", _KR, re.compile(r"소환수(?:의)? 공격 및 시전 속도\s*(\d+(?:\.\d+)?)\s*%\s*증가")),
    ("minion_speed", _EN, re.compile(r"minions have (\d+(?:\.\d+)?)% increased attack and cast speed", re.I)),
    ("minion_res", _KR, re.compile(r"소환수 모든 원소 저항\s*\+?\s*(\d+)")),
    ("minion_res", _EN, re.compile(r"minions have \+?(\d+)% to all elemental resistances", re.I)),
    ("spell_phys_pct", _KR, re.compile(r"주문 물리 피해\s*(\d+(?:\.\d+)?)\s*%\s*(?:증가|증폭)")),
    ("spell_phys_pct", _EN, re.compile(r"(\d+(?:\.\d+)?)% (?:increased|more) physical spell damage", re.I)),
    ("spell_fire_pct", _KR, re.compile(r"주문 화염 피해\s*(\d+(?:\.\d+)?)\s*%\s*(?:증가|증폭)")),
    ("spell_fire_pct", _EN, re.compile(r"(\d+(?:\.\d+)?)% (?:increased|more) fire spell damage", re.I)),
    ("spell_cold_pct", _KR, re.compile(r"주문 냉기 피해\s*(\d+(?:\.\d+)?)\s*%\s*(?:증가|증폭)")),
    ("spell_cold_pct", _EN, re.compile(r"(\d+(?:\.\d+)?)% (?:increased|more) cold spell damage", re.I)),
    ("spell_lightning_pct", _KR, re.compile(r"주문 번개 피해\s*(\d+(?:\.\d+)?)\s*%\s*(?:증가|증폭)")),
    ("spell_lightning_pct", _EN, re.compile(r"(\d+(?:\.\d+)?)% (?:increased|more) lightning spell damage", re.I)),
    ("spell_chaos_pct", _KR, re.compile(r"주문 카오스 피해\s*(\d+(?:\.\d+)?)\s*%\s*(?:증가|증폭)")),
    ("spell_chaos_pct", _EN, re.compile(r"(\d+(?:\.\d+)?)% (?:increased|more) chaos spell damage", re.I)),
    ("spell_pct", _KR, re.compile(r"주문 피해\s*(\d+(?:\.\d+)?)\s*%\s*(?:증가|증폭)")),
    ("spell_pct", _EN, re.compile(r"(\d+(?:\.\d+)?)% (?:increased|more) spell damage", re.I)),
    ("cast_speed", _KR, re.compile(r"시전 속도\s*(\d+(?:\.\d+)?)\s*%\s*증가")),
    ("cast_speed", _EN, re.compile(r"(\d+(?:\.\d+)?)% increased cast speed", re.I)),
    ("spell_crit", _KR, re.compile(r"주문 치명타 명중 확률\s*\+?\s*(\d+(?:\.\d+)?)\s*%")),
    ("spell_crit", _EN, re.compile(r"\+?(\d+(?:\.\d+)?)% (?:increased )?(?:spell )?critical hit chance for spells", re.I)),
    ("chaos_pct", _KR, re.compile(r"카오스 피해\s*(\d+(?:\.\d+)?)\s*%\s*증가")),
    ("chaos_pct", _EN, re.compile(r"(\d+(?:\.\d+)?)% increased chaos damage", re.I)),
    ("dot_pct", _KR, re.compile(r"지속 피해\s*(\d+(?:\.\d+)?)\s*%\s*증가")),
    ("dot_pct", _EN, re.compile(r"(\d+(?:\.\d+)?)% increased damage over time", re.I)),
    ("spirit_pct", _KR, re.compile(r"정신력\s*(\d+(?:\.\d+)?)\s*%\s*증가")),
    ("spirit_pct", _EN, re.compile(r"(\d+(?:\.\d+)?)% increased spirit", re.I)),
    ("mana_regen", _KR, re.compile(r"마나 재생 속도\s*(\d+(?:\.\d+)?)\s*%\s*증가")),
    ("mana_regen", _EN, re.compile(r"(\d+(?:\.\d+)?)% increased mana regeneration rate", re.I)),
    ("pin", _KR, re.compile(r"고정 축적\s*(\d+(?:\.\d+)?)\s*%\s*증가")),
    ("pin", _EN, re.compile(r"(\d+(?:\.\d+)?)% increased pin buildup", re.I)),
    # --- 피해 증폭(%) ---
    ("phys_pct", _KR, re.compile(r"물리 피해\s*(\d+(?:\.\d+)?)\s*%\s*증가")),
    ("phys_pct", _EN, re.compile(r"(\d+(?:\.\d+)?)% increased physical damage", re.I)),
    ("ele_pct", _KR, re.compile(r"원소 피해\s*(\d+(?:\.\d+)?)\s*%\s*증가")),
    ("ele_pct", _EN, re.compile(r"(\d+(?:\.\d+)?)% increased elemental damage", re.I)),
    ("cold_pct", _KR, re.compile(r"냉기 피해\s*(\d+(?:\.\d+)?)\s*%\s*증가")),
    ("cold_pct", _EN, re.compile(r"(\d+(?:\.\d+)?)% increased cold damage", re.I)),
    ("fire_pct", _KR, re.compile(r"화염 피해\s*(\d+(?:\.\d+)?)\s*%\s*증가")),
    ("fire_pct", _EN, re.compile(r"(\d+(?:\.\d+)?)% increased fire damage", re.I)),
    ("lightning_pct", _KR, re.compile(r"번개 피해\s*(\d+(?:\.\d+)?)\s*%\s*증가")),
    ("lightning_pct", _EN, re.compile(r"(\d+(?:\.\d+)?)% increased lightning damage", re.I)),
    # --- 공격/치명타 ---
    ("attack_speed", _KR, re.compile(r"공격 속도\s*(\d+(?:\.\d+)?)\s*%\s*증가")),
    ("attack_speed", _EN, re.compile(r"(\d+(?:\.\d+)?)% increased attack speed", re.I)),
    ("crit_chance", _KR, re.compile(r"치명타 명중 확률\s*\+?\s*(\d+(?:\.\d+)?)\s*%")),
    ("crit_chance", _EN, re.compile(r"\+?(\d+(?:\.\d+)?)% (?:increased )?critical hit chance", re.I)),
    ("crit_damage", _KR, re.compile(r"치명타 피해 보너스\s*\+?\s*(\d+(?:\.\d+)?)\s*%")),
    ("crit_damage", _EN, re.compile(r"\+?(\d+(?:\.\d+)?)% to critical damage bonus", re.I)),
    # --- 스킬 레벨 ---
    ("melee_skills", _KR, re.compile(r"(?:모든\s*)?근접 스킬(?:의)? 레벨\s*\+?\s*(\d+)")),
    ("melee_skills", _EN, re.compile(r"\+?(\d+) to level of all melee skills", re.I)),
    # --- 생명력/마나 ---
    ("life", _KR, re.compile(r"(?:최대 생명력|생명력 최대치)\s*\+?\s*(\d+)")),
    ("life", _EN, re.compile(r"\+?(\d+) to maximum life", re.I)),
    ("mana", _KR, re.compile(r"(?:최대 마나|마나 최대치)\s*\+?\s*(\d+)")),
    ("mana", _EN, re.compile(r"\+?(\d+) to maximum mana", re.I)),
    ("life_regen", _KR, re.compile(r"생명력 재생")),
    ("life_regen", _EN, re.compile(r"regenerate .* life per second", re.I)),
    # --- 저항 ---
    ("fire_res", _KR, re.compile(r"화염 저항\s*\+?\s*(\d+)")),
    ("fire_res", _EN, re.compile(r"\+?(\d+)% to fire resistance", re.I)),
    ("cold_res", _KR, re.compile(r"냉기 저항\s*\+?\s*(\d+)")),
    ("cold_res", _EN, re.compile(r"\+?(\d+)% to cold resistance", re.I)),
    ("lightning_res", _KR, re.compile(r"번개 저항\s*\+?\s*(\d+)")),
    ("lightning_res", _EN, re.compile(r"\+?(\d+)% to lightning resistance", re.I)),
    ("chaos_res", _KR, re.compile(r"카오스 저항\s*\+?\s*(\d+)")),
    ("chaos_res", _EN, re.compile(r"\+?(\d+)% to chaos resistance", re.I)),
    ("all_res", _KR, re.compile(r"(?:모든 )?원소 저항\s*\+?\s*(\d+)")),
    ("all_res", _EN, re.compile(r"\+?(\d+)% to all elemental resistances", re.I)),
    # --- 이동/방어 ---
    ("move_speed", _KR, re.compile(r"이동 속도\s*(\d+(?:\.\d+)?)\s*%\s*증가")),
    ("move_speed", _EN, re.compile(r"(\d+(?:\.\d+)?)% increased movement speed", re.I)),
    ("armour_pct", _KR, re.compile(r"방어도\s*(\d+(?:\.\d+)?)\s*%\s*증가")),
    ("armour_pct", _EN, re.compile(r"(\d+(?:\.\d+)?)% increased armour", re.I)),
    ("armour_flat", _KR, re.compile(r"방어도\s*\+?\s*(\d+)")),
    ("armour_flat", _EN, re.compile(r"\+?(\d+) to armour", re.I)),
    ("evasion_pct", _KR, re.compile(r"회피\s*(\d+(?:\.\d+)?)\s*%\s*증가")),
    ("evasion_pct", _EN, re.compile(r"(\d+(?:\.\d+)?)% increased evasion rating", re.I)),
    ("evasion_flat", _KR, re.compile(r"회피\s*\+?\s*(\d+)")),
    ("evasion_flat", _EN, re.compile(r"\+?(\d+) to evasion rating", re.I)),
    ("es_pct", _KR, re.compile(r"에너지 보호막\s*(\d+(?:\.\d+)?)\s*%\s*증가")),
    ("es_pct", _EN, re.compile(r"(\d+(?:\.\d+)?)% increased energy shield", re.I)),
    ("es_flat", _KR, re.compile(r"에너지 보호막(?: 최대치)?\s*\+?\s*(\d+)")),
    ("es_flat", _EN, re.compile(r"\+?(\d+) to maximum energy shield", re.I)),
    ("block", _KR, re.compile(r"막기 확률\s*\+?\s*(\d+)")),
    ("block", _EN, re.compile(r"\+?(\d+)% chance to block", re.I)),
    # --- 능력치 ---
    ("str", _KR, re.compile(r"힘\s*\+?\s*(\d+)")),
    ("str", _EN, re.compile(r"\+?(\d+) to strength", re.I)),
    ("dex", _KR, re.compile(r"민첩\s*\+?\s*(\d+)")),
    ("dex", _EN, re.compile(r"\+?(\d+) to dexterity", re.I)),
    ("int", _KR, re.compile(r"지능\s*\+?\s*(\d+)")),
    ("int", _EN, re.compile(r"\+?(\d+) to intelligence", re.I)),
    ("spirit", _KR, re.compile(r"정신력\s*\+?\s*(\d+)")),
    ("spirit", _EN, re.compile(r"\+?(\d+) to spirit", re.I)),
    ("accuracy", _KR, re.compile(r"정확도\s*\+?\s*(\d+)")),
    ("accuracy", _EN, re.compile(r"\+?(\d+) to accuracy rating", re.I)),
    # --- 흡수/기타 ---
    ("leech_mana", _KR, re.compile(r"물리 피해의\s*(\d+(?:\.\d+)?)\s*%\s*를?\s*마나로 흡수|마나 흡수")),
    ("leech_mana", _EN, re.compile(r"leech(?:es)? .* as mana", re.I)),
    ("leech_life", _KR, re.compile(r"생명력 흡수|생명력으로 흡수")),
    ("leech_life", _EN, re.compile(r"leech(?:es)? .* as life", re.I)),
    ("bleed", _KR, re.compile(r"출혈")),
    ("bleed", _EN, re.compile(r"bleed", re.I)),
    ("freeze", _KR, re.compile(r"동결 축적|빙결")),
    ("freeze", _EN, re.compile(r"freeze|chill", re.I)),
    ("rarity", _KR, re.compile(r"아이템 희귀도\s*(\d+(?:\.\d+)?)\s*%")),
    ("rarity", _EN, re.compile(r"(\d+(?:\.\d+)?)% increased rarity of items found", re.I)),
    # --- 부적 전용 ---
    ("charm_duration_pct", _KR, re.compile(r"부적 지속 시간\s*(\d+(?:\.\d+)?)\s*%\s*증가")),
    ("charm_duration_pct", _EN, re.compile(r"(\d+(?:\.\d+)?)% increased charm duration", re.I)),
    ("charm_life_recovery", _KR, re.compile(r"사용 시 생명력\s*(\d+) 회복")),
    ("charm_life_recovery", _EN, re.compile(r"recovers? (\d+) life (?:when used|on use)", re.I)),
    ("charm_mana_recovery", _KR, re.compile(r"사용 시 마나\s*(\d+) 회복")),
    ("charm_mana_recovery", _EN, re.compile(r"recovers? (\d+) mana (?:when used|on use)", re.I)),
    # --- 플라스크 전용 ---
    # 기본 회복량·지속 시간·충전 줄은 속성까지 반영된 최종값이라, 아래 % 옵션은
    # 주로 표시·적합도용이다. 비교 점수에서는 즉시 회복처럼 기본값에 안 잡히는
    # 옵션만 따로 센다(compare.py).
    ("flask_low_recovery_pct", _KR, re.compile(r"낮은 (?:생명력|마나) 상태일 때 사용 시 회복\s*(\d+(?:\.\d+)?)\s*%\s*(?:증폭|증가)")),
    ("flask_low_recovery_pct", _EN, re.compile(r"(\d+(?:\.\d+)?)% more recovery if used while on low (?:life|mana)", re.I)),
    ("flask_instant_pct", _KR, re.compile(r"회복량의\s*(\d+(?:\.\d+)?)\s*%를?\s*즉시 회복")),
    ("flask_instant_pct", _EN, re.compile(r"(\d+(?:\.\d+)?)% of recovery applied instantly", re.I)),
    ("flask_instant_pct", _KR, re.compile(r"^즉시 회복$")),
    ("flask_instant_pct", _EN, re.compile(r"^instant recovery$", re.I)),
    ("flask_minion_recovery_pct", _KR, re.compile(r"소환수의 생명력 회복\s*(\d+(?:\.\d+)?)\s*%")),
    ("flask_minion_recovery_pct", _EN, re.compile(r"(\d+(?:\.\d+)?)% of life recovery also applies to minions|minions recover (\d+(?:\.\d+)?)%", re.I)),
    ("flask_recovery_penalty_pct", _KR, re.compile(r"사용 시 (?:마나|생명력)에서 회복한 (?:생명력|마나)의\s*(\d+(?:\.\d+)?)\s*%\s*제거")),
    ("flask_recovery_penalty_pct", _EN, re.compile(r"removes (\d+(?:\.\d+)?)% of (?:life|mana) recovered from (?:mana|life) when used", re.I)),
    ("flask_recovery_pct", _KR, re.compile(r"(?:회복량|생명력 회복|마나 회복)\s*(\d+(?:\.\d+)?)\s*%\s*증가")),
    ("flask_recovery_pct", _EN, re.compile(r"(\d+(?:\.\d+)?)% increased (?:amount recovered|life recovered|mana recovered)", re.I)),
    ("flask_recovery_reduced_pct", _KR, re.compile(r"(?:회복량|회복하는 생명력|회복하는 마나|생명력 회복|마나 회복)\s*(\d+(?:\.\d+)?)\s*%\s*(?:감소|감폭)")),
    ("flask_recovery_reduced_pct", _EN, re.compile(r"(\d+(?:\.\d+)?)% (?:reduced|less) (?:amount recovered|life recovered|mana recovered)", re.I)),
    ("flask_recovery_rate_pct", _KR, re.compile(r"회복 속도\s*(\d+(?:\.\d+)?)\s*%\s*증가")),
    ("flask_recovery_rate_pct", _EN, re.compile(r"(\d+(?:\.\d+)?)% increased recovery rate", re.I)),
    ("flask_recovery_rate_reduced_pct", _KR, re.compile(r"회복 속도\s*(\d+(?:\.\d+)?)\s*%\s*감소")),
    ("flask_recovery_rate_reduced_pct", _EN, re.compile(r"(\d+(?:\.\d+)?)% reduced recovery rate", re.I)),
    ("flask_charge_cost_reduced_pct", _KR, re.compile(r"사용 1회당 충전 소모량\s*(\d+(?:\.\d+)?)\s*%\s*감소")),
    ("flask_charge_cost_reduced_pct", _EN, re.compile(r"(\d+(?:\.\d+)?)% reduced charges per use", re.I)),
    ("flask_charge_cost_increased_pct", _KR, re.compile(r"사용 1회당 충전 소모량\s*(\d+(?:\.\d+)?)\s*%\s*증가")),
    ("flask_charge_cost_increased_pct", _EN, re.compile(r"(\d+(?:\.\d+)?)% increased charges per use", re.I)),
    ("flask_max_charges_pct", _KR, re.compile(r"충전 최대치\s*(\d+(?:\.\d+)?)\s*%\s*증가")),
    ("flask_max_charges_pct", _EN, re.compile(r"(\d+(?:\.\d+)?)% increased maximum charges", re.I)),
    ("flask_max_charges_reduced_pct", _KR, re.compile(r"충전 최대치\s*(\d+(?:\.\d+)?)\s*%\s*감소")),
    ("flask_max_charges_reduced_pct", _EN, re.compile(r"(\d+(?:\.\d+)?)% reduced maximum charges", re.I)),
    ("flask_charges_gained_pct", _KR, re.compile(r"충전량\s*(\d+(?:\.\d+)?)\s*%\s*증가")),
    ("flask_charges_gained_pct", _EN, re.compile(r"(\d+(?:\.\d+)?)% increased charges gained", re.I)),
    ("flask_charge_on_kill_pct", _KR, re.compile(r"적 처치 시\s*(\d+(?:\.\d+)?)\s*%의 확률로 충전 획득")),
    ("flask_charge_on_kill_pct", _EN, re.compile(r"(\d+(?:\.\d+)?)% chance to gain a charge when you kill an enemy", re.I)),
    ("flask_charges_per_second", _KR, re.compile(r"1초마다 충전\s*(\d+(?:\.\d+)?)\s*획득")),
    ("flask_charges_per_second", _EN, re.compile(r"gains (\d+(?:\.\d+)?) charges per second", re.I)),
    ("flask_duration_pct", _KR, re.compile(r"^지속시간\s*(\d+(?:\.\d+)?)\s*%\s*증가")),
    ("flask_duration_pct", _EN, re.compile(r"(\d+(?:\.\d+)?)% increased duration", re.I)),
    ("flask_duration_reduced_pct", _KR, re.compile(r"^지속시간\s*(\d+(?:\.\d+)?)\s*%\s*감소")),
    ("flask_duration_reduced_pct", _EN, re.compile(r"(\d+(?:\.\d+)?)% reduced duration", re.I)),
    ("flask", _KR, re.compile(r"플라스크.{0,12}(회복|충전)")),
    ("flask", _EN, re.compile(r"flask.{0,20}(recovery|charges)", re.I)),
    ("companion", _KR, re.compile(r"소환수|반려수|종자")),
    ("companion", _EN, re.compile(r"companion|minion|squire", re.I)),
    ("stun", _KR, re.compile(r"기절 (?:축적|한계치)")),
    ("stun", _EN, re.compile(r"stun buildup|stun threshold", re.I)),
]

MOD_LABEL = {
    "phys_pct": "물리 피해 %",
    "ele_pct": "원소 피해 %",
    "cold_pct": "냉기 피해 %",
    "fire_pct": "화염 피해 %",
    "lightning_pct": "번개 피해 %",
    "adds_phys": "물리 피해 추가",
    "adds_cold": "냉기 피해 추가",
    "adds_fire": "화염 피해 추가",
    "adds_lightning": "번개 피해 추가",
    "adds_chaos": "카오스 피해 추가",
    "attack_speed": "공격 속도",
    "crit_chance": "치명타 확률",
    "crit_damage": "치명타 피해",
    "melee_skills": "근접 스킬 레벨",
    "life": "최대 생명력",
    "mana": "최대 마나",
    "life_regen": "생명력 재생",
    "fire_res": "화염 저항",
    "cold_res": "냉기 저항",
    "lightning_res": "번개 저항",
    "chaos_res": "카오스 저항",
    "all_res": "모든 원소 저항",
    "move_speed": "이동 속도",
    "armour_pct": "방어도 %",
    "armour_flat": "방어도",
    "evasion_pct": "회피 %",
    "evasion_flat": "회피",
    "es_pct": "에너지 보호막 %",
    "es_flat": "에너지 보호막",
    "block": "막기 확률",
    "str": "힘",
    "dex": "민첩",
    "int": "지능",
    "spirit": "정신력",
    "accuracy": "정확도",
    "leech_mana": "마나 흡수",
    "leech_life": "생명력 흡수",
    "bleed": "출혈",
    "freeze": "동결/빙결",
    "rarity": "아이템 희귀도",
    "charm_duration_pct": "부적 지속 시간 %",
    "charm_life_recovery": "사용 시 생명력 회복",
    "charm_mana_recovery": "사용 시 마나 회복",
    "flask": "플라스크",
    "flask_recovery_pct": "플라스크 회복량 %",
    "flask_recovery_reduced_pct": "플라스크 회복량 감소 %",
    "flask_recovery_rate_pct": "플라스크 회복 속도 %",
    "flask_recovery_rate_reduced_pct": "플라스크 회복 속도 감소 %",
    "flask_instant_pct": "즉시 회복 비율",
    "flask_low_recovery_pct": "낮은 상태 회복 증폭",
    "flask_minion_recovery_pct": "소환수 생명력 회복",
    "flask_recovery_penalty_pct": "회복 시 다른 자원 제거",
    "flask_charges_gained_pct": "플라스크 충전량 %",
    "flask_max_charges_pct": "플라스크 충전 최대치 %",
    "flask_max_charges_reduced_pct": "플라스크 충전 최대치 감소 %",
    "flask_charge_cost_reduced_pct": "충전 소모량 감소 %",
    "flask_charge_cost_increased_pct": "충전 소모량 증가 %",
    "flask_charge_on_kill_pct": "처치 시 충전 획득 확률",
    "flask_charges_per_second": "초당 충전 획득",
    "flask_duration_pct": "플라스크 지속시간 %",
    "flask_duration_reduced_pct": "플라스크 지속시간 감소 %",
    "companion": "소환수/종자",
    "stun": "기절",
    "spell_pct": "주문 피해 %",
    "spell_phys_pct": "주문 물리 피해 %",
    "spell_fire_pct": "주문 화염 피해 %",
    "spell_cold_pct": "주문 냉기 피해 %",
    "spell_lightning_pct": "주문 번개 피해 %",
    "spell_chaos_pct": "주문 카오스 피해 %",
    "cast_speed": "시전 속도",
    "spell_crit": "주문 치명타 확률",
    "spell_skills": "모든 주문 스킬 레벨",
    "phys_spell_skills": "모든 물리 주문 스킬 레벨",
    "fire_spell_skills": "모든 화염 주문 스킬 레벨",
    "cold_spell_skills": "모든 냉기 주문 스킬 레벨",
    "lightning_spell_skills": "모든 번개 주문 스킬 레벨",
    "chaos_spell_skills": "모든 카오스 주문 스킬 레벨",
    "minion_skills": "모든 소환수 스킬 레벨",
    "minion_damage": "소환수 피해",
    "minion_life": "소환수 최대 생명력",
    "minion_speed": "소환수 공격·시전 속도",
    "minion_command": "소환수 명령 피해",
    "minion_res": "소환수 원소 저항",
    "chaos_pct": "카오스 피해 %",
    "dot_pct": "지속 피해 %",
    "spirit_pct": "정신력 %",
    "mana_regen": "마나 재생 속도",
    "pin": "고정 축적",
    "other": "기타",
}

# 기본 수치(속성이 아닌 아이템 자체 값)
BASE_STAT_PATTERNS = [
    ("phys", re.compile(r"^물리 피해:\s*(\d+)\s*[~-]\s*(\d+)")),
    ("phys", re.compile(r"^physical damage:\s*(\d+)\s*[~-]\s*(\d+)", re.I)),
    ("ele", re.compile(r"^원소 피해:\s*(\d+)\s*[~-]\s*(\d+)")),
    ("ele", re.compile(r"^elemental damage:\s*(\d+)\s*[~-]\s*(\d+)", re.I)),
    ("ele", re.compile(r"^(?:냉기|화염|번개) 피해:\s*(\d+)\s*[~-]\s*(\d+)")),
    ("ele", re.compile(r"^(?:cold|fire|lightning) damage:\s*(\d+)\s*[~-]\s*(\d+)", re.I)),
    ("aps", re.compile(r"^초당 공격 횟수:?\s*(\d+(?:\.\d+)?)")),
    ("aps", re.compile(r"^attacks per second:?\s*(\d+(?:\.\d+)?)", re.I)),
    ("crit", re.compile(r"^치명타 명중 확률:?\s*(\d+(?:\.\d+)?)")),
    ("crit", re.compile(r"^critical hit chance:?\s*(\d+(?:\.\d+)?)", re.I)),
    ("armour", re.compile(r"^방어도:\s*(\d+)")),
    ("armour", re.compile(r"^armour:\s*(\d+)", re.I)),
    ("evasion", re.compile(r"^회피:\s*(\d+)")),
    ("evasion", re.compile(r"^evasion rating:\s*(\d+)", re.I)),
    ("es", re.compile(r"^에너지 보호막:\s*(\d+)")),
    ("es", re.compile(r"^energy shield:\s*(\d+)", re.I)),
    ("spirit", re.compile(r"^정신력:\s*(\d+)")),
    ("spirit", re.compile(r"^spirit:\s*(\d+)", re.I)),
    ("block", re.compile(r"^막기 확률:\s*(\d+)")),
    ("block", re.compile(r"^chance to block:\s*(\d+)", re.I)),
    ("range", re.compile(r"^무기 사거리:?\s*(\d+(?:\.\d+)?)")),
    ("range", re.compile(r"^weapon range:?\s*(\d+(?:\.\d+)?)", re.I)),
    # 플라스크 기본 수치: 회복량·지속 시간 / 소모·최대 충전.
    # 영문 충전 줄은 부적과 같은 문장이라 슬롯을 보고 키를 가른다(아래 파싱부).
    ("flask_recovery_kr", re.compile(r"^(\d+(?:\.\d+)?)\s*초\s*동안\s*(\d+)\s*(생명력|마나)\s*회복")),
    ("flask_recovery_kr_alt", re.compile(r"^(\d+(?:\.\d+)?)\s*초\s*동안\s*(생명력|마나)\s*(\d+)\s*회복")),
    ("flask_recovery_en", re.compile(r"^recovers (\d+) (life|mana) over (\d+(?:\.\d+)?) seconds", re.I)),
    ("flask_duration", re.compile(r"^(\d+(?:\.\d+)?)\s*초\s*지속")),
    ("flask_duration", re.compile(r"^지속 시간:?\s*(\d+(?:\.\d+)?)\s*초")),
    ("flask_duration", re.compile(r"^lasts (\d+(?:\.\d+)?) seconds", re.I)),
    ("flask_charges_kr", re.compile(r"사용 시 충전\s*(\d+)\s*중\s*(\d+)\s*소모")),
    ("flask_charges_en", re.compile(r"consumes (\d+) of (\d+) charges", re.I)),
    ("flask_charges_current", re.compile(r"^현재 충전량:?\s*(\d+)")),
    ("flask_charges_current", re.compile(r"^currently has (\d+) charges", re.I)),
    # 부적 기본 수치: 지속 시간 / 소모·최대 충전
    ("charm_duration", re.compile(r"^(\d+(?:\.\d+)?)\s*초\s*지속")),
    ("charm_duration", re.compile(r"^지속 시간:?\s*(\d+(?:\.\d+)?)\s*초")),
    ("charm_duration", re.compile(r"^lasts (\d+(?:\.\d+)?) seconds", re.I)),
    ("charm_charges_kr", re.compile(r"충전\s*(\d+)\s*(?:개\s*)?중\s*(\d+)\s*(?:개\s*)?소모")),
    ("charm_charges_en", re.compile(r"consumes (\d+) of (\d+) charges", re.I)),
]

_PAREN_RE = re.compile(r"\([^)]*\)")
_BRACE_LINE_RE = re.compile(r"^\s*\{.*\}\s*$")
_MULTISPACE_RE = re.compile(r"\s{2,}")


@dataclass
class Mod:
    key: str
    value: float
    text: str
    lang: str = "kr"

    @property
    def label(self) -> str:
        return MOD_LABEL.get(self.key, self.key)


@dataclass
class Item:
    raw: str = ""
    lang: str = "kr"
    slot: str = "unknown"
    class_line: str = ""
    rarity: str = ""
    name: str = ""
    base: str = ""
    item_level: Optional[int] = None
    req_level: Optional[int] = None
    req_str: Optional[int] = None
    req_dex: Optional[int] = None
    req_int: Optional[int] = None
    quality: Optional[int] = None
    mods: List[Mod] = field(default_factory=list)
    base_stats: Dict[str, float] = field(default_factory=dict)
    unknown_lines: List[str] = field(default_factory=list)

    # --- 계산 값 ---
    @property
    def flask_type(self) -> str:
        """플라스크 종류: life/mana/utility/hybrid. 플라스크가 아니면 빈 문자열."""
        if self.slot != "flask":
            return ""
        text = f"{self.class_line} {self.base} {self.name}".lower()
        has_life = "생명력" in text or "life" in text or "flask_life_recovery" in self.base_stats
        has_mana = "마나" in text or "mana" in text or "flask_mana_recovery" in self.base_stats
        if "하이브리드" in text or "hybrid" in text or (has_life and has_mana and
                "flask_life_recovery" in self.base_stats and
                "flask_mana_recovery" in self.base_stats):
            return "hybrid"
        if "유틸리티" in text or "utility" in text:
            return "utility"
        if has_life:
            return "life"
        if has_mana:
            return "mana"
        # 회복 줄이 없는 플라스크는 지속 효과용으로 본다.
        return "utility"

    @property
    def slot_label(self) -> str:
        if self.slot == "flask":
            return {"life": "생명력 플라스크", "mana": "마나 플라스크",
                    "utility": "유틸리티 플라스크", "hybrid": "하이브리드 플라스크"}.get(
                        self.flask_type, "플라스크")
        return SLOT_LABEL.get(self.slot, "기타")

    @property
    def rarity_label(self) -> str:
        return RARITY_LABEL.get(self.rarity, "?")

    @property
    def is_weapon(self) -> bool:
        return self.slot in ("weapon_1h", "weapon_2h", "other_weapon",
                             "wand", "sceptre", "staff")

    @property
    def is_caster_gear(self) -> bool:
        return self.slot in ("wand", "sceptre", "staff", "focus")

    @property
    def phys_dps(self) -> Optional[float]:
        lo = self.base_stats.get("phys_min")
        hi = self.base_stats.get("phys_max")
        aps = self.base_stats.get("aps")
        if lo is None or hi is None:
            return None
        if not aps:
            aps = 1.0
        return (lo + hi) / 2.0 * aps

    def has(self, key: str) -> bool:
        return any(m.key == key for m in self.mods)

    def value(self, key: str) -> float:
        return sum(m.value for m in self.mods if m.key == key)

    def summary_line(self) -> str:
        parts = [f"[{self.slot_label}]", self.name or self.base or "(이름 없음)"]
        if self.rarity:
            parts.append(f"({self.rarity_label})")
        if self.item_level:
            parts.append(f"ilvl {self.item_level}")
        return " ".join(parts)


# ---------------------------------------------------------------------------
# 파싱
# ---------------------------------------------------------------------------
def _norm_line(line: str) -> str:
    """수치 범위 (37-42) / (augmented) / (implicit) 등을 걷어낸 비교용 문자열."""
    s = line.strip()
    s = _PAREN_RE.sub("", s)
    s = s.replace("(augmented)", "").replace("(implicit)", "").replace("(rune)", "")
    s = s.replace("\t", " ")
    return _MULTISPACE_RE.sub(" ", s).strip()


def _is_flag_line(line: str) -> bool:
    low = line.strip().lower()
    if not low:
        return True
    if _BRACE_LINE_RE.match(line):
        return True
    return any(w in low for w in FLAG_WORDS)


def _slot_from_text(text: str) -> str:
    low = text.strip().lower()
    for key, slot in CLASS_KEYWORDS:
        if key in low:
            return slot
    return "unknown"


def _parse_rarity(raw: str) -> str:
    low = raw.strip().lower()
    for ko, en in RARITY_KO.items():
        if ko in raw:
            return en
    for en_key, val in RARITY_EN.items():
        if en_key in low:
            return val
    return ""


def looks_like_item(text: str) -> bool:
    """클립보드 내용이 PoE2 아이템 텍스트인지 빠르게 판별."""
    if not text or len(text) < 20:
        return False
    low = text.lower()
    has_rarity = ("아이템 희귀도" in text) or ("희귀도:" in text) or ("rarity:" in low)
    has_class = ("아이템 종류" in text) or ("item class" in low)
    return has_rarity and (has_class or "--------" in text)


def _extract_numbers(groups) -> Tuple[float, float]:
    vals = []
    for g in groups:
        if g is None:
            continue
        try:
            vals.append(float(g))
        except (TypeError, ValueError):
            continue
    if not vals:
        return 0.0, 0.0
    if len(vals) == 1:
        return vals[0], vals[0]
    return vals[0], vals[1]


def _match_mod(line: str, lang: str) -> Optional[Mod]:
    for key, pat_lang, rx in MOD_PATTERNS:
        if pat_lang != lang:
            continue
        m = rx.search(line)
        if not m:
            continue
        groups = m.groups()
        if key.startswith("adds_"):
            lo, hi = _extract_numbers(groups)
            return Mod(key=key, value=(lo + hi) / 2.0, text=line, lang=lang)
        if groups and any(g is not None for g in groups):
            # 대체 그룹이 있는 패턴은 잡힌 첫 숫자를 쓴다.
            lo, _ = _extract_numbers(groups)
            return Mod(key=key, value=lo, text=line, lang=lang)
        if key == "flask_instant_pct":
            return Mod(key=key, value=100.0, text=line, lang=lang)
        return Mod(key=key, value=0.0, text=line, lang=lang)
    return None


def parse_item(text: str) -> Item:
    """Ctrl+C 텍스트를 Item 으로 변환한다. 형식이 어긋나도 예외를 던지지 않는다."""
    item = Item(raw=text or "")
    if not text:
        return item

    clean = text.replace("\ufeff", "").replace("\r\n", "\n").replace("\r", "\n")
    # 아이템 두 개가 한 텍스트에 붙어 오면 마지막 아이템만 읽는다.
    starts = [m.start() for m in re.finditer(r"(?m)^(?:아이템 종류|Item Class)\s*:", clean)]
    if len(starts) > 1:
        clean = clean[starts[-1]:]
    item.lang = "en" if ("Rarity:" in clean or "Item Class:" in clean) and "아이템 희귀도" not in clean else "kr"

    lines = clean.split("\n")
    name_lines: List[str] = []
    in_requirements = False
    block_index = 0

    for raw_line in lines:
        line = raw_line.strip()
        if SEPARATOR_RE.match(line):
            in_requirements = False
            block_index += 1
            continue
        if not line:
            continue

        low = line.lower()

        # 아이템 종류 / 희귀도
        if low.startswith("아이템 종류") or low.startswith("item class"):
            item.class_line = line.split(":", 1)[1].strip() if ":" in line else ""
            slot = _slot_from_text(item.class_line)
            if slot != "unknown":
                item.slot = slot
            continue
        if low.startswith("아이템 희귀도") or low.startswith("rarity"):
            item.rarity = _parse_rarity(line.split(":", 1)[1] if ":" in line else line)
            continue

        # 요구사항 (한 줄 표기: "요구 사항: 레벨 16, 16 힘, 16 민첩")
        if low.startswith(("요구사항:", "요구 사항:", "requirements:", "requires level")) and \
                (":" not in line or line.split(":", 1)[1].strip()):
            rest = line.split(":", 1)[1] if ":" in line else line
            m = re.search(r"(?:레벨|level)\s*(\d+)", rest, re.I)
            if m:
                item.req_level = int(m.group(1))
            for attr, names in (("req_str", ("힘", "str", "strength")),
                                ("req_dex", ("민첩", "dex", "dexterity")),
                                ("req_int", ("지능", "int", "intelligence"))):
                m = re.search(r"(\d+)\s*(?:" + "|".join(names) + r")", rest, re.I)
                if m:
                    setattr(item, attr, int(m.group(1)))
            continue
        if low.rstrip(":") in ("요구사항", "요구 사항", "requirements"):
            in_requirements = True
            continue
        if in_requirements:
            norm = _norm_line(line)
            if re.match(r"^레벨:?\s*\d+", norm) or re.match(r"^level:?\s*\d+", norm, re.I):
                item.req_level = int(re.search(r"\d+", norm).group())
                continue
            m = re.match(r"^(힘|str|strength):?\s*(\d+)", norm, re.I)
            if m:
                item.req_str = int(m.group(2))
                continue
            m = re.match(r"^(민첩|dex|dexterity):?\s*(\d+)", norm, re.I)
            if m:
                item.req_dex = int(m.group(2))
                continue
            m = re.match(r"^(지능|int|intelligence):?\s*(\d+)", norm, re.I)
            if m:
                item.req_int = int(m.group(2))
                continue
            continue

        norm = _norm_line(line)

        # 소켓(홈) 줄 — "홈: S S" 처럼 S 개수가 소켓 수다.
        m = re.match(r"^(?:홈|소켓|sockets?)\s*:\s*(.*)$", norm, re.I)
        if m:
            item.base_stats["sockets"] = float(m.group(1).upper().count("S"))
            continue

        # 아이템 레벨 / 퀄리티
        m = re.match(r"^아이템 레벨:?\s*(\d+)", norm) or re.match(r"^item level:?\s*(\d+)", norm, re.I)
        if m:
            item.item_level = int(m.group(1))
            continue
        m = re.match(r"^퀄리티.*?\+?(\d+)%", norm) or re.match(r"^quality.*?\+?(\d+)%", norm, re.I)
        if m:
            item.quality = int(m.group(1))
            continue

        # 아이템 자체 수치
        stat_hit = False
        for key, rx in BASE_STAT_PATTERNS:
            mm = rx.search(norm)
            if not mm:
                continue
            if key in ("phys", "ele"):
                item.base_stats[key + "_min"] = float(mm.group(1))
                item.base_stats[key + "_max"] = float(mm.group(2))
            elif key.startswith("flask_recovery_"):
                if key == "flask_recovery_kr":
                    duration, amount, kind = mm.group(1), mm.group(2), mm.group(3)
                elif key == "flask_recovery_kr_alt":
                    duration, kind, amount = mm.group(1), mm.group(2), mm.group(3)
                else:
                    amount, kind, duration = mm.group(1), mm.group(2), mm.group(3)
                kind_key = "life" if kind in ("생명력", "life") else "mana"
                item.base_stats["flask_duration"] = float(duration)
                item.base_stats["flask_recovery_amount"] = float(amount)
                item.base_stats[f"flask_{kind_key}_recovery"] = float(amount)
            elif key in ("flask_duration", "charm_duration"):
                prefix = "flask" if item.slot == "flask" else "charm"
                item.base_stats[f"{prefix}_duration"] = float(mm.group(1))
            elif key in ("flask_charges_kr", "flask_charges_en",
                         "charm_charges_kr", "charm_charges_en"):
                # 영문은 플라스크·부적 문장이 같아서 종류 줄로 가른다.
                prefix = "flask" if item.slot == "flask" else "charm"
                if key.endswith("_kr"):
                    item.base_stats[f"{prefix}_charges_max"] = float(mm.group(1))
                    item.base_stats[f"{prefix}_charges_used"] = float(mm.group(2))
                else:
                    item.base_stats[f"{prefix}_charges_used"] = float(mm.group(1))
                    item.base_stats[f"{prefix}_charges_max"] = float(mm.group(2))
            else:
                item.base_stats[key] = float(mm.group(1))
            stat_hit = True
            break
        if stat_hit:
            continue

        if _is_flag_line(line):
            continue

        # 이름 블록(첫 구분선 앞)에서 베이스/이름 추출
        if block_index == 0:
            name_lines.append(line)
            continue

        mod = _match_mod(norm, item.lang)
        if mod is None and item.lang == "en":
            mod = _match_mod(norm, "kr")
        if mod is None and item.lang == "kr":
            mod = _match_mod(norm, "en")
        if mod is not None:
            if "(rune)" in line.lower():
                mod.text = f"{mod.text} (룬)"
            item.mods.append(mod)
        else:
            item.unknown_lines.append(line)

    # --- 이름/베이스 정리 ---
    if name_lines:
        item.name = name_lines[0]
        item.base = name_lines[-1] if len(name_lines) > 1 else name_lines[0]
        if item.slot == "unknown":
            item.slot = _slot_from_text(" ".join(name_lines))
        # 종류 줄이 없어 이름으로 뒤늦게 플라스크/부적을 안 경우 기본 수치 키를 맞춘다.
        if item.slot in ("flask", "charm"):
            wrong, right = ("charm", "flask") if item.slot == "flask" else ("flask", "charm")
            for suffix in ("duration", "charges_max", "charges_used"):
                wrong_key, right_key = f"{wrong}_{suffix}", f"{right}_{suffix}"
                if wrong_key in item.base_stats and right_key not in item.base_stats:
                    item.base_stats[right_key] = item.base_stats.pop(wrong_key)
        if not item.rarity and len(name_lines) > 1:
            item.rarity = "rare"

    return item
