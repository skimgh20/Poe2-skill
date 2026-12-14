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

SAMPLES = [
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
