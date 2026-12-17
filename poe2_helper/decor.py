# -*- coding: utf-8 -*-
"""꾸미기 — 테마 색상과 까망이 말풍선 문구.

UI(tkinter)와 분리해 두어 색상 대비와 문구를 테스트로 검사할 수 있다.
어두운 테마 4종과 흰색(라이트) 테마 1종. 본문 글자는 배경과 대비 7:1 이상,
보조 글자도 4.5:1 이상이 되게 골랐다(가시성이 가장 중요).
흰색 테마는 판정·강조 색을 어둡게 골라 흰 배경에서도 읽히게 했다.
"""

from __future__ import annotations

import random
from typing import Dict, Optional, Tuple

# 색상 키: bg(창 배경) panel(패널) alt(버튼) deep(깊은 배경)
# accent(강조) accent_light(밝은 강조) text(본문) soft(보조) dim(흐린 글자)
# border(테두리) supp(보조 젬) footer(맨 아래 작은 글자) skill(스킬 이름)
# good/ok/mid/bad(판정) warn(경고) route(패시브 길잡이 길)
THEMES: Dict[str, dict] = {
    "dark": {
        "label": "기본 다크",
        "colors": {
            "bg": "#111318", "panel": "#171A21", "alt": "#1E222B",
            "deep": "#0C0E12", "accent": "#D4AF37", "accent_light": "#E8C766",
            "text": "#DCDCDC", "soft": "#B9C0CB", "dim": "#8B909A",
            "border": "#262B36", "supp": "#9FB4CC", "footer": "#8A919C",
            "skill": "#FFFFFF", "good": "#6FD08C", "ok": "#A8D8A8",
            "mid": "#E0B84A", "bad": "#C9A05C", "warn": "#E08A5A",
            "route": "#4FC3F7",
        },
    },
    "purple": {
        "label": "보라",
        "colors": {
            "bg": "#16121F", "panel": "#1E1830", "alt": "#2A2140",
            "deep": "#100C18", "accent": "#C4A1FF", "accent_light": "#DCC6FF",
            "text": "#E6E0F2", "soft": "#C9BEE0", "dim": "#A99BC4",
            "border": "#352A52", "supp": "#B7C9E8", "footer": "#9C8FBA",
            "skill": "#FFFFFF", "good": "#7FE0A0", "ok": "#B2E4C0",
            "mid": "#F0C75E", "bad": "#E3B878", "warn": "#F0A878",
            "route": "#4FC3F7",
        },
    },
    "blue": {
        "label": "파랑",
        "colors": {
            "bg": "#0E1622", "panel": "#14202F", "alt": "#1C2C40",
            "deep": "#0A1018", "accent": "#6FC3F7", "accent_light": "#A5DCFA",
            "text": "#DCE8F2", "soft": "#B4C8DA", "dim": "#93A9BC",
            "border": "#26394E", "supp": "#A8D8C8", "footer": "#869DB2",
            "skill": "#FFFFFF", "good": "#6FD08C", "ok": "#A8D8A8",
            "mid": "#F0C75E", "bad": "#E3B878", "warn": "#F0A878",
            "route": "#4FC3F7",
        },
    },
    "green": {
        "label": "초록",
        "colors": {
            "bg": "#101A14", "panel": "#16241B", "alt": "#1F3024",
            "deep": "#0B120E", "accent": "#8FD694", "accent_light": "#BCE8BE",
            "text": "#DEEBDE", "soft": "#BCCFBC", "dim": "#9AB29A",
            "border": "#2A4030", "supp": "#A8C8E0", "footer": "#8CA88C",
            "skill": "#FFFFFF", "good": "#7FE08F", "ok": "#B8E8B0",
            "mid": "#F0C75E", "bad": "#E3B878", "warn": "#F0A878",
            "route": "#4FC3F7",
        },
    },
    "white": {
        "label": "흰색",
        "colors": {
            "bg": "#FFFFFF", "panel": "#F7F7F5", "alt": "#E6E6DF",
            "deep": "#F2F2EE", "accent": "#7A5F00", "accent_light": "#665000",
            "text": "#1B1B1B", "soft": "#3D4451", "dim": "#565D66",
            "border": "#AFAFA2", "supp": "#33506E", "footer": "#5A6068",
            "skill": "#000000", "good": "#166B2C", "ok": "#1F5E24",
            "mid": "#8A5A00", "bad": "#B3261E", "warn": "#A8430F",
            "route": "#01579B",
        },
    },
}

DEFAULT_THEME = "dark"
THEME_IDS: Tuple[str, ...] = tuple(THEMES.keys())


def normalize_theme(value) -> str:
    """설정에 저장된 테마 값이 이상하면 기본 다크로 돌린다."""
    return value if value in THEMES else DEFAULT_THEME


def theme_colors(theme_id: str) -> Dict[str, str]:
    return THEMES[normalize_theme(theme_id)]["colors"]


def theme_label(theme_id: str) -> str:
    return THEMES[normalize_theme(theme_id)]["label"]


# ---------------------------------------------------------------------------
# 색상 대비 (WCAG 상대 휘도) — 테스트에서 가시성을 검사할 때 쓴다.
# ---------------------------------------------------------------------------

def _luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))

    def lin(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def contrast_ratio(fg: str, bg: str) -> float:
    """두 색의 대비 비율(1~21). 클수록 잘 읽힌다."""
    l1, l2 = _luminance(fg), _luminance(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


# ---------------------------------------------------------------------------
# 까망이 말풍선 문구 — 판정(확정/임시/버림)마다 장난스럽게 여러 개.
# ---------------------------------------------------------------------------

KKAMANG_IDLE = "아이템 복사해봐!"
KKAMANG_REGISTERED = "등록 완료! 이제 비교해줄게"

KKAMANG_LINES: Dict[str, Tuple[str, ...]] = {
    "확정": (
        "이거 먹어!",
        "오 이거 좋다, 바로 껴!",
        "확정! 고민 끝!",
        "이건 챙겨야지~",
        "좋아좋아, 교체해!",
    ),
    "임시": (
        "일단 킵해",
        "음… 일단 보관!",
        "애매해, 창고행?",
        "나중에 다시 보자",
        "버리긴 아깝네",
    ),
    "버림": (
        "버려버려",
        "이건 상점행~",
        "으음, 분해하자",
        "이건 아니야 아니야",
        "미련 없이 버려!",
    ),
}


def pick_kkamang_line(level: str, rng: Optional[random.Random] = None) -> str:
    """판정 단계에 맞는 말풍선 문구를 랜덤으로 하나 고른다."""
    lines = KKAMANG_LINES.get(level) or KKAMANG_LINES["임시"]
    return (rng or random).choice(lines)
