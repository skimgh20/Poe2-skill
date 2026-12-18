# -*- coding: utf-8 -*-
"""UI 배선 스모크 테스트 — 가짜 tkinter 로 앱을 실제로 생성/조작한다.

Tk 가 있는 Windows 에서는 진짜 창을 띄우지 않고(CI 헤드리스) 같은 스텁을 쓰므로
어디서나 동일하게 돈다. 검사 범위:
  * 앱 생성(위젯 트리 구성) 이 예외 없이 끝나는지
  * 빌드/액트 전환, 미니 모드 전환, 예시/붙여넣기/지우기, 빌드 변경 재평가
  * 클립보드 자동 감지 경로
"""

import importlib
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import fake_tk  # tests/ 안의 스텁
from poe2_helper import samples


class UiSmokeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # 설정 파일이 실제 사용자 폴더에 쓰이지 않도록 임시 APPDATA 를 쓴다.
        cls._tmp = tempfile.mkdtemp(prefix="poe2helper-test-")
        cls._saved_appdata = os.environ.get("APPDATA")
        os.environ["APPDATA"] = cls._tmp
        cls._saved = {name: sys.modules.get(name) for name in ("tkinter", "tkinter.font")}
        cls._saved_ui = sys.modules.get("poe2_helper.ui")
        mod, font_mod = fake_tk.build_module()
        sys.modules["tkinter"] = mod
        sys.modules["tkinter.font"] = font_mod
        sys.modules.pop("poe2_helper.ui", None)
        cls.ui = importlib.import_module("poe2_helper.ui")
        # 가짜 클립보드(root._clip)와 진짜 Windows 변경 번호가 어긋나면
        # 앱 시작 폴링이 저장한 번호 때문에 _clip 을 바꿔도 읽기를
        # 건너뛴다(Windows CI 에서만 실패). 번호 없음(None) 폴백으로
        # 고정한다 — 번호 경로는 test_perf_lag 가 따로 검사한다.
        cls._orig_clip_seq = cls.ui._clipboard_sequence
        cls.ui._clipboard_sequence = lambda: None

    @classmethod
    def tearDownClass(cls):
        cls.ui._clipboard_sequence = cls._orig_clip_seq
        if cls._saved_appdata is None:
            os.environ.pop("APPDATA", None)
        else:
            os.environ["APPDATA"] = cls._saved_appdata
        shutil.rmtree(cls._tmp, ignore_errors=True)
        for name, saved in cls._saved.items():
            if saved is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = saved
        sys.modules.pop("poe2_helper.ui", None)
        if cls._saved_ui is not None:
            sys.modules["poe2_helper.ui"] = cls._saved_ui

    def setUp(self):
        self.root = fake_tk.Tk()
        self.app = self.ui.DuelistHelperApp(self.root)

    def tearDown(self):
        try:
            self.app.on_close()
        except Exception:
            pass

    def test_app_builds(self):
        self.assertEqual(self.app.build_id, "arctic_cyclone")
        self.assertEqual(self.app.class_id, "duelist")
        self.assertEqual(self.app.stage_key, "act1")
        self.assertTrue(self.app.content_text.get().strip())      # 액트 내용 렌더됨
        self.assertIn("아이템 감정", self.app.item_text.get())    # 안내 문구 렌더됨
        self.assertIn("PoE2-Helper", self.root.title())
        self.assertIn("아크틱", self.root.title())
        self.assertEqual(len(self.app.build_buttons), 4)          # 듀얼리스트 빌드만

    def test_class_selector_switches_to_witch(self):
        self.app.class_var.set("witch")
        self.app.on_class_change()
        self.assertEqual(self.app.class_id, "witch")
        self.assertEqual(self.app.build_id, "minion_infernalist")  # 직업의 첫 빌드
        self.assertEqual(len(self.app.build_buttons), 3)
        self.assertIn("소환수", self.app.content_text.get())
        self.assertIn("해골 저격수", self.app.content_text.get())
        self.assertIn("운용 & 콤보", self.app.content_text.get())
        self.assertIn("인퍼널리스트", self.root.title())

    def test_class_switch_back_keeps_duelist_builds(self):
        self.app.class_var.set("witch")
        self.app.on_class_change()
        self.app.class_var.set("duelist")
        self.app.on_class_change()
        self.assertEqual(self.app.build_id, "arctic_cyclone")
        self.assertEqual(len(self.app.build_buttons), 4)
        self.assertIn("아크틱", self.app.content_text.get())

    def test_witch_build_switch_updates_content(self):
        self.app.class_var.set("witch")
        self.app.on_class_change()
        self.app.build_var.set("ed_contagion_lich")
        self.app.on_build_change()
        self.assertEqual(self.app.class_id, "witch")
        self.assertIn("정수 흡수", self.app.content_text.get())
        self.assertIn("리치", self.root.title())
        self.app.build_var.set("exsang_bloodmage")
        self.app.on_build_change()
        self.assertIn("방혈", self.app.content_text.get())

    def test_witch_sample_and_reevaluation_on_class_switch(self):
        self.app.class_var.set("witch")
        self.app.on_class_change()
        self.app.build_var.set("minion_infernalist")
        self.app.on_build_change()
        self.app.on_sample()
        first = self.app.last_eval
        self.assertIsNotNone(first)
        self.assertEqual(first.build_id, "minion_infernalist")
        self.assertEqual(first.item.slot, "sceptre")
        self.app.build_var.set("ed_contagion_lich")
        self.app.on_build_change()
        self.assertEqual(self.app.last_eval.build_id, "ed_contagion_lich")
        self.assertEqual(self.app.last_eval.item.slot, "sceptre")  # 마지막 아이템 재평가
        self.assertNotEqual(first.ratio, self.app.last_eval.ratio)

    def test_mini_label_shows_class_icon_for_witch(self):
        self.app.class_var.set("witch")
        self.app.on_class_change()
        self.app.toggle_mini()
        self.assertIn("🔮", self.app.mini_label.options.get("text", ""))
        self.assertIn("인퍼널리스트", self.app.mini_label.options.get("text", ""))
        self.app.toggle_mini()
        self.app.class_var.set("duelist")
        self.app.on_class_change()
        self.assertEqual(self.app.mini_icon.options.get("text", ""), "⚔️")

    def test_settings_keep_class_id(self):
        self.app.class_var.set("witch")
        self.app.on_class_change()
        self.app.on_close()
        import json
        path = os.path.join(os.environ["APPDATA"], "PoE2Helper", "settings.json")
        with open(path, "r", encoding="utf-8") as fh:
            saved = json.load(fh)
        self.assertEqual(saved["class_id"], "witch")
        self.assertEqual(saved["build_id"], "minion_infernalist")
        self.assertIn("opacity", saved)

    def test_legacy_settings_folder_migrated(self):
        # 옛 이름 폴더(PoE2DuelistHelper)의 설정이 새 폴더로 복사돼야 한다.
        import json
        legacy_dir = os.path.join(os.environ["APPDATA"], "PoE2DuelistHelper")
        os.makedirs(legacy_dir, exist_ok=True)
        with open(os.path.join(legacy_dir, "settings.json"), "w",
                  encoding="utf-8") as fh:
            json.dump({"class_id": "witch", "campaign_done": ["a"]}, fh)
        new_path = os.path.join(os.environ["APPDATA"], "PoE2Helper",
                                "settings.json")
        if os.path.exists(new_path):
            os.remove(new_path)
        loaded = self.ui._load_settings()
        self.assertEqual(loaded.get("class_id"), "witch")
        self.assertEqual(loaded.get("campaign_done"), ["a"])
        self.assertTrue(os.path.exists(new_path))

    def test_stage_switch_updates_content(self):
        self.app.select_stage("act5_6")
        self.assertIn("액트 5~6", self.app.content_text.get())
        self.assertEqual(self.app.stage_key, "act5_6")

    def test_build_switch_updates_content(self):
        self.app.build_var.set("knight_squire")
        self.app.on_build_change()
        self.assertIn("나이트", self.app.content_text.get())
        self.assertIn("종자", self.app.content_text.get())

    def test_mini_mode_toggles(self):
        self.assertFalse(self.app.mini)
        self.app.toggle_mini()
        self.assertTrue(self.app.mini)
        self.assertIn("액트", self.app.mini_label.options.get("text", ""))
        self.app.toggle_mini()
        self.assertFalse(self.app.mini)

    def test_sample_evaluation(self):
        self.app.on_sample()
        self.assertIsNotNone(self.app.last_eval)
        self.assertIn(self.app.last_eval.verdict, self.app.item_text.get())
        self.assertIn("장화" if False else "감정", self.app.status_var.get())

    def test_paste_with_clipboard(self):
        self.root.clipboard_append(samples.EN_WEAPON)
        self.app.on_paste()
        self.assertIsNotNone(self.app.last_eval)
        self.assertEqual(self.app.last_eval.item.lang, "en")
        self.assertIn("양손 검", self.app.item_text.get())

    def test_clear(self):
        self.app.on_sample()
        self.app.on_clear()
        self.assertIsNone(self.app.last_eval)
        self.assertIn("아이템 감정", self.app.item_text.get())

    def test_build_change_reevaluates_last_item(self):
        self.root.clipboard_append(samples.KO_WEAPON_2H)
        self.app.on_paste()
        first = self.app.last_eval.verdict
        self.app.build_var.set("bleed_cyclone")
        self.app.on_build_change()
        self.assertEqual(self.app.last_eval.build_id, "bleed_cyclone")
        self.assertNotEqual(first, "")  # 재평가되어도 결과가 남아 있다

    def test_auto_clipboard_path(self):
        self.root._clip = samples.KO_BOOTS
        self.app._poll_clipboard()
        self.assertIsNotNone(self.app.last_eval)
        self.assertIn("장화", self.app.item_text.get())
        self.assertIn("자동", self.app.status_var.get())

    def test_ignores_non_item_clipboard(self):
        self.root._clip = "https://poe2db.tw/kr/Cyclone"
        self.app._poll_clipboard()
        self.assertIsNone(self.app.last_eval)

    def test_garbage_clipboard_does_not_crash(self):
        self.root._clip = "아이템 희귀도: 희귀\n--------\n???"
        self.app._poll_clipboard()
        self.assertIsNone(self.app.last_eval)

    def test_register_gear_and_compare(self):
        # 착용 갑옷 등록 → 새 갑옷 감정 시 비교가 같이 뜬다.
        self.app.evaluate_text(samples.KO_BODY)
        self.app.on_register_gear()
        self.assertIn("body", self.app.current_gear)
        self.assertIn("갑옷", self.app.gear_label.options.get("text", ""))
        self.assertIn("지금 낀 장비", self.app.item_text.get())
        weaker = samples.KO_BODY.replace("최대 생명력 +95", "최대 생명력 +30")
        self.app.evaluate_text(weaker)
        self.assertIn("⚖️ 지금 낀 장비와 비교", self.app.item_text.get())
        self.assertIn("생명 -65", self.app.item_text.get())

    def test_gear_survives_restart_and_close(self):
        self.app.evaluate_text(samples.KO_BODY)
        self.app.on_register_gear()
        self.app.settings["campaign_done"] = ["x"]
        self.app.on_close()
        app2 = self.ui.DuelistHelperApp(fake_tk.Tk())
        try:
            self.assertIn("body", app2.current_gear)
            # 종료 저장이 다른 설정(캠페인 체크)을 지우지 않는다.
            self.assertEqual(app2.settings.get("campaign_done"), ["x"])
        finally:
            app2.on_close()

    def test_topmost_and_opacity(self):
        self.app.open_options_window()
        self.app.options_topmost_check.invoke()
        self.assertFalse(self.app.topmost_var.get())
        self.assertFalse(self.app.settings["topmost"])
        self.app.opacity_scale.set(75)
        self.assertEqual(self.app.opacity_label.options["text"], "75%")
        self.assertEqual(self.app.settings["opacity"], 75)


if __name__ == "__main__":
    unittest.main()
