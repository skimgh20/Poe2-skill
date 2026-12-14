# -*- coding: utf-8 -*-
"""PoE2 1.0 'Conquerors of Wraeclast' 듀얼리스트 빌드/액트 데이터.

모든 데이터는 2026-12-11 출시된 1.0.0 기준 가이드에서 확인한 내용이며,
각 항목의 ``source`` 와 ``confidence`` 에 근거를 남겼다.

이름 표기 규칙
--------------
* ``한글 (English)``  : 한글명을 poe2db 한국어판(kr)에서 확인한 경우
* ``한글* (English)`` : 한글명을 확인하지 못한 경우. 괄호 안 영문명이 정확한 이름.
"""

PATCH = "1.0.0 (Conquerors of Wraeclast, 2026-12-11 출시)"
PATCH_CHECKED = "2026-12-14"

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
                       "세 번째 스킬 젬을 받으면 피 묻은 칼날 대신 이것으로 준비 태세를 만든다."),
                _skill("피 묻은 칼날 (Bloodied Blade)", "초반 보조",
                       ["격노 I (Rage I)", "빠른 공격 I (Rapid Attacks I)"],
                       "아주 초반 격노 수급용. 모래 휩쓸기가 나오면 교체."),
                _skill("위협 (Intimidate)", "보스 오프너",
                       ["불굴 (Tireless)"],
                       "레벨 7 해금. 다음 공격 2회를 강화한다."),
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
                "Guts and Glory → Armed to the Teeth: 공격/근접 피해부터.",
                "Colossal Weapon: 충전 베기 회전의 범위 확보.",
                "Overwhelm: 양손 검 피해 25% 증폭 계열 노드.",
                "힘:민첩은 1:1 유지 (검 요구치가 힘·민첩 동일). 지능은 기본 7에서 투자하지 않음.",
            ],
            "ascendancy": [
                "아직 없음 — 액트 2 '세케마스의 시련'에서 전직과 2포인트를 얻는다.",
            ],
            "gear": [
                "액트 1은 드랍되는 양손 검 중 물리 피해가 가장 높은 것.",
                "Vampiric Longsword(흡혈 긴 검)가 나오면 생명력 흡수 내재 옵션으로 생존이 편해진다.",
                "방어구는 방어도+회피 하이브리드, 장화에는 이동 속도.",
            ],
            "notes": [
                "이 액트 구간은 Game8의 액트 1~2 스킬 표를 그대로 따른다.",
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
                       "젬 등급 7 = 22레벨 해금. 집중 유지로 이동하며 회전."),
                _skill("칼날 도관 (Blade Conduit)", "번개 주입",
                       ["증폭* (Amplification)", "빠른 공격 I (Rapid Attacks I)"],
                       "감전 지대를 만들고 회오리바람이 그 원소를 띠게 한다."),
                _skill("모래 휩쓸기 (Sand Scour)", "태세 진입",
                       ["범위 확대 I (Magnified Area I)", "충돌 충격파 (Impact Shockwave)"]),
                _skill("충전 베기 (Charged Slash)", "보스 보조",
                       ["원소 병기 I (Elemental Armament I)", "격노 I (Rage I)"]),
                _skill("위협 (Intimidate)", "보스 오프너",
                       ["지옥불 강화* (Infernal Empowerment)", "불굴 (Tireless)"]),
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
                "Perpetual Motion: 이동 중 피해/마나 효율 — 회오리바람 전환의 핵심.",
                "Stance Breaker, Overwhelm, Colossal Weapon 유지.",
                "양손 검 피해·공격 속도 노드를 우선.",
            ],
            "ascendancy": [
                "세케마스의 시련 → 다재다능한 대가 (Manifold Master)",
                "무기 숙련: 결의 (Weapon Mastery: Determination) — 1번 무기 세트.",
            ],
            "gear": [
                "1번 무기 세트: 물리 위주 양손 검 (모래 휩쓸기/충전 베기용).",
                "2번 무기 세트: 번개 피해 위주 양손 검 (번개 회오리바람용).",
                "반지: Iron Ring으로 초반 피해 보정 + 아이템 희귀도.",
                "목걸이: Azure Amulet(마나 재생) — 회오리바람 마나 소모가 크다.",
            ],
            "notes": [
                "액트 2 후반부터 회오리바람이 주력이 되지만, 셋업이 없으면 약하다. 충전 베기를 계속 써도 된다.",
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
                "Emboldened Avatar: 동결 축적 강화 → 보스에서 격분 충전 안정화.",
                "Bloodthirsty: 회오리바람 흡수로 피해/생존 보정.",
                "마라케스의 유물(Maraketh Artefacts)과 모래 원반 연계를 위해 모래/냉기 노드.",
            ],
            "ascendancy": [
                "성장기 (Formative Years) → 빈민가의 교활함 (Slumborn Cunning) → 사구의 모래 (Sand of the Dunes)",
                "마라케스의 유물 (Maraketh Artefacts) — 모래 원반이 바람 칼날을 남기고 냉기 피해가 점화에도 기여.",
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
                "치명타 확률·피해 노드 (동결과 함께 격분 충전 안정화).",
                "최대 생명력, 방어도/회피, 원소 저항.",
                "냉기 피해 및 원소 피해 증폭 노드.",
            ],
            "ascendancy": [
                "전투의 전통 (Traditions of Combat) — 카루이 유물(생명력 +200) 또는 바알 유물.",
                "방어 방식 (Defensive Styles) — 절제/풍요/유인과 반격 중 생존에 맞는 것.",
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
                "Guts and Glory → Armed to the Teeth.",
                "양손 무기 피해 25% 증가, 기절 축적 15% 노드.",
                "힘:민첩 1:1. 지능은 기본값 유지.",
            ],
            "ascendancy": ["아직 없음 — 액트 2 시련에서 해금."],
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
                "격노 명중(Rage on Hit) 노드 — 피 묻은 칼날의 격노 I을 다른 보조로 바꿀 수 있다.",
                "양손 피해, 출혈 강도, 출혈 대상에게 주는 피해.",
            ],
            "ascendancy": [
                "다재다능한 대가 (Manifold Master) — 3번째 무기 세트 + 세트마다 무기 숙련 1개.",
                "성장기 (Formative Years) → 구덩이 투사 (Pit Fighter) → 투기장의 피 (Blood of the Arena).",
                "투기장의 피: 물리 피해의 20%가 혈액상실을 유발, 혈액상실 소모/처치 시 생명력 흡수.",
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
                       ["불굴 (Tireless)", "두 번째 바람 I* (Second Wind I)"]),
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
                "Overwhelm, Stance Breaker, Ripping Blade → 양손 피해.",
                "Curved Weapon, Light on your Feet, Battle Trance, Heavy Drinker.",
                "액트 4쯤 Blood Magic(생명력 소모)으로 마나 문제 해결.",
            ],
            "ascendancy": [
                "전투의 전통 (Traditions of Combat) → 바알 유물 (Vaal Artifacts): 출혈 10% 확률 가중, 무기 요구치 30% 감소.",
                "방어 방식 (Defensive Styles) → 가중*(Aggravate).",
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
                "Giant's Blood — 양손 검 2자루 쌍수(힘 요구치 3배, 다재다능한 대가 -20%).",
                "출혈 강도, 출혈 대상 피해, 방어구/생명력.",
                "격노 최대치 +2/+8 (중앙 노드).",
            ],
            "ascendancy": [
                "3번째 승천(엔드게임 시련): 풍요 (Abundance) — 생명력 흡수가 최대 생명력을 초과.",
                "무기 숙련: 2번 세트는 파탄(Ruin) 대신 결의/신념 조합.",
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
                _skill("위협 (Intimidate)", "보스 오프너", ["불굴 (Tireless)"]),
            ],
            "spirit": ["재의 전령 (Herald of Ash) — 정신력 30 확보 후."],
            "combo": [
                "일반 몹: 피 묻은 칼날 유지 → 충전 베기 회전. 두 버튼이면 충분.",
                "보스: 위협 → 피 묻은 칼날 → 충전 베기.",
                "액트 1 후반: 대지 분리 균열 위에 칼날 내리꽂기.",
            ],
            "passives": [
                "Guts and Glory, Armed to the Teeth, 양손/한손 검 피해.",
                "이 구간은 나이트/무기의 달인 공통 루트라 전직 선택 전에도 같다.",
            ],
            "ascendancy": ["아직 없음 — 액트 2 세케마스의 시련에서 선택."],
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
                "검 피해·공격 속도.",
                "반려수 피해(Companion Damage) 소형 노드가 종자에 직접 붙는다.",
            ],
            "ascendancy": [
                "존경받는 스승 (Esteemed Mentor) — 종자 소환.",
                "교전 훈련 (Engagement Training) — 종자 명령 스킬(신속한 위치 변경).",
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
                _skill("위협 (Intimidate)", "보조", ["불굴 (Tireless)"]),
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
                "막기 확률, 방어도/회피, 최대 생명력.",
                "깃발 범위·지속시간 노드.",
                "검 피해와 공격 속도.",
            ],
            "ascendancy": [
                "깃발의 군주 (Bannerlord) → 바알의 깃발 군주 (Bannerlord of the Vaal)",
                "정의로운 보루 (Righteous Bastion) — 막은 피해의 25%를 4초 가호로.",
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
                "힘 스택 노드 + 반려수 피해.",
                "막기·방어도·생명력.",
                "소환수 생존(종자 생명력) 노드.",
            ],
            "ascendancy": [
                "명예결속 (Honourbound) → 서약자 (Oathsworn) — 기백으로 파도.",
                "십자군 이끌기 (Lead the Crusade) — 정의의 성전/신념의 성전 선택.",
                "영광스러운 입장 (Glorious Entrance) — 해방자의 전차(영광 100).",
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

BUILDS = [ARCTIC, BLEED, KNIGHT]

BUILD_BY_ID = {b["id"]: b for b in BUILDS}

BUILD_IDS = [b["id"] for b in BUILDS]


def get_build(build_id):
    return BUILD_BY_ID.get(build_id, BUILDS[0])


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
    "arctic_cyclone": [
        "다재다능한 대가 (Manifold Master) + 무기 숙련: 결의",
        "성장기 (Formative Years) → 빈민가의 교활함 (Slumborn Cunning) → 사구의 모래 (Sand of the Dunes)",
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
    "knight_squire": [
        "존경받는 스승 (Esteemed Mentor) — 종자 소환",
        "깃발의 군주 (Bannerlord) → 바알의 깃발 군주 (Bannerlord of the Vaal)",
        "정의로운 보루 (Righteous Bastion)",
        "명예결속 (Honourbound) → 서약자 (Oathsworn)",
        "십자군 이끌기 (Lead the Crusade) → 영광스러운 입장 (Glorious Entrance)",
    ],
}

# 화면 하단 범례
NAME_LEGEND = "한글명은 poe2db 한국어판 기준. *표시는 한글명 미확인(괄호 영문명이 정확한 이름)."
