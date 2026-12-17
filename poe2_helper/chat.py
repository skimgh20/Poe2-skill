# -*- coding: utf-8 -*-
"""사용자끼리 대화 — 무료 공개 pub/sub(ntfy.sh) 기반 채팅.

별도 서버 없이 ntfy.sh 토픽 하나를 공유한다. 표준 라이브러리(urllib)만
쓰므로 EXE 빌드에 외부 패키지가 필요 없다.

* 구독: ``GET https://ntfy.sh/<토픽>/json`` JSON 스트림을 백그라운드
  스레드에서 읽어 큐에 넣는다. UI 스레드는 큐만 비우므로 네트워크가
  느리거나 끊겨도 창이 멈추지 않는다.
* 발행: ``POST https://ntfy.sh/<토픽>`` 에 JSON 본문을 보낸다.
* 본문은 ``{"v": 1, "id": ..., "n": 닉네임, "t": 내용}`` 뿐이다.
  닉네임 말고 사용자 정보(설정·장비·IP 등)는 보내지 않는다.
* 토픽은 추측하기 어렵게 길게 정해 코드에 고정했다. 그래도 공개
  토픽이라, 토픽 이름을 아는 사람은 누구나 읽고 쓸 수 있다.
  개인정보는 채팅에 적지 않는 게 좋다.
* 기본은 꺼짐 — 사용자가 연결 버튼을 눌러야만 네트워크를 쓴다.
"""

from __future__ import annotations

import json
import queue
import re
import threading
import time
import urllib.error
import urllib.request
import uuid
from dataclasses import dataclass
from typing import Callable, List, Optional, Tuple

# 토픽 이름 — 추측하기 어렵게 랜덤 문자열을 붙였다(코드 고정).
TOPIC = "poe2-helper-chat-823ec63c928f8420a40c22b9"
BASE_URL = "https://ntfy.sh"

MAX_NICKNAME_LEN = 20
MAX_MESSAGE_LEN = 500
MAX_DISPLAY = 200          # 화면에 남기는 최근 메시지 수
DEFAULT_NICKNAME = "익명"

# 연결할 때 최근 몇 분치 메시지를 같이 받아온다(ntfy since 파라미터).
SINCE = "30m"
_RECONNECT_WAIT = 5.0      # 연결이 끊기면 이만큼 쉬고 다시 붙는다
_STREAM_TIMEOUT = 90       # keepalive(45초)보다 길게 — 조용한 방에서도 안 끊기게
_PUBLISH_TIMEOUT = 10

_CONTROL_RE = re.compile(r"[\x00-\x1f\x7f]")


@dataclass(frozen=True)
class ChatMessage:
    nickname: str
    text: str
    msg_id: str = ""
    mine: bool = False
    # ntfy 이벤트 시각(epoch 초). 연결할 때 불러오는 지난 메시지를
    # 새 메시지 알림으로 세지 않기 위해 쓴다. 모르면 0.
    time: float = 0.0

    def format(self) -> str:
        return format_message(self.nickname, self.text)


def sanitize_nickname(raw) -> str:
    """닉네임을 한 줄로 다듬는다. 비면 기본 닉네임."""
    nick = _CONTROL_RE.sub(" ", str(raw or "")).strip()
    nick = re.sub(r"\s+", " ", nick)[:MAX_NICKNAME_LEN].strip()
    return nick or DEFAULT_NICKNAME


def sanitize_text(raw) -> str:
    """메시지 본문을 다듬는다. 줄바꿈은 공백으로, 길이는 제한."""
    text = _CONTROL_RE.sub(" ", str(raw or ""))
    text = re.sub(r"\s+", " ", text).strip()
    return text[:MAX_MESSAGE_LEN].strip()


def format_message(nickname: str, text: str) -> str:
    return f"{sanitize_nickname(nickname)}: {sanitize_text(text)}"


