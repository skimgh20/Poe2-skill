# -*- coding: utf-8 -*-
import unittest

from poe2_helper import campaign, data, items, trade, tree


class TreeTest(unittest.TestCase):
    def test_tree_data_loads(self):
        loaded = tree.load_tree()
        self.assertGreater(len(loaded["nodes"]), 5000)

    def test_every_build_has_targets(self):
        for build in data.BUILDS:
            self.assertTrue(tree.target_nodes(build["id"]), build["id"])


class CampaignTest(unittest.TestCase):
    def test_rewards_cover_acts_1_to_6(self):
        acts = {r[0] for r in campaign.REWARDS}
        self.assertEqual(acts, {1, 2, 3, 4, 5, 6})
        keys = [campaign.reward_key(i) for i in range(len(campaign.REWARDS))]
        self.assertEqual(len(keys), len(set(keys)))


class TradeQueryTest(unittest.TestCase):
    def test_template(self):
        self.assertEqual(trade._template("생명력 최대치 +87"), "생명력 최대치 +#")
        self.assertEqual(trade._template("냉기 피해 13-18"), "냉기 피해 #~#")

    def test_unique_query(self):
        item = items.Item(rarity="unique", name="앤드바리우스", base="황금 반지")
        body = trade.build_query(item)
        self.assertEqual(body["query"]["name"], "앤드바리우스")
        self.assertEqual(body["query"]["type"], "황금 반지")


if __name__ == "__main__":
    unittest.main()


class RouteTest(unittest.TestCase):
    def test_route_starts_at_class_start_and_hits_targets(self):
        for build in data.BUILDS:
            taken, edges, marks = tree.route(build["id"])
            self.assertGreater(len(taken), 1, build["id"])
            self.assertTrue(marks, build["id"])
            self.assertLessEqual(marks[-1][2], 90, build["id"])
            adj = tree._adjacency()
            self.assertTrue(all(b in adj[a] for a, b in edges), build["id"])
