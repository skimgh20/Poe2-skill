# -*- coding: utf-8 -*-
"""자동 업데이트 — GitHub Releases 에서 새 EXE 를 받아 교체한다.

동작
----
1. 시작할 때(백그라운드) 또는 업데이트 버튼을 눌렀을 때
   ``https://api.github.com/repos/skimgh20/Poe2-skill/releases/latest`` 를 조회한다.
2. 릴리스 태그(``v1.2.0``)가 지금 버전(``poe2_helper.__version__``)보다
   높으면 화면에 알린다.
3. 버튼을 누르면 릴리스에 첨부된 ``PoE2-Helper.exe`` 를
   지금 EXE 옆의 고유한 임시 파일(.tmp)로 받고, 그 폴더에 쓸 수
   없으면 ``%TEMP%`` 에 다시 받아서, 실행 중인 EXE 를
   ``.old.exe`` 로 이름 바꾼 뒤(윈도우는 실행 중 파일도 이름 변경은
   허용한다) 새 파일을 그 자리에 넣고 바로 다시 실행한다.
   옛 이름(PoE2-Duelist-Helper.exe)으로 실행 중이면 새 이름 자리에
   넣어서 파일이 두 개로 남지 않게 하고, 남은 옛 파일은 재시작한
   새 버전이 옛 프로세스 종료 뒤 재시도하며 정리한다. 배치 파일 방식은 실기기에서 재시작이 안 돼서 버렸다.

설정은 ``%APPDATA%\\PoE2Helper\\settings.json`` 에 따로 저장되므로
EXE 를 교체해도 등록 장비·캠페인 체크가 그대로 남는다.

네트워크 실패·릴리스 없음 같은 예외는 전부 잡아서 결과 객체로 돌려준다.
업데이트 확인 때문에 프로그램 실행이 막히는 일은 없다.
표준 라이브러리만 사용한다.
"""

from __future__ import annotations

import errno
import json
import os
import re
import shutil
import stat
import threading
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


def _remove_quietly(path: str) -> None:
    if not path:
        return
    try:
        os.remove(path)
    except OSError:
        pass


def update_log_path() -> str:
    return os.path.join(tempfile.gettempdir(), "poe2-update.log")


def _log(message: str) -> None:
    """업데이트 과정을 로그에 남긴다. 실패해도 업데이트를 막지 않는다."""
    try:
        stamp = time.strftime("%Y-%m-%d %H:%M:%S")
        with open(update_log_path(), "a", encoding="utf-8") as fh:
            fh.write(f"[{stamp}] {message}\n")
    except OSError:
        pass


def _error_detail(exc: BaseException) -> str:
    """화면과 로그에 남길 짧고 구체적인 오류 설명."""
    parts = [type(exc).__name__]
    code = getattr(exc, "code", None)
    if code is not None:
        parts.append(f"HTTP {code}")
    err_no = getattr(exc, "errno", None)
    if err_no is not None:
        parts.append(f"errno {err_no}")
    win_error = getattr(exc, "winerror", None)
    if win_error is not None:
        parts.append(f"WinError {win_error}")
    message = str(exc).strip()
    if message:
        parts.append(message)
    return " · ".join(parts)


class _DownloadStorageError(Exception):
    """로컬 파일 생성/쓰기 실패 — 다른 폴더로 재시도할 수 있다."""

    def __init__(self, path: str, cause: OSError):
        super().__init__(str(cause))
        self.path = path
        self.cause = cause


