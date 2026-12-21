# -*- coding: utf-8 -*-
"""설정 파일 손상 방어: 원자적 저장 + 백업 복구."""

import os
import unittest

from ui_fixture import FakeTkUiTest


class SettingsBackupTest(FakeTkUiTest):
    def settings_path(self):
        return os.path.join(self.appdata, "PoE2Helper", "settings.json")

    def test_save_leaves_backup_and_no_tmp(self):
        self.ui._save_settings({"current_gear": {"ring1": "x"}})
        self.assertTrue(os.path.exists(self.settings_path() + ".bak"))
        self.assertFalse(os.path.exists(self.settings_path() + ".tmp"))
        self.assertEqual(self.ui._load_settings(),
                         {"current_gear": {"ring1": "x"}})

    def test_corrupt_main_recovers_from_backup(self):
        self.ui._save_settings({"campaign_done": ["a", "b"]})
        with open(self.settings_path(), "w", encoding="utf-8") as fh:
            fh.write('{"campaign_done": ["a"')  # 반쪽으로 잘린 파일
        self.assertEqual(self.ui._load_settings(),
                         {"campaign_done": ["a", "b"]})

    def test_both_corrupt_returns_empty(self):
        self.ui._save_settings({"x": 1})
        for suffix in ("", ".bak"):
            with open(self.settings_path() + suffix, "w",
                      encoding="utf-8") as fh:
                fh.write("not json")
        self.assertEqual(self.ui._load_settings(), {})


if __name__ == "__main__":
    unittest.main()
