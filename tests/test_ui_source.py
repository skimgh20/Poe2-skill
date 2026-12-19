# -*- coding: utf-8 -*-
"""UI 소스 검사 — tkinter 없는 환경에서도 문법/의존성을 검증한다.

샌드박스(리눅스)에는 Tk 가 없어 창을 띄울 수 없으므로, 이 테스트가
* 문법 오류 없이 컴파일되는지
* 표준 라이브러리만 import 하는지  (PyInstaller 무의존성 빌드 조건)
* 앱이 요구하는 위젯/메서드가 실제로 정의돼 있는지
를 확인한다.
"""

import ast
import os
import py_compile
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UI_PATH = os.path.join(ROOT, "poe2_helper", "ui.py")
MAIN_PATH = os.path.join(ROOT, "main.py")

STDLIB_OK = {
    "tkinter", "json", "os", "sys", "ctypes", "typing", "dataclasses", "re", "textwrap",
    "__future__", "threading", "traceback", "webbrowser", "shutil", "math", "time",
    "queue", "faulthandler",  # 워커→UI 큐, 네이티브 충돌 기록
    "winsound",  # 윈도우 전용 표준 라이브러리(채팅 알림음)
}


class UiSourceTest(unittest.TestCase):
    def test_files_compile(self):
        for path in (UI_PATH, MAIN_PATH):
            py_compile.compile(path, doraise=True)

    def test_ui_imports_only_stdlib(self):
        with open(UI_PATH, "r", encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root = alias.name.split(".")[0]
                    self.assertTrue(root in STDLIB_OK or root == "poe2_helper",
                                    f"외부 의존성 발견: {alias.name}")
            elif isinstance(node, ast.ImportFrom):
                if node.level:  # 상대 import
                    continue
                root = (node.module or "").split(".")[0]
                self.assertTrue(root in STDLIB_OK,
                                f"외부 의존성 발견: {node.module}")

    def test_required_features_exist(self):
        with open(UI_PATH, "r", encoding="utf-8") as fh:
            source = fh.read()
        for token in (
            "-topmost",            # 항상 위
            "-alpha",              # 투명도
            "toggle_mini",         # 미니 모드
            "_poll_clipboard",     # Ctrl+C 감시
            "looks_like_item",     # 아이템 텍스트 판별
            "500x900",             # 기본 창 크기
            "class_var",           # 직업 선택
            "on_class_change",     # 직업 전환 배선
            "builds_for_class",    # 직업별 빌드 필터
            "class_choices",       # 직업 목록
            "PoE2-Helper",  # 창 제목
            "toggle_eval",         # 감별 ON/OFF 버튼
            "set_eval_enabled",    # 감별 상태 적용
            "set_view",            # 메뉴 탭 (빌드/아이템/둘 다)
            "grid_remove",         # 패널 숨김
            "on_f9_key",           # 창 안 F9
            "GlobalHotkey",        # 전역 F9 등록
            "eval_on",             # 설정 저장
        ):
            self.assertIn(token, source, f"UI 에서 '{token}' 를 찾지 못했습니다")

    def test_engine_modules_do_not_import_tkinter(self):
        for name in ("items", "evaluate", "present", "data", "samples", "hotkey"):
            path = os.path.join(ROOT, "poe2_helper", name + ".py")
            with open(path, "r", encoding="utf-8") as fh:
                source = fh.read()
            self.assertNotIn("import tkinter", source,
                             f"{name}.py 는 tkinter 없이 동작해야 합니다")


if __name__ == "__main__":
    unittest.main()