def _download_once(release: ReleaseInfo, dest_dir: str, opener=None,
                   progress: Optional[Callable[[int, int], None]] = None,
                   timeout: float = 60.0, dest_name: str = "") -> str:
    """한 폴더에 새 EXE 를 받는다.

    로컬 저장 실패는 _DownloadStorageError 로 올려 호출한 쪽이 다른
    폴더에 재시도하게 하고, 네트워크 실패는 저장 실패로 오인하지 않게
    바로 UpdateError 로 구분한다.
    """
    base_name = os.path.basename(dest_name) or (ASSET_NAME + ".update.tmp")
    dest = ""
    fd = None
    try:
        os.makedirs(dest_dir, exist_ok=True)
        # 고정 파일명을 쓰면 이전 찌꺼기나 백신 검사로 잠긴 .tmp 때문에
        # 바탕화면이 쓰기 가능해도 실패한다. 매번 고유한 이름을 쓴다.
        fd, dest = tempfile.mkstemp(
            prefix=base_name + ".poe2-update-", suffix=".tmp", dir=dest_dir)
    except OSError as exc:
        if fd is not None:
            try:
                os.close(fd)
            except OSError:
                pass
        _remove_quietly(dest)
        _log(f"download storage create failed dir={dest_dir} "
             f"error={_error_detail(exc)}")
        raise _DownloadStorageError(dest or dest_dir, exc) from exc

    _log(f"download start tag={release.tag} dest={dest} "
         f"expected_size={release.asset_size}")
    request = urllib.request.Request(release.asset_url, headers=HEADERS)
    open_url = opener or urllib.request.urlopen
    received = 0
    try:
        try:
            response = open_url(request, timeout=timeout)
        except Exception as exc:
            _log(f"download connect failed dest={dest} "
                 f"error={_error_detail(exc)}")
            raise UpdateError(
                "다운로드 연결에 실패했어. 인터넷 연결을 확인해줘. "
                f"(원인: {_error_detail(exc)} · 로그: {update_log_path()})"
            ) from exc

        try:
            out = os.fdopen(fd, "wb")
            fd = None
        except OSError as exc:
            try:
                response.close()
            except Exception:
                pass
            _log(f"download storage open failed dest={dest} "
                 f"error={_error_detail(exc)}")
            raise _DownloadStorageError(dest, exc) from exc

        with response, out:
            while True:
                try:
                    chunk = response.read(1024 * 256)
                except Exception as exc:
                    _log(f"download read failed dest={dest} "
                         f"received={received} error={_error_detail(exc)}")
                    raise UpdateError(
                        "다운로드가 중간에 끊겼어. 인터넷 연결을 확인하고 "
                        f"다시 눌러줘. (원인: {_error_detail(exc)} · "
                        f"로그: {update_log_path()})") from exc
                if not chunk:
                    break
                try:
                    out.write(chunk)
                except OSError as exc:
                    _log(f"download storage write failed dest={dest} "
                         f"received={received} error={_error_detail(exc)}")
                    raise _DownloadStorageError(dest, exc) from exc
                received += len(chunk)
                if progress is not None:
                    try:
                        progress(received, release.asset_size)
                    except Exception:
                        pass
    except BaseException:
        if fd is not None:
            try:
                os.close(fd)
            except OSError:
                pass
        _remove_quietly(dest)
        raise

    if release.asset_size and received != release.asset_size:
        _remove_quietly(dest)
        _log(f"download size mismatch dest={dest} received={received} "
             f"expected={release.asset_size}")
        raise UpdateError(
            f"다운로드가 중간에 끊겼어. ({received}/{release.asset_size}바이트 · "
            f"로그: {update_log_path()}) 다시 눌러줘.")
    try:
        with open(dest, "rb") as fh:
            magic = fh.read(2)
    except OSError as exc:
        _remove_quietly(dest)
        _log(f"download verify read failed dest={dest} "
             f"error={_error_detail(exc)}")
        raise UpdateError(
            "받은 파일을 확인할 수 없어서 중단했어. "
            f"(원인: {_error_detail(exc)} · 로그: {update_log_path()})") from exc
    if magic != b"MZ":
        _remove_quietly(dest)
        _log(f"download invalid exe dest={dest} magic={magic!r}")
        raise UpdateError(
            f"받은 파일이 EXE 형식이 아니야. 중단했어. (로그: {update_log_path()})")
    _log(f"download ok dest={dest} received={received}")
    return dest


