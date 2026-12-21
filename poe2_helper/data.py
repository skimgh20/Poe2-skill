# -*- coding: utf-8 -*-
"""PoE2 1.0 'Conquerors of Wraeclast' 전직업(10직업 32빌드) 빌드/액트 데이터.

모든 데이터는 2026-12-11 출시된 1.0.0 기준 가이드에서 확인한 내용이며,
각 항목의 ``source`` 와 ``confidence`` 에 근거를 남겼다.

이름 표기 규칙
--------------
* ``한글 (English)``  : 한글명을 poe2db 한국어판(kr)에서 확인한 경우
* ``한글* (English)`` : 한글명을 확인하지 못한 경우. 괄호 안 영문명이 정확한 이름.
"""

PATCH = "1.0.0 (Conquerors of Wraeclast, 2026-12-11 출시)"
PATCH_CHECKED = "2026-12-17"

SOURCES = {
    "game8_arctic": "Game8 — Arctic Cyclone Duelist leveling build (1.0)",
    "outputlag": "Output Lag — Knight vs Master at Arms: Duelist guide (1.0, 2026-12-13 갱신)",
    "conquest": "ConquestCapped — Duelist Leveling Guide (1.0): Cyclone and Worldcutter (2026-12-12)",
    "ronarray": "Mobalytics/Ronarray — Cyclone / Charged Slash Master at Arms (2026-12-13 갱신)",
    "p4wnyhof": "Mobalytics/p4wnyhof — Explosive Bleed Master at Arms (2026-12-14 갱신)",
    "jorgen": "Mobalytics/Jorgen — Strength Stacking Squire Knight (2026-12-14 갱신)",
    "poe2db": "poe2db (kr) — 스킬 젬/전직/요구치 데이터, 패치 1.0.0",
    "gamesgg": "GAMES.GG — Duelist: Knight vs Master at Arms (2026-12-12)",
    "poexile": "PoExile — Knight / Master at Arms 전직 트리 (1.0)",
    "ninthsky_cs": "9SKY — Charged Slash / Cyclone Master at Arms (1.0, 2026-12-12)",
    "raiddex_cs": "Raiddex — Charged Slash Knight 두 버튼 세팅 (Chrix, 1.0, 2026-12-12)",
    "evergamer": "Evergamer — Duelist Builds for 1.0 (2026-12-12 poe.ninja 판독)",
    "raiddex_minion": "Raiddex — Minion Infernalist: 해골 저격수·지옥불 사냥개 (Chrix, 2026-12-13)",
    "mobalytics_minion": "Mobalytics — AaronActionRPG 소환수 인퍼널리스트 레벨링 (1.0, 2026-12-09)",
    "maxroll_minion": "Maxroll — Minion Army Infernalist (Helm Breaker, 2026-12-14 갱신)",
    "mgn_witch": "MGN — Witch Builds for 1.0 (DEADRABB1T·Luxthos·LugoHQ 런, 2026-12-13)",
    "deadrabbit": "Mobalytics — DEADRABB1T ED Contagion Lich 레벨 1~엔드게임 (2026-12-13)",
    "aoeah_witch": "AoEah — PoE2 1.0 Best Witch Builds (2026-12-10)",
    "outputlag_witch": "Output Lag — PoE2 1.0 Witch Guide: Lich·Infernalist·Blood Mage (2026-12-13 갱신)",
    "raiddex_bonestorm": "Raiddex — Bonestorm/Exsanguinate Blood Mage (Chrix, 1.0, 2026-12-13)",
    "pobarchive": "PoB Archives(Volta's Grimoire 정리) — LangKatLegenda 방혈 블러드 메이지 (2026-12-13)",
    "mgn_sorceress": "MGN — Sorceress Builds for 1.0 (Phalanx·Sleepy Cat·Caliathlol·WesDesu 런, 2026-12-13)",
    "fubgun_sorc": "Mobalytics/Fubgun — [1.0] Sorc leveling Guide (2026-12-11 갱신)",
    "caliathlol": "Caliathlol — Ember Fusillade + Firestorm Fire Stormweaver (1.0, 2026-12-12)",
    "frosty_sorceress": "FrostyBoost — Best PoE 2 Sorceress Builds by Ladder Data (2026-12-13)",
}

# 직업: (키, 화면 라벨, 영문명)
CLASSES = [
    ("duelist", "⚔️ 듀얼리스트", "Duelist"),
    ("warrior", "🪓 워리어", "Warrior"),
    ("mercenary", "🧨 머서너리", "Mercenary"),
    ("ranger", "🏹 레인저", "Ranger"),
    ("huntress", "🔱 헌트리스", "Huntress"),
    ("monk", "👊 몽크", "Monk"),
    ("shadow", "🌑 섀도우", "Shadow"),
    ("witch", "🔮 위치", "Witch"),
    ("sorceress", "✨ 소서리스", "Sorceress"),
    ("druid", "🌿 드루이드", "Druid"),
]

CLASS_IDS = [c[0] for c in CLASSES]

# 직업별로 화면 문구가 다른 구간 제목
CLASS_LABELS = {
    "duelist": {
        "title": "듀얼리스트",
        "combo": "태세 & 콤보",
        "attr": "패시브 & 능력치 (힘·민첩)",
        "spirit": "정신력 젬 (Spirit)",
    },
    "witch": {
        "title": "위치",
        "combo": "운용 & 콤보",
        "attr": "패시브 & 능력치 (지능·정신력)",
        "spirit": "정신력 젬 (Spirit)",
    },
    "sorceress": {
        "title": "소서리스",
        "combo": "운용 & 콤보",
        "attr": "패시브 & 능력치 (지능·원소)",
        "spirit": "정신력 젬 (Spirit)",
    },
    "warrior": {
        "title": "워리어",
        "combo": "운용 & 콤보",
        "attr": "패시브 & 능력치 (힘·방어도)",
        "spirit": "정신력 젬 (Spirit)",
    },
    "mercenary": {
        "title": "머서너리",
        "combo": "운용 & 콤보",
        "attr": "패시브 & 능력치 (힘·민첩)",
        "spirit": "정신력 젬 (Spirit)",
    },
    "ranger": {
        "title": "레인저",
        "combo": "운용 & 콤보",
        "attr": "패시브 & 능력치 (민첩·회피)",
        "spirit": "정신력 젬 (Spirit)",
    },
    "huntress": {
        "title": "헌트리스",
        "combo": "운용 & 콤보",
        "attr": "패시브 & 능력치 (민첩·회피)",
        "spirit": "정신력 젬 (Spirit)",
    },
    "monk": {
        "title": "몽크",
        "combo": "운용 & 콤보",
        "attr": "패시브 & 능력치 (민첩·지능)",
        "spirit": "정신력 젬 (Spirit)",
    },
    "shadow": {
        "title": "섀도우",
        "combo": "운용 & 콤보",
        "attr": "패시브 & 능력치 (민첩·지능)",
        "spirit": "정신력 젬 (Spirit)",
    },
    "druid": {
        "title": "드루이드",
        "combo": "운용 & 콤보",
        "attr": "패시브 & 능력치 (힘·지능)",
        "spirit": "정신력 젬 (Spirit)",
    },
}

# 액트 탭: (키, 화면 라벨, 레벨 구간)
STAGES = [
    ("act1", "액트 1 (초반)", "Lv 1~15"),
    ("act2", "액트 2", "Lv 15~25"),
    ("act3_4", "액트 3~4", "Lv 25~45"),
    ("act5_6", "액트 5~6 & 엔드게임", "Lv 45~90"),
]

STAGE_KEYS = [s[0] for s in STAGES]


def _skill(name, role, supports, note=""):
    return {"name": name, "role": role, "supports": list(supports), "note": note}


