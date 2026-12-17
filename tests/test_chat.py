# -*- coding: utf-8 -*-
"""💬 대화(ntfy.sh 채팅) 테스트 — 네트워크 없이 인코딩/큐/UI 배선 검사."""

import json
import os
import sys
import threading
import unittest
import urllib.error

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from poe2_helper import chat, decor  # noqa: E402
from ui_fixture import FakeTkUiTest  # noqa: E402


def ntfy_line(payload_dict):
    event = {"event": "message", "topic": chat.TOPIC,
             "message": json.dumps(payload_dict, ensure_ascii=False)}
    return (json.dumps(event, ensure_ascii=False) + "\n").encode("utf-8")


class EncodeDecodeTest(unittest.TestCase):
    def test_roundtrip_korean(self):
        msg, payload = chat.encode_message("까망이", "안녕! 빌드 뭐 써?")
        self.assertTrue(msg.mine)
        decoded = chat.decode_payload(ntfy_line(json.loads(payload)))
        self.assertIsNotNone(decoded)
        self.assertEqual(decoded.nickname, "까망이")
        self.assertEqual(decoded.text, "안녕! 빌드 뭐 써?")
        self.assertEqual(decoded.msg_id, msg.msg_id)
        self.assertFalse(decoded.mine)
        self.assertEqual(decoded.format(), "까망이: 안녕! 빌드 뭐 써?")

    def test_payload_only_nickname_and_text(self):
        _msg, payload = chat.encode_message("닉", "내용")
        data = json.loads(payload)
        self.assertEqual(set(data), {"v", "id", "n", "t"})

    def test_empty_message_rejected(self):
        for raw in ("", "   ", "\n\t", None):
            with self.assertRaises(ValueError):
                chat.encode_message("닉", raw)

    def test_length_limit_and_newlines(self):
        msg, _ = chat.encode_message("닉", "가" * 900)
        self.assertEqual(len(msg.text), chat.MAX_MESSAGE_LEN)
        msg, _ = chat.encode_message("닉", "첫줄\n둘째줄")
        self.assertEqual(msg.text, "첫줄 둘째줄")

    def test_nickname_sanitize(self):
        self.assertEqual(chat.sanitize_nickname(""), chat.DEFAULT_NICKNAME)
        self.assertEqual(chat.sanitize_nickname(None), chat.DEFAULT_NICKNAME)
        self.assertEqual(chat.sanitize_nickname("  a\nb  "), "a b")
        self.assertLessEqual(len(chat.sanitize_nickname("가" * 50)),
                             chat.MAX_NICKNAME_LEN)

    def test_decode_ignores_non_chat(self):
        self.assertIsNone(chat.decode_payload(b'{"event":"open"}\n'))
        self.assertIsNone(chat.decode_payload(b'{"event":"keepalive"}\n'))
        self.assertIsNone(chat.decode_payload(b"not json"))
        self.assertIsNone(chat.decode_payload(b""))
        self.assertIsNone(chat.decode_payload(None))
        # 우리 형식이 아닌 본문(토픽을 아는 남의 메시지)은 버린다
        self.assertIsNone(chat.decode_payload(ntfy_line({"hello": 1})))
        plain = {"event": "message", "message": "그냥 텍스트"}
        self.assertIsNone(chat.decode_payload(json.dumps(plain)))
        # 빈 본문도 버린다
        self.assertIsNone(chat.decode_payload(
            ntfy_line({"v": 1, "n": "닉", "t": "  "})))

    def test_trim_messages(self):
        msgs = [chat.ChatMessage("닉", str(i)) for i in range(250)]
        trimmed = chat.trim_messages(msgs)
        self.assertEqual(len(trimmed), chat.MAX_DISPLAY)
        self.assertEqual(trimmed[0].text, "50")
        self.assertEqual(trimmed[-1].text, "249")

    def test_topic_is_long_and_fixed(self):
        self.assertTrue(chat.TOPIC.startswith("poe2-helper-chat-"))
        self.assertGreaterEqual(len(chat.TOPIC), 30)


class FakeResponse:
    def __init__(self, lines=(), body=b""):
        self._lines = list(lines)
        self._body = body
        self.closed = False

    def __iter__(self):
        return iter(self._lines)

    def read(self):
        return self._body

    def close(self):
        self.closed = True