def download_update(release: ReleaseInfo, dest_dir: str, opener=None,
                    progress: Optional[Callable[[int, int], None]] = None,
                    timeout: float = 60.0, dest_name: str = "",
                    fallback_dir: Optional[str] = None) -> str:
    """새 EXE 를 임시 파일로 받고 경로를 돌려준다.

    먼저 dest_dir(보통 EXE 옆)에 받고, 로컬 저장만 실패하면
    fallback_dir(기본 ``%TEMP%``)에 다시 받는다. 네트워크 실패는
    폴더를 바꿔도 소용없으므로 재시도하지 않는다.
    """
    if not _is_allowed_url(release.asset_url):
        _log(f"download rejected url={release.asset_url!r}")
        raise UpdateError(
            f"다운로드 주소가 이상해서 중단했어. (로그: {update_log_path()})")

    candidates = []
    for folder in (dest_dir,
                   tempfile.gettempdir() if fallback_dir is None
                   else fallback_dir):
        if not folder:
            continue
        absolute = os.path.abspath(folder)
        if os.path.normcase(absolute) not in [
                os.path.normcase(item) for item in candidates]:
            candidates.append(absolute)

    storage_errors = []
    for index, folder in enumerate(candidates):
        try:
            return _download_once(
                release, folder, opener=opener, progress=progress,
                timeout=timeout, dest_name=dest_name)
        except _DownloadStorageError as exc:
            storage_errors.append(exc)
            if index + 1 < len(candidates):
                _log(f"download fallback from={folder} "
                     f"to={candidates[index + 1]} "
                     f"error={_error_detail(exc.cause)}")

    details = "; ".join(
        f"{exc.path}: {_error_detail(exc.cause)}" for exc in storage_errors)
    _log(f"download storage failed everywhere {details}")
    raise UpdateError(
        "새 파일 저장에 실패했어. 프로그램 폴더와 임시 폴더 모두 쓸 수 "
        f"없었어. (원인: {details} · 로그: {update_log_path()})")


def target_exe_path(current_exe: str) -> str:
    """새 버전이 들어갈 자리.

    옛 이름으로 실행 중이면 새 이름 자리로 옮겨 파일이 두 개로 남지
    않게 한다. 그 외 이름(사용자가 바꾼 이름 등)은 그 자리를 그대로
    교체한다.
    """
    current = os.path.abspath(current_exe)
    if os.path.basename(current).lower() == LEGACY_ASSET_NAME.lower():
        return os.path.join(os.path.dirname(current), ASSET_NAME)
    return current


def _restart_env() -> dict:
    """새 버전을 독립 프로세스로 띄우기 위한 환경변수.

    PyInstaller onefile 은 ``_PYI_*`` 환경변수로 부모-자식 프로세스를
    구분한다. 이걸 그대로 상속하면 새 버전이 옛 앱의 하위 프로세스로
    취급돼 옛 ``_MEI`` 임시 폴더를 공유하고, 옛 앱이 종료할 때 그
    폴더를 못 지워 "Failed to remove temporary directory" 경고창이 뜬다.
    공식 방법인 ``PYINSTALLER_RESET_ENVIRONMENT=1`` 을 켜고, 옛
    PyInstaller 호환을 위해 내부 변수도 함께 제거한다.
    """
    env = {key: value for key, value in os.environ.items()
           if not key.startswith("_PYI_") and key != "_MEIPASS2"}
    env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
    return env


def _launch(exe_path: str, popen=None) -> None:
    run = popen or subprocess.Popen
    kwargs = {"cwd": os.path.dirname(os.path.abspath(exe_path)) or ".",
              "env": _restart_env(),
              "stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL,
              "stderr": subprocess.DEVNULL, "close_fds": True}
    if os.name == "nt":
        # 부모(옛 앱)가 종료해도 새 앱이 같이 죽지 않게 분리한다.
        kwargs["creationflags"] = (
            getattr(subprocess, "DETACHED_PROCESS", 0)
            | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0))
    run([exe_path], **kwargs)


def _move_new_file(new_exe: str, target: str) -> None:
    """새 파일을 제자리로 옮긴다. %TEMP% 가 다른 드라이브여도 된다."""
    try:
        os.replace(new_exe, target)
        return
    except OSError as exc:
        if exc.errno != errno.EXDEV:
            raise
        _log(f"move cross-device new={new_exe} target={target} "
             f"error={_error_detail(exc)}")

    target_dir = os.path.dirname(os.path.abspath(target)) or "."
    fd, staged = tempfile.mkstemp(
        prefix=os.path.basename(target) + ".poe2-update-",
        suffix=".tmp", dir=target_dir)
    try:
        with os.fdopen(fd, "wb") as out, open(new_exe, "rb") as source:
            shutil.copyfileobj(source, out, length=1024 * 256)
        os.replace(staged, target)
    except BaseException:
        _remove_quietly(staged)
        raise
    _remove_quietly(new_exe)