# ---------------------------------------------------------------------------
# 1) 아크틱 사이클론 — Master at Arms (냉기/빙결)
# ---------------------------------------------------------------------------
ARCTIC = {
    "id": "arctic_cyclone",
    "name": "❄️ 아크틱 사이클론",
    "short": "아크틱 사이클론",
    "ascendancy": "무기의 달인 (Master at Arms)",
    "tagline": "냉기·빙결 기반 · 입문/안정성 추천",
    "focus": "빙결 → 격분 충전 → 모래 원반",
    "weapon": "양손 검 (Shiversting 우선)",
    "stages": {
        "act1": {
            "level": "Lv 1~15",
            "headline": "충전 베기 + 모래 휩쓸기 2버튼으로 액트 1 클리어",
            "skills": [
                _skill("충전 베기 (Charged Slash)", "주력 딜",
                       ["원소 병기 I (Elemental Armament I)", "격노 I (Rage I)"],
                       "준비 태세에서 쓰면 회전하며 연쇄 전기 투사체를 뿌린다."),
                _skill("모래 휩쓸기 (Sand Scour)", "태세 진입",
                       ["범위 확대 I (Magnified Area I)", "충돌 충격파 (Impact Shockwave)"],
                       "세 번째 스킬 젬을 받으면 피 묻은 칼날 대신 이것으로 준비 태세를 만든다. Conquest 가이드에서는 후반 태세용으로 등장한다."),
                _skill("피 묻은 칼날 (Bloodied Blade)", "초반 보조",
                       ["격노 I (Rage I)", "빠른 공격 I (Rapid Attacks I)"],
                       "아주 초반 격노 수급용. 모래 휩쓸기가 나오면 교체."),
                _skill("위협 (Intimidate)", "보스 오프너",
                       ["끈기 (Tireless)"],
                       "레벨 7 해금. 다음 공격 2회를 강화한다. Conquest 가이드에서는 후반 보스 콤보용으로 등장한다."),
                _skill("교전 (Engage)", "패리 폭발", [],
                       "Conquest 가이드 액트 1 구성. 피 묻은 칼날·충전 베기와 함께 쓴다."),
                _skill("대지 분리 (Earthrend)", "범위 보조", [],
                       "교전 다음 단계에서 합류한다."),
                _skill("칼날 내리꽂기 (Blade Plunge)", "보스 보조", [],
                       "대지 분리와 함께 합류한다."),
            ],
            "spirit": [
                "재의 전령 (Herald of Ash) — 정신력 30. 액트 1 프레이손 '안개의 왕'에서 정신력 +30 확보 후.",
            ],
            "combo": [
                "일반 몹: 모래 휩쓸기 → (준비 태세) → 충전 베기 회전 베기. 두 번 누르면 팩 정리.",
                "보스: 위협(강화) → 모래 휩쓸기(준비 태세) → 충전 베기로 감전 유도 후 반복.",
                "피 묻은 칼날은 '눌러서 유지'하면 끝날 때 준비 태세가 된다. 충전 베기의 선행 조건이다.",
            ],
            "passives": [
                "먼저 공격 피해 노드부터 찍어라. 목표 노드: 영광의 용기*(Guts and Glory) → 무장 완료*(Armed to the Teeth).",
                "그다음 거대한 무기*(Colossal Weapon)를 찍어라. 충전 베기 회전 범위가 넓어진다.",
                "압도(Overwhelm)도 찍어라. 양손 검 피해가 25% 오른다.",
                "능력치는 힘과 민첩을 번갈아 찍어 비슷하게 맞춰라. 지능은 찍지 마라.",
            ],
            "ascendancy": [
                "아직 전직 전이다. 액트 2 세케마스의 시련을 깨면 전직 포인트 2개를 받는다.",
            ],
            "gear": [
                "액트 1은 드랍되는 양손 검 중 물리 피해가 가장 높은 것.",
                "Vampiric Longsword(흡혈 긴 검)가 나오면 생명력 흡수 내재 옵션으로 생존이 편해진다.",
                "방어구는 방어도+회피 하이브리드, 장화에는 이동 속도.",
            ],
            "notes": [
                "이 액트 구간은 Game8의 액트 1~2 스킬 표를 따른다. Conquest 가이드는 피 묻은 칼날+충전 베기+교전으로 시작해 대지 분리+칼날 내리꽂기로 넘어간다.",
            ],
            "source": "game8_arctic, conquest",
            "confidence": "가이드 검증",
        },
        "act2": {
            "level": "Lv 15~25",
            "headline": "22레벨 Perpetual Motion 이후 회오리바람으로 클리어 전환",
            "skills": [
                _skill("회오리바람 (Cyclone)", "주력 클리어",
                       ["급성장 I (Burgeon I)", "격노 I (Rage I)", "근접 전투 I (Close Combat I)"],
                       "젬 등급 7, 약 23레벨 해금. 집중 유지로 이동하며 회전. Conquest 가이드는 Wake of Destruction+Greentusk 확보 후 선대의 부름 I+격노로 전환한다."),
                _skill("칼날 도관 (Blade Conduit)", "번개 주입",
                       ["증폭 (Amplification)", "빠른 공격 I (Rapid Attacks I)"],
                       "감전 지대를 만들고 회오리바람이 그 원소를 띠게 한다. 젬 등급 9(약 31레벨)라 이 구간보다 한 구간 늦게 합류한다."),
                _skill("모래 휩쓸기 (Sand Scour)", "태세 진입",
                       ["범위 확대 I (Magnified Area I)", "충돌 충격파 (Impact Shockwave)"]),
                _skill("충전 베기 (Charged Slash)", "보스 보조",
                       ["원소 병기 I (Elemental Armament I)", "격노 I (Rage I)"]),
                _skill("위협 (Intimidate)", "보스 오프너",
                       ["지옥불의 강화 (Infernal Empowerment)", "끈기 (Tireless)"]),
            ],
            "spirit": [
                "재의 전령 (Herald of Ash) — 원소 병기 II + 범위 확대 I 연결.",
            ],
            "combo": [
                "일반 몹: 칼날 도관 → 회오리바람 유지. 감전 지대 위를 지나면 번개 회오리바람.",
                "보스: 위협 → 모래 휩쓸기 → 충전 베기(감전) → 회오리바람.",
                "회오리바람은 사용 중 이동 속도 -40% 페널티가 있다. 패시브/장비로 이 페널티를 줄인다.",
            ],
            "passives": [
                "영구 운동*(Perpetual Motion)을 먼저 찍어라. 움직이면서 싸울 때 피해와 마나 효율이 좋아져서 회오리바람 전환의 핵심이다.",
                "태세 파괴자*(Stance Breaker), 압도(Overwhelm), 거대한 무기*(Colossal Weapon)는 그대로 유지해라.",
                "남는 포인트는 양손 검 피해와 공격 속도 노드에 써라.",
            ],
            "ascendancy": [
                "전직 포인트를 받으면 다재다능한 대가(Manifold Master)를 먼저 찍어라.",
                "무기 숙련은 1번 무기 세트에 결의(Weapon Mastery: Determination)를 골라라.",
            ],
            "gear": [
                "1번 무기 세트: 물리 위주 양손 검 (모래 휩쓸기/충전 베기용).",
                "2번 무기 세트: 번개 피해 위주 양손 검 (번개 회오리바람용).",
                "반지: Iron Ring으로 초반 피해 보정 + 아이템 희귀도.",
                "목걸이: Azure Amulet(마나 재생) — 회오리바람 마나 소모가 크다.",
            ],
            "notes": [
                "액트 2 후반부터 회오리바람이 주력이 되지만, 셋업이 없으면 약하다. 충전 베기를 계속 써도 된다. 칼날 도관은 약 31레벨부터라 그전엔 충전 베기가 주력이다.",
            ],
            "source": "game8_arctic, ronarray, conquest",
            "confidence": "가이드 검증",
        },
        "act3_4": {
            "level": "Lv 25~45",
            "headline": "Shiversting의 아크틱 사이클론으로 빙결·격분 충전 순환",
            "skills": [
                _skill("아크틱 사이클론 (Arctic Cyclone)", "주력 딜",
                       ["급성장 II (Burgeon II)", "원소 병기 II (Elemental Armament II)", "격노 I (Rage I)"],
                       "고유 양손 검 Shiversting이 부여. 동결 축적이 높아 빙결이 빠르다."),
                _skill("모래 휩쓸기 (Sand Scour)", "모래 태세",
                       ["기절 I (Stun I)", "충돌 충격파 (Impact Shockwave)", "베기 태세* (Cleaving Stance)"]),
                _skill("사구의 모래 (Sand of the Dunes)", "모래 원반 보조",
                       ["지속시간 연장 II (Prolonged Duration II)", "범위 확대 II (Magnified Area II)", "원소 병기 II (Elemental Armament II)"],
                       "빈민가의 교활함 승천이 부여하는 스킬."),
                _skill("꿰기 (Skewer)", "접근기",
                       ["근접 전투 I (Close Combat I)", "약점 찾기* (Find Weakness)"]),
                _skill("메아리치는 타격 (Echoing Strikes)", "버스트",
                       ["재사용 대기시간 회복* (Cooldown Recovery I)", "두 번째 바람 I* (Second Wind I)"]),
                _skill("전투 격분 (Combat Frenzy)", "격분 충전 생성", []),
                _skill("얼음의 전령 (Herald of Ice)", "정신력 젬",
                       ["집중 범위* (Concentrated Area)", "원소 병기 II (Elemental Armament II)"]),
            ],
            "spirit": [
                "전투 격분 (Combat Frenzy) — 적 동결 시 격분 충전. 충전 대량 I*, 재사용 대기시간 회복 I*, 달의 폭격* (Lunar Bombardment) 연결.",
                "얼음의 전령 (Herald of Ice) — 적을 산산조각내면 얼음 폭발. 재의 전령과 교체.",
            ],
            "combo": [
                "1) 아크틱 사이클론 유지 → 빙결 → 전투 격분으로 격분 충전.",
                "2) 꿰기로 붙어서 약점 노출.",
                "3) 모래 휩쓸기로 모래 태세 진입.",
                "4) 다시 아크틱 사이클론 → 모래 강화 효과로 모래 원반 발사.",
                "5) 격분 충전이 남으면 메아리치는 타격으로 다음 타격 강화·복제.",
            ],
            "passives": [
                "대담한 화신*(Emboldened Avatar)을 찍어라. 적이 더 잘 얼어서 보스전에서 격분 충전을 안정적으로 얻는다.",
                "피에 굶주림*(Bloodthirsty)도 찍어라. 회오리바람으로 흡수하면서 피해와 생존을 챙긴다.",
                "마라케스의 유물(Maraketh Artefacts)과 모래 원반을 같이 쓰려면 모래·냉기 노드를 찍어라.",
            ],
            "ascendancy": [
                "성장기(Formative Years)에서 빈민가의 교활함(Slumborn Cunning)을 고르고, 사구의 모래(Sand of the Dunes)까지 찍어라.",
                "마라케스의 유물(Maraketh Artefacts)을 찍어라. 모래 원반이 바람 칼날을 남기고 냉기 피해가 점화에도 기여한다.",
            ],
            "gear": [
                "1번 무기 세트: Shiversting (아크틱 사이클론 부여, 동결 축적, 냉기 피해 추가, 마나 흡수).",
                "2번 무기 세트: Edge of Confluence — 모래 원반이 바람 칼날을 남긴다.",
                "장화: Wake of Destruction(이동 시 감전 지대) — 회오리바람이 감전 지대를 띠게 한다.",
                "투구·장갑: 치명타 명중 확률. 목걸이: Crimson Amulet + 치명타 확률/피해.",
                "반지: Topaz Ring(냉기 피해), Ruby Ring(화염 저항 보충).",
            ],
            "notes": [
                "이 구간은 Shiversting 고유 검에 크게 의존한다. 검 없이는 아크틱 사이클론을 쓸 수 없다.",
                "Conquest 가이드는 23~46레벨에도 충전 베기(원소 병기 II)가 주력이고, 정신력은 재의 전령에서 피의 전령(Herald of Blood, 교전으로 피 태세 진입 시)으로, 성장기는 투기장의 피(Blood of the Arena)를 고른다. 이 빌드는 아크틱 사이클론·얼음의 전령·전투 격분 합성이라 그대로 유지한다.",
            ],
            "source": "game8_arctic, poe2db",
            "confidence": "가이드 검증",
        },
        "act5_6": {
            "level": "Lv 45~90",
            "headline": "빙결 순환 유지 + 저항/치명타 정리, T15 이상은 물리 전환 검토",
            "skills": [
                _skill("아크틱 사이클론 (Arctic Cyclone)", "주력 딜",
                       ["급성장 II (Burgeon II)", "원소 병기 II (Elemental Armament II)", "근접 전투 II (Close Combat II)"]),
                _skill("세계절단자 (Worldcutter)", "보스 보조",
                       ["묵직의 휘두르기* (Heavy Swing)", "근접 전투 II (Close Combat II)"],
                       "젬 등급 11(늦은 액트 4~)부터. 3단계 방출이 가장 강하다. 양손 검 2번 세트."),
                _skill("모래 휩쓸기 (Sand Scour) / 사구의 모래 (Sand of the Dunes)", "태세·원반",
                       ["범위 확대 II (Magnified Area II)"]),
                _skill("메아리치는 타격 (Echoing Strikes)", "버스트", []),
            ],
            "spirit": [
                "전투 격분 (Combat Frenzy) + 얼음의 전령 (Herald of Ice) 유지.",
                "정신력 확보: 액트 3 '아작 습지' +30, 액트 5 '황폐한 지하실' +40.",
            ],
            "combo": [
                "일반 맵: 아크틱 사이클론 유지 → 빙결 폭발 → 격분 충전 순환.",
                "보스: 꿰기 → 모래 휩쓸기 → 아크틱 사이클론(모래 강화) → 3단계 세계절단자 방출.",
                "액트 5~6 구간은 저항 75% 캡과 생명력 확보가 딜보다 우선.",
            ],
            "passives": [
                "치명타 확률과 치명타 피해 노드를 찍어라. 동결과 같이 격분 충전을 안정적으로 얻는다.",
                "남는 포인트는 최대 생명력, 방어도·회피, 원소 저항 노드에 써라.",
                "냉기 피해와 원소 피해 노드도 마무리해라.",
            ],
            "ascendancy": [
                "전투의 전통(Traditions of Combat, 3차 시련)을 찍고 바알 유물(Vaal Artefacts)을 골라라.",
                "방어 방식(Defensive Styles)을 찍고 절제·풍요·유인과 반격 중 생존에 맞는 걸 골라라.",
            ],
            "gear": [
                "무기: 물리 피해와 냉기 피해가 함께 붙은 양손 검. 근접 스킬 레벨 +가 최우선.",
                "방어구: 생명력 + 저항 75% 캡. 방어도/회피 하이브리드.",
                "장화: 이동 속도 25% 이상.",
                "엔드게임 T15 이상에서 원소 회오리바람 딜이 부족하면 물리 셋업으로 전환(아래 '물리·출혈' 빌드 참고).",
            ],
            "notes": [
                "Game8 가이드는 액트 3~4까지만 다룬다. 액트 5~6·엔드게임 항목은 1.0 데이터(Ronarray의 원소→물리 전환 보고, poe2db 젬 등급)와 일반 원칙을 합쳐 구성했다.",
            ],
            "source": "game8_arctic, ronarray, conquest, poe2db",
            "confidence": "가이드 조각 + 1.0 데이터",
        },
    },
}