class ChatClientTest(unittest.TestCase):
    def test_subscribe_delivers_messages_via_queue(self):
        _msg, payload = chat.encode_message("친구", "하이")
        lines = [b'{"event":"open"}\n', ntfy_line(json.loads(payload))]
        requests = []

        def opener(request, timeout):
            requests.append(request)
            return FakeResponse(lines)

        client = chat.ChatClient(opener=opener, reconnect_wait=60)
        self.assertTrue(client.start())
        self.assertFalse(client.start())  # 이미 연결 중
        got = chat.wait_for_event(client, "message", timeout=5)
        client.stop()
        self.assertIsNotNone(got)
        self.assertEqual(got.format(), "친구: 하이")
        self.assertIn(chat.TOPIC, requests[0].full_url)
        self.assertIn("/json", requests[0].full_url)

    def test_publish_posts_json_body(self):
        captured = {}

        def opener(request, timeout):
            captured["url"] = request.full_url
            captured["data"] = request.data
            captured["method"] = request.get_method()
            return FakeResponse(body=b'{"id":"x"}')

        client = chat.ChatClient(opener=opener)
        msg = client.publish("나", "보낸다")
        self.assertEqual(captured["method"], "POST")
        self.assertTrue(captured["url"].endswith("/" + chat.TOPIC))
        data = json.loads(captured["data"])
        self.assertEqual(data["n"], "나")
        self.assertEqual(data["t"], "보낸다")
        self.assertEqual(data["id"], msg.msg_id)

    def test_network_error_goes_to_queue_not_raise(self):
        def opener(request, timeout):
            raise urllib.error.URLError("연결 거부")

        client = chat.ChatClient(opener=opener, reconnect_wait=60)
        client.start()
        err = chat.wait_for_event(client, "error", timeout=5)
        client.stop()
        self.assertIsNotNone(err)
        self.assertIn("연결이 끊겼어", err)

    def test_send_async_failure_event(self):
        def opener(request, timeout):
            raise urllib.error.URLError("오프라인")

        client = chat.ChatClient(opener=opener)
        msg = client.send_async("나", "안녕")
        self.assertEqual(msg.format(), "나: 안녕")  # 화면 표시용으로 바로 반환
        err = chat.wait_for_event(client, "error", timeout=5)
        self.assertIsNotNone(err)
        self.assertIn("못 보냈어", err)
        with self.assertRaises(ValueError):
            client.send_async("나", "   ")

    def test_drain_limit(self):
        client = chat.ChatClient(opener=lambda r, timeout: FakeResponse())
        for i in range(5):
            client.events.put(("status", str(i)))
        self.assertEqual(len(client.drain(limit=3)), 3)
        self.assertEqual(len(client.drain()), 2)
        self.assertEqual(client.drain(), [])


