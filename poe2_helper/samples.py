# -*- coding: utf-8 -*-
"""테스트/예시 버튼에서 쓰는 실제 형식의 Ctrl+C 아이템 텍스트.

게임이 내보내는 형식(아이템 종류 / 아이템 희귀도 / 요구 사항 / 아이템 레벨 /
``--------`` 구분선)을 그대로 따랐다. 수치는 1.0 액트 5~6·초반 엔드게임대
장비를 가정한 현실적인 값이다.
"""

KO_WEAPON_2H = """아이템 종류: 양손 검
아이템 희귀도: 희귀
불꽃의 경계
대형 검
--------
퀄리티: +20%
--------
요구사항:
레벨: 65
힘: 62
민첩: 62
--------
아이템 레벨: 82
--------
물리 피해: 180-260
치명타 명중 확률: 5.00%
초당 공격 횟수: 1.45
무기 사거리: 1.3 미터
--------
물리 피해 145% 증가
물리 피해 22~38 추가
공격 속도 13% 증가
모든 근접 스킬 레벨 +2
화염 저항 +25%
힘 +18
"""

KO_WEAPON_COLD = """아이템 종류: 양손 검
아이템 희귀도: 희귀
서리의 끝
바스타드 소드
--------
퀄리티: +18%
--------
요구사항:
레벨: 62
힘: 58
민첩: 58
--------
아이템 레벨: 79
--------
물리 피해: 95-160
치명타 명중 확률: 5.00%
초당 공격 횟수: 1.55
--------
냉기 피해 38~74 추가
물리 피해 88% 증가
공격 속도 11% 증가
동결 축적 25% 증가
모든 근접 스킬 레벨 +1
"""

KO_BOOTS = """아이템 종류: 장화
아이템 희귀도: 희귀
질풍의 발걸음
은색 장화
--------
퀄리티: +12%
--------
요구사항:
레벨: 68
민첩: 60
--------
아이템 레벨: 80
--------
방어도: 210
회피: 180
--------
이동 속도 30% 증가
최대 생명력 +85
화염 저항 +40%
냉기 저항 +38%
"""

KO_RING = """아이템 종류: 반지
아이템 희귀도: 희귀
피의 서약
금 반지
--------
요구사항:
레벨: 60
--------
아이템 레벨: 78
--------
물리 피해 9~16 추가
최대 생명력 +70
번개 저항 +35%
모든 원소 저항 +12%
마나 흡수
"""

KO_BODY = """아이템 종류: 갑옷
아이템 희귀도: 희귀
용암의 껍질
바알 흉갑
--------
퀄리티: +20%
--------
요구사항:
레벨: 65
힘: 60
--------
아이템 레벨: 81
--------
방어도: 620
--------
최대 생명력 +95
화염 저항 +42%
냉기 저항 +40%
번개 저항 +41%
방어도 68% 증가
"""

KO_TRASH_RING = """아이템 종류: 반지
아이템 희귀도: 일반
철 반지
--------
요구사항:
레벨: 12
--------
아이템 레벨: 20
--------
물리 피해 +2
"""

KO_ADVANCED_WEAPON = """아이템 종류: 양손 검
아이템 희귀도: 희귀
격노의 메아리
드레드 롱소드
--------
퀄리티: +20% (augmented)
--------
요구사항:
레벨: 65
힘: 64 (augmented)
민첩: 64
--------
아이템 레벨: 85
--------
물리 피해: 96-174
치명타 명중 확률: 5.00%
초당 공격 횟수: 1.50
--------
{ 접두어 속성 부여 "무자비한" (등급: 1) — 피해, 물리, 공격 }
물리 피해 172(160-179)% 증가
{ 접미어 속성 부여 "신속한" (등급: 1) — 공격, 속도 }
공격 속도 15(14-16)% 증가
{ 접미어 속성 부여 "숙련된" (등급: 1) — 스킬 }
모든 근접 스킬 레벨 +3
{ 접두어 속성 부여 "흉포한" (등급: 2) — 피해, 물리, 공격 }
물리 피해 18(15-22)~31(28-34) 추가
출혈 22% 증가
--------
타락
"""

EN_BOOTS = """Item Class: Boots
Rarity: Rare
Doom Stride
Slink Boots
--------
Quality: +20%
--------
Requirements:
Level: 65
Dex: 62
--------
Item Level: 80
--------
Evasion Rating: 260
--------
30% increased Movement Speed
+90 to maximum Life
+42% to Cold Resistance
+38% to Lightning Resistance
+15% to Chaos Resistance
"""

