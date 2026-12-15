# -*- coding: utf-8 -*-
"""소서리스 3빌드 데이터.

2026-12-14 기준 1.0 출시 직후 공개 가이드에서 확인한 운용을
앱의 액트 4구간 형식으로 정리했다. 한글명이 확인되지 않은 스킬은
기존 표기 규칙대로 ``한글* (English)`` 로 적는다.
"""


def _skill(name, role, supports, note=""):
    return {"name": name, "role": role, "supports": list(supports), "note": note}


def _stage(level, headline, skills, spirit, combo, passives, ascendancy,
           gear, notes, source):
    return {
        "level": level,
        "headline": headline,
        "skills": skills,
        "spirit": spirit,
        "combo": combo,
        "passives": passives,
        "ascendancy": ascendancy,
        "gear": gear,
        "notes": notes,
        "source": source,
        "confidence": "가이드 검증(1.0 초기)",
    }


ICE_NOVA_CHRONO = {
    "id": "ice_nova_chronomancer",
    "name": "❄️ 아이스 노바 크로노맨서",
    "short": "아이스 노바",
    "ascendancy": "크로노맨서 (Chronomancer)",
    "tagline": "아이스 노바·스냅 빙결 폭발 · 캠페인 강추",
    "focus": "빙결 → 스냅 폭발 → 서리 벽 보스전",
    "weapon": "지팡이(주문 피해·냉기/모든 주문 레벨)",
    "stages": {
        "act1": _stage(
            "Lv 1~15",
            "6레벨부터 아이스 노바 + 스냅으로 무리를 얼리고 터뜨린다",
            [
                _skill("얼음 신성* (Ice Nova)", "주력 딜",
                       ["촉발 (Unleash)", "범위 확대 I (Magnified Area I)"],
                       "적 무리 한가운데서 시전해 빙결을 쌓는다."),
                _skill("스냅* (Snap)", "빙결 폭발", ["북극성 I (Zenith I)"],
                       "1.0에서 재사용 대기시간이 사라졌다. 얼린 적에게 바로 쓴다."),
                _skill("서리 폭탄 (Frost Bomb)", "노출·보스", ["강력한 노출* (Potent Exposure)"],
                       "보스에게 먼저 던져 냉기 저항을 깎는다."),
                _skill("동결의 표식* (Freezing Mark)", "보스 보조", [],
                       "단일 대상 빙결을 돕는다."),
            ],
            ["정신력을 확보하면 서리 갑옷* (Arctic Armour)부터 켠다."],
            [
                "무리: 무리 안으로 들어가 아이스 노바 → 얼면 스냅.",
                "보스: 서리 폭탄 → 동결의 표식 → 아이스 노바와 스냅 반복.",
            ],
            [
                "먼저 주문 피해 노드부터 찍어라. 목표 노드: 순수한 힘*(Raw Power) → 원소의 힘*(Elemental Force).",
                "냉기 피해와 동결 축적 노드를 먼저 찍어라.",
                "능력치는 지능 요구치만 맞추고 남는 포인트는 생명력과 에너지 보호막에 써라.",
            ],
            ["아직 전직 전이다. 액트 2 세케마스의 시련을 깨고 크로노맨서로 전직해라."],
            [
                "지팡이: 주문 피해 증폭, 냉기/모든 주문 스킬 레벨, 추가 냉기 피해 순서.",
                "장화 이동 속도, 방어구는 생명력·저항·에너지 보호막.",
            ],
            ["스냅의 재사용 대기시간 제거가 이 빌드의 핵심이다."],
            "mgn_sorceress, fubgun_sorc",
        ),
        "act2": _stage(
            "Lv 15~25",
            "첫 승천으로 시전 속도를 올리고, 보스전은 폭풍의 구체 + 잿불 연사로 보탠다",
            [
                _skill("얼음 신성* (Ice Nova)", "주력 딜",
                       ["촉발 (Unleash)", "범위 확대 I (Magnified Area I)"]),
                _skill("스냅* (Snap)", "빙결 폭발", ["북극성 I (Zenith I)"]),
                _skill("폭풍의 구체* (Orb of Storms)", "번개 주입·보스",
                       ["과잉 I (Overabundance I)", "촉발 (Unleash)"],
                       "잿불 연사에 번개 주입을 공급한다."),
                _skill("잿불 연사* (Ember Fusillade)", "보스 보조",
                       ["통제된 파괴* (Controlled Destruction)"],
                       "폭풍의 구체 안에서 시전한다."),
                _skill("서리 폭탄 (Frost Bomb)", "노출", ["강력한 노출* (Potent Exposure)"]),
            ],
            ["서리 갑옷* (Arctic Armour) 유지. 정신력이 남으면 저주 오라를 검토한다."],
            [
                "무리: 아이스 노바 → 스냅 반복.",
                "보스: 서리 폭탄 → 폭풍의 구체 → 잿불 연사, 얼면 스냅.",
            ],
            [
                "소용돌이*(Roil)와 끝없는 눈보라*(Endless Blizzard)를 찍어라. 냉기 피해와 동결이 강해진다.",
                "노출 효과와 시전 속도 노드도 찍어라.",
                "에너지 보호막 노드를 조금씩 챙기기 시작해라.",
            ],
            [
                "모래시계*(Quicksand Hourglass)를 먼저 찍어라. 범위와 스킬 속도를 번갈아 강화한다.",
            ],
            [
                "지팡이 주문 피해와 냉기/모든 주문 레벨을 계속 노린다.",
                "목걸이 주문 스킬 레벨, 장화 이동 속도, 저항 75% 목표.",
            ],
            ["잿불 연사는 번개 주입이 없으면 약하므로 폭풍의 구체와 함께 쓴다."],
            "mgn_sorceress, fubgun_sorc",
        ),
        "act3_4": _stage(
            "Lv 25~45",
            "31레벨 서리 벽 합류 — 보스에게 벽을 세우고 스냅으로 한 번에 터뜨린다",
            [
                _skill("얼음 신성* (Ice Nova)", "주력 딜",
                       ["촉발 (Unleash)", "북극성 II (Zenith II)"]),
                _skill("스냅* (Snap)", "빙결·서리 벽 폭발", ["북극성 I (Zenith I)"]),
                _skill("서리 벽* (Frost Wall)", "보스 딜",
                       ["두 번째 바람 I* (Second Wind I)"],
                       "31레벨부터. 보스 발밑에 세우고 스냅으로 폭발시킨다."),
                _skill("서리 폭탄 (Frost Bomb)", "노출",
                       ["강력한 노출* (Potent Exposure)", "짧은 도화선 I* (Short Fuse I)"]),
                _skill("원소 약화 (Elemental Weakness)", "저주", ["효율 I (Efficiency I)"]),
            ],
            ["신성모독 (Blasphemy) + 원소 약화, 또는 서리 갑옷* (Arctic Armour) 중 정신력에 맞는 쪽."],
            [
                "무리: 아이스 노바 → 스냅.",
                "보스: 서리 폭탄·원소 약화 → 서리 벽 → 스냅 → 아이스 노바 반복.",
            ],
            [
                "빙하화*(Glaciation)와 기후 변화*(Climate Change)를 찍어라. 동결과 냉기 피해가 강해진다.",
                "피할 수 없는 냉기*(Inescapable Cold)와 노출 관련 노드도 찍어라.",
                "액트 3부터는 에너지 보호막이 붙은 장비를 늘려라.",
            ],
            [
                "모래시계*(Quicksand Hourglass)는 그대로 유지해라.",
                "때때로*(Now and Again)를 찍어라. 아이스 노바가 메아리·반복될 확률이 생긴다.",
            ],
            [
                "지팡이: 주문 피해 증폭 > 추가 원소 피해 > 냉기/모든 주문 레벨 > 시전 속도.",
                "갑옷·투구·집중구 에너지 보호막, 저항과 이동 속도.",
            ],
            ["서리 벽은 1.0에서 1회 사용·재사용 대기시간 3초로 바뀌었다."],
            "mgn_sorceress, fubgun_sorc, frosty_sorceress",
        ),
        "act5_6": _stage(
            "Lv 45~90",
            "에너지 보호막을 키우고 빙결 노드를 완성해 맵으로 넘어간다",
            [
                _skill("얼음 신성* (Ice Nova)", "주력 딜",
                       ["촉발 (Unleash)", "북극성 II (Zenith II)"]),
                _skill("스냅* (Snap)", "빙결 폭발", ["북극성 I (Zenith I)"]),
                _skill("서리 벽* (Frost Wall)", "보스 딜",
                       ["두 번째 바람 I* (Second Wind I)"]),
                _skill("서리 폭탄 (Frost Bomb)", "노출",
                       ["강력한 노출* (Potent Exposure)", "짧은 도화선 I* (Short Fuse I)"]),
                _skill("시간 균열* (Temporal Rift)", "생존·위치 복구", [],
                       "위험할 때 마나와 위치를 되돌린다."),
            ],
            ["신성모독 (Blasphemy) + 원소 약화 유지. 정신력은 목걸이·갑옷에서 확보한다."],
            [
                "맵: 무리 속 아이스 노바 → 스냅, 위험하면 시간 균열.",
                "보스: 노출·저주 → 서리 벽 → 스냅 → 아이스 노바 반복.",
            ],
            [
                "폭풍의 대군주*(Archon of the Storm)와 냉기·동결 핵심 노드를 완성해라.",
                "에너지 보호막 최대치와 재충전 노드, 효율적인 시전*(Efficient Casting)을 찍어라.",
                "파멸의 속삭임*(Whispers of Doom)은 저주를 하나 더 걸 여유가 있을 때만 찍어라.",
            ],
            [
                "위상 형태*(Phased Form)를 찍어라. 받는 피해 일부가 늦춰져서 생존이 좋아진다.",
                "남은 포인트는 때때로*(Now and Again)나 시간 균열 관련 노드로 마무리해라.",
            ],
            [
                "지팡이: 냉기/모든 주문 레벨, 주문 피해 증폭, 추가 냉기 피해, 시전 속도.",
                "목걸이 모든 주문 레벨, 에너지 보호막 장비와 저항 75%.",
            ],
            ["엔드게임 수치는 출시 직후라 가이드마다 조금씩 다르다."],
            "mgn_sorceress, frosty_sorceress",
        ),
    },
}

