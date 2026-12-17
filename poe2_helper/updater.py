# -*- coding: utf-8 -*-
"""자동 업데이트 — GitHub Releases 에서 새 EXE 를 받아 교체한다.

동작
----
1. 시작할 때(백그라운드) 또는 업데이트 버튼을 눌렀을 때
   ``https://api.github.com/repos/skimgh20/Poe2-skill/releases/latest`` 를 조회한다.
2. 릴리스 태그(``v1.2.0``)가 지금 버전(``poe2_helper.__version__``)보다
   높으면 화면에 알린다.
3. 버튼을 누르면 릴리스에 첨부된 ``PoE2-Helper.exe`` 를
   지금 EXE 옆에 임시 파일로 받고, 종료 후 교체·재시작하는 배치 파일을
   띄운 뒤 앱을 종료한다. 실행 중인 EXE 는 윈도우에서 덮어쓸 수 없어서
   이 방식을 쓴다.

설정은 ``%APPDATA%\\PoE2Helper\\settings.json`` 에 따로 저장되므로
EXE 를 교체해도 등록 장비·캠페인 체크가 그대로 남는다.

네트워크 실패·릴리스 없음 같은 예외는 전부 잡아서 결과 객체로 돌려준다.
업데이트 확인 때문에 프로그램 실행이 막히는 일은 없다.
표준 라이브러리만 사용한다.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Callable, Optional, Tuple

from . import __version__

REPO = "skimgh20/Poe2-skill"
API_URL = f"https://api.github.com/repos/{REPO}/releases/latest"
RELEASES_URL = f"https://github.com/{REPO}/releases"
ASSET_NAME = "PoE2-Helper.exe"
# 이름 바꾸기 전 릴리스 첨부 이름 — 옛 릴리스도 업데이트로 받을 수 있게 함께 찾는다.
LEGACY_ASSET_NAME = "PoE2-Duelist-Helper.exe"
HEADERS = {
    "Accept": "application/vnd.github+json",
    "User-Agent": f"Poe2-skill/{__version__} (github.com/{REPO})",
}
# 릴리스 첨부 파일은 github.com → *.githubusercontent.com 으로 리다이렉트된다.
_ALLOWED_HOSTS = ("github.com", "githubusercontent.com")


class UpdateError(Exception):
    """사용자에게 그대로 보여줄 수 있는 한국어 오류 메시지."""


@dataclass
class ReleaseInfo:
    tag: str                 # 예: "v1.2.0"
    version: str             # 예: "1.2.0"
    asset_url: str           # EXE 다운로드 주소
    asset_size: int = 0      # 바이트 (모르면 0)
    html_url: str = ""       # 릴리스 페이지


@dataclass
class UpdateCheck:
    # status: "update" | "latest" | "no_release" | "error"
    status: str
    release: Optional[ReleaseInfo] = None
    message: str = ""


# ---------------------------------------------------------------------------
# 버전 비교
# ---------------------------------------------------------------------------

def parse_version(text) -> Optional[Tuple[int, ...]]:
    """``v1.2.3`` → ``(1, 2, 3)``. 숫자가 아니면 None."""
    if not text:
        return None
    cleaned = str(text).strip().lstrip("vV")
    # "1.2.0-beta" 같은 꼬리는 떼고 숫자 부분만 본다.
    cleaned = re.split(r"[-+]", cleaned, maxsplit=1)[0]
    parts = cleaned.split(".")
    numbers = []
    for part in parts:
        if not part.isdigit():
            return None
        numbers.append(int(part))
    return tuple(numbers) if numbers else None


def is_newer(latest, current) -> bool:
    """latest 가 current 보다 높은 버전인지. 해석 불가면 False(조용히 넘어감)."""
    new = parse_version(latest)
    old = parse_version(current)
    if new is None or old is None:
        return False
    length = max(len(new), len(old))
    new += (0,) * (length - len(new))
    old += (0,) * (length - len(old))
    return new > old


# ---------------------------------------------------------------------------
# 릴리스 조회
# ---------------------------------------------------------------------------

def _is_allowed_url(url: str) -> bool:
    try:
        parsed = urllib.parse.urlparse(url)
    except ValueError:
        return False
    if parsed.scheme != "https":
        return False
    host = (parsed.hostname or "").lower()
    return any(host == allowed or host.endswith("." + allowed)
               for allowed in _ALLOWED_HOSTS)


def _release_from_payload(payload) -> Optional[ReleaseInfo]:
    """GitHub API 응답에서 EXE 첨부가 있는 릴리스 정보만 뽑는다."""
    if not isinstance(payload, dict):
        return None
    tag = str(payload.get("tag_name") or "")
    if parse_version(tag) is None:
        return None
    assets = [a for a in payload.get("assets") or [] if isinstance(a, dict)]
    # 새 이름을 먼저 찾고, 없으면 옛 이름 첨부도 받는다(이름 교체 과도기).
    assets.sort(key=lambda a: 0 if a.get("name") == ASSET_NAME else 1)
    for asset in assets:
        if asset.get("name") not in (ASSET_NAME, LEGACY_ASSET_NAME):
            continue
        url = str(asset.get("browser_download_url") or "")
        if not _is_allowed_url(url):
            return None
        try:
            size = int(asset.get("size") or 0)
        except (TypeError, ValueError):
            size = 0
        return ReleaseInfo(
            tag=tag,
            version=tag.lstrip("vV"),
            asset_url=url,
            asset_size=size,
            html_url=str(payload.get("html_url") or RELEASES_URL),
        )
    return None


def check_for_update(current_version: str = __version__, opener=None,
                     timeout: float = 10.0) -> UpdateCheck:
    """최신 릴리스를 확인한다. 어떤 실패도 예외로 던지지 않는다."""
    open_url = opener or urllib.request.urlopen
    request = urllib.request.Request(API_URL, headers=HEADERS)
    try:
        with open_url(request, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return UpdateCheck("no_release", message="아직 릴리스가 없어.")
        return UpdateCheck("error",
                           message=f"업데이트 확인 실패({exc.code}) — 나중에 다시 눌러줘.")
    except Exception:
        return UpdateCheck("error",
                           message="업데이트 확인 실패 — 인터넷 연결을 확인해줘.")
    release = _release_from_payload(payload)
    if release is None:
        return UpdateCheck("no_release",
                           message="릴리스에 EXE 파일이 없어서 업데이트할 수 없어.")
    if is_newer(release.version, current_version):
        return UpdateCheck(
            "update", release=release,
            message=f"새 버전 {release.tag} 가 나왔어. (지금 {current_version})")
    return UpdateCheck("latest", release=release,
                       message=f"최신 버전이야. (v{current_version})")


# ---------------------------------------------------------------------------
# 다운로드 + 교체
# ---------------------------------------------------------------------------

def is_frozen() -> bool:
    """PyInstaller EXE 로 실행 중인지."""
    return bool(getattr(sys, "frozen", False))


def current_exe_path() -> str:
    return os.path.abspath(sys.executable)


def download_update(release: ReleaseInfo, dest_dir: str, opener=None,
                    progress: Optional[Callable[[int, int], None]] = None,
                    timeout: float = 60.0) -> str:
    """새 EXE 를 dest_dir 에 임시 파일로 받고 경로를 돌려준다.

    받은 크기가 릴리스 정보와 다르거나 EXE 형식이 아니면 지우고 실패한다.
    """
    if not _is_allowed_url(release.asset_url):
        raise UpdateError("다운로드 주소가 이상해서 중단했어.")
    os.makedirs(dest_dir, exist_ok=True)
    dest = os.path.join(dest_dir, ASSET_NAME + ".update.exe")
    request = urllib.request.Request(release.asset_url, headers=HEADERS)
    open_url = opener or urllib.request.urlopen
    received = 0
    try:
        with open_url(request, timeout=timeout) as response, \
                open(dest, "wb") as out:
            while True:
                chunk = response.read(1024 * 256)
                if not chunk:
                    break
                out.write(chunk)
                received += len(chunk)
                if progress is not None:
                    progress(received, release.asset_size)
    except UpdateError:
        raise
    except OSError as exc:
        _remove_quietly(dest)
        raise UpdateError(
            "새 파일을 저장할 수 없어. 프로그램 폴더에 쓸 수 있는지 확인해줘."
        ) from exc
    except Exception as exc:
        _remove_quietly(dest)
        raise UpdateError("다운로드에 실패했어. 인터넷 연결을 확인해줘.") from exc

    if release.asset_size and received != release.asset_size:
        _remove_quietly(dest)
        raise UpdateError("다운로드가 중간에 끊겼어. 다시 눌러줘.")
    try:
        with open(dest, "rb") as fh:
            magic = fh.read(2)
    except OSError:
        magic = b""
    if magic != b"MZ":
        _remove_quietly(dest)
        raise UpdateError("받은 파일이 EXE 형식이 아니야. 중단했어.")
    return dest


def _remove_quietly(path: str) -> None:
    try:
        os.remove(path)
    except OSError:
        pass


def build_replace_script(current_exe: str = "", new_exe: str = "",
                         pid: int = 0) -> str:
    """앱 종료를 기다렸다가 EXE 를 교체하고 다시 실행하는 배치 내용.

    경로는 배치 파일에 직접 적지 않고 환경변수로 넘긴다. 한글·공백·% 가
    든 경로도 인코딩 문제 없이 그대로 전달되기 때문이다.
    PID 대기는 최대 60초까지만 한다. tasklist 출력에서 PID 숫자가 다른
    프로세스 번호의 일부와 겹치면 영원히 기다릴 수 있어서다. 그 뒤에는
    move 재시도가 파일 잠금 해제를 기다린다.
    모든 단계는 로그 파일(POE2_UPDATE_LOG)에 남긴다.
    """
    return (
        "@echo off\r\n"
        "setlocal\r\n"
        'set "CURRENT=%POE2_UPDATE_CURRENT%"\r\n'
        'set "NEW=%POE2_UPDATE_NEW%"\r\n'
        'set "DIR=%POE2_UPDATE_DIR%"\r\n'
        'set "LOG=%POE2_UPDATE_LOG%"\r\n'
        f'set "PID={int(pid)}"\r\n'
        'echo [%DATE% %TIME%] update start pid=%PID% >> "%LOG%"\r\n'
        'echo current="%CURRENT%" new="%NEW%" >> "%LOG%"\r\n'
        "set /a WAITED=0\r\n"
        ":wait_exit\r\n"
        'tasklist /FI "PID eq %PID%" /NH 2>nul | find "%PID%" >nul\r\n'
        "if errorlevel 1 goto replace_init\r\n"
        "set /a WAITED+=1\r\n"
        "if %WAITED% GEQ 60 goto replace_init\r\n"
        "ping -n 2 127.0.0.1 >nul\r\n"
        "goto wait_exit\r\n"
        ":replace_init\r\n"
        'echo [%DATE% %TIME%] waited %WAITED%s, replacing >> "%LOG%"\r\n'
        "set /a TRIES=0\r\n"
        ":replace\r\n"
        'move /y "%NEW%" "%CURRENT%" >> "%LOG%" 2>&1\r\n'
        "if not errorlevel 1 goto replaced\r\n"
        "set /a TRIES+=1\r\n"
        "if %TRIES% GEQ 60 goto failed\r\n"
        "ping -n 2 127.0.0.1 >nul\r\n"
        "goto replace\r\n"
        ":replaced\r\n"
        'echo [%DATE% %TIME%] replaced ok, restarting >> "%LOG%"\r\n'
        'start "" /D "%DIR%" "%CURRENT%"\r\n'
        'echo start errorlevel=%ERRORLEVEL% >> "%LOG%"\r\n'
        'del "%~f0" >nul 2>&1\r\n'
        "exit /b 0\r\n"
        ":failed\r\n"
        'echo [%DATE% %TIME%] replace FAILED after %TRIES% tries, '
        'starting old exe >> "%LOG%"\r\n'
        'start "" /D "%DIR%" "%CURRENT%"\r\n'
        'echo start errorlevel=%ERRORLEVEL% >> "%LOG%"\r\n'
        "exit /b 1\r\n"
    )


def update_log_path() -> str:
    return os.path.join(tempfile.gettempdir(), "poe2-update.log")


def launch_replacer(new_exe: str, current_exe: Optional[str] = None,
                    pid: Optional[int] = None, popen=None) -> str:
    """교체 배치 파일을 임시 폴더에 쓰고 띄운다. 배치 경로를 돌려준다."""
    current = current_exe or current_exe_path()
    script = build_replace_script(pid=pid or os.getpid())
    fd, bat_path = tempfile.mkstemp(prefix="poe2-update-", suffix=".bat")
    try:
        # 배치 내용은 ASCII 뿐이라 인코딩 문제가 없다(경로는 환경변수).
        with os.fdopen(fd, "w", encoding="ascii", newline="") as fh:
            fh.write(script)
    except OSError as exc:
        _remove_quietly(bat_path)
        raise UpdateError("업데이트 준비에 실패했어. 다시 눌러줘.") from exc
    env = dict(os.environ)
    env["POE2_UPDATE_CURRENT"] = current
    env["POE2_UPDATE_NEW"] = new_exe
    env["POE2_UPDATE_DIR"] = os.path.dirname(os.path.abspath(current)) or "."
    env["POE2_UPDATE_LOG"] = update_log_path()
    run = popen or subprocess.Popen
    kwargs = {"env": env, "stdin": subprocess.DEVNULL,
              "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    if os.name == "nt":
        # CREATE_NO_WINDOW 와 DETACHED_PROCESS 를 같이 주면 윈도우가
        # 프로세스 생성을 거부할 수 있어 DETACHED 쪽만 쓴다.
        # 부모(앱)가 종료해도 배치가 같이 죽지 않게 분리한다.
        kwargs["creationflags"] = (
            getattr(subprocess, "DETACHED_PROCESS", 0)
            | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0))
    log_before = _file_size(env["POE2_UPDATE_LOG"])
    try:
        proc = run(["cmd", "/c", bat_path], close_fds=True, **kwargs)
    except Exception as exc:
        _remove_quietly(bat_path)
        raise UpdateError("업데이트 실행에 실패했어. 다시 눌러줘.") from exc
    if popen is None:
        # 배치가 실제로 시작됐는지 로그 첫 줄로 확인한다. 안 떴으면
        # 앱을 종료시키지 않고 실패로 알린다.
        for _ in range(20):
            if _file_size(env["POE2_UPDATE_LOG"]) > log_before:
                break
            if proc is not None and proc.poll() is not None:
                break
            time.sleep(0.1)
        if _file_size(env["POE2_UPDATE_LOG"]) <= log_before:
            _remove_quietly(bat_path)
            raise UpdateError(
                "업데이트 실행에 실패했어. 다시 눌러줘. "
                f"(로그: {env['POE2_UPDATE_LOG']})")
    return bat_path


def _file_size(path: str) -> int:
    try:
        return os.path.getsize(path)
    except OSError:
        return 0


def apply_update(release: ReleaseInfo, opener=None,
                 progress: Optional[Callable[[int, int], None]] = None,
                 exe_path: Optional[str] = None, popen=None) -> str:
    """새 EXE 를 받아 교체 배치를 띄운다. 호출한 쪽은 바로 종료해야 한다."""
    if exe_path is None:
        if not is_frozen():
            raise UpdateError(
                "자동 업데이트는 EXE 로 실행할 때만 돼. "
                f"릴리스 페이지에서 받아줘: {release.html_url or RELEASES_URL}")
        exe_path = current_exe_path()
    dest_dir = os.path.dirname(os.path.abspath(exe_path)) or "."
    new_exe = download_update(release, dest_dir, opener=opener,
                              progress=progress)
    try:
        return launch_replacer(new_exe, current_exe=exe_path, popen=popen)
    except UpdateError:
        _remove_quietly(new_exe)
        raise