EN_WEAPON = """Item Class: Two Hand Swords
Rarity: Rare
Rift Bite
Bastard Sword
--------
Quality: +20%
--------
Requirements:
Level: 66
Str: 64
Dex: 64
--------
Item Level: 84
--------
Physical Damage: 210-320
Critical Hit Chance: 5.00%
Attacks per Second: 1.40
--------
168% increased Physical Damage
Adds 25 to 40 Physical Damage
13% increased Attack Speed
+30% to Critical Damage Bonus
+220 to Accuracy Rating
+2 to Level of all Melee Skills
"""

EN_HELMET = """Item Class: Helmets
Rarity: Rare
Gale Crown
Iron Casque
--------
Quality: +10%
--------
Requirements:
Level: 60
Str: 45
--------
Item Level: 76
--------
Armour: 240
--------
+72 to maximum Life
+38% to Fire Resistance
+12% to all Elemental Resistances
25% increased Critical Hit Chance
"""

KO_WITCH_SCEPTRE = """아이템 종류: 셉터
아이템 희귀도: 희귀
망자의 지휘봉
덜컹대는 셉터
--------
퀄리티: +20%
--------
요구사항:
레벨: 65
지능: 60
--------
아이템 레벨: 82
--------
정신력: 100
--------
모든 소환수 스킬 레벨 +3
소환수가 주는 피해 38% 증가
정신력 22% 증가
소환수 최대 생명력 45% 증가
지능 +18
화염 저항 +25%
"""

KO_WITCH_WAND = """아이템 종류: 마법봉
아이템 희귀도: 희귀
무덤의 노래
위더링 완드
--------
퀄리티: +18%
--------
요구사항:
레벨: 66
지능: 132
--------
아이템 레벨: 84
--------
주문 피해 41% 증가
카오스 피해 12~26 추가
시전 속도 17% 증가
모든 카오스 주문 스킬 레벨 +2
마나 최대치 +68
화염 저항 +16%
"""

KO_WITCH_STAFF = """아이템 종류: 지팡이
아이템 희귀도: 희귀
비명의 끝
포효하는 지팡이
--------
퀄리티: +20%
--------
요구사항:
레벨: 65
지능: 110
--------
아이템 레벨: 80
--------
물리 피해: 60-110
초당 공격 횟수: 1.20
--------
모든 물리 주문 스킬 레벨 +3
주문 물리 피해 85% 증가
시전 속도 14% 증가
고정 축적 40% 증가
최대 생명력 +60
지능 +20
"""

KO_WITCH_FOCUS = """아이템 종류: 집중구
아이템 희귀도: 희귀
끝없는 메아리
뼈 집중구
--------
요구사항:
레벨: 62
지능: 90
--------
아이템 레벨: 79
--------
에너지 보호막: 180
--------
에너지 보호막 최대치 +35
에너지 보호막 65% 증가
주문 피해 25% 증가
시전 속도 10% 증가
모든 카오스 주문 스킬 레벨 +1
번개 저항 +30%
"""

EN_WITCH_WAND = """Item Class: Wands
Rarity: Rare
Grave Song
Withered Wand
--------
Quality: +18%
--------
Requirements:
Level: 66
Int: 132
--------
Item Level: 84
--------
40% increased Spell Damage
Adds 12 to 26 Chaos Damage
18% increased Cast Speed
+2 to Level of all Chaos Spell Skills
+68 to maximum Mana
+16% to Fire Resistance
"""

EN_WITCH_HELMET = """Item Class: Helmets
Rarity: Rare
Bone Whisper
Wicker Tiara
--------
Quality: +20%
--------
Requirements:
Level: 65
Int: 100
--------
Item Level: 82
--------
Energy Shield: 320
--------
+2 to Level of all Minion Skills
Minions deal 28% increased Damage
Minions have 40% increased maximum Life
+72 to maximum Life
+40% increased Energy Shield
+18% to Lightning Resistance
"""

KO_SORC_COLD_STAFF = """아이템 종류: 지팡이
아이템 희귀도: 희귀
겨울의 노래
차가운 지팡이
--------
요구사항:
레벨: 65
지능: 110
--------
아이템 레벨: 82
--------
모든 냉기 주문 스킬 레벨 +3
주문 냉기 피해 82% 증가
주문 피해 35% 증가
시전 속도 15% 증가
동결 축적 35% 증가
최대 마나 +55
"""