EMBER_STORMWEAVER = {
    "id": "ember_firestorm_stormweaver",
    "name": "🔥 잿불·화염 폭풍 스톰위버",
    "short": "잿불 스톰위버",
    "ascendancy": "스톰위버 (Stormweaver)",
    "tagline": "잿불 연사로 사냥, 화염 폭풍으로 보스 처치",
    "focus": "폭풍의 구체 → 잿불 연사 → 화염 폭풍",
    "weapon": "지팡이(모든/화염 주문 레벨·주문 피해)",
    "stages": {
        "act1": _stage(
            "Lv 1~15",
            "번개 화살로 시작해 액트 1 끝에서 폭풍의 구체 + 잿불 연사를 맞춘다",
            [
                _skill("번개 화살* (Spark)", "초반 사냥",
                       ["촉발 (Unleash)", "통제된 파괴* (Controlled Destruction)"]),
                _skill("잿불 연사* (Ember Fusillade)", "주력 딜",
                       ["통제된 파괴* (Controlled Destruction)"],
                       "번개 주입을 받아야 제대로 강해진다."),
                _skill("폭풍의 구체* (Orb of Storms)", "번개 주입",
                       ["과잉 I (Overabundance I)", "촉발 (Unleash)"]),
                _skill("서리 폭탄 (Frost Bomb)", "노출·보스", []),
                _skill("화염 벽 (Flame Wall)", "격노의 유령 소환", []),
            ],
            ["격노의 유령 (Raging Spirits) — 화염 벽을 시전할 때 함께 소환된다."],
            [
                "무리: 폭풍의 구체를 깔고 그 안에서 잿불 연사.",
                "보스: 서리 폭탄 → 폭풍의 구체 → 잿불 연사 반복.",
            ],
            [
                "먼저 주문 피해 노드부터 찍어라. 목표 노드: 순수한 힘*(Raw Power) → 원소의 힘*(Elemental Force).",
                "화염 피해와 시전 속도 노드를 찍어라.",
                "능력치는 지능 요구치만 맞추고 생명력과 저항을 챙겨라.",
            ],
            ["아직 전직 전이다. 액트 2 세케마스의 시련을 깨고 스톰위버로 전직해라."],
            [
                "지팡이: 주문 피해, 모든/화염 주문 레벨, 추가 원소 피해.",
                "장화 이동 속도, 방어구는 생명력·저항 중심.",
            ],
            ["폭풍의 구체가 나오기 전에는 번개 화살과 아이스 노바가 더 편할 수 있다."],
            "mgn_sorceress, caliathlol",
        ),
        "act2": _stage(
            "Lv 15~25",
            "첫 승천 후 폭풍의 구체 안에서 잿불 연사로 캠페인을 밀어붙인다",
            [
                _skill("잿불 연사* (Ember Fusillade)", "주력 딜",
                       ["통제된 파괴* (Controlled Destruction)", "상승하는 폭풍* (Rising Tempest)"]),
                _skill("폭풍의 구체* (Orb of Storms)", "번개 주입",
                       ["과잉 I (Overabundance I)", "촉발 (Unleash)"]),
                _skill("살아있는 폭탄* (Living Bomb)", "화염 주입·보조",
                       ["상승하는 폭풍* (Rising Tempest)", "과잉 I (Overabundance I)"]),
                _skill("마나 폭풍* (Mana Tempest)", "폭딜 구간", ["효율 I (Efficiency I)"],
                       "잿불이 충전된 뒤 켜면 한 번에 터진다. 마나 소모 주의."),
                _skill("원소 약화 (Elemental Weakness)", "저주", []),
            ],
            ["격노의 유령 (Raging Spirits) 유지. 정신력이 남으면 원소 폭풍* (Elemental Storm) 보조."],
            [
                "무리: 폭풍의 구체 → 잿불 연사 → 마나 폭풍으로 마무리.",
                "보스: 원소 약화·서리 폭탄 → 폭풍의 구체 → 잿불 연사 → 마나 폭풍.",
            ],
            [
                "원소 피해, 화염 피해, 주입 관련 노드를 찍어라.",
                "마나 최대치와 마나 재생 노드를 조금씩 챙기기 시작해라.",
                "장비를 에너지 보호막 붙은 것으로 천천히 바꿔라.",
            ],
            ["폭풍 소환자*(Tempest Caller)를 먼저 찍어라. 원소 폭풍이 자동으로 나가서 초반 딜을 보탠다."],
            [
                "지팡이 주문 피해와 모든/화염 주문 레벨.",
                "목걸이 주문 레벨, 장화 이동 속도, 저항 75% 목표.",
            ],
            ["마나 폭풍 안에 오래 서 있으면 마나가 빠르게 마른다."],
            "mgn_sorceress, caliathlol",
        ),
        "act3_4": _stage(
            "Lv 25~45",
            "화염 폭풍이 합류해 보스전이 강해진다. 사냥은 계속 잿불 연사",
            [
                _skill("잿불 연사* (Ember Fusillade)", "사냥·주력",
                       ["통제된 파괴* (Controlled Destruction)", "상승하는 폭풍* (Rising Tempest)"]),
                _skill("화염 폭풍* (Firestorm)", "보스 딜",
                       ["촉발 (Unleash)", "상승하는 폭풍* (Rising Tempest)"],
                       "화염 주입을 소비할 때 크게 강해진다."),
                _skill("폭풍의 구체* (Orb of Storms)", "번개 주입",
                       ["과잉 I (Overabundance I)", "촉발 (Unleash)"]),
                _skill("살아있는 폭탄* (Living Bomb)", "화염 주입",
                       ["상승하는 폭풍* (Rising Tempest)", "과잉 I (Overabundance I)"]),
                _skill("서리 폭탄 (Frost Bomb)", "노출",
                       ["강력한 노출* (Potent Exposure)", "주문 연쇄* (Spell Cascade)"]),
            ],
            ["신성모독 (Blasphemy) + 원소 약화. 원소 폭풍* (Elemental Storm)도 함께 운용한다."],
            [
                "무리: 폭풍의 구체 → 잿불 연사.",
                "보스: 노출·저주 → 살아있는 폭탄 → 화염 폭풍 → 잿불 연사 반복.",
            ],
            [
                "화염·원소 피해, 노출 효과, 시전 속도 노드를 찍어라.",
                "마나 최대치, 마나 재생, 에너지 보호막 노드도 찍어라.",
                "주입을 안정적으로 얻게 해주는 노드를 먼저 찍어라.",
            ],
            [
                "폭풍 소환자*(Tempest Caller)는 그대로 유지해라.",
                "겹치는 돌풍*(Multiplying Squalls)을 찍어라. 원소 스킬 상한이 오른다.",
            ],
            [
                "지팡이: 모든/화염 주문 레벨, 주문 피해 증폭, 추가 원소 피해, 시전 속도.",
                "갑옷·투구·장화 에너지 보호막과 저항.",
            ],
            ["화염 폭풍은 세 번째 승천 포인트 전후부터 편해진다."],
            "mgn_sorceress, caliathlol",
        ),
        "act5_6": _stage(
            "Lv 45~90",
            "화염 폭풍 3개를 유지하고, 후반에는 마나 스태킹으로 넘어간다",
            [
                _skill("잿불 연사* (Ember Fusillade)", "사냥·주력",
                       ["통제된 파괴* (Controlled Destruction)", "상승하는 폭풍* (Rising Tempest)"]),
                _skill("화염 폭풍* (Firestorm)", "보스 딜",
                       ["촉발 (Unleash)", "상승하는 폭풍* (Rising Tempest)"]),
                _skill("폭풍의 구체* (Orb of Storms)", "번개 주입",
                       ["과잉 I (Overabundance I)", "촉발 (Unleash)"]),
                _skill("회복* (Convalescence)", "생존 버튼",
                       ["재사용 대기시간 회복 I (Cooldown Recovery I)"]),
                _skill("대마법사* (Archmage)", "후반 마나 스태킹", [],
                       "마나 장비를 갖춘 뒤 켠다."),
            ],
            ["신성모독 (Blasphemy) + 원소 약화, 원소 폭풍* (Elemental Storm) 유지."],
            [
                "맵: 잿불 연사 연속 시전, 큰 무리에는 살아있는 폭탄을 섞는다.",
                "보스: 서리 폭탄 → 화염 폭풍 → 잿불 연사 → 살아있는 폭탄 반복.",
            ],
            [
                "화염·원소 피해와 시전 속도 노드를 완성해라.",
                "마나 최대치, 마나 재생, 에너지 보호막 노드를 마무리해라.",
                "대마법사로 바꾸기 전에 마나가 버티는지 먼저 확인해라.",
            ],
            [
                "굴절된 주입*(Refracted Infusion)을 찍어라. 세 원소 주입을 모두 활용하게 된다.",
                "마나 스태킹으로 바꿀 때 폭풍의 회상*(Storm's Recollection)을 찍어라.",
            ],
            [
                "지팡이 또는 마법봉+집중구: 화염/모든 주문 레벨, 주문 피해, 시전 속도.",
                "반지·허리띠 마나, 에너지 보호막 장비와 저항 75%.",
                "언약* (The Covenant)은 후반 선택지이며 필수는 아니다.",
            ],
            ["젬 레벨이 딜의 큰 비중이라 무기·목걸이 주문 레벨을 계속 노린다."],
            "mgn_sorceress, caliathlol",
        ),
    },
}

