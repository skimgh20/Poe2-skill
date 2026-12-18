# -*- coding: utf-8 -*-
"""렉 수정 고정 테스트.

사용자 지적: "헬퍼가 자꾸 렉걸리는데 왜그런거야?"
원인으로 잡은 것들을 다시 느려지지 않게 고정한다:
  * 트리 길 계산(route)·목표·전직 노드를 그릴 때마다 재계산하지 않는다
  * 클립보드가 안 바뀌었으면 내용을 통째로 읽지 않는다(Windows 변경 번호)
  * 큰 클립보드(엑셀 표 복사)는 아이템으로 검사하지 않는다
  * 채팅 지난 메시지가 한꺼번에 와도 전체 목록을 한 번만 다시 그린다
  * 트리 드래그 그리기는 몰릴 때 한 번으로 합친다
"""

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from poe2_helper import chat, tree  # noqa: E402
from ui_fixture import FakeTkUiTest  # noqa: E402


class TreeCacheTest(unittest.TestCase):
    def test_route_cached_and_copy_isolated(self):
        tree.load_tree()
        taken1, edges1, marks1 = tree.route("sunder_titan", "act5_6")
        # 반환값을 바꿔도 캐시가 오염되면 안 된다.
        taken1.clear()
        edges1.clear()
        marks1.clear()
        taken2, edges2, marks2 = tree.route("sunder_titan", "act5_6")
        self.assertTrue(taken2)
        self.assertTrue(edges2)
        self.assertTrue(marks2)
        # 같은 객체를 돌려주지 않는다(복사본).
        taken3, _e, _m = tree.route("sunder_titan", "act5_6")
        self.assertIsNot(taken2, taken3)
        self.assertEqual(taken2, taken3)

    def test_target_and_ascendancy_cached(self):
        self.assertEqual(tree.target_nodes("sunder_titan"),
                         tree.target_nodes("sunder_titan"))
        ids1, taken1 = tree.ascendancy_nodes("sunder_titan", "act2")
        taken1.clear()
        ids2, taken2 = tree.ascendancy_nodes("sunder_titan", "act2")
        self.assertEqual(ids1, ids2)
        self.assertTrue(taken2)


class ClipboardPollTest(FakeTkUiTest):
    def test_unchanged_sequence_skips_clipboard_read(self):
        app, ui = self.app, self.ui
        reads = []
        orig_get = self.root.clipboard_get
        self.root.clipboard_get = lambda *a, **k: reads.append(1) or orig_get(*a, **k)
        orig_seq = ui._clipboard_sequence
        ui._clipboard_sequence = lambda: 42
        try:
            app._last_clip_seq = 42
            app._poll_clipboard()
            self.assertEqual(reads, [])       # 안 바뀌면 안 읽는다
            ui._clipboard_sequence = lambda: 43
            app._poll_clipboard()
            self.assertEqual(len(reads), 1)   # 바뀌면 한 번 읽는다
        finally:
            ui._clipboard_sequence = orig_seq

    def test_failed_read_does_not_consume_sequence(self):
        # 다른 앱이 클립보드를 잡고 있어 읽기가 실패하면 변경 번호를
        # 저장하면 안 된다 — 저장하면 다음 폴링이 "안 바뀐 것"으로 보고
        # 그 아이템을 영영 놓친다.
        app, ui = self.app, self.ui
        orig_get = self.root.clipboard_get
        orig_seq = ui._clipboard_sequence
        ui._clipboard_sequence = lambda: 42
        app._last_clip_seq = 41

        def locked(*a, **k):
            raise ui.tk.TclError("clipboard locked")

        try:
            self.root.clipboard_get = locked
            app._poll_clipboard()
            self.assertEqual(app._last_clip_seq, 41)   # 실패 시 번호 미저장
            self.root.clipboard_get = orig_get
            self.root._clip = "복사한 내용"
            app._poll_clipboard()                      # 다음 폴링에서 재시도
            self.assertEqual(app._last_clip_seq, 42)
        finally:
            self.root.clipboard_get = orig_get
            ui._clipboard_sequence = orig_seq

    def test_huge_clipboard_not_evaluated(self):
        app, ui = self.app, self.ui
        evaluated = []
        app.evaluate_text = lambda *a, **k: evaluated.append(a)
        orig_seq = ui._clipboard_sequence
        ui._clipboard_sequence = lambda: None
        self.root._clip = "x" * (ui.MAX_CLIP_TEXT + 1)
        try:
            app._last_clip = ""
            app._poll_clipboard()
        finally:
            ui._clipboard_sequence = orig_seq
        self.assertEqual(evaluated, [])
        self.assertTrue(app._last_clip.startswith("\x00big:"))


class ChatBatchRenderTest(FakeTkUiTest):
    def test_history_burst_renders_once(self):
        app = self.app
        renders = []
        orig = app._render_chat_messages
        app._render_chat_messages = lambda: renders.append(1) or orig()

        class FakeClient:
            def drain(self):
                return [("message", chat.ChatMessage(
                    f"친구{i}", f"메시지 {i}", msg_id=f"m{i}"))
                    for i in range(50)]

        app.chat_client = FakeClient()
        app._poll_chat()
        self.assertEqual(len(app._chat_messages), 50)
        self.assertEqual(len(renders), 1)     # 50개 와도 한 번만 그린다


class TreeDrawCoalesceTest(FakeTkUiTest):
    def test_drag_draws_coalesced(self):
        app = self.app
        app.view_mode = "tree"
        app._tree_draw_job = None
        jobs = []
        orig_after = self.root.after
        self.root.after = lambda ms, fn=None, *a: jobs.append((ms, fn)) or "job"
        try:
            for _ in range(10):
                app._schedule_tree_draw()
        finally:
            self.root.after = orig_after
        self.assertEqual(len(jobs), 1)        # 몰려도 예약은 하나
        self.assertEqual(jobs[0][0], 16)


if __name__ == "__main__":
    unittest.main()