# ---------------------------------------------------------------------------
# 2) 물리·출혈 사이클론 & 월드커터 — Master at Arms
# ---------------------------------------------------------------------------
BLEED = {
    "id": "bleed_cyclone",
    "name": "🩸 물리·출혈 사이클론 & 월드커터",
    "short": "물리·출혈 사이클론",
    "ascendancy": "무기의 달인 (Master at Arms)",
    "tagline": "피의 전령 연쇄 폭발 · 물리/출혈",
    "focus": "출혈 중첩 → 혈액상실 폭발",
    "weapon": "양손 검 (물리 피해 중심)",
    "stages": {
        "act1": {
            "level": "Lv 1~15",
            "headline": "패리 → 교전 폭발, 14레벨부터 천공+찢는 질주",
            "skills": [
                _skill("피 묻은 칼날 (Bloodied Blade)", "태세/출혈",
                       ["격노 I (Rage I)", "빠른 공격 I (Rapid Attacks I)"],
                       "패리된 적을 맞히면 출혈 폭발. 유지하면 피 태세."),
                _skill("교전 (Engage)", "패리 폭발",
                       ["범위 확대 I (Magnified Area I)"],
                       "레니에게서 획득. 패리를 소모해 화면을 정리한다."),
                _skill("천공 (Perforate)", "주력 딜 (14레벨~)",
                       ["크레센도 I* (Crescendo I)", "빠른 공격 I (Rapid Attacks I)"],
                       "3타째 드릴 찌르기가 출혈을 건다. 준비 태세에서는 바로 드릴."),
                _skill("찢는 질주 (Rending Dash)", "마무리/이동",
                       ["집중 범위* (Concentrated Area)", "포악함 I (Brutality I)"],
                       "처치 시 격분 충전, 낮은 생명력 처형, 준비 태세 유지."),
                _skill("충전 베기 (Charged Slash)", "선택",
                       ["번개 조율 (Lightning Attunement)", "빠른 공격 I (Rapid Attacks I)"]),
            ],
            "spirit": [
                "피의 전령 (Herald of Blood) + 범위 확대 I — 출혈한 적이 죽으면 폭발. 첫 정신력 젬으로 가장 효율적.",
            ],
            "combo": [
                "일반 몹: 패리 → 교전(폭발). 살아남으면 피 묻은 칼날 유지 → 피의 파장 베기.",
                "보스: 패리 → 피 묻은 칼날(출혈) → 교전. 14레벨 이후엔 천공 연타 → 찢는 질주로 혈액상실 소모.",
                "붉은 골짜기(Red Vale)의 무기 거치대를 차면 액트 1 무기 업그레이드가 공짜다(피해 약 2배).",
            ],
            "passives": [
                "먼저 공격 피해 노드부터 찍어라. 목표 노드: 영광의 용기*(Guts and Glory) → 무장 완료*(Armed to the Teeth).",
                "압도(Overwhelm)를 찍어라. 양손 무기 피해 25%, 기절 축적 15%가 오른다.",
                "능력치는 힘과 민첩을 번갈아 찍어 비슷하게 맞춰라. 지능은 찍지 마라.",
            ],
            "ascendancy": ["아직 전직 전이다. 액트 2 세케마스의 시련을 깨면 전직 포인트를 받는다."],
            "gear": [
                "1번 세트: 한손 검 2자루(패리용), 2번 세트: 양손 검(피 묻은 칼날/교전).",
                "무기: 물리 피해가 가장 높은 검. 액트 1 방어구 레벨 상한 14.",
                "모든 부위 최대 생명력, 장화 이동 속도.",
            ],
            "notes": [
                "p4wnyhof의 액트 1~6 런(11시간, 1~65레벨)을 기준으로 한 출혈 루트다. 사이클론은 22레벨부터.",
            ],
            "source": "p4wnyhof, ronarray, conquest",
            "confidence": "가이드 검증",
        },
        "act2": {
            "level": "Lv 15~25",
            "headline": "투기장의 피로 혈액상실 흡혈, 22레벨 회오리바람 해금",
            "skills": [
                _skill("천공 (Perforate)", "주력 딜",
                       ["크레센도 I* (Crescendo I)", "빠른 공격 I (Rapid Attacks I)", "포악함 I (Brutality I)"]),
                _skill("찢는 질주 (Rending Dash)", "마무리",
                       ["집중 범위* (Concentrated Area)", "포악함 I (Brutality I)"]),
                _skill("혈기 격노 (Blood Rage)", "격분 충전",
                       ["충전 대량 I* (Charge Profusion I)"],
                       "창 계열 젬. 격노를 모두 소모해 격노 1당 확률로 격분 충전."),
                _skill("피 묻은 칼날 (Bloodied Blade)", "피 태세",
                       ["포악함 I (Brutality I)"]),
                _skill("꿰기 (Skewer)", "보스 디버프", [],
                       "젬 등급 7 = 22레벨. 출혈 중인 적의 약점을 벌린다."),
                _skill("회오리바람 (Cyclone)", "클리어 전환", [],
                       "22레벨 해금. 셋업 전에는 천공이 더 강하다."),
            ],
            "spirit": ["피의 전령 (Herald of Blood) 유지."],
            "combo": [
                "일반 몹: 천공 연타 → 찢는 질주로 마무리(격분 충전) → 피 묻은 칼날(피 태세) → 천공 3타 폭발.",
                "보스: 꿰기 → 천공 연타(출혈·혈액상실) → 찢는 질주로 혈액상실 소모 → 반복.",
                "패리에는 파괴의 패리*(Shattering Parry) + 방어구 철거자 I을 붙여 방어구를 부순다(방어구 파괴 = 받는 물리 피해 25% 증가).",
            ],
            "passives": [
                "명중 시 격노*(Rage on Hit) 노드를 찍어라. 그러면 피 묻은 칼날에 붙인 격노 I 보조를 다른 보조로 바꿀 수 있다.",
                "그다음은 양손 무기 피해, 출혈 강도, 출혈 중인 적에게 주는 피해 노드를 찍어라.",
            ],
            "ascendancy": [
                "다재다능한 대가(Manifold Master)를 찍어라. 무기 세트가 3개가 되고 세트마다 무기 숙련을 하나씩 고를 수 있다.",
                "성장기(Formative Years)에서 구덩이 투사(Pit Fighter)를 골라라. 투기장의 피(Blood of the Arena) 스킬을 받는다.",
                "투기장의 피는 물리 피해의 20%가 혈액상실을 유발하고, 처치하면 생명력을 흡수한다.",
            ],
            "gear": [
                "무기: 물리 피해 위주 양손 검. 액트 2 방어구 레벨 상한 28.",
                "반지: 물리 피해 + 생명력. 목걸이: 근접 스킬 레벨.",
                "마나가 부족하면 반지에 마나 흡수.",
            ],
            "notes": ["회오리바람은 Engage+Gladiator's Prowess 셋업(Greentusk)이 갖춰지기 전엔 약하다."],
            "source": "p4wnyhof, ronarray",
            "confidence": "가이드 검증",
        },
        "act3_4": {
            "level": "Lv 25~45",
            "headline": "회오리바람 + 양 태세, 세계절단자(11등급)로 보스 딜",
            "skills": [
                _skill("회오리바람 (Cyclone)", "주력 클리어",
                       ["선대의 부름 I (Ancestral Call I)", "빠른 공격 II (Rapid Attacks II)", "근접 전투 II (Close Combat II)"],
                       "피 태세에서 피의 파장(115% 피해·출혈)을 뿌린다."),
                _skill("교전 (Engage) + 검투사의 기량 (Gladiator's Prowess)", "태세 셋업",
                       ["집중 범위* (Concentrated Area)"],
                       "Engage로 패리 → Gladiator's Prowess로 피+모래 태세 동시 진입. 3번 무기 세트(쌍수 Greentusk) 전용."),
                _skill("세계절단자 (Worldcutter)", "보스 버스트",
                       ["묵직한 휘두르기* (Heavy Swing)", "근접 전투 II (Close Combat II)"],
                       "젬 등급 11(늦은 액트 4~). 3단계 방출 + 피의 지대."),
                _skill("내장 적출 (Eviscerate)", "선택 버스트",
                       ["급성장 II (Burgeon II)", "근접 전투 I (Close Combat I)"]),
                _skill("위협 (Intimidate)", "보조",
                       ["끈기 (Tireless)", "두 번째 바람 I* (Second Wind I)"]),
            ],
            "spirit": [
                "피의 전령 (Herald of Blood) + 광폭 (Berserk) 준비.",
                "전투 격분 (Combat Frenzy) — 찢는 질주에 고정(Pin)을 붙이면 처치/고정마다 격분 충전.",
                "활력 II (Vitality II) — 생존 보조.",
            ],
            "combo": [
                "일반 몹: 교전 → 검투사의 기량(양 태세) → 회오리바람 유지 → 6~8초마다 반복.",
                "보스: 위협 → 모래 휩쓸기 → 메아리치는 타격 → 세계절단자 3단계 방출.",
                "장화 Wake of Destruction의 감전 지대 위를 회전하면 회오리바람이 번개를 띤다.",
            ],
            "passives": [
                "압도(Overwhelm), 태세 파괴자*(Stance Breaker), 찢는 칼날*(Ripping Blade) 쪽으로 찍어 양손 무기 피해를 올려라.",
                "곡선 무기*(Curved Weapon), 가벼운 발걸음*(Light on your Feet), 전투 황홀*(Battle Trance), 대음주가*(Heavy Drinker)를 찍어라.",
                "액트 4쯤 되면 피의 마법*(Blood Magic)을 찍어라. 마나 대신 생명력을 쓰게 돼서 마나 문제가 사라진다.",
            ],
            "ascendancy": [
                "전투의 전통(Traditions of Combat)을 찍고 바알 유물(Vaal Artifacts)을 골라라. 출혈이 가중되고 무기 요구치가 30% 줄어든다.",
                "방어 방식(Defensive Styles)을 찍고 가중*(Aggravate)을 골라라.",
            ],
            "gear": [
                "무기 정렬: 근접 스킬 레벨 + > 물리 피해 > 공격 속도.",
                "Essence of Abrasion으로 물리 피해 높은 마법 검 제작(액트 4, 300+ DPS).",
                "장갑: 물리 피해 > 공격 속도 > 생명력 > 저항.",
                "장화: 이동 속도 > 생명력 > 저항. 허리띠: 플라스크 회복 내재(Rawhide Belt).",
            ],
            "notes": ["Giant's Blood(양손 검 2자루 쌍수)는 힘 요구치가 매우 높아 예산이 준비된 뒤에."],
            "source": "ronarray, conquest, p4wnyhof",
            "confidence": "가이드 검증",
        },
        "act5_6": {
            "level": "Lv 45~90",
            "headline": "물리 전환 + Giant's Blood, T15 이상도 출혈로 커버",
            "skills": [
                _skill("회오리바람 (Cyclone) + 검투사의 기량 (Gladiator's Prowess)", "주력",
                       ["선대의 부름 I (Ancestral Call I)", "빠른 공격 II (Rapid Attacks II)"]),
                _skill("세계절단자 (Worldcutter)", "보스",
                       ["묵직한 휘두르기* (Heavy Swing)", "근접 전투 II (Close Combat II)"]),
                _skill("실혈 (Haemorrhage)", "출혈 폭발",
                       ["깊은 상처 I (Deep Cuts I)", "포악함 II (Brutality II)"],
                       "젬 등급 3이지만 엔드게임에서 강해진다. 출혈을 터뜨린다."),
                _skill("찢는 질주 (Rending Dash)", "정리/이동",
                       ["고정*(Pin)", "포악함 I (Brutality I)"]),
                _skill("메아리치는 타격 (Echoing Strikes)", "버스트",
                       ["높아진 충전* (Heightened Charges)"]),
            ],
            "spirit": [
                "피의 전령 (Herald of Blood) + 광폭 (Berserk) — 격노 효율 53% 증가.",
                "활력 II (Vitality II) 또는 압도적인 존재감 (Overwhelming Presence).",
            ],
            "combo": [
                "맵 클리어: 검투사의 기량 → 천공/회오리바람 2버튼.",
                "보스: 방어구 파괴(Beetle Swarm 장화) → 천공 연타 → 실혈 폭발 → 혈액상실 소모 → 반복.",
                "게임 옵션 'Always Attack Without Moving'을 켜야 검투사의 기량이 안정적으로 발동한다.",
            ],
            "passives": [
                "거인의 피*(Giant's Blood)를 찍으면 양손 검을 두 자루 들 수 있다. 대신 힘 요구치가 3배가 되니 힘을 충분히 올려라.",
                "출혈 강도, 출혈 중인 적에게 주는 피해, 방어도와 생명력 노드를 찍어라.",
                "격노 최대치를 올려주는 중앙 노드도 찍어라.",
            ],
            "ascendancy": [
                "엔드게임 시련 뒤에는 풍요(Abundance)를 골라라. 생명력 흡수가 최대 생명력을 넘어서 쌓인다.",
                "무기 숙련 2번 세트는 파탄(Ruin) 대신 결의와 신념 조합으로 골라라.",
            ],
            "gear": [
                "Beetle Bites 장화 — 방어구를 대신 부숴 준다(핵심).",
                "허리띠·반지·목걸이에 힘 (Giant's Blood 요구치).",
                "무기: 근접 스킬 레벨 +3 이상 또는 Giant's Blood 없이는 교체하지 않는다.",
                "생명력 흡수 오버플로로 실질 생명력 2.3~4k.",
            ],
            "notes": [
                "Ronarray는 1.0 엔드게임에서 원소 회오리바람이 T15+ 딜이 부족하다며 물리 셋업으로 바꿨다(2026-12-13 갱신).",
            ],
            "source": "ronarray, p4wnyhof, conquest",
            "confidence": "가이드 검증",
        },
    },
}