DJINN_VARASHTA = {
    "id": "djinn_varashta",
    "name": "🪔 진 소환수 바라쉬타",
    "short": "진 소환수",
    "ascendancy": "바라쉬타의 제자* (Disciple of Varashta)",
    "tagline": "진 소환수가 때리고 본체는 단단하게 버티는 빌드",
    "focus": "켈라리·루잔 진 + 해골·격노의 유령",
    "weapon": "셉터(소환수 레벨·정신력) + 집중구",
    "stages": {
        "act1": _stage(
            "Lv 1~15",
            "직접 주문으로 버티다가 해골 방화범과 격노의 유령을 모은다",
            [
                _skill("화염탄* (Firebolt)", "초반 직접 딜", []),
                _skill("번개 화살* (Spark)", "초반 사냥", ["촉발 (Unleash)"]),
                _skill("해골 방화범 (Skeletal Arsonist)", "소환수 딜",
                       ["원소의 군단 (Elemental Army)"]),
                _skill("화염 벽 (Flame Wall)", "격노의 유령 소환", []),
                _skill("해골 전사 (Skeletal Warrior)", "전열", ["희생양 I (Sacrificial Lamb I)"],
                       "셉터가 부여하는 베이스를 쓰면 유지하기 쉽다."),
            ],
            ["격노의 유령 (Raging Spirits) — 안개의 왕 이후 화염 벽으로 소환한다."],
            [
                "무리: 화염 벽으로 격노의 유령을 부르고 해골 방화범이 정리하게 둔다.",
                "보스: 소환수를 앞에 세우고 본체는 거리 유지.",
            ],
            [
                "먼저 소환수 피해 노드부터 찍어라. 목표 노드: 거대한 추종*(Gigantic Following) → 대담한 지휘*(Emboldening Lead).",
                "소환수 생명력과 내 에너지 보호막 노드도 찍어라.",
                "능력치는 지능 요구치만 맞추고 생존 노드를 챙겨라.",
            ],
            ["아직 전직 전이다. 액트 2 세케마스의 시련을 깨고 바라쉬타의 제자로 전직해라."],
            [
                "셉터: 모든 소환수 스킬 레벨과 정신력.",
                "투구·목걸이 소환수 레벨, 방어구는 생명력·저항·에너지 보호막.",
            ],
            ["켈라리가 합류하는 액트 2부터 빌드가 본격적으로 켜진다."],
            "frosty_sorceress",
        ),
        "act2": _stage(
            "Lv 15~25",
            "첫 승천으로 켈라리가 합류해 진 소환수 빌드가 시작된다",
            [
                _skill("오염된 모래 켈라리* (Kelari, the Tainted Sands)", "주력 진",
                       ["지시 I (Bidding I)"],
                       "켈라리의 잔혹함* (Kelari's Brutality)과 기만* (Kelari's Deception)을 활용한다."),
                _skill("해골 방화범 (Skeletal Arsonist)", "소환수 딜",
                       ["원소의 군단 (Elemental Army)"]),
                _skill("격노의 유령 (Raging Spirits)", "추가 딜",
                       ["마지막 헐떡임 (Last Gasp)", "빠른 공격 I (Rapid Attacks I)"]),
                _skill("고통의 공물 (Pain Offering)", "소환수 버프", []),
                _skill("원소 약화 (Elemental Weakness)", "저주", ["효율 I (Efficiency I)"]),
            ],
            ["해골 방화범과 격노의 유령을 정신력 범위 안에서 유지한다."],
            [
                "무리: 켈라리 명령 → 해골과 격노의 유령이 정리.",
                "보스: 원소 약화 → 고통의 공물 → 켈라리 명령 반복.",
            ],
            [
                "시간술*(Chronomancy)과 인형술사*(Puppet Master)를 찍어라. 소환수 속도와 피해가 오른다.",
                "공포의 군주*(Lord of Horrors)를 찍어 소환수가 차지하는 정신력을 줄여라.",
                "에너지 보호막 노드도 챙겨라.",
            ],
            ["켈라리의 바랴*(Barya of Kelari)를 찍고 켈라리의 기만*(Kelari's Deception)까지 올려라. 켈라리 진 소환을 받는다."],
            [
                "셉터 소환수 레벨 +2 이상, 정신력.",
                "투구·목걸이 소환수 레벨, 장화 이동 속도, 저항.",
            ],
            ["진은 언데드가 아니므로 언데드 전용 강화만으로는 부족하다."],
            "frosty_sorceress",
        ),
        "act3_4": _stage(
            "Lv 25~45",
            "루잔까지 합류하고 망령·성직자로 전열을 두껍게 만든다",
            [
                _skill("오염된 모래 켈라리* (Kelari, the Tainted Sands)", "주력 진",
                       ["지시 I (Bidding I)"]),
                _skill("불타는 검 루잔* (Ruzhan, the Blazing Sword)", "두 번째 진",
                       ["지시 I (Bidding I)"],
                       "루잔의 도박* (Ruzhan's Gambit)을 활용한다."),
                _skill("망령 속박 (Bind Spectre)", "망령 소환수", [],
                       "바알 경비병 같은 단단한 망령을 우선한다."),
                _skill("해골 성직자 (Skeletal Cleric)", "소환수 회복", []),
                _skill("늑대 무리* (Wolf Pack)", "추가 소환수", ["충성심* (Loyalty)"]),
                _skill("고통의 공물 (Pain Offering)", "소환수 버프", []),
            ],
            ["정신력은 진 유지 후 해골 성직자·방화범 순서로 배분한다."],
            [
                "무리: 진 명령을 번갈아 쓰고 소환수가 전열을 맡는다.",
                "보스: 원소 약화 → 고통의 공물 → 켈라리·루잔 명령 반복.",
            ],
            [
                "커지는 무리*(Growing Swarm)와 잠들지 못하는 죽음*(Restless Dead)을 찍어 소환수 운용을 강화해라.",
                "결정질 살점*(Crystalline Flesh)과 인내하는 장벽*(Patient Barrier)을 찍어 에너지 보호막 생존을 올려라.",
                "소환수 저항과 생명력 노드도 함께 챙겨라.",
            ],
            [
                "루잔의 바랴*(Barya of Ruzhan)를 찍고 루잔의 도박*(Ruzhan's Gambit)까지 올려라. 루잔 진 소환을 받는다.",
                "네 번째 가르침*(The Fourth Teaching)을 찍어 생존을 올려라.",
            ],
            [
                "셉터·투구·목걸이 소환수 레벨, 갑옷·목걸이 정신력.",
                "모든 부위 에너지 보호막과 저항 75% 목표.",
            ],
            ["망령 선택은 출시 직후 계속 검증 중이라 단단한 망령부터 쓴다."],
            "frosty_sorceress",
        ),
        "act5_6": _stage(
            "Lv 45~90",
            "에너지 보호막과 막기를 완성하고, 후반에는 카오스 면역을 검토한다",
            [
                _skill("오염된 모래 켈라리* (Kelari, the Tainted Sands)", "주력 진",
                       ["지시 I (Bidding I)"]),
                _skill("불타는 검 루잔* (Ruzhan, the Blazing Sword)", "두 번째 진",
                       ["지시 I (Bidding I)"],
                       "후반에는 나비라* (Navira) 조합으로 바꿀 수 있다."),
                _skill("망령 속박 (Bind Spectre)", "망령 소환수", []),
                _skill("해골 성직자 (Skeletal Cleric)", "소환수 회복", []),
                _skill("회복* (Convalescence)", "생존 버튼", []),
                _skill("굶주린 무리* (Ravenous Swarm)", "추가 딜", []),
            ],
            ["진과 성직자를 우선 유지하고, 남는 정신력으로 방화범을 늘린다."],
            [
                "맵: 진 명령을 유지하며 소환수 뒤에서 이동한다.",
                "보스: 저주·공물 후 진 명령 반복, 위험하면 회복 사용.",
            ],
            [
                "끈질긴 타락자*(Relentless Fallen)와 소환수 생명력·저항 노드를 완성해라.",
                "에너지 보호막 재충전과 막기 노드를 찍어라.",
                "카오스 면역(Chaos Inoculation)은 에너지 보호막이 충분한 85레벨 전후에만 찍어라. 생명력이 1이 되는 대신 카오스 피해에 면역이 된다.",
            ],
            [
                "네 번째 가르침*(The Fourth Teaching)은 그대로 유지해라.",
                "신성한 의식*(Sacred Rituals)으로 생존을 마무리해라.",
            ],
            [
                "셉터 모든 소환수 레벨, 투구·목걸이 소환수 레벨.",
                "에너지 보호막 장비, 저항 75%, 장화 이동 속도.",
                "필수 고유 아이템은 없다. 본멜드·울르의 뼈 등은 선택지다.",
            ],
            ["단단한 대신 엔드게임 딜 평가는 가이드마다 갈린다."],
            "frosty_sorceress",
        ),
    },
}