def replace_and_restart(new_exe: str, current_exe: Optional[str] = None,
                        popen=None) -> str:
    """새 파일을 제자리에 넣고 바로 다시 실행한다. 들어간 경로를 돌려준다.

    실행 중인 EXE 는 덮어쓸 수 없지만 이름 변경은 된다. 그래서
    지금 파일 → ``.old.exe`` 로 치우고, 새 파일 → 제자리로 넣은 뒤
    새 파일을 실행한다. 중간에 실패하면 원래대로 되돌린다.
    ``.old.exe`` 는 다음 시작 때 cleanup_leftovers 가 지운다.
    """
    current = os.path.abspath(current_exe or current_exe_path())
    target = target_exe_path(current)
    backup = current + ".old.exe"
    _log(f"replace start current={current} target={target} new={new_exe}")
    _remove_quietly(backup)
    try:
        os.rename(current, backup)
    except OSError as exc:
        _log(f"rename current failed: {exc!r}")
        raise UpdateError(
            "지금 파일을 치울 수 없어서 업데이트를 중단했어. "
            f"(원인: {_error_detail(exc)} · 로그: {update_log_path()})") from exc
    try:
        # 제자리에 옛 복사본이 있어도 덮어쓴다(파일 두 개 방지).
        # %TEMP% 폴백 파일이 다른 드라이브에 있어도 복사해서 넣는다.
        _move_new_file(new_exe, target)
    except OSError as exc:
        _log(f"move new failed: {exc!r}")
        try:
            os.rename(backup, current)
        except OSError as rollback_exc:
            _log(f"rollback failed: {rollback_exc!r}")
        raise UpdateError(
            "새 파일을 제자리에 넣을 수 없어서 업데이트를 중단했어. "
            f"(원인: {_error_detail(exc)} · 로그: {update_log_path()})") from exc
    _log("replaced ok, launching new exe")
    try:
        _launch(target, popen=popen)
    except Exception as exc:
        _log(f"launch failed: {exc!r}")
        # 새 파일이 안 뜨면 옛 파일로 되돌리고 지금 앱은 계속 쓴다.
        _remove_quietly(target)
        try:
            os.rename(backup, current)
        except OSError as rollback_exc:
            _log(f"rollback failed: {rollback_exc!r}")
        raise UpdateError(
            "새 버전을 실행할 수 없어서 업데이트를 중단했어. "
            f"(원인: {_error_detail(exc)} · 로그: {update_log_path()})") from exc
    _log("launched ok")
    return target


def _cleanup_targets(current: str) -> list:
    """정리 대상 경로 목록. 실행 중인 파일 자체는 빼고 돌려준다."""
    folder = os.path.dirname(current)
    names = [ASSET_NAME + ".old.exe", LEGACY_ASSET_NAME + ".old.exe",
             ASSET_NAME + ".update.exe", LEGACY_ASSET_NAME + ".update.exe",
             ASSET_NAME + ".update.tmp", LEGACY_ASSET_NAME + ".update.tmp",
             os.path.basename(current) + ".old.exe",
             os.path.basename(current) + ".update.tmp"]
    # 옛 이름으로 실행 중이 아니면 옆에 남은 옛 이름 복사본도 정리한다.
    # 새 이름이든 사용자가 바꾼 이름이든, 옛 이름 파일은 구버전 찌꺼기다.
    if os.path.basename(current).lower() != LEGACY_ASSET_NAME.lower():
        names.append(LEGACY_ASSET_NAME)
    # 고유 이름으로 받은 임시 파일 찌꺼기도 정리한다. 접두사가 정확히
    # 맞는 .tmp 만 건드리고, 다른 파일은 그대로 둔다.
    prefixes = tuple(
        name + ".poe2-update-"
        for name in {ASSET_NAME, LEGACY_ASSET_NAME,
                     os.path.basename(current),
                     ASSET_NAME + ".update.tmp",
                     LEGACY_ASSET_NAME + ".update.tmp",
                     os.path.basename(current) + ".update.tmp"})
    try:
        for name in os.listdir(folder):
            if name.startswith(prefixes) and name.endswith(".tmp"):
                names.append(name)
    except OSError as exc:
        _log(f"cleanup list failed folder={folder} "
             f"error={_error_detail(exc)}")
    targets = []
    for name in dict.fromkeys(names):
        path = os.path.join(folder, name)
        if os.path.abspath(path).lower() == current.lower():
            continue
        targets.append(path)
    return targets