# ---------------------------------------------------------------------------
# 3) 나이트 종자 & 깃발 — Knight
# ---------------------------------------------------------------------------
KNIGHT = {
    "id": "knight_squire",
    "name": "🛡️ 나이트 종자 & 깃발",
    "short": "나이트 종자 & 깃발",
    "ascendancy": "나이트 (Knight)",
    "tagline": "종자 동반자 + 바알 깃발 · 가장 단순한 시작",
    "focus": "종자 장비 세팅 + 깃발 오라",
    "weapon": "양손/한손 검 + 방패(타지)",
    "stages": {
        "act1": {
            "level": "Lv 1~15",
            "headline": "두 직업 공통 검 루트 — 충전 베기 + 피 묻은 칼날",
            "skills": [
                _skill("충전 베기 (Charged Slash)", "주력 딜",
                       ["번개 조율 (Lightning Attunement)", "빠른 공격 I (Rapid Attacks I)"]),
                _skill("피 묻은 칼날 (Bloodied Blade)", "태세 진입",
                       ["격노 I (Rage I)", "빠른 공격 I (Rapid Attacks I)"]),
                _skill("교전 (Engage)", "패리 폭발", ["범위 확대 I (Magnified Area I)"]),
                _skill("대지 분리 (Earthrend)", "범위 보조", [],
                       "젬 등급 3. 균열에 매장된 칼날을 남긴다."),
                _skill("칼날 내리꽂기 (Blade Plunge)", "보스 보조", [],
                       "젬 등급 5. 균열 위에 쓰면 함께 폭발한다."),
                _skill("위협 (Intimidate)", "보스 오프너", ["끈기 (Tireless)"]),
            ],
            "spirit": ["재의 전령 (Herald of Ash) — 정신력 30 확보 후."],
            "combo": [
                "일반 몹: 피 묻은 칼날 유지 → 충전 베기 회전. 두 버튼이면 충분.",
                "보스: 위협 → 피 묻은 칼날 → 충전 베기.",
                "액트 1 후반: 대지 분리 균열 위에 칼날 내리꽂기.",
            ],
            "passives": [
                "먼저 영광의 용기*(Guts and Glory)와 무장 완료*(Armed to the Teeth)를 찍고, 검 피해 노드를 올려라.",
                "이 구간은 전직을 뭘 고르든 같은 길이라 고민하지 말고 찍으면 된다.",
            ],
            "ascendancy": ["아직 전직 전이다. 액트 2 세케마스의 시련을 깨고 나이트로 전직해라."],
            "gear": [
                "무기: 가장 높은 물리 피해의 검. 초반엔 쌍수(패리)도 좋다.",
                "방어구: 방어도+회피, 생명력, 장화 이동 속도.",
            ],
            "notes": ["액트 1은 두 승천 모두 동일한 검 젬 루트를 쓴다."],
            "source": "gamesgg, conquest, ronarray",
            "confidence": "가이드 검증",
        },
        "act2": {
            "level": "Lv 15~25",
            "headline": "존경받는 스승 → 종자 소환. 종자에게 검 젬 2~3개",
            "skills": [
                _skill("종자 소환 (Summon Squire)", "동반자",
                       [],
                       "존경받는 스승 승천이 부여. 스킬 창에서 장비를 주고 젬을 넣는다."),
                _skill("회오리바람 (Cyclone)", "주력 클리어",
                       ["선대의 부름 I (Ancestral Call I)", "빠른 공격 II (Rapid Attacks II)"],
                       "22레벨 해금."),
                _skill("충전 베기 (Charged Slash)", "종자 젬 1",
                       ["원소 병기 II (Elemental Armament II)"]),
                _skill("대지 분리 (Earthrend)", "종자 젬 2", []),
                _skill("실혈 (Haemorrhage)", "종자 젬 3", [],
                       "종자가 서로 다른 스킬을 쓸수록 피해가 커진다(8초 내 스킬 1개당 +20%)."),
                _skill("전쟁 깃발 (War Banner)", "정신력 젬", [],
                       "젬 등급 4. 영광 100을 소모해 설치, 10초 지속."),
            ],
            "spirit": [
                "전쟁 깃발 (War Banner) — 종자와 본인 피해 보조.",
                "전투 격분 (Combat Frenzy) — 아직 정신력이 부족하면 나중에.",
            ],
            "combo": [
                "종자에게 검 + 근접 공격 젬 2~3개를 넣고 본인은 회오리바람.",
                "영광이 100 차면 전쟁 깃발 설치 → 종자와 함께 안에서 싸운다.",
                "액트 2 시련(세케마스)에서 존경받는 스승을 먼저 찍는다.",
            ],
            "passives": [
                "검 피해와 공격 속도 노드를 찍어라.",
                "반려수 피해(Companion Damage) 노드를 찍어라. 종자가 주는 피해가 직접 오른다.",
            ],
            "ascendancy": [
                "존경받는 스승(Esteemed Mentor)을 찍어라. 종자 소환 스킬을 받는다.",
                "교전 훈련(Engagement Training)을 찍어라. 종자 명령 스킬을 받는다.",
            ],
            "gear": [
                "종자 장비: 근접 근접 무기(탈리스만 제외), 방어구. 종자 피해는 본인 장비보다 '넣어 준 젬'이 중요.",
                "본인: 생명력·저항 위주.",
            ],
            "notes": [
                "출시 직후 버그: 종자가 자기 능력치가 아니라 플레이어 능력치로 젬을 검사한다. 힘/민첩이 모자라면 젬이 잠긴다.",
            ],
            "source": "jorgen, outputlag, poexile",
            "confidence": "가이드 검증",
        },
        "act3_4": {
            "level": "Lv 25~45",
            "headline": "깃발의 군주(바알) + 정의로운 보루로 탱킹, 회오리바람 유지",
            "skills": [
                _skill("회오리바람 (Cyclone)", "주력",
                       ["선대의 부름 I (Ancestral Call I)", "빠른 공격 II (Rapid Attacks II)", "근접 전투 II (Close Combat II)"]),
                _skill("전쟁 깃발 (War Banner) + 바알 전기 (Vaal Standard)", "깃발",
                       ["지속시간 연장 II (Prolonged Duration II)"],
                       "바알 전기는 깃발 주변에 피의 지대를 만들고 아군을 강화한다."),
                _skill("종자 소환 (Summon Squire)", "동반자", [],
                       "충전 베기·대지 분리·실혈 3개 순환."),
                _skill("방패의 벽 (Shield Wall)", "방어",
                       ["방어구 철거자 I (Armour Demolisher I)"],
                       "막기 기반 방어. 방어구를 부수는 보조와 함께 쓰면 나이트에 잘 맞는다."),
                _skill("피의 전령 (Herald of Blood)", "정신력 젬", []),
                _skill("위협 (Intimidate)", "보조", ["끈기 (Tireless)"]),
            ],
            "spirit": [
                "전쟁 깃발 (War Banner) + 피의 전령 (Herald of Blood).",
                "정신력 확보: 액트 3 아작 습지 +30, 액트 5 황폐한 지하실 +40.",
            ],
            "combo": [
                "깃발 설치 → 그 안에서 회오리바람. 깃발 오라가 본인·종자 피해를 올린다.",
                "방패를 들면 막기 → 정의로운 보루로 4초 가호.",
                "종자는 적을 붙잡고 어그로를 끌어 준다. 본인은 뒤에서 회전.",
            ],
            "passives": [
                "막기 확률, 방어도·회피, 최대 생명력 노드를 찍어 생존을 올려라.",
                "깃발 범위와 지속시간 노드도 찍어라.",
                "남는 포인트는 검 피해와 공격 속도에 써라.",
            ],
            "ascendancy": [
                "깃발의 군주(Bannerlord)를 찍고 바알의 깃발 군주(Bannerlord of the Vaal)까지 올려라.",
                "정의로운 보루(Righteous Bastion)를 찍어라. 막은 피해의 25%가 4초 동안 가호로 돌아온다.",
            ],
            "gear": [
                "방패(타지) 또는 쌍수 — 타지는 이제 막기 대신 패리를 준다.",
                "방어구: 방어도 위주 + 생명력 + 저항.",
                "깃발 지속시간/범위 옵션은 목걸이·주얼에서.",
            ],
            "notes": ["깃발은 1.0에서 영광 100(이전 200), 지속 10초로 저렴해졌다."],
            "source": "poexile, outputlag, jorgen",
            "confidence": "가이드 검증",
        },
        "act5_6": {
            "level": "Lv 45~90",
            "headline": "힘 스택 + 종자 장비 세팅(엔드게임은 Brutus' Lead Sprinkler)",
            "skills": [
                _skill("종자 소환 (Summon Squire)", "주력 딜",
                       ["녹아내린 신의 용광로* (Forge of the Molten One)", "빠른 공격 II (Rapid Attacks II)"],
                       "종자 주무기 Brutus' Lead Sprinkler — 힘 스택으로 명중 피해."),
                _skill("전쟁 깃발 (War Banner) + 카루이 전기 (Karui Standard)", "깃발",
                       ["지속시간 연장 II (Prolonged Duration II)"],
                       "카루이 전기: 깃발이 흙 기둥을 세우고, 근처에서 함성하면 터진다."),
                _skill("방패의 벽 (Shield Wall) + 스키터링 스톤 II", "보조 소환",
                       ["스키터링 스톤 II* (Skittering Stone II)"]),
                _skill("공명하는 방패 (Resonating Shield)", "방어구 파괴", []),
                _skill("광폭 (Berserk)", "정신력 젬", []),
            ],
            "spirit": [
                "전쟁 깃발 (War Banner) + 광폭 (Berserk).",
                "종자 피해를 위해 반려수 피해 노드/장비.",
            ],
            "combo": [
                "깃발 설치 → 종자가 딜, 본인은 공명하는 방패로 방어구 파괴 지원.",
                "힘을 최대한 쌓고(허리띠·반지·목걸이), 종자에게 힘을 넘긴다(Sturdy Ally).",
                "방어: Aegis Aurora + Geofri's Sanctuary로 방어도/ES → 막기로 ES 회복.",
            ],
            "passives": [
                "힘을 올려주는 노드와 반려수 피해 노드를 찍어라. 힘이 오르면 종자도 세진다.",
                "막기, 방어도, 생명력 노드로 생존을 마무리해라.",
                "종자가 잘 안 죽게 소환수 생명력 노드도 찍어라.",
            ],
            "ascendancy": [
                "명예결속(Honourbound)을 찍고 서약자(Oathsworn)까지 올려라.",
                "십자군 이끌기(Lead the Crusade)를 찍고 정의의 성전이나 신념의 성전 중 하나를 골라라.",
                "영광스러운 입장(Glorious Entrance)을 찍어라. 해방자의 전차 스킬을 받는다.",
            ],
            "gear": [
                "종자: Brutus' Lead Sprinkler → Irongrasp → Crown of Eyes → Trampletoe → The Master's Reach.",
                "본인: Kaom's Roots(종자 생명력), Aegis Aurora + Geofri's Sanctuary.",
                "목걸이: Astramentis + 지능 1줄(홀 사용 시 지능 요구).",
            ],
            "notes": [
                "Jorgen의 빌드는 '진행 중(WIP)'이며 유니크 의존도가 높다. 저예산 대안은 회오리바람+깃발 유지.",
                "출시 직후 버그: 서약자의 성소 버프가 겹치지 않고 덮어쓴다.",
            ],
            "source": "jorgen, outputlag, poexile",
            "confidence": "가이드 검증(WIP)",
        },
    },
}