SPARK_STORMWEAVER = {
    "id": "spark_comet_stormweaver",
    "name": "⚡ 스파크·혜성 스톰위버",
    "short": "스파크 스톰위버",
    "ascendancy": "스톰위버 (Stormweaver)",
    "tagline": "스파크로 캠페인·맵, 후반 혜성 전환 · 번개 빌드",
    "focus": "스파크 사냥 → 폭풍의 구체 → 혜성 폭딜",
    "weapon": "지팡이(번개/모든 주문 레벨·주문 피해)",
    "stages": {
        "act1": _stage(
            "Lv 1~15",
            "스파크로 무리를 쓸고, 보스는 서리 폭탄으로 저항을 깎는다",
            [
                _skill("번개 화살* (Spark)", "주력 딜",
                       ["촉발 (Unleash)", "통제된 파괴* (Controlled Destruction)"],
                       "벽에 튕기며 무리를 정리한다. 좁은 곳에서 특히 강하다."),
                _skill("서리 폭탄 (Frost Bomb)", "노출·보스", ["강력한 노출* (Potent Exposure)"]),
                _skill("마나 잔재* (Mana Remnants)", "마나 회복", [],
                       "처치 시 마나 잔재를 만들어 시전을 이어간다."),
                _skill("얼음 신성* (Ice Nova)", "근접 보조", [],
                       "스파크가 약한 초반 구간을 메운다."),
            ],
            ["마나 잔재* (Mana Remnants)부터 켠다. 정신력이 남으면 서리 갑옷* (Arctic Armour)."],
            [
                "무리: 스파크를 벽·모서리 쪽으로 쏴 튕기게 만든다.",
                "보스: 서리 폭탄 → 스파크 연속 시전, 마나 잔재를 밟아 회복.",
            ],
            [
                "먼저 주문 피해 노드부터 찍어라. 목표 노드: 순수한 힘*(Raw Power) → 원소의 힘*(Elemental Force).",
                "번개 피해와 시전 속도 노드를 찍어라.",
                "능력치는 지능 요구치만 맞추고 생명력과 저항을 챙겨라.",
            ],
            ["아직 전직 전이다. 액트 2 세케마스의 시련을 깨고 스톰위버로 전직해라."],
            [
                "지팡이: 주문 피해, 번개/모든 주문 스킬 레벨, 추가 번개 피해.",
                "장화 이동 속도, 방어구는 생명력·저항 중심.",
            ],
            ["스파크는 1.0에서 투사체가 하나 줄었지만 캠페인 사냥은 여전히 편하다."],
            "frosty_sorceress, mgn_sorceress",
        ),
        "act2": _stage(
            "Lv 15~25",
            "폭풍의 구체와 잿불 연사로 보스 딜을 보태고 스파크로 사냥한다",
            [
                _skill("번개 화살* (Spark)", "주력 사냥",
                       ["촉발 (Unleash)", "통제된 파괴* (Controlled Destruction)"]),
                _skill("폭풍의 구체* (Orb of Storms)", "번개 주입·보스",
                       ["과잉 I (Overabundance I)", "촉발 (Unleash)"]),
                _skill("잿불 연사* (Ember Fusillade)", "보스 보조",
                       ["통제된 파괴* (Controlled Destruction)"],
                       "폭풍의 구체 안에서 시전한다."),
                _skill("원소 약화 (Elemental Weakness)", "저주", []),
                _skill("서리 폭탄 (Frost Bomb)", "노출", ["강력한 노출* (Potent Exposure)"]),
            ],
            ["마나 잔재* (Mana Remnants) 유지. 정신력이 남으면 서리 갑옷* (Arctic Armour)."],
            [
                "무리: 스파크로 정리하며 전진한다.",
                "보스: 원소 약화·서리 폭탄 → 폭풍의 구체 → 잿불 연사, 스파크도 섞는다.",
            ],
            [
                "강력한 주문*(Potent Incantation)과 숙련된 징표*(Practiced Signs)를 찍어라. 주문 피해와 시전 속도가 오른다.",
                "노출 효과와 번개 피해 노드도 찍어라.",
                "마나 최대치와 마나 재생 노드를 조금씩 챙기기 시작해라.",
            ],
            ["일정한 돌풍*(Constant Gale)을 먼저 찍어라."],
            [
                "지팡이 주문 피해와 번개/모든 주문 레벨.",
                "목걸이 주문 레벨, 장화 이동 속도, 저항 75% 목표.",
            ],
            ["잿불 연사는 보스 보조용이고, 사냥 주력은 계속 스파크다."],
            "frosty_sorceress",
        ),
        "act3_4": _stage(
            "Lv 25~45",
            "힘의 문양과 서리 갑옷으로 보스전과 생존을 챙긴다",
            [
                _skill("번개 화살* (Spark)", "주력 사냥",
                       ["촉발 (Unleash)", "통제된 파괴* (Controlled Destruction)"]),
                _skill("폭풍의 구체* (Orb of Storms)", "번개 주입·보스",
                       ["과잉 II (Overabundance II)", "촉발 (Unleash)"]),
                _skill("힘의 문양* (Sigil of Power)", "보스 버프", [],
                       "울리는 지팡이* (Chiming Staff)가 부여하면 따로 젬을 쓰지 않아도 된다."),
                _skill("서리 폭탄 (Frost Bomb)", "노출", ["강력한 노출* (Potent Exposure)"]),
                _skill("원소 약화 (Elemental Weakness)", "저주", ["효율 I (Efficiency I)"]),
            ],
            ["서리 갑옷* (Arctic Armour) + 마나 잔재* (Mana Remnants)."],
            [
                "무리: 스파크로 쓸며 이동한다.",
                "보스: 힘의 문양 위에 서서 노출·저주 → 폭풍의 구체 → 스파크 연속 시전.",
            ],
            [
                "벗겨진 방어*(Stripped Defences)와 과다 노출*(Overexposure)을 찍어라. 노출 효과가 강해진다.",
                "원소 균형*(Elemental Equilibrium)과 번개 피해 노드도 찍어라.",
                "38레벨 전후부터 장비를 에너지 보호막 붙은 것으로 바꿔라.",
            ],
            [
                "일정한 돌풍*(Constant Gale)은 그대로 유지해라.",
                "폭풍의 회상*(Storm's Recollection)을 찍어라. 잔재 활용이 강해진다.",
            ],
            [
                "울리는 지팡이* (Chiming Staff) 또는 번개/모든 주문 레벨 지팡이.",
                "갑옷·투구 에너지 보호막, 저항과 이동 속도.",
            ],
            ["혜성 전환은 아직 이르다. 스파크 장비부터 맞춘다."],
            "frosty_sorceress",
        ),
        "act5_6": _stage(
            "Lv 45~90",
            "스파크로 맵을 돌다가 혜성 장비가 모이면 원소 상태이상 시전으로 전환한다",
            [
                _skill("번개 화살* (Spark)", "맵 사냥",
                       ["촉발 (Unleash)", "통제된 파괴* (Controlled Destruction)"]),
                _skill("혜성* (Comet)", "후반 주력 딜",
                       ["빠른 시전 II (Rapid Casting II)"],
                       "원소 상태이상 시전* (Cast on Elemental Ailment)으로 자동 발동한다."),
                _skill("원소 상태이상 시전* (Cast on Elemental Ailment)", "혜성 발동",
                       ["무한한 에너지 II* (Boundless Energy II)"]),
                _skill("폭풍의 구체* (Orb of Storms)", "번개 주입·보스",
                       ["과잉 II (Overabundance II)"]),
                _skill("원소 흡수* (Siphon Elements)", "주입 유지", []),
                _skill("화염 폭풍* (Firestorm)", "보스 보조", []),
            ],
            ["서리 갑옷* (Arctic Armour) 또는 신성모독 (Blasphemy) + 원소 약화 중 정신력에 맞는 쪽."],
            [
                "맵: 스파크로 사냥하고, 혜성 전환 후에는 상태이상을 쌓아 혜성을 떨어뜨린다.",
                "보스: 노출·저주 → 폭풍의 구체 → 스파크/혜성 순환.",
            ],
            [
                "폭풍 파괴자*(Stormbreaker)와 번개·원소 피해 노드를 완성해라.",
                "에너지 보호막 최대치, 재충전, 마나 노드를 찍어라.",
                "카오스 면역(Chaos Inoculation)은 혜성 단계에서 에너지 보호막이 충분할 때만 찍어라. 생명력이 1이 되는 대신 카오스 피해에 면역이 된다.",
            ],
            [
                "두 번 타격*(Strike Twice)을 찍어라. 번개 타격이 강해진다.",
                "폭풍의 형성자*(Shaper of Storms)로 마무리해라.",
            ],
            [
                "지팡이: 번개/모든 주문 레벨, 주문 피해 증폭, 추가 번개 피해, 시전 속도.",
                "목걸이 모든 주문 레벨, 에너지 보호막 장비와 저항 75%.",
                "형제애의 부름* (Call of the Brotherhood)은 혜성 단계에서 필요하다. 그 전에는 필수가 아니다.",
            ],
            ["혜성 장비가 모이기 전에는 스파크 그대로 맵을 도는 게 안전하다."],
            "frosty_sorceress, mgn_sorceress",
        ),
    },
}

SORCERESS_BUILDS = [ICE_NOVA_CHRONO, EMBER_STORMWEAVER, SPARK_STORMWEAVER, DJINN_VARASHTA]
