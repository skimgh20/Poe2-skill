# -*- coding: utf-8 -*-
"""소서리스 4빌드 아이템 감정 테스트."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from poe2_helper import present, samples
from poe2_helper.evaluate import evaluate
from poe2_helper.items import parse_item


def ev(text, build_id):
    return evaluate(parse_item(text), build_id)


class SorceressEvaluateTest(unittest.TestCase):
    def test_cold_staff_fits_ice_nova_best(self):
        ice = ev(samples.KO_SORC_COLD_STAFF, "ice_nova_chronomancer")
        ember = ev(samples.KO_SORC_COLD_STAFF, "ember_firestorm_stormweaver")
        djinn = ev(samples.KO_SORC_COLD_STAFF, "djinn_varashta")
        self.assertEqual(ice.class_id, "sorceress")
        self.assertGreater(ice.ratio, ember.ratio)
        self.assertGreater(ice.ratio, djinn.ratio)
        self.assertGreaterEqual(ice.rank, 2)
        self.assertIn("먹어", ice.action)

    def test_fire_staff_fits_ember_best(self):
        ember = ev(samples.KO_SORC_FIRE_STAFF, "ember_firestorm_stormweaver")
        ice = ev(samples.KO_SORC_FIRE_STAFF, "ice_nova_chronomancer")
        self.assertGreater(ember.ratio, ice.ratio)
        self.assertGreaterEqual(ember.rank, 2)
        self.assertIn("먹어", ember.action)

    def test_minion_sceptre_fits_djinn_best(self):
        djinn = ev(samples.KO_WITCH_SCEPTRE, "djinn_varashta")
        ice = ev(samples.KO_WITCH_SCEPTRE, "ice_nova_chronomancer")
        self.assertGreater(djinn.ratio, ice.ratio)
        self.assertGreaterEqual(djinn.rank, 2)

    def test_lightning_staff_fits_spark_best(self):
        spark = ev(samples.KO_SORC_LIGHTNING_STAFF, "spark_comet_stormweaver")
        ice = ev(samples.KO_SORC_LIGHTNING_STAFF, "ice_nova_chronomancer")
        ember = ev(samples.KO_SORC_LIGHTNING_STAFF, "ember_firestorm_stormweaver")
        self.assertGreater(spark.ratio, ice.ratio)
        self.assertGreater(spark.ratio, ember.ratio)
        self.assertGreaterEqual(spark.rank, 2)
        self.assertIn("먹어", spark.action)

    def test_sorceress_guide_text_has_passive_order(self):
        text = present.stage_text("ice_nova_chronomancer", "act3_4")
        self.assertIn("🎯 지금 할 것", text)
        self.assertIn("1. [1순위]", text)
        self.assertIn("서리 벽", text)
        self.assertIn("패시브 & 능력치 (지능·원소)", text)


if __name__ == "__main__":
    unittest.main()