# ---------------------------------------------------------------------------
# 4) 충전 베기 번개 검술 — Master at Arms
# ---------------------------------------------------------------------------
CHARGED = {
    "id": "charged_slash",
    "name": "⚡ 충전 베기 번개 검술",
    "short": "충전 베기 번개",
    "ascendancy": "무기의 달인 (Master at Arms)",
    "tagline": "1.0 최다 사용 주력기 · 레벨 1부터 그대로",
    "focus": "피 묻은 칼날 준비 태세 → 충전 베기 회전·연쇄 번개",
    "weapon": "양손 검 1자루 (물리 피해 중심)",
    "stages": {
        "act1": {
            "level": "Lv 1~15",
            "headline": "피 묻은 칼날을 눌러 준비 태세 → 충전 베기. 두 버튼으로 액트 1 클리어",
            "skills": [
                _skill("충전 베기 (Charged Slash)", "주력 딜",
                       ["번개 조율 (Lightning Attunement)", "원소 병기 I (Elemental Armament I)",
                        "선대의 부름 I (Ancestral Call I)"],
                       "준비 태세에서 쓰면 회전하며 연쇄 번개 5발을 뿌린다. 번개 피해는 무기 물리 피해에서 나온다."),
                _skill("피 묻은 칼날 (Bloodied Blade)", "준비 태세·격노",
                       ["격노 I (Rage I)", "빠른 공격 I (Rapid Attacks I)"],
                       "눌러서 유지하면 준비 태세가 되고 격노가 쌓인다. 젬 레벨은 올리지 않아도 된다(마나만 늘어난다)."),
                _skill("위협 (Intimidate)", "보스 오프너", ["끈기 (Tireless)"],
                       "레벨 6. 다음 타격 2회를 강화한다."),
                _skill("대지 분리 (Earthrend)", "매장 검 보조", ["원소 병기 I (Elemental Armament I)"],
                       "레벨 6. 준비 태세에서 쓰면 땅에 검을 심고, 다음 충전 베기가 그것들을 함께 터뜨린다."),
            ],
            "spirit": [
                "재의 전령 (Herald of Ash) — 젬 레벨 36부터. 그 전에는 정신력 젬 없이 진행한다(프레이손 '안개의 왕'에서 +30 확보).",
            ],
            "combo": [
                "일반 몹: 피 묻은 칼날을 누른 채 접근 → 준비 태세 → 충전 베기 → 다시 칼날. 두 버튼 반복.",
                "보스: 대지 분리로 매장 검을 심고 → 충전 베기로 검과 보스를 함께 맞힌다.",
                "충전 베기는 번개 주력기라도 무기 물리 피해가 높은 양손 검을 써야 한다.",
            ],
            "passives": [
                "먼저 공격 피해 노드부터 찍어라. 목표 노드: 영광의 용기*(Guts and Glory) → 무장 완료*(Armed to the Teeth). 양손 무기 범위도 같이 오른다.",
                "15레벨 전후에 압도(Overwhelm)를 찍어라. 양손 무기 피해가 25% 오른다.",
                "능력치는 힘과 민첩을 번갈아 찍어 비슷하게 맞춰라. 지능은 찍지 마라.",
            ],
            "ascendancy": ["아직 전직 전이다. 액트 2 세케마스의 시련을 깨고 무기의 달인으로 전직해라."],
            "gear": [
                "무기: 드랍되는 양손 검 중 물리 피해가 가장 높은 것 하나면 충분하다.",
                "방어구: 생명력·저항, 장화 이동 속도.",
            ],
            "notes": [
                "충전 베기는 1.0에서 가장 많이 쓰인 주력기다(poe.ninja 12월 12일 1만 캐릭터 이상).",
                "Bloodied Blade는 액트 1 두 직업(나이트·무기의 달인) 공통 검 루트의 핵심이다.",
            ],
            "source": "ninthsky_cs, raiddex_cs, evergamer",
            "confidence": "가이드 검증",
        },
        "act2": {
            "level": "Lv 15~25",
            "headline": "첫 승천 '투기장의 피'로 피 손실·흡혈 확보, 31레벨 칼날 도관 준비",
            "skills": [
                _skill("충전 베기 (Charged Slash)", "주력 딜",
                       ["번개 조율 (Lightning Attunement)", "원소 병기 I (Elemental Armament I)",
                        "선대의 부름 I (Ancestral Call I)", "빠른 공격 I (Rapid Attacks I)"]),
                _skill("피 묻은 칼날 (Bloodied Blade)", "준비 태세·격노",
                       ["격노 I (Rage I)", "빠른 공격 I (Rapid Attacks I)"]),
                _skill("모래 휩쓸기 (Sand Scour)", "격노 수급", ["범위 확대 I (Magnified Area I)"],
                       "휠클릭 이동 방향 반대로 튕기듯 쓰면 격노가 빨리 찬다."),
                _skill("위협 (Intimidate)", "보스 오프너",
                       ["지옥불의 강화 (Infernal Empowerment)", "끈기 (Tireless)"]),
                _skill("전쟁 깃발 (War Banner)", "정신력 젬", [],
                       "레벨 10. 영광 100을 모아 설치하면 공격 피해 25% 증폭·공격 속도 25% 증가."),
            ],
            "spirit": [
                "전쟁 깃발 (War Banner) — 영광 100, 10초 지속. 보스·무리 양쪽에서 이득.",
            ],
            "combo": [
                "일반 몹: 칼날 → 충전 베기 반복. 영광이 차면 전쟁 깃발을 깐다.",
                "보스: 전쟁 깃발 → 위협 → (31레벨 이후) 칼날 도관 → 충전 베기.",
                "피 묻은 칼날의 젬 등급은 올리지 않는다. 준비 태세와 격노만 만들면 된다.",
            ],
            "passives": [
                "압도(Overwhelm)는 그대로 두고, 다음은 양손 무기 공격 속도 노드를 찍어라.",
                "33레벨쯤 되면 검 노드 두 개를 찍어라. 찢는 칼날*(Ripping Blade)은 적을 죽일수록 공격 속도가 오르고, 다레소의 혼백(Spirit of Daresso)은 충전 베기가 20% 확률로 한 번 더 나간다.",
                "무기 세트 포인트는 액트 4까지 쓰지 말고 아껴 둬라.",
            ],
            "ascendancy": [
                "먼저 방어도·회피 작은 노드를 찍고, 성장기 (Formative Years)에서 구덩이 투사 (Pit Fighter)를 골라라. 투기장의 피 (Blood of the Arena) 스킬을 받는다 — 물리 피해의 20%가 피 손실을 유발, 처치 시 흡수.",
                "액트 3 시련 뒤 다재다능한 대가(Manifold Master)를 찍어라. 무기 세트가 3개가 되고 세트마다 무기 숙련을 고를 수 있다.",
            ],
            "gear": [
                "무기: 물리 피해 위주 양손 검. 액트 2 방어구 레벨 상한 28.",
                "장갑: 마나 흡수 — 충전 베기는 마나를 많이 쓴다.",
                "반지: 번개 피해 + 생명력, 아니면 저항 채우기.",
            ],
            "notes": [
                "P4wnyhof는 액트 2에서 투기장의 피를, 액트 3 시련 뒤 다재다능한 대가를 찍었다.",
            ],
            "source": "ninthsky_cs, raiddex_cs, p4wnyhof, evergamer",
            "confidence": "가이드 검증",
        },
        "act3_4": {
            "level": "Lv 25~45",
            "headline": "칼날 도관 감전 지대 + 충전 베기, 세계절단자로 보스 딜",
            "skills": [
                _skill("충전 베기 (Charged Slash)", "주력 딜",
                       ["원소 병기 II (Elemental Armament II)", "선대의 부름 II (Ancestral Call II)",
                        "원소 집중 (Elemental Focus)", "빠른 공격 II (Rapid Attacks II)"],
                       "회전과 연쇄 번개는 감전을 유발하지 않으므로 원소 집중의 '감전 불가'가 걸림돌이 되지 않는다. 감전은 칼날 도관이 맡는다."),
                _skill("칼날 도관 (Blade Conduit)", "감전 지대",
                       ["지속시간 연장 I (Prolonged Duration I)"],
                       "31레벨. 보스 발밑에 감전 지대를 깔고 그 위에서 회전한다. 감전된 적은 받는 피해가 늘어난다."),
                _skill("세계절단자 (Worldcutter)", "보스 버스트",
                       ["묵직한 휘두르기 (Heavy Swing)", "급성장 II (Burgeon II)"],
                       "젬 11. 3단계 방출이 가장 강하다. 양손 검 그대로 쓴다."),
                _skill("메아리치는 타격 (Echoing Strikes)", "버스트",
                       ["고조된 충전 (Heightened Charges)", "새로운 활력 III (Second Wind III)"]),
                _skill("위협 (Intimidate)", "보조",
                       ["끈기 (Tireless)", "지옥불의 강화 (Infernal Empowerment)"]),
            ],
            "spirit": [
                "재의 전령 (Herald of Ash) — 강한 적 처치 시 폭발.",
                "전투 격분 (Combat Frenzy) — 처치 시 격분 충전. 정신력이 남을 때만.",
                "정신력 확보: 액트 3 '아작 습지' +30, 액트 5 '황폐한 지하실' +40.",
            ],
            "combo": [
                "일반 몹: 칼날 → 충전 베기. 감전 지대가 있으면 그 위에서 돈다.",
                "보스: 전쟁 깃발 → 위협 → 칼날 도관 → 충전 베기 → 세계절단자 3단계.",
                "주력 무기에 공격 속도가 붙으면 회전 사이 간격이 줄어 딜이 크게 오른다.",
            ],
            "passives": [
                "찢는 칼날*(Ripping Blade)과 다레소의 혼백(Spirit of Daresso)은 그대로 유지해라. 충전 베기가 가끔 두 번 나가는 게 핵심이다.",
                "그다음은 번개 피해, 번개 저항 관통, 공격 속도 노드를 찍어라.",
                "죽으면 전투 황홀*(Battle Trance)과 단련된 방어*(Tempered Defences)를 찍어라. 격노와 생존용이다.",
            ],
            "ascendancy": [
                "무기 숙련은 2번 세트에 결의(Determination), 3번 세트에 파탄(Ruin)을 골라라.",
                "전투의 전통(Traditions of Combat)을 찍고 카루이 유물이나 바알 유물 중 하나를 골라라.",
            ],
            "gear": [
                "무기: 41레벨부터 '공격에 원소 피해'가 붙은 양손 검도 후보.",
                "장갑: 번개 피해 + 공격 속도. 목걸이: 근접 스킬 레벨.",
                "마나: 장갑 마나 흡수, 반지 '적 처치 시 마나'. 충전 베기 마나 소모가 크다.",
            ],
            "notes": [
                "원소 집중은 25% 증폭을 주면서 감전을 막는데, 이 스킬은 애초에 감전을 못 걸어 손해가 없다.",
            ],
            "source": "raiddex_cs, ninthsky_cs, ronarray",
            "confidence": "가이드 검증",
        },
        "act5_6": {
            "level": "Lv 45~90",
            "headline": "감전 지대 회전 유지 + 마나 관리, 필요하면 사이클론·물리 전환",
            "skills": [
                _skill("충전 베기 (Charged Slash)", "주력 딜",
                       ["선대의 부름 II (Ancestral Call II)", "빠른 공격 II (Rapid Attacks II)",
                        "근접 전투 II (Close Combat II)", "원소 집중 (Elemental Focus)"]),
                _skill("칼날 도관 (Blade Conduit)", "감전 지대",
                       ["지속시간 연장 II (Prolonged Duration II)"]),
                _skill("회오리바람 (Cyclone)", "선택 전환",
                       ["선대의 부름 I (Ancestral Call I)", "빠른 공격 II (Rapid Attacks II)",
                        "근접 전투 II (Close Combat II)"],
                       "감전 지대 위를 지나면 번개 회오리바람. Greentusk 2자루 + Wake of Destruction(감전 지대 장화) + 검투사의 기량 세트가 갖춰진 뒤에만."),
                _skill("세계절단자 (Worldcutter)", "보스 버스트",
                       ["묵직한 휘두르기 (Heavy Swing)", "근접 전투 II (Close Combat II)"]),
                _skill("메아리치는 타격 (Echoing Strikes)", "버스트", ["고조된 충전 (Heightened Charges)"]),
            ],
            "spirit": [
                "재의 전령 + 전투 격분 유지.",
                "사이클론으로 갈아타면 피의 전령 (Herald of Blood)·재의 전령 둘 중 하나를 고른다.",
            ],
            "combo": [
                "맵: 칼날 → 충전 베기. 무리 밀도가 높으면 사이클론 유지가 편하다.",
                "보스: 도관 → 충전 베기 → 세계절단자. 번개 저항이 높은 보스는 물리 무기로 바꿔 세계절단자만 쓴다.",
                "T15 이상에서 번개 딜이 부족하면 ronarray처럼 물리 셋업으로 전환한다.",
            ],
            "passives": [
                "번개 피해, 공격 속도, 저항 관통 노드를 마무리하고 격노 최대치 노드를 찍어라.",
                "남는 포인트는 생명력, 저항, 방어도·회피 노드에 써라.",
            ],
            "ascendancy": [
                "방어 방식(Defensive Styles)을 찍고 절제·풍요·유인 중 생존에 맞는 걸 골라라.",
                "무기 숙련은 2번 세트에 결의, 3번 세트에 파탄을 골라라.",
            ],
            "gear": [
                "무기: 근접 스킬 레벨 + > 물리(또는 번개) 피해 > 공격 속도.",
                "장화: 이동 속도 25% 이상. 허리띠: 플라스크 회복 내재.",
                "사이클론 전환 시: Greentusk 2자루, Wake of Destruction 장화.",
            ],
            "notes": [
                "ronarray는 1.0 엔드게임 테스트에서 원소 사이클론 딜이 부족하다며 물리 전환을 권했다(2026-12-13).",
            ],
            "source": "ninthsky_cs, ronarray, evergamer",
            "confidence": "가이드 조각 + 1.0 데이터",
        },
    },
}