def encode_message(nickname: str, text: str,
                   msg_id: Optional[str] = None) -> Tuple[ChatMessage, bytes]:
    """보낼 메시지를 (표시용 객체, 전송 바이트)로 만든다.

    빈 메시지는 ValueError. id 는 내 메시지가 구독 스트림으로 되돌아올 때
    중복 표시를 막는 용도라, 매번 새로 만든다(사용자 식별자가 아니다).
    """
    body = sanitize_text(text)
    if not body:
        raise ValueError("빈 메시지는 보낼 수 없어")
    msg = ChatMessage(sanitize_nickname(nickname), body,
                      msg_id or uuid.uuid4().hex, mine=True,
                      time=time.time())
    payload = {"v": 1, "id": msg.msg_id, "n": msg.nickname, "t": msg.text}
    return msg, json.dumps(payload, ensure_ascii=False).encode("utf-8")


def decode_payload(raw) -> Optional[ChatMessage]:
    """ntfy 이벤트 한 줄(JSON)을 ChatMessage 로 바꾼다.

    open/keepalive 같은 비메시지 이벤트, 깨진 JSON, 우리 형식이 아닌
    본문은 None 을 돌려 조용히 버린다.
    """
    if isinstance(raw, (bytes, bytearray)):
        try:
            raw = bytes(raw).decode("utf-8")
        except UnicodeDecodeError:
            return None
    if not isinstance(raw, str) or not raw.strip():
        return None
    try:
        event = json.loads(raw)
    except ValueError:
        return None
    if not isinstance(event, dict) or event.get("event") != "message":
        return None
    body = event.get("message")
    if not isinstance(body, str):
        return None
    try:
        payload = json.loads(body)
    except ValueError:
        return None
    if not isinstance(payload, dict) or payload.get("v") != 1:
        return None
    text = sanitize_text(payload.get("t"))
    if not text:
        return None
    msg_id = payload.get("id")
    event_time = event.get("time")
    return ChatMessage(
        sanitize_nickname(payload.get("n")), text,
        msg_id if isinstance(msg_id, str) else "",
        time=float(event_time) if isinstance(event_time, (int, float)) else 0.0)


def trim_messages(messages: List[ChatMessage],
                  limit: int = MAX_DISPLAY) -> List[ChatMessage]:
    """최근 limit 개만 남긴다."""
    if limit <= 0:
        return []
    return messages[-limit:]


# 큐 이벤트: ("message", ChatMessage) / ("status", str) / ("error", str)
ChatEvent = Tuple[str, object]
Opener = Callable[..., object]


def _default_opener(request, timeout):
    return urllib.request.urlopen(request, timeout=timeout)