KO_SORC_FIRE_STAFF = """아이템 종류: 지팡이
아이템 희귀도: 희귀
잿불의 왕관
불타는 지팡이
--------
요구사항:
레벨: 65
지능: 110
--------
아이템 레벨: 82
--------
모든 화염 주문 스킬 레벨 +3
주문 화염 피해 84% 증가
주문 피해 36% 증가
시전 속도 16% 증가
최대 마나 +72
마나 재생 속도 35% 증가
"""

KO_SORC_LIGHTNING_STAFF = """아이템 종류: 지팡이
아이템 희귀도: 희귀
폭풍의 노래
번개 지팡이
--------
요구사항:
레벨: 65
지능: 110
--------
아이템 레벨: 82
--------
모든 번개 주문 스킬 레벨 +3
주문 번개 피해 83% 증가
주문 피해 35% 증가
시전 속도 17% 증가
최대 마나 +65
마나 재생 속도 32% 증가
"""

SAMPLES = [
    ("한글 셉터 (소환수)", KO_WITCH_SCEPTRE),
    ("한글 마법봉 (카오스)", KO_WITCH_WAND),
    ("한글 지팡이 (물리 주문)", KO_WITCH_STAFF),
    ("한글 집중구 (ES)", KO_WITCH_FOCUS),
    ("영문 마법봉", EN_WITCH_WAND),
    ("영문 투구 (소환수)", EN_WITCH_HELMET),
    ("한글 지팡이 (냉기 소서리스)", KO_SORC_COLD_STAFF),
    ("한글 지팡이 (화염 소서리스)", KO_SORC_FIRE_STAFF),
    ("한글 지팡이 (번개 소서리스)", KO_SORC_LIGHTNING_STAFF),
    ("한글 양손 검 (물리)", KO_WEAPON_2H),
    ("한글 양손 검 (냉기)", KO_WEAPON_COLD),
    ("한글 장화", KO_BOOTS),
    ("한글 반지", KO_RING),
    ("한글 갑옷", KO_BODY),
    ("영문 장화", EN_BOOTS),
    ("영문 양손 검", EN_WEAPON),
    ("고급 정보 한글 검", KO_ADVANCED_WEAPON),
    ("잡템 반지", KO_TRASH_RING),
]

DEFAULT_SAMPLE = KO_WEAPON_2H

# 빌드별 '예시' 버튼이 보여 줄 아이템
SAMPLE_BY_BUILD = {
    "arctic_cyclone": KO_WEAPON_COLD,
    "bleed_cyclone": KO_WEAPON_2H,
    "knight_squire": KO_BODY,
    "charged_slash": EN_WEAPON,
    "minion_infernalist": KO_WITCH_SCEPTRE,
    "ed_contagion_lich": KO_WITCH_WAND,
    "exsang_bloodmage": KO_WITCH_STAFF,
    "ice_nova_chronomancer": KO_SORC_COLD_STAFF,
    "ember_firestorm_stormweaver": KO_SORC_FIRE_STAFF,
    "spark_comet_stormweaver": KO_SORC_LIGHTNING_STAFF,
    "djinn_varashta": KO_WITCH_SCEPTRE,
    "sunder_titan": KO_WEAPON_2H,
    "shield_wall_warbringer": KO_BODY,
    "shield_wall_smith": KO_BODY,
    "stormblast_tactician": KO_WEAPON_2H,
    "galvanic_witchhunter": KO_WEAPON_COLD,
    "incendiary_gemling": KO_WEAPON_2H,
    "ice_shot_deadeye": KO_WEAPON_COLD,
    "lightning_arrow_deadeye": EN_WEAPON,
    "gas_arrow_pathfinder": KO_RING,
    "companion_spirit_walker": KO_WITCH_SCEPTRE,
    "lightning_spear_amazon": EN_WEAPON,
    "thorns_ritualist": KO_BODY,
    "whirling_martial_artist": KO_WEAPON_2H,
    "ice_strike_invoker": KO_RING,
    "ice_shot_chayula": KO_WEAPON_COLD,
    "shrapnel_trap_infiltrator": KO_WEAPON_2H,
    "viper_strike_infiltrator": KO_WEAPON_2H,
    "dagger_assassin": KO_WEAPON_2H,
    "plant_oracle": KO_WITCH_STAFF,
    "bear_shaman": KO_WEAPON_2H,
    "totem_shaman": KO_BODY,
}