# ---------------------------------------------------------------------------
# 5) 소환수 인퍼널리스트 — Witch
# ---------------------------------------------------------------------------
MINION = {
    "id": "minion_infernalist",
    "name": "🔥 소환수 인퍼널리스트",
    "short": "소환수 인퍼널리스트",
    "ascendancy": "인퍼널리스트 (Infernalist)",
    "tagline": "해골 저격수 가스 화살 + 방화범 기폭 · 입문 추천",
    "focus": "가스 화살 → 지옥불 사냥개·방화범 기폭",
    "weapon": "셉터(덜컹대는 셉터) + 집중구",
    "stages": {
        "act1": {
            "level": "Lv 1~15",
            "headline": "덜컹대는 셉터의 해골 전사 + 해골 저격수. 직접 딜은 전염·정수 흡수",
            "skills": [
                _skill("해골 저격수 (Skeletal Sniper)", "주력 딜",
                       ["범위 확대 I (Magnified Area I)", "마지막 헐떡임 (Last Gasp)"],
                       "명령(가스 화살)이 4초마다 돌아오고, 1.0에서 폭발 피해가 두 배 이상이 됐다. 정신력 39."),
                _skill("해골 전사 (Skeletal Warrior)", "전열",
                       ["육탄 방어 I (Meat Shield I)", "희생양 I (Sacrificial Lamb I)"],
                       "덜컹대는 셉터(Rattling Sceptre)가 부여한다. 정신력 20. 방화범의 기폭 재료이기도 하다."),
                _skill("해골 방화범 (Skeletal Arsonist)", "기폭 장치",
                       ["원소의 군단 (Elemental Army)"],
                       "레벨 6. 명령으로 부상한 해골 전사를 터뜨려 가스 구름을 폭발시킨다."),
                _skill("전염 (Contagion)", "직접 딜·확산", ["촉발 (Unleash)"],
                       "적 하나에 걸고 죽이면 무리에 퍼진다. 해골이 늘기 전까지 직접 딜을 맡는다."),
                _skill("정수 흡수 (Essence Drain)", "직접 딜", ["북극성 I (Zenith I)"],
                       "전염이 걸린 적에게 쏘면 디버프가 퍼진다."),
            ],
            "spirit": [
                "격노의 유령 (Raging Spirits) — 프레이손 '안개의 왕'에서 정신력 +30 확보 후. 화염 벽을 시전할 때마다 함께 소환된다.",
                "셉터 정신력으로 해골 저격수 39 + 전사 20 + 방화범 39를 유지한다. 모자라면 저격수부터.",
            ],
            "combo": [
                "무리: 전염 → 정수 흡수로 한 마리 정리(전염 확산) → 해골 저격수 가스 화살 명령.",
                "가스 구름 위에서 해골 방화범 명령 → 부상한 해골 전사가 터지며 가스가 폭발한다.",
                "액트 1은 해골이 적으니 전염·정수 흡수로 직접 딜을 보탠다.",
            ],
            "passives": [
                "먼저 소환수 피해 노드부터 찍어라. 목표 노드: 순수한 파괴*(Raw Destruction) → 죽은 자의 힘*(Power of the Dead) → 대담한 지휘*(Emboldening Lead).",
                "명령 강화 노드인 내 명령에*(At your Command)와 가스 구름을 키우는 커지는 무리*(Growing Swarm)는 액트 2부터 찍어라.",
                "능력치는 지능 요구치만 맞추고, 남는 포인트는 생명력과 에너지 보호막에 써라.",
            ],
            "ascendancy": ["아직 전직 전이다. 액트 2 세케마스의 시련을 깨고 인퍼널리스트로 전직해라."],
            "gear": [
                "무기: 덜컹대는 셉터(Rattling Sceptre) 고정 — 해골 전사를 부여하는 유일한 베이스. '모든 소환수 스킬 레벨 +'가 최우선.",
                "투구·목걸이: 모든 소환수 스킬 레벨 +. 갑옷·목걸이: 정신력.",
                "방어구: 에너지 보호막 중심 + 생명력, 원소 저항 75%.",
            ],
            "notes": [
                "다른 셉터로 바꾸면 해골 전사를 새로 소환할 수 없다. 셉터는 덜컹대는 셉터만 쓴다.",
            ],
            "source": "raiddex_minion, mobalytics_minion, maxroll_minion",
            "confidence": "가이드 검증",
        },
        "act2": {
            "level": "Lv 15~25",
            "headline": "첫 승천으로 지옥불 사냥개 합류, 고통의 공물로 소환수 강화",
            "skills": [
                _skill("해골 저격수 (Skeletal Sniper)", "주력 딜",
                       ["다중 사격 I (Multishot I)", "화염 조율 (Fire Attunement)", "마지막 헐떡임 (Last Gasp)"]),
                _skill("해골 방화범 (Skeletal Arsonist)", "기폭 장치",
                       ["원소의 군단 (Elemental Army)", "지시 I (Bidding I)"]),
                _skill("지옥불 사냥개 소환 (Summon Infernal Hound)", "추가 딜", [],
                       "첫 승천이 부여. 명령으로 돌진해 화염 폭발. 정신력을 쓰지 않는다."),
                _skill("고통의 공물 (Pain Offering)", "소환수 버프",
                       ["지속시간 연장 I (Prolonged Duration I)"],
                       "해골 전사 위에 바쳐 소환수 피해와 속도를 올린다."),
                _skill("시체 폭발 (Detonate Dead)", "직접 기폭", ["범위 확대 I (Magnified Area I)"],
                       "22레벨. 가스 구름 안에 시체가 있으면 방화범 없이 직접 터뜨린다."),
                _skill("해골 전사 (Skeletal Warrior)", "전열",
                       ["육탄 방어 I (Meat Shield I)", "희생양 I (Sacrificial Lamb I)"]),
            ],
            "spirit": [
                "지옥불 사냥개 — 정신력 0. 남는 정신력은 전부 해골 저격수에 넣는다.",
                "화염 벽 (Flame Wall)을 계속 시전해 격노의 유령을 유지한다.",
            ],
            "combo": [
                "무리: 가스 화살 → 방화범 기폭 → 사냥개 돌진으로 남은 적 정리.",
                "보스: 4초마다 가스 화살 갱신 → 사냥개 → 고통의 공물. 악마 신관이 오면 원소 약화까지.",
                "정신력이 모자라면 사냥개(무료)와 저격수만 유지하고 방화범은 시체 폭발로 대신한다.",
            ],
            "passives": [
                "내 명령에*(At your Command), 커지는 무리*(Growing Swarm), 공포의 군주*(Lord of Horrors)를 찍어라. 마지막 건 소환수가 차지하는 정신력을 줄여준다.",
                "소환수 생명력과 내 에너지 보호막 노드도 찍어라.",
            ],
            "ascendancy": [
                "충성스러운 지옥사냥개(Loyal Hellhound)를 찍어라. 사냥개 소환과 명령 스킬을 받는다.",
                "크타쉬의 봉신(Vassal of K'Tash)을 찍어라. 악마 신관 소환 스킬을 받는다. 사냥개와 순서는 바꿔도 된다.",
            ],
            "gear": [
                "셉터: 모든 소환수 스킬 레벨 +2 이상, 정신력.",
                "투구·목걸이: 소환수 스킬 레벨, 갑옷: 정신력. 액트 2 방어구 상한 28.",
                "반지·허리띠: 저항과 생명력.",
            ],
            "notes": [
                "1.0 변경: 가스 구름은 '기폭 장치' 태그 스킬로만 터진다. 화염 벽·화산·지옥불 사냥개는 기폭 장치가 아니다.",
            ],
            "source": "raiddex_minion, mgn_witch, maxroll_minion",
            "confidence": "가이드 검증",
        },
        "act3_4": {
            "level": "Lv 25~45",
            "headline": "두 번째 승천으로 악마 신관 합류 — 원소 약화를 대신 걸어 준다",
            "skills": [
                _skill("해골 저격수 (Skeletal Sniper)", "주력 딜",
                       ["다중 사격 II (Multishot II)", "지시 I (Bidding I)", "화염 조율 (Fire Attunement)"]),
                _skill("악마 신관 (Demon Magus)", "저주 담당",
                       ["원소 약화 (Elemental Weakness)", "지속시간 연장 I (Prolonged Duration I)",
                        "저주받은 지대 (Cursed Ground)"],
                       "크타쉬의 봉신이 부여. 소켓한 주문을 대신 시전한다 — 원소 약화를 넣어 두면 알아서 저주를 건다."),
                _skill("해골 방화범 (Skeletal Arsonist)", "기폭 장치",
                       ["원소의 군단 (Elemental Army)", "지시 I (Bidding I)"]),
                _skill("지옥불 사냥개 소환 (Summon Infernal Hound)", "추가 딜",
                       ["원소 병기 II (Elemental Armament II)", "화염 조율 (Fire Attunement)"]),
                _skill("고통의 공물 (Pain Offering)", "소환수 버프", ["육탄 방어 I (Meat Shield I)"]),
                _skill("망령 속박 (Bind Spectre)", "선택 소환수", [],
                       "액트 3 후반부터 바알 경비병을 잡아 쓴다(에너지 보호막·화염 지대). 화면이 너무 시끄러우면 방화범 유지."),
            ],
            "spirit": [
                "지옥불 계약 → 크타쉬의 계약 (Covenant of K'Tash): 소환수 피해 +, 처치 시 에너지 보호막. 정신력 대신 ES를 5%/초 소모한다.",
                "베이다트의 계약은 언데드 소환수를 전부 희생시켜 이 빌드와 맞지 않는다.",
                "정신력 확보: 액트 3 아작 습지 +30.",
            ],
            "combo": [
                "무리: 악마 신관이 원소 약화를 걸어 둔 상태에서 가스 화살 → 방화범 기폭.",
                "보스: 원소 약화 확인 → 고통의 공물 → 사냥개 돌진 → 가스 화살 갱신.",
                "기폭은 '가스 → 방화범' 두 명령을 연달아. 방화범 명령이 늦으면 가스가 먼저 사라진다.",
            ],
            "passives": [
                "41레벨쯤 불사의 대군주*(Archon of Undeath)를 찍어라. 명령을 내릴 때마다 소환수가 강해진다.",
                "소환수 피해, 명령 피해, 효과 범위 노드를 찍어라.",
                "에너지 보호막 노드인 순수한 에너지*(Pure Energy)와 융합*(Melding)을 찍어라.",
            ],
            "ascendancy": [
                "크타쉬의 봉신(Vassal of K'Tash)을 찍어 악마 신관 소환 스킬을 받아라.",
                "지옥불 계약(Infernal Covenant)을 찍고 크타쉬의 계약을 골라라. 소환수 피해가 10~15% 오른다.",
            ],
            "gear": [
                "셉터·투구·목걸이: 모든 소환수 스킬 레벨. 갑옷·목걸이: 정신력.",
                "집중구: 에너지 보호막 + 저항.",
                "액트 4 구간은 에너지 보호막 베이스로 갈아탄다.",
            ],
            "notes": [
                "악마 신관 평가는 갈린다 — Luxthos·LugoHQ는 강력하다고, DEADRABB1T는 보스 방 밖에 서 있어 답답하다고 했다.",
            ],
            "source": "raiddex_minion, mgn_witch, maxroll_minion",
            "confidence": "가이드 검증",
        },
        "act5_6": {
            "level": "Lv 45~90",
            "headline": "정신력·에너지 보호막 정리, 사냥개 3마리 + 성직자로 엔드게임",
            "skills": [
                _skill("해골 저격수 (Skeletal Sniper)", "주력 딜",
                       ["다중 사격 II (Multishot II)", "지시 II (Bidding II)", "희생양 II (Sacrificial Lamb II)"]),
                _skill("해골 방화범 (Skeletal Arsonist)", "기폭 장치",
                       ["원소의 군단 (Elemental Army)", "지시 II (Bidding II)"]),
                _skill("지옥불 사냥개 소환 (Summon Infernal Hound)", "추가 딜", [],
                       "충성스러운 무리까지 찍으면 3마리. 명령마다 화염 폭발."),
                _skill("해골 성직자 (Skeletal Cleric)", "회복", ["육탄 방어 I (Meat Shield I)"],
                       "52레벨, 정신력이 남으면. 소환수를 살려 두는 값이 크다."),
                _skill("뼈 공물 (Bone Offering)", "소환수 방어", ["지속시간 연장 II (Prolonged Duration II)"]),
                _skill("고통의 공물 (Pain Offering)", "소환수 버프", ["지속시간 연장 II (Prolonged Duration II)"]),
            ],
            "spirit": [
                "크타쉬의 계약 유지 — 처치 시 에너지 보호막.",
                "남는 정신력은 저격수 → 성직자 순서로. 정신력 확보: 액트 5 '황폐한 지하실' +40.",
            ],
            "combo": [
                "맵: 가스 화살 → 방화범 기폭 → 사냥개 3마리 돌진. 성직자가 뒤에서 회복.",
                "보스: 고통의 공물 → 사냥개 전부 → 4초마다 가스 화살. 소환수가 죽으면 7.5초 뒤 부활한다.",
                "에너지 보호막이 곧 생존력 — 계약 사용은 큰 무리 앞에서만.",
            ],
            "passives": [
                "공포의 군주*(Lord of Horrors)를 유지하고 소환수 생명력과 저항 노드를 찍어라.",
                "에너지 보호막 최대치와 재충전 노드를 찍어라. 방패를 쓰면 막기 노드도 찍어라.",
                "저주 효과 노드를 찍어라. 악마 신관의 원소 약화 저주가 더 세진다.",
            ],
            "ascendancy": [
                "충성스러운 무리(Loyal Pack)를 찍어라. 사냥개가 2마리 더 나온다.",
                "지옥불 계약을 아직 안 찍었으면 여기서 찍어라.",
            ],
            "gear": [
                "투구 본멜드(+2 소환수 레벨), 갑옷 사크로산크툼(생존), 방패 프리즘 가디언, 신발 본즈 오브 울르(소환수 수).",
                "반지 에버그래스핑(소환수 카오스 추가 피해), 투구 소켓 탈리스만 오브 락라케시.",
                "무기: 덜컹대는 셉터 + 소환수 레벨 + 정신력.",
            ],
            "notes": [
                "Maxroll은 소환수 생존·정신력·에너지 보호막을 최우선으로 두고 사냥개 3마리와 성직자까지 정신력을 배분한다.",
            ],
            "source": "maxroll_minion, raiddex_minion, outputlag_witch",
            "confidence": "가이드 검증",
        },
    },
}