class ChatClient:
    """ntfy 구독/발행 클라이언트. 네트워크 작업은 전부 백그라운드 스레드.

    opener 를 갈아끼우면 네트워크 없이 테스트할 수 있다.
    opener(request, timeout) 은 응답 객체를 돌려줘야 하고, 구독 응답은
    줄 단위 반복(iterable of bytes)과 close() 를 지원해야 한다.
    """

    def __init__(self, topic: str = TOPIC, base_url: str = BASE_URL,
                 opener: Optional[Opener] = None,
                 reconnect_wait: float = _RECONNECT_WAIT) -> None:
        self.topic = topic
        self.base_url = base_url.rstrip("/")
        self._opener = opener or _default_opener
        self._reconnect_wait = reconnect_wait
        self.events: "queue.Queue[ChatEvent]" = queue.Queue()
        self._stop = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._response = None
        self._lock = threading.Lock()

    # ------------------------------------------------------------------ 상태
    @property
    def running(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    def subscribe_url(self) -> str:
        return f"{self.base_url}/{self.topic}/json?since={SINCE}"

    def publish_url(self) -> str:
        return f"{self.base_url}/{self.topic}"

    # ------------------------------------------------------------------ 연결
    def start(self) -> bool:
        """구독을 시작한다. 이미 연결 중이면 False."""
        with self._lock:
            if self.running:
                return False
            self._stop.clear()
            self._thread = threading.Thread(
                target=self._subscribe_loop, name="poe2-chat", daemon=True)
            self._thread.start()
            return True

    def stop(self) -> None:
        """구독을 끊는다. 읽고 있는 응답을 닫아 스레드를 깨운다."""
        self._stop.set()
        response, self._response = self._response, None
        if response is not None:
            try:
                response.close()
            except Exception:
                pass

    def _request(self, url: str, data: Optional[bytes] = None):
        headers = {"User-Agent": "PoE2-Helper"}
        if data is not None:
            headers["Content-Type"] = "application/json; charset=utf-8"
        return urllib.request.Request(url, data=data, headers=headers)

    def _subscribe_loop(self) -> None:
        while not self._stop.is_set():
            try:
                request = self._request(self.subscribe_url())
                response = self._opener(request, timeout=_STREAM_TIMEOUT)
                self._response = response
                if self._stop.is_set():
                    self._close_quietly(response)
                    break
                self.events.put(("status", "연결됐어 · 최근 메시지를 불러오는 중"))
                for line in response:  # type: ignore[union-attr]
                    if self._stop.is_set():
                        break
                    msg = decode_payload(line)
                    if msg is not None:
                        self.events.put(("message", msg))
                self._close_quietly(response)
            except Exception as exc:  # 네트워크 오류로 프로그램이 죽으면 안 된다
                if not self._stop.is_set():
                    self.events.put(
                        ("error", f"연결이 끊겼어 ({_short_error(exc)}) · 다시 붙는 중"))
            finally:
                self._response = None
            if self._stop.is_set():
                break
            # 스트림이 조용히 끝난 경우도 잠시 쉬고 다시 붙는다.
            self._stop.wait(self._reconnect_wait)
        self.events.put(("status", "연결 끊김"))

    @staticmethod
    def _close_quietly(response) -> None:
        try:
            response.close()
        except Exception:
            pass

    # ------------------------------------------------------------------ 발행
    def publish(self, nickname: str, text: str) -> ChatMessage:
        """메시지를 동기 발행한다. 실패하면 예외를 그대로 올린다.

        UI 에서는 send_async 를 써서 창이 멈추지 않게 한다.
        """
        msg, payload = encode_message(nickname, text)
        request = self._request(self.publish_url(), data=payload)
        response = self._opener(request, timeout=_PUBLISH_TIMEOUT)
        try:
            read = getattr(response, "read", None)
            if callable(read):
                read()
        finally:
            self._close_quietly(response)
        return msg

    def send_async(self, nickname: str, text: str) -> ChatMessage:
        """검증 후 백그라운드로 발행한다. 빈 메시지는 ValueError.

        보낸 메시지는 바로 돌려줘서 화면에 먼저 띄우고, 발행 실패는
        큐의 ("error", ...) 이벤트로 알린다.
        """
        msg, payload = encode_message(nickname, text)

        def work() -> None:
            try:
                request = self._request(self.publish_url(), data=payload)
                response = self._opener(request, timeout=_PUBLISH_TIMEOUT)
                try:
                    read = getattr(response, "read", None)
                    if callable(read):
                        read()
                finally:
                    self._close_quietly(response)
            except Exception as exc:
                self.events.put(
                    ("error", f"메시지를 못 보냈어 ({_short_error(exc)})"))

        threading.Thread(target=work, name="poe2-chat-send",
                         daemon=True).start()
        return msg

    # ------------------------------------------------------------------ 큐
    def drain(self, limit: int = 100) -> List[ChatEvent]:
        """쌓인 이벤트를 최대 limit 개까지 꺼낸다(UI 폴링용)."""
        out: List[ChatEvent] = []
        for _ in range(limit):
            try:
                out.append(self.events.get_nowait())
            except queue.Empty:
                break
        return out


def _short_error(exc: Exception) -> str:
    if isinstance(exc, urllib.error.HTTPError):
        return f"HTTP {exc.code}"
    if isinstance(exc, urllib.error.URLError):
        reason = getattr(exc, "reason", exc)
        return str(reason)[:80] or "네트워크 오류"
    return (str(exc)[:80] or type(exc).__name__)


def wait_for_event(client: ChatClient, kind: str,
                   timeout: float = 5.0) -> Optional[object]:
    """테스트/점검용 — 특정 종류 이벤트가 올 때까지 기다린다."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            event_kind, payload = client.events.get(timeout=0.1)
        except queue.Empty:
            continue
        if event_kind == kind:
            return payload
    return None