class ChatUiTest(FakeTkUiTest):
    def test_chat_tab_exists_and_panel_toggles(self):
        self.assertEqual(len(self.ui.VIEW_TABS), 6)
        self.assertIn("chat", self.ui.VIEW_MODES)
        self.assertIn("chat", self.app.view_buttons)
        self.assertFalse(self.app.chat_panel._mapped)
        self.app.set_view("chat")
        self.assertTrue(self.app.chat_panel._mapped)
        self.assertFalse(self.app.content_wrap._mapped)
        self.assertFalse(self.app.item_panel._mapped)
        self.app.set_view("build")
        self.assertFalse(self.app.chat_panel._mapped)
        self.assertTrue(self.app.content_wrap._mapped)

    def test_default_disconnected(self):
        # 탭을 열어도 자동으로 연결하지 않는다(기본 꺼짐).
        self.app.set_view("chat")
        self.assertIsNone(self.app.chat_client)
        self.assertIn("꺼져 있어", self.app.chat_status_var.get())

    def test_send_requires_connection_and_text(self):
        self.app.set_view("chat")
        self.app.chat_input_var.set("안녕")
        self.app.on_chat_send()
        self.assertIn("연결", self.app.chat_status_var.get())
        self.assertEqual(self.app._chat_messages, [])
        # 빈 메시지
        self.app.chat_input_var.set("   ")
        self.app.on_chat_send()
        self.assertIn("빈 메시지", self.app.chat_status_var.get())
        # 길이 초과
        self.app.chat_input_var.set("가" * (chat.MAX_MESSAGE_LEN + 1))
        self.app.on_chat_send()
        self.assertIn("자까지", self.app.chat_status_var.get())

    def test_send_and_receive_display_with_dedupe(self):
        sent = {}

        def opener(request, timeout):
            sent["data"] = request.data
            return FakeResponse(body=b"{}")

        client = chat.ChatClient(opener=opener)
        client._thread = threading.current_thread()  # running 으로 보이게
        self.app.chat_client = client
        self.app.set_view("chat")
        self.app.chat_nick_var.set("까망이")
        self.app.chat_input_var.set("첫 메시지")
        self.app.on_chat_send()
        self.assertEqual(self.app.chat_input_var.get(), "")
        self.assertIn("까망이: 첫 메시지", self.app.chat_text.get())
        # 닉네임이 설정에 저장됐다
        self.assertEqual(self.settings_file()["chat_nickname"], "까망이")

        # 내 메시지가 구독으로 되돌아와도 중복 표시하지 않는다
        mine = self.app._chat_messages[-1]
        echo = chat.ChatMessage(mine.nickname, mine.text, mine.msg_id)
        self.app._append_chat_message(echo)
        self.assertEqual(self.app.chat_text.get().count("첫 메시지"), 1)

        # 남의 메시지는 닉네임과 함께 표시된다
        self.app._append_chat_message(chat.ChatMessage("친구", "반가워", "id-1"))
        self.assertIn("친구: 반가워", self.app.chat_text.get())

    def test_message_cap_200(self):
        for i in range(230):
            self.app._append_chat_message(
                chat.ChatMessage("닉", f"메시지{i}", f"id-{i}"))
        self.assertEqual(len(self.app._chat_messages), chat.MAX_DISPLAY)
        text = self.app.chat_text.get()
        self.assertNotIn("메시지0\n", text)
        self.assertIn("메시지229", text)

    def test_nickname_restored_from_settings(self):
        self.write_settings({"chat_nickname": "저장된닉"})
        app = self.ui.DuelistHelperApp(self.ui.tk.Tk())
        try:
            self.assertEqual(app.chat_nickname, "저장된닉")
            self.assertEqual(app.chat_nick_var.get(), "저장된닉")
        finally:
            app.on_close()

    def test_queue_poll_updates_status_and_messages(self):
        client = chat.ChatClient(opener=lambda r, timeout: FakeResponse())
        self.app.chat_client = client
        client.events.put(("status", "연결됐어"))
        client.events.put(("message", chat.ChatMessage("친구", "큐 메시지", "q1")))
        client.events.put(("error", "연결이 끊겼어 (테스트)"))
        self.app._poll_chat()
        self.assertIn("친구: 큐 메시지", self.app.chat_text.get())
        self.assertIn("끊겼어", self.app.chat_status_var.get())

    def test_chat_widgets_visible_in_all_themes(self):
        # 채팅 입력칸/목록 글자가 전 테마(흰색 포함)에서 읽히는지 대비 검사
        for theme_id in decor.THEME_IDS:
            colors = decor.theme_colors(theme_id)
            self.assertGreaterEqual(
                decor.contrast_ratio(colors["text"], colors["alt"]), 4.5,
                theme_id)
            self.assertGreaterEqual(
                decor.contrast_ratio(colors["text"], colors["panel"]), 4.5,
                theme_id)
            self.assertGreaterEqual(
                decor.contrast_ratio(colors["dim"], colors["panel"]), 4.5,
                theme_id)
        # 흰색 테마로 바꿔도 채팅 위젯 색이 팔레트를 따라간다
        self.app.set_theme("white")
        white = decor.theme_colors("white")
        self.assertEqual(self.app.chat_input.options["bg"], white["alt"])
        self.assertEqual(self.app.chat_input.options["fg"], white["text"])
        self.assertEqual(self.app.chat_text.tags["chat_other"]["foreground"],
                         white["text"])


if __name__ == "__main__":
    unittest.main()