# ---------------------------------------------------------------------------
# 6) 정수 흡수·전염 리치 — Witch
# ---------------------------------------------------------------------------
EDLICH = {
    "id": "ed_contagion_lich",
    "name": "🧪 정수 흡수·전염 리치",
    "short": "정수 흡수·전염 리치",
    "ascendancy": "리치 (Lich)",
    "tagline": "카오스 지속 피해 · 가장 안전한 리그 스타트",
    "focus": "전염 확산 → 정수 흡수·부패 중첩 → 영혼 추출 회수",
    "weapon": "마법봉 + 집중구 또는 지팡이",
    "stages": {
        "act1": {
            "level": "Lv 1~15",
            "headline": "전염 + 얽어매기로 정리, 화산 → 정수 흡수 → 뼈 폭풍 순서로 받는다",
            "skills": [
                _skill("전염 (Contagion)", "주력 클리어", ["촉발 (Unleash)"],
                       "적 하나에 걸고 죽이면 무리에 퍼진다. 액트 1의 주력."),
                _skill("얽어매기 (Entangle)", "묶기·보조 딜", [],
                       "레벨 2 젬(붉은 골짜기 리그 메커니즘). 힘·지능 하이브리드라 힘 1~2노드가 필요하다."),
                _skill("화산 (Volcano)", "보스 단일 딜", [],
                       "레벨 1 젬(클리어펠). 채널할수록 강해진다. 뼈 폭풍이 나오면 교체."),
                _skill("정수 흡수 (Essence Drain)", "주력 지속 피해",
                       ["고통 격화 I (Swift Affliction I)", "연쇄 I (Chain I)"],
                       "레벨 3 젬(녹슨 왕). 전염이 걸린 적에게 쏘면 디버프가 함께 퍼진다."),
                _skill("뼈 폭풍 (Bonestorm)", "보스 주력", ["급성장 I (Burgeon I)", "북극성 I (Zenith I)"],
                       "레벨 5 젬(레이티스). 채널 후 방출 — 화산을 대신한다."),
            ],
            "spirit": [
                "굶주린 무리 (Ravenous Swarm) + 부식 (Corrosion) — 방어구를 부순다. 또는 고사시키는 존재 (Withering Presence) + 지속시간 연장 I.",
                "정신력 젬은 프레이손 '안개의 왕' +30 이후에 쓴다(액트 1에서는 택1).",
            ],
            "combo": [
                "무리: 전염 → 얽어매기로 묶고 정리. 전염이 퍼지면 다음 무리로 이동.",
                "보스: 화산(채널) → 정수 흡수로 부패 중첩 → 뼈 폭풍 방출.",
                "얽어매기·화산은 힘 요구가 있어 힘 노드 1~2개 또는 힘 목걸이로 맞춘다.",
            ],
            "passives": [
                "먼저 피해 노드부터 찍어라. 목표 노드: 강력한 주문*(Potent Incantation), 맴도는 공포*(Lingering Horror), 공허*(Void), 어두운 입구*(Dark Entries).",
                "능력치는 지능 위주로 찍어라. 힘은 스킬 요구치 때문에 1~2개만 찍으면 된다.",
            ],
            "ascendancy": ["아직 전직 전이다. 액트 2 첫 시련을 깨고 리치(Lich)로 전직해라."],
            "gear": [
                "무기: 위더링 완드(카오스 화살로 위축 중첩) 또는 볼타익 스태프 + 집중구.",
                "모든 카오스 주문 스킬 레벨 / 모든 주문 스킬 레벨, 주문 피해, 시전 속도.",
                "생명력, 냉기 저항(액트 1 막보스가 냉기 피해).",
            ],
            "notes": [
                "상점 정규식(DEADRABB1T): \"\\d+% i.+mov|^\\+.*ills$|\\d.+m life\" — 이동 속도·스킬 레벨·생명력이 붙은 물건을 강조한다.",
            ],
            "source": "deadrabbit, mgn_witch, aoeah_witch",
            "confidence": "가이드 검증",
        },
        "act2": {
            "level": "Lv 15~25",
            "headline": "첫 시련에서 리치 — 영혼 없는 형상 → 영원한 생",
            "skills": [
                _skill("정수 흡수 (Essence Drain)", "주력 지속 피해",
                       ["고통 격화 I (Swift Affliction I)", "북극성 I (Zenith I)", "연쇄 I (Chain I)"]),
                _skill("전염 (Contagion)", "확산", ["촉발 (Unleash)", "범위 확대 I (Magnified Area I)"]),
                _skill("뼈 폭풍 (Bonestorm)", "보스 보조", ["급성장 I (Burgeon I)", "북극성 I (Zenith I)"]),
                _skill("굶주린 무리 (Ravenous Swarm)", "정신력 젬", ["부식 (Corrosion)"]),
                _skill("고사시키는 존재 (Withering Presence)", "정신력 젬", ["지속시간 연장 I (Prolonged Duration I)"],
                       "주변의 적을 위축시켜 카오스 피해를 늘린다. 정신력이 남을 때."),
            ],
            "spirit": [
                "굶주린 무리 유지 + 남는 정신력으로 고사시키는 존재.",
                "액트 2 정신력 확보처는 없으니 프레이손 +30 하나로 운용한다.",
            ],
            "combo": [
                "전염 → 정수 흡수(전염이 디버프를 옮긴다) → 뼈 폭풍으로 마무리.",
                "리치가 되면 화산·얽어매기는 과감히 뺀다. 정수 흡수·전염 2버튼이 더 빠르다.",
                "전염이 걸리지 않은 적이 남으면 정수 흡수를 직접 꽂아 시작한다.",
            ],
            "passives": [
                "융합*(Melding)과 무거운 완충*(Heavy Buffer)을 찍어 에너지 보호막을 늘리기 시작해라.",
                "지속 피해, 카오스 피해, 시전 속도 노드를 찍어라.",
                "리치 전직 노드 중 에너지 보호막을 올려주는 작은 노드들이 좋다.",
            ],
            "ascendancy": [
                "액트 2 첫 시련을 깨고 리치(Lich)로 전직해라.",
                "영혼 없는 형상(Soulless Form)을 찍어라. 받는 피해의 10%가 에너지 보호막을 통과하는 대신 마나 재생이 생명력 회복으로 바뀐다.",
                "영원한 생(Eternal Life)을 찍어라. 에너지 보호막이 있는 동안 생명력이 변하지 않는다.",
            ],
            "gear": [
                "마법봉·집중구에 카오스/주문 스킬 레벨, 주문 피해, 시전 속도.",
                "반지·목걸이 시전 속도, 방어구는 ES 베이스(액트 2 상한 28).",
            ],
            "notes": ["리치 방어 노드가 초반 생존을 크게 올린다. 액트 2 시련은 세케마스."],
            "source": "deadrabbit, mgn_witch, outputlag_witch",
            "confidence": "가이드 검증",
        },
        "act3_4": {
            "level": "Lv 25~45",
            "headline": "신성 모독+시간의 사슬로 묶고, 어둠의 제웅·절망으로 단일 딜",
            "skills": [
                _skill("정수 흡수 (Essence Drain)", "주력 지속 피해",
                       ["고통 격화 II (Swift Affliction II)", "연쇄 II (Chain II)", "북극성 II (Zenith II)"]),
                _skill("전염 (Contagion)", "확산", ["촉발 (Unleash)", "범위 확대 II (Magnified Area II)"]),
                _skill("어둠의 제웅 (Dark Effigy)", "단일 딜 보조", ["절망 (Despair)"],
                       "31레벨. 토템이 디버프를 계속 걸어 준다. 마나 소모가 1.0에서 크게 줄었다."),
                _skill("신성 모독 (Blasphemy) + 시간의 사슬 (Temporal Chains)", "저주 오라", [],
                       "26레벨. 주변 적이 느려져 접근 자체가 힘들어진다."),
                _skill("영혼 추출 (Soul Extraction)", "버스트",
                       ["부패 (Decay)", "카오스 숙련 (Chaos Mastery)"],
                       "젬 11. 부패를 소모해 큰 한 방 — 보스 마무리용."),
            ],
            "spirit": [
                "신성 모독(시간의 사슬) + 굶주린 무리 또는 고사시키는 존재.",
                "정신력: 아작 습지 +30, 황폐한 지하실 +40.",
            ],
            "combo": [
                "무리: 저주 오라를 켠 채 전염 → 정수 흡수. 적이 늦게 들어온다.",
                "보스: 절망 → 전염·정수 흡수로 부패 중첩 → 영혼 추출로 회수 → 반복.",
                "시간의 사슬은 생존기이자 정확도 보정 — 끊지 않는다.",
            ],
            "passives": [
                "순수한 에너지*(Pure Energy)와 융합*(Melding)으로 에너지 보호막을 키우고 저주 효과 노드도 찍어라.",
                "지속 피해, 카오스 피해, 시전 속도 노드를 계속 올려라.",
                "에너지 보호막 재충전이 빨리 시작되는 노드부터 찍어라. 맞고 나서 바로 차는 게 안전하다.",
            ],
            "ascendancy": [
                "멸망의 속삭임(Whispers of Doom)을 찍어라. 저주를 하나 더 걸 수 있다.",
                "섬뜩한 강화(Eldritch Empowerment)는 에너지 보호막이 잘 유지될 때만 찍어라. 보호막 5%를 태워 주문 피해가 30% 오른다.",
            ],
            "gear": [
                "에너지 보호막 베이스(집중구·갑옷·투구) 우선, 원소 저항 75%.",
                "무기: 카오스 주문 레벨 + 주문 피해 + 시전 속도.",
                "카오스 저항은 후반에 반지로 보충.",
            ],
            "notes": ["영혼 추출은 11등급 젬이라 액트 4 후반부터 쓸 수 있다."],
            "source": "deadrabbit, mgn_witch, poe2db",
            "confidence": "가이드 검증",
        },
        "act5_6": {
            "level": "Lv 45~90",
            "headline": "10,000 ES + 영원한 생, 원하면 저생명(low-life) 트릭",
            "skills": [
                _skill("정수 흡수 (Essence Drain)", "주력 지속 피해",
                       ["고통 격화 II (Swift Affliction II)", "연쇄 III (Chain III)", "빠른 시전 II (Rapid Casting II)"]),
                _skill("전염 (Contagion)", "확산", ["촉발 (Unleash)", "범위 확대 II (Magnified Area II)"]),
                _skill("어둠의 제웅 (Dark Effigy) + 절망 (Despair)", "단일 딜", [],
                       "보스에 절망을 유지한 뒤 정수 흡수·영혼 추출을 겹친다."),
                _skill("영혼 분리 (Soulrend)", "엔드게임 주력", [],
                       "새 지팡이 베이스가 부여한다. 젬 20 정수 흡수(454.8/초)보다 훨씬 높은 지속 피해를 낸다."),
                _skill("영혼 추출 (Soul Extraction)", "버스트", ["부패 (Decay)", "카오스 숙련 (Chaos Mastery)"]),
            ],
            "spirit": [
                "신성 모독(시간의 사슬) + 고사시키는 존재 유지.",
                "정신력이 남으면 굶주린 무리를 추가해 방어구 파괴를 얹는다.",
            ],
            "combo": [
                "맵: 전염 → 정수 흡수 → 걸어가며 정리. 영혼 분리가 나오면 그것으로 교체.",
                "보스: 절망 → 부패 중첩 → 영혼 추출 회수.",
                "저생명 트릭: 영원한 생으로 생명력을 고정하고 앗지리의 멸시로 ES를 생명력처럼 쓴다.",
            ],
            "passives": [
                "에너지 보호막 10,000을 목표로 보호막 노드를 전부 찍고 재충전 노드도 챙겨라.",
                "생명력이 낮을 때 세지는 옵션을 챙겨라. 처형 III, 테크로드의 시선, 최후의 일격 같은 것들이다.",
                "지속 피해와 카오스 피해 노드를 마무리해라.",
            ],
            "ascendancy": [
                "결정화된 성구함(Crystalline Phylactery)을 찍어라. 기본 주얼 소켓을 받고 그 주얼 효과가 100% 오른다.",
                "강령술 도관(Necromantic Conduit)을 찍어라. 피해의 30%가 카오스 피해로 추가된다.",
            ],
            "gear": [
                "고ES 베이스 + 저항 캡 + 카오스 저항. 마법봉·집중구에 카오스 주문 레벨.",
                "저생명 셋업: 앗지리의 멸시(황금 관), 테크로드의 시선, 최후의 일격.",
                "주얼: ES·지속 피해·시전 속도.",
            ],
            "notes": [
                "DEADRABB1T는 '풀 생명 + 빠른 시전/ES 재충전' 버전을 먼저 권하고, 저생명은 그다음 단계로 둔다.",
            ],
            "source": "deadrabbit, mgn_witch, aoeah_witch",
            "confidence": "가이드 검증",
        },
    },
}

