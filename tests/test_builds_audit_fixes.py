# -*- coding: utf-8 -*-
"""신규 21빌드 전수 검수(2026-12-17)에서 지적된 오류가 다시 깨지지 않게 고정한다."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from poe2_helper import builds_extra as b


def skills(build, stage):
    return {s["name"]: s["supports"] for s in build["stages"][stage]["skills"]}


def text(build, stage=None):
    stages = build["stages"].values() if stage is None else [build["stages"][stage]]
    parts = []
    for st in stages:
        parts.append(st["headline"])
        for s in st["skills"]:
            parts.append(s["name"])
            parts.extend(s["supports"])
            parts.append(s.get("note", ""))
        for key in ("spirit", "combo", "passives", "ascendancy", "gear", "notes"):
            parts.extend(st[key])
    return "\n".join(parts)


class WarriorAuditTest(unittest.TestCase):
    def test_warbringer_shield_wall_supports_and_cry(self):
        s = skills(b.SHIELD_WALL_WARBRINGER, "act3_4")
        self.assertIn("지옥불 함성 (Infernal Cry)", s)
        wall = s["방패의 벽 (Shield Wall)"]
        self.assertNotIn("화염 조율 (Fire Attunement)", wall)
        self.assertIn("꿰뚫기 (Impale)", wall)
        self.assertIn("범위 확대 II (Magnified Area II)", wall)
        end_wall = skills(b.SHIELD_WALL_WARBRINGER, "act5_6")["방패의 벽 (Shield Wall)"]
        self.assertIn("안의 성채 (Ahn's Citadel)", end_wall)

    def test_smith_coal_stoker_timing_and_masterwork_limit(self):
        order = " ".join(b.SHIELD_WALL_SMITH["asc_order"])
        self.assertIn("맵 진입 후 세 번째", order)
        self.assertIn("흰색", text(b.SHIELD_WALL_SMITH))


class MercenaryAuditTest(unittest.TestCase):
    def test_stormblast_detonation_and_no_early_fork(self):
        s = skills(b.STORMBLAST_TACTICIAN, "act3_4")
        mirage = s["투영된 신기루* (Projected Mirage)"]
        self.assertIn("폭발성 사격 (Explosive Shot)", mirage)
        galv = s["충격 탄환 (Galvanic Rounds)"]
        self.assertNotIn("갈래 (Fork)", galv)
        self.assertNotIn("신속한 탄창 (Rapid Clip)", galv)

    def test_galvanic_no_fork_and_voltaic_mark(self):
        for stage in b.GALVANIC_WITCHHUNTER["stages"]:
            for sup in skills(b.GALVANIC_WITCHHUNTER, stage).values():
                self.assertNotIn("갈래 (Fork)", sup)
        end = skills(b.GALVANIC_WITCHHUNTER, "act5_6")
        self.assertIn("전도성 징표 (Voltaic Mark)", end)
        self.assertNotIn("동결의 징표 (Freezing Mark)", end)
        self.assertIn("관통 III (Pierce III)",
                      end["충격 탄환 (Galvanic Rounds)"])

    def test_incendiary_links_and_weapon_sets(self):
        end = skills(b.INCENDIARY_GEMLING, "act5_6")
        self.assertIn("이글거리는 화염 III (Searing Flame III)",
                      end["소이 사격 (Incendiary Shot)"])
        self.assertIn("원소 집중 (Elemental Focus)",
                      end["기름 유탄 (Oil Grenade)"])
        self.assertIn("폭발 투사체 I (Nova Projectiles)",
                      end["기름 유탄 (Oil Grenade)"])
        self.assertIn("무기 세트", text(b.INCENDIARY_GEMLING, "act3_4"))


class RangerHuntressAuditTest(unittest.TestCase):
    def test_ice_shot_no_early_tier2_and_no_key_label_bug(self):
        # Maxroll 가이드 Level 15-30: 원소 병기 II가 맞다 (2026-12-21 기록).
        s = skills(b.ICE_SHOT_DEADEYE, "act2")
        self.assertIn("원소 병기 II (Elemental Armament II)",
                      s["얼음 화살 (Ice Shot)"])
        self.assertNotIn("기회의 창 II (Window of Opportunity II)",
                         s["저격 (Snipe)"])
        self.assertNotIn("key_skill_level", b.ICE_SHOT_DEADEYE)

    def test_lightning_arrow_crit_bias_lowered(self):
        bias = b.LIGHTNING_ARROW_DEADEYE["bias"]
        self.assertLessEqual(bias["crit_chance"], 0.6)
        self.assertIn("crit_damage", bias)

    def test_gas_arrow_chaos_not_poison_material(self):
        bias = b.GAS_ARROW_PATHFINDER["bias"]
        self.assertLess(bias["chaos_pct"], bias["phys_pct"])
        self.assertIn("카오스 피해 %는 독에 안 붙", text(b.GAS_ARROW_PATHFINDER))
        self.assertIn("덩굴 화살 (Vine Arrow)",
                      skills(b.GAS_ARROW_PATHFINDER, "act5_6"))

    def test_companion_tiers_and_cleric_timing(self):
        self.assertNotIn("격분 주입 I (Feeding Frenzy I)",
                         skills(b.COMPANION_SPIRIT_WALKER, "act2")
                         ["야생 보호자 (Wild Protector)"])
        self.assertNotIn("해골 성직자 (Skeletal Cleric)",
                         skills(b.COMPANION_SPIRIT_WALKER, "act3_4"))
        self.assertIn("절망 (Despair)",
                      skills(b.COMPANION_SPIRIT_WALKER, "act3_4"))

    def test_lightning_spear_no_innervate_no_early_fork(self):
        # Maxroll 가이드: 자극은 액트 4 Storm Lance/액트 5+ 번개 창부터 (2026-12-21 기록).
        for stage in ("act1", "act2"):
            for sup in skills(b.LIGHTNING_SPEAR_AMAZON, stage).values():
                self.assertNotIn("자극 (Innervate)", sup)
        self.assertNotIn("갈래 (Fork)",
                         skills(b.LIGHTNING_SPEAR_AMAZON, "act3_4")
                         ["번개 창 (Lightning Spear)"])

    def test_thorns_thornskin_not_on_fissure(self):
        end = skills(b.THORNS_RITUALIST, "act5_6")
        self.assertFalse(any("Thornskin" in s
                             for s in end["화산 균열 (Volcanic Fissure)"]))
        self.assertIn("가시피부 II (Thornskin II)",
                      end["주운 판금 (Scavenged Plating)"])


class MonkShadowAuditTest(unittest.TestCase):
    def test_whirling_act1_and_hollow_focus(self):
        s = skills(b.WHIRLING_MARTIAL, "act1")
        self.assertEqual(s["날개 돌풍 (Wing Blast)"],
                         ["충돌 충격파 (Impact Shockwave)"])
        self.assertIn("공허의 집중", text(b.WHIRLING_MARTIAL, "act2"))
        self.assertIn("분리 (Rend)", skills(b.WHIRLING_MARTIAL, "act2"))

    def test_ice_strike_supports_on_right_skills(self):
        for stage in b.ICE_STRIKE_INVOKER["stages"]:
            s = skills(b.ICE_STRIKE_INVOKER, stage)
            # 가이드 ACT 2부터 얼음 타격에 원소 병기 II (2026-12-21 기록).
            if stage in ("act2", "act3_4"):
                self.assertIn("원소 병기 II (Elemental Armament II)",
                              s["얼음 타격 (Ice Strike)"])
            self.assertNotIn("중량 (Heft)", s["폭풍의 종 (Tempest Bell)"])
        self.assertNotIn("격파 장법 (Shattering Palm)",
                         skills(b.ICE_STRIKE_INVOKER, "act2"))

    def test_chayula_into_the_breach_from_first_ascendancy(self):
        for stage in ("act2", "act3_4", "act5_6"):
            self.assertIn("균열 속으로 (Into the Breach)",
                          skills(b.ICE_SHOT_CHAYULA, stage))

    def test_viper_and_shrapnel_timing(self):
        self.assertNotIn("치명적인 중독 II (Deadly Poison II)",
                         skills(b.VIPER_STRIKE_INFILTRATOR, "act1")
                         ["맹독 타격 (Viper Strike)"])
        self.assertNotIn("선대의 부름 II (Ancestral Call II)",
                         skills(b.VIPER_STRIKE_INFILTRATOR, "act3_4")
                         ["맹독 타격 (Viper Strike)"])
        self.assertIn("고철 수집가는 액트 3부터다", text(b.SHRAPNEL_TRAP_INFILTRATOR, "act2"))

    def test_dagger_assassin_blade_of_night_links(self):
        for stage in b.DAGGER_ASSASSIN["stages"]:
            s = skills(b.DAGGER_ASSASSIN, stage)
            blade = s["밤의 칼날 (Blade of Night)"]
            self.assertNotIn("은폐 (Conceal)", blade)
        # 가이드 ACT 4: 기세/선대의 부름 I/빠른 공격 II (2026-12-21 기록).
        blade34 = skills(b.DAGGER_ASSASSIN, "act3_4")["밤의 칼날 (Blade of Night)"]
        self.assertIn("기세 (Momentum)", blade34)
        self.assertIn("그림자 속으로* (Into the Shadows)",
                      " ".join(b.DAGGER_ASSASSIN["asc_order"]))
        self.assertIn("파편 덫 (Shrapnel Trap)",
                      skills(b.DAGGER_ASSASSIN, "act3_4"))


class DruidAuditTest(unittest.TestCase):
    def test_plant_entangle_and_no_bonestorm_late(self):
        s = skills(b.PLANT_ORACLE, "act3_4")
        self.assertNotIn("뼈 폭풍 (Bonestorm)", s)
        self.assertNotIn("전염 (Contagion)", s)
        self.assertIn("북극성 II (Zenith II)", s["얽어매기 (Entangle)"])
        self.assertNotIn("취약성 (Vulnerability)", s)

    def test_bear_walking_calamity_only_endgame(self):
        # Maxroll 가이드 Act 3+ 단계부터 걸어다니는 대재난 (2026-12-21 기록).
        for stage in ("act1", "act2"):
            self.assertNotIn("걸어다니는 대재난 (Walking Calamity)",
                             skills(b.BEAR_SHAMAN, stage))
        self.assertIn("걸어다니는 대재난 (Walking Calamity)",
                      skills(b.BEAR_SHAMAN, "act5_6"))
        # 보조 젬이 비어 있으면 안 된다.
        for stage in b.BEAR_SHAMAN["stages"]:
            for name, sup in skills(b.BEAR_SHAMAN, stage).items():
                if "Rampage" in name:  # Maul 맵 보조는 기록에 목록이 없어 비움
                    self.assertTrue(sup, f"{stage} {name}")

    def test_totem_transition_only_endgame(self):
        for stage in ("act1", "act2", "act3_4"):
            self.assertNotIn("선대의 전사 토템 (Ancestral Warrior Totem)",
                             skills(b.TOTEM_SHAMAN, stage))
        s = skills(b.TOTEM_SHAMAN, "act3_4")
        self.assertIn("뼈 폭풍 (Bonestorm)", s)
        self.assertIn("몸부림치는 덩굴 (Thrashing Vines)", s)
        end = skills(b.TOTEM_SHAMAN, "act5_6")
        self.assertNotIn("전쟁의 주먹 II (Fist of War II)",
                         end["산산조각 (Sunder)"])


if __name__ == "__main__":
    unittest.main()