def _try_remove(path: str) -> bool:
    """파일 하나를 지운다. 없으면 성공으로 본다. 읽기 전용이면 풀고 재시도."""
    try:
        os.remove(path)
        return True
    except FileNotFoundError:
        return True
    except OSError:
        pass
    # 읽기 전용 속성이면 삭제가 막힌다 — 속성을 풀고 한 번 더 시도한다.
    try:
        os.chmod(path, stat.S_IWRITE)
        os.remove(path)
        return True
    except FileNotFoundError:
        return True
    except OSError:
        return False


def cleanup_leftovers(exe_path: Optional[str] = None, retries: int = 1,
                      delay: float = 2.0, sleep=None) -> list:
    """업데이트 찌꺼기와 옛 이름 복사본을 정리한다. 지운 경로 목록 반환.

    - ``.old.exe`` / ``.update.exe`` / ``.update.tmp`` 찌꺼기
    - 옛 이름으로 실행 중이 아닐 때 옆에 남은 옛 이름 파일
      (같은 폴더의 정확한 옛 이름만. 다른 파일은 건드리지 않는다)

    업데이트 직후 재시작한 새 버전이 이걸 부르면, 옛 프로세스가 아직
    살아 있어 ``.old.exe`` 가 잠겨 삭제가 실패한다(옛 앱은 약 2초 뒤
    강제 종료된다). 그래서 한 번만 시도하면 찌꺼기가 영영 남는다.
    retries 만큼 delay 간격으로 다시 시도해 옛 프로세스가 죽은 뒤에
    지운다. 실행 중인 파일 자체는 지우지 않는다.
    """
    if exe_path is None:
        if not is_frozen():
            return []
        exe_path = current_exe_path()
    current = os.path.abspath(exe_path)
    wait = sleep or time.sleep
    removed = []
    for attempt in range(max(1, retries)):
        remaining = []
        for path in _cleanup_targets(current):
            if not os.path.exists(path):
                continue
            if _try_remove(path):
                removed.append(path)
                _log(f"cleanup removed {path}")
            else:
                remaining.append(path)
        if not remaining:
            break
        if attempt + 1 < max(1, retries):
            wait(delay)
        else:
            _log(f"cleanup gave up remaining={remaining}")
    return removed


def cleanup_leftovers_async(exe_path: Optional[str] = None,
                            retries: int = 15, delay: float = 2.0):
    """정리를 백그라운드 스레드에서 재시도하며 돌린다. 스레드 반환.

    시작 화면을 막지 않으면서, 옛 프로세스가 죽고 백신 검사가 끝날
    때까지(최대 약 30초) 찌꺼기 삭제를 계속 시도한다.
    """
    if exe_path is None and not is_frozen():
        return None

    def work():
        try:
            cleanup_leftovers(exe_path, retries=retries, delay=delay)
        except Exception as exc:  # 정리 실패가 앱을 죽이면 안 된다
            _log(f"cleanup async failed error={_error_detail(exc)}")

    thread = threading.Thread(target=work, daemon=True,
                              name="poe2-cleanup")
    thread.start()
    return thread


def apply_update(release: ReleaseInfo, opener=None,
                 progress: Optional[Callable[[int, int], None]] = None,
                 exe_path: Optional[str] = None, popen=None) -> str:
    """새 EXE 를 받아 제자리에 넣고 다시 실행한다.

    호출한 쪽은 바로 종료해야 한다(새 버전이 이미 떠 있다).
    새 버전이 들어간 경로를 돌려준다.
    """
    if exe_path is None:
        if not is_frozen():
            raise UpdateError(
                "자동 업데이트는 EXE 로 실행할 때만 돼. "
                f"릴리스 페이지에서 받아줘: {release.html_url or RELEASES_URL}")
        exe_path = current_exe_path()
    exe_path = os.path.abspath(exe_path)
    dest_dir = os.path.dirname(exe_path) or "."
    target = target_exe_path(exe_path)
    _log(f"apply {release.tag} current={exe_path} target={target}")
    new_exe = download_update(
        release, dest_dir, opener=opener, progress=progress,
        dest_name=os.path.basename(target) + ".update.tmp",
        fallback_dir=tempfile.gettempdir())
    try:
        return replace_and_restart(new_exe, current_exe=exe_path, popen=popen)
    except UpdateError:
        _remove_quietly(new_exe)
        raise