# ---------------------------------------------------------------------------
# 7) 방혈 블러드 메이지 — Witch
# ---------------------------------------------------------------------------
EXSANG = {
    "id": "exsang_bloodmage",
    "name": "🩸 방혈 블러드 메이지",
    "short": "방혈 블러드 메이지",
    "ascendancy": "블러드 메이지 (Blood Mage)",
    "tagline": "생명력을 태우는 물리 주문 · 보스 특화",
    "focus": "방혈로 부패혈 → 뼈 폭풍·영원한 비명으로 상환",
    "weapon": "지팡이(비명을 잡는 그물) 또는 마법봉 + 집중구",
    "stages": {
        "act1": {
            "level": "Lv 1~15",
            "headline": "뼈 창살로 묶고 뼈 폭풍으로 때린다 — 승천 전에는 생명력 소모가 없다",
            "skills": [
                _skill("전염 (Contagion)", "무리 정리", ["범위 확대 I (Magnified Area I)"],
                       "전염을 걸고 발굴로 마무리해 확산시키는 초반 2버튼."),
                _skill("발굴 (Unearth)", "마무리·확산", ["북극성 I (Zenith I)", "빠른 시전 I (Rapid Casting I)"]),
                _skill("뼈 창살 (Bone Cage)", "묶기·생존",
                       ["연속 주문 (Spell Cascade)", "포악함 I (Brutality I)"],
                       "레벨 6. 근접한 적을 묶고(고정) 때린다. 이 빌드의 주 생존기."),
                _skill("굶주린 무리 (Ravenous Swarm)", "정신력 젬", ["부식 (Corrosion)"],
                       "레벨 10, 정신력 30. 방어구 파괴와 임페일 회수."),
                _skill("뼈 폭풍 (Bonestorm)", "보스 주력",
                       ["급성장 I (Burgeon I)", "효율 I (Efficiency I)"],
                       "레벨 14. 채널 후 방출. 효율 I로 비용을 30% 낮춘다."),
            ],
            "spirit": ["굶주린 무리 — 정신력 30부터. 혼자 따라다니며 방어구를 부순다."],
            "combo": [
                "무리: 전염 → 발굴로 마무리(확산) → 뼈 창살로 붙은 적 처리.",
                "보스: 뼈 창살로 고정 → 뼈 폭풍 채널·방출.",
                "승천 전에는 주문이 마나만 쓴다. 마나 물약을 넉넉히 챙긴다.",
            ],
            "passives": [
                "먼저 물리 주문 피해 노드부터 찍어라. 목표 노드: 순수한 파괴*(Raw Destruction) → 들쭉날쭉한 파편*(Jagged Shards).",
                "15레벨까지 숙련된 징표*(Practiced Signs)와 강력한 주문*(Potent Incantation)을 찍어라.",
            ],
            "ascendancy": ["아직 전직 전이다. 액트 2 첫 시련을 깨고 블러드 메이지로 전직해라. 혈액술(Sanguimancy) 스킬은 포인트 없이 자동으로 받는다."],
            "gear": [
                "무기: 드루이드 지팡이 또는 물리 주문 마법봉. 주문 물리 피해·주문 스킬 레벨.",
                "생명력·저항. ES는 후반에.",
            ],
            "notes": ["방혈이 약해도 뼈 창살·뼈 폭풍으로 캠페인을 끝낼 수 있게 짜인 루트다."],
            "source": "raiddex_bonestorm, pobarchive, aoeah_witch",
            "confidence": "가이드 검증",
        },
        "act2": {
            "level": "Lv 15~25",
            "headline": "첫 시련 — 피 가시로 방혈. 활력 착취는 두 번째 승천",
            "skills": [
                _skill("방혈 (Exsanguinate)", "주력 클리어",
                       ["연쇄 I (Chain I)", "포악함 I (Brutality I)"],
                       "피 가시가 부여. 생명력 5% 소모, 3대상 연쇄 2회, 연쇄마다 20% 증폭. 부패혈을 남긴다."),
                _skill("뼈 창살 (Bone Cage)", "묶기", ["연속 주문 (Spell Cascade)", "포악함 I (Brutality I)"]),
                _skill("뼈 폭풍 (Bonestorm)", "보스 주력", ["급성장 I (Burgeon I)", "효율 I (Efficiency I)"]),
                _skill("굶주린 무리 (Ravenous Swarm)", "정신력 젬", ["부식 (Corrosion)"]),
                _skill("신성 모독 (Blasphemy) + 취약성 (Vulnerability)", "저주", [],
                       "정신력이 93쯤 모이면 켠다. 적 방어구를 무시하는 명중을 만든다."),
            ],
            "spirit": [
                "굶주린 무리 유지. 정신력 93 전후가 되면 신성 모독(취약성)을 추가.",
            ],
            "combo": [
                "무리: 방혈을 무리 한가운데 → 생명력 잔류물을 밟으며 이동.",
                "보스: 방혈로 부패혈 → 다른 명중(뼈 폭풍)으로 상환. 상환될 때 생명력 손실이 2배가 된다.",
                "생명력이 절반 아래면 잠시 멈추고 잔류물을 줍는다.",
            ],
            "passives": [
                "피의 제물(Sacrificial Blood)을 찍어라. 생명력을 쓰는 주문 피해가 40% 오른다.",
                "극심한 고통*(Excruciation)과 골화*(Ossification)를 찍어라. 고정된 적에게 더 강해진다.",
            ],
            "ascendancy": [
                "첫 시련 뒤 피 가시(Blood Barbs)를 찍어라. 방혈 스킬을 받는다.",
                "두 번째 시련 뒤 활력 착취(Vitality Siphon)를 찍어라. 주문 피해의 20%를 생명력으로 흡수해서 이때부터 안정된다.",
            ],
            "gear": [
                "모든 물리 주문 스킬 레벨이 가장 큰 업그레이드.",
                "생명력·저항·ES. 생명력 흡수·재생이 붙으면 편하다.",
            ],
            "notes": ["부패혈은 출혈이 아니다 — 출혈 노드는 방혈에 도움이 되지 않는다."],
            "source": "raiddex_bonestorm, pobarchive, mgn_witch",
            "confidence": "가이드 검증",
        },
        "act3_4": {
            "level": "Lv 25~45",
            "headline": "덤불 매복(33) → 비명을 잡는 그물(49): 고정 → 영원한 비명 순환 완성",
            "skills": [
                _skill("방혈 (Exsanguinate)", "주력 클리어",
                       ["포악함 II (Brutality II)", "북극성 II (Zenith II)",
                        "물리 숙련 (Physical Mastery)", "도미누스의 장악 (Dominus' Grasp)"],
                       "도미누스의 장악으로 연쇄가 4회가 되고 4번째 타격이 80% 더 강하다."),
                _skill("영원한 비명 (Eternal Screams)", "부패혈 상환",
                       ["포악함 II (Brutality II)", "북극성 I (Zenith I)",
                        "처형 I (Execute I)", "Bone Shrapnel"],
                       "비명을 잡는 그물의 '고정 시 발동' — 0.5초마다 타격해 부패혈을 갚는다."),
                _skill("뼈 창살 (Bone Cage)", "고정", ["연속 주문 (Spell Cascade)", "포악함 I (Brutality I)"]),
                _skill("뼈 폭풍 (Bonestorm)", "보스 딜",
                       ["급성장 II (Burgeon II)", "포악함 II (Brutality II)",
                        "신중한 시전 (Considered Casting)", "물리 숙련 (Physical Mastery)"]),
                _skill("굶주린 무리 (Ravenous Swarm)", "보조",
                       ["부식 (Corrosion)", "방어구 철거자 II (Armour Demolisher II)",
                        "물리 숙련 (Physical Mastery)"]),
            ],
            "spirit": [
                "신성 모독 + 취약성 — 영구 저주.",
                "굶주린 무리 유지(방어구 파괴).",
            ],
            "combo": [
                "무리: 방혈 → 뼈 창살로 고정 → 영원한 비명이 자동으로 부패혈을 갚는다.",
                "보스: 취약성 → 방혈 연사 → 뼈 폭풍 방출 → 고정 유지.",
                "고정이 끊기면 상환 루프가 멈춘다. 덤불 매복 장화로 이동하며 고정을 쌓아 둔다.",
            ],
            "passives": [
                "무덤의 손길*(Touch of the Grave), 묘지 관리자*(Crypt Keeper), 뼈 가시*(Bone Spike)를 찍어라. 치명타가 터지면 적이 고정된다.",
                "고정 지속시간, 고정 축적, 물리 주문 피해 노드를 찍어라.",
            ],
            "ascendancy": [
                "탐욕스러운 상처(Grasping Wounds)를 찍어라. 받는 피해의 25%를 4초에 나눠 받는다.",
                "선택으로 핏빛 물결(Sanguine Tides)을 찍고 피 저장고(Blood Reservoir)까지 올려라. 흡수한 피를 폭발로 쓴다.",
            ],
            "gear": [
                "덤불 매복 (Bushwhack, 33레벨 장화) — 이동하며 고정을 쌓는다(1카오스 수준).",
                "비명을 잡는 그물 (Screamcatcher, 49레벨 지팡이) — 주문 피해 83~97% 증폭, 모든 물리 주문 스킬 +3, 원소 피해 없음, 고정 축적 50%.",
                "물리 숙련·고정 관련 주얼.",
            ],
            "notes": ["핵심은 '부패혈 200%를 다른 명중으로 상환한다'는 규칙 — 방혈 혼자서는 부패혈을 못 갚는다."],
            "source": "pobarchive, raiddex_bonestorm, mgn_witch",
            "confidence": "가이드 검증",
        },
        "act5_6": {
            "level": "Lv 45~90",
            "headline": "진홍색 힘 + ES/생명력 이중 방어, 생명력 관리가 곧 딜",
            "skills": [
                _skill("방혈 (Exsanguinate)", "주력",
                       ["포악함 II (Brutality II)", "북극성 II (Zenith II)", "물리 숙련 (Physical Mastery)",
                        "도미누스의 장악 (Dominus' Grasp)", "빠른 시전 II (Rapid Casting II)"]),
                _skill("뼈 폭풍 (Bonestorm)", "보스 딜",
                       ["급성장 II (Burgeon II)", "포악함 II (Brutality II)", "효율 II (Efficiency II)",
                        "물리 숙련 (Physical Mastery)"]),
                _skill("영원한 비명 (Eternal Screams)", "상환",
                       ["포악함 II (Brutality II)", "북극성 I (Zenith I)", "처형 I (Execute I)"]),
                _skill("뼈 창살 (Bone Cage)", "고정·생존", ["연속 주문 (Spell Cascade)", "포악함 I (Brutality I)"]),
                _skill("신성 모독 (Blasphemy) + 취약성 (Vulnerability)", "저주", ["고조된 저주 (Heightened Curse)"]),
            ],
            "spirit": [
                "신성 모독(취약성) + 굶주린 무리.",
                "정신력이 남으면 뼈 공물을 추가해 소환수가 아니라 자신을 지킨다(제물 계열).",
            ],
            "combo": [
                "맵: 방혈 연사 → 생명력 잔류물 회수 → 뼈 창살로 붙은 적 고정.",
                "보스: 취약성 → 방혈로 부패혈 최대(적 생명력 절반) → 뼈 폭풍·영원한 비명으로 상환.",
                "생명력이 절반 아래로 내려가면 잠시 멈추고 잔류물을 줍는다.",
            ],
            "passives": [
                "물질보다 정신*(Mind over Matter)을 찍어라. 피해를 생명력보다 마나에서 먼저 받게 된다.",
                "뼈까지 베기*(Cut to the Bone), 뼈 갑옷*(Bone Armour), 에너지 보호막과 생명력 노드를 찍어라.",
                "치명타 빌드로 갈 거면 살점 가르기 옵션과 같이 챙겨라.",
            ],
            "ascendancy": [
                "진홍색 힘(Crimson Power)을 찍어라. 갑옷 에너지 보호막만큼 최대 생명력이 오른다.",
                "치명타 셋업을 했으면 살점 가르기(Sunder the Flesh)를 찍어라. 주문 치명타 확률 기본값이 15%가 된다.",
            ],
            "gear": [
                "갑옷 ES가 곧 생명력(진홍색 힘) — 고ES 갑옷.",
                "모든 물리 주문 스킬 레벨, 주문 물리 피해, 시전 속도.",
                "생명력 흡수·재생, 저항 캡.",
            ],
            "notes": [
                "LangKatLegenda는 12월 12일 붉은 맵까지 이 셋업으로 갔고, 방혈이 약할 때는 뼈 창살·뼈 폭풍으로 마무리하는 플랜을 유지했다.",
            ],
            "source": "pobarchive, mgn_witch, aoeah_witch",
            "confidence": "가이드 검증(1.0 초기)",
        },
    },
}

for _b in (ARCTIC, BLEED, KNIGHT, CHARGED):
    _b["class"] = "duelist"
for _b in (MINION, EDLICH, EXSANG):
    _b["class"] = "witch"

from .sorceress import SORCERESS_BUILDS

for _b in SORCERESS_BUILDS:
    _b["class"] = "sorceress"

from .builds_extra import EXTRA_BUILDS, SOURCES_EXTRA

SOURCES.update(SOURCES_EXTRA)

BUILDS = ([ARCTIC, BLEED, KNIGHT, CHARGED, MINION, EDLICH, EXSANG]
          + SORCERESS_BUILDS + EXTRA_BUILDS)

BUILD_BY_ID = {b["id"]: b for b in BUILDS}

BUILD_IDS = [b["id"] for b in BUILDS]

BUILDS_BY_CLASS = {cid: [b for b in BUILDS if b["class"] == cid] for cid in CLASS_IDS}


def get_build(build_id):
    return BUILD_BY_ID.get(build_id, BUILDS[0])


def build_class(build_id):
    """빌드가 속한 직업 키. 알 수 없으면 첫 직업."""
    return BUILD_BY_ID.get(build_id, BUILDS[0]).get("class", CLASS_IDS[0])


def builds_for_class(class_id):
    return BUILDS_BY_CLASS.get(class_id, BUILDS_BY_CLASS[CLASS_IDS[0]])


def class_label(class_id):
    for key, label, _en in CLASSES:
        if key == class_id:
            return label
    return CLASSES[0][1]


def class_name(class_id):
    for key, _label, en in CLASSES:
        if key == class_id:
            return en
    return CLASSES[0][2]


def class_icon(class_id):
    """'⚔️ 듀얼리스트' 에서 아이콘만."""
    return class_label(class_id).split(" ")[0]


def class_labels(class_id):
    return CLASS_LABELS.get(class_id, CLASS_LABELS[CLASS_IDS[0]])


def get_stage(build_id, stage_key):
    build = get_build(build_id)
    return build["stages"].get(stage_key, build["stages"][STAGE_KEYS[0]])


def stage_label(stage_key):
    for key, label, _ in STAGES:
        if key == stage_key:
            return label
    return STAGES[0][1]


def stage_range(stage_key):
    for key, _, rng in STAGES:
        if key == stage_key:
            return rng
    return STAGES[0][2]


# 아스센던시 순서(가이드별 권장) — 화면 '승천 순서' 요약에 사용
ASCENDANCY_ORDER = {
    "charged_slash": [
        "투기장의 피 (Blood of the Arena) — 액트 2 첫 시련",
        "다재다능한 대가 (Manifold Master) — 3번째 무기 세트 + 무기 숙련",
        "전투의 전통 (Traditions of Combat) → 카루이/바알 유물",
        "방어 방식 (Defensive Styles)",
    ],
    "minion_infernalist": [
        "충성스러운 지옥사냥개 (Loyal Hellhound) — 사냥개 명령",
        "크타쉬의 봉신 (Vassal of K'Tash) — 악마 신관",
        "지옥불 계약 (Infernal Covenant) → 크타쉬의 계약",
        "충성스러운 무리 (Loyal Pack) — 사냥개 3마리",
    ],
    "ed_contagion_lich": [
        "영혼 없는 형상 (Soulless Form)",
        "영원한 생 (Eternal Life)",
        "멸망의 속삭임 (Whispers of Doom)",
        "섬뜩한 강화 (Eldritch Empowerment)",
        "결정화된 성구함 (Crystalline Phylactery)",
    ],
    "exsang_bloodmage": [
        "혈액술 (Sanguimancy) — 0포인트 자동",
        "피 가시 (Blood Barbs) — 방혈",
        "활력 착취 (Vitality Siphon)",
        "탐욕스러운 상처 (Grasping Wounds)",
        "진홍색 힘 (Crimson Power)",
    ],
    "arctic_cyclone": [
        "다재다능한 대가 (Manifold Master) + 무기 숙련: 결의",
        "성장기(Formative Years)에서 빈민가의 교활함(Slumborn Cunning)을 고르고, 사구의 모래(Sand of the Dunes)까지 찍어라.",
        "마라케스의 유물 (Maraketh Artefacts)",
        "전투의 전통 (Traditions of Combat) → 카루이 유물",
        "방어 방식 (Defensive Styles)",
    ],
    "bleed_cyclone": [
        "다재다능한 대가 (Manifold Master) + 무기 숙련: 파탄",
        "성장기 → 구덩이 투사 (Pit Fighter) → 투기장의 피 (Blood of the Arena)",
        "전투의 전통 → 바알 유물 (Vaal Artifacts)",
        "방어 방식 → 가중 (Aggravate)",
        "엔드게임 3번째 승천: 풍요 (Abundance) — 흡수 오버플로",
    ],
    "ice_nova_chronomancer": [
        "모래시계* (Quicksand Hourglass) — 범위·스킬 속도",
        "때때로* (Now and Again) — 아이스 노바 메아리·반복",
        "위상 형태* (Phased Form) — 받는 피해 분산",
        "시간 균열* (Temporal Rift) 관련 노드로 마무리",
    ],
    "ember_firestorm_stormweaver": [
        "폭풍 소환자* (Tempest Caller) — 원소 폭풍",
        "겹치는 돌풍* (Multiplying Squalls) — 원소 스킬 상한 증가",
        "굴절된 주입* (Refracted Infusion) — 세 원소 주입 활용",
        "폭풍의 회상* (Storm's Recollection) — 마나 스태킹 전환",
    ],
    "spark_comet_stormweaver": [
        "일정한 돌풍* (Constant Gale)",
        "폭풍의 회상* (Storm's Recollection)",
        "두 번 타격* (Strike Twice)",
        "폭풍의 형성자* (Shaper of Storms)",
    ],
    "djinn_varashta": [
        "켈라리의 바랴* (Barya of Kelari) + 켈라리의 기만* (Kelari's Deception)",
        "루잔의 바랴* (Barya of Ruzhan) + 루잔의 도박* (Ruzhan's Gambit)",
        "네 번째 가르침* (The Fourth Teaching)",
        "신성한 의식* (Sacred Rituals)",
    ],
    "knight_squire": [
        "존경받는 스승 (Esteemed Mentor) — 종자 소환",
        "깃발의 군주(Bannerlord)를 찍고 바알의 깃발 군주(Bannerlord of the Vaal)까지 올려라.",
        "정의로운 보루 (Righteous Bastion)",
        "명예결속 (Honourbound) → 서약자 (Oathsworn)",
        "십자군 이끌기 (Lead the Crusade) → 영광스러운 입장 (Glorious Entrance)",
    ],
}

for _b in EXTRA_BUILDS:
    ASCENDANCY_ORDER[_b["id"]] = _b["asc_order"]

# 화면 하단 범례
NAME_LEGEND = "한글명은 poe2db 한국어판 기준. *표시는 한글명 미확인(괄호 영문명이 정확한 이름)."
