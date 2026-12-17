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
   임시 폴더의 백업 파일로 이름 바꾼 뒤(윈도우는 실행 중 파일도 이름
   변경은 허용한다) 새 파일을 그 자리에 넣고 바로 다시 실행한다.
   백업을 EXE 옆(.old.exe)에 두면 옛 프로세스가 잠그는 동안 바탕화면에
   파일이 두 개로 보여서, 눈에 안 띄는 임시 폴더로 치운다(다른
   드라이브면 옆자리로 폴백). 옛 이름이나 브라우저 중복 다운로드
   복사본(``PoE2-Duelist-Helper (2).exe`` 등)으로 실행 중이면 새 이름
   자리에 넣어서 파일이 두 개로 남지 않게 하고, 남은 복사본·찌꺼기는
   재시작한 새 버전이 옛 프로세스 종료 뒤 오래 재시도하며 정리한다.
   배치 파일 방식은 실기기에서 재시작이 안 돼서 버렸다.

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
import uuid
from dataclasses import dataclass
from typing import Callable, Optional, Tuple

from . import __version__

REPO = "skimgh20/Poe2-skill"
API_URL = f"https://api.github.com/repos/{REPO}/releases/latest"
RELEASES_URL = f"https://github.com/{REPO}/releases"
ASSET_NAME = "PoE2-Helper.exe"
# 이름 바꾸기 전 릴리스 첨부 이름 — 옛 릴리스도 업데이트로 받을 수 있게 함께 찾는다.
LEGACY_ASSET_NAME = "PoE2-Duelist-Helper.exe"
# 임시 폴더에 치워 두는 옛 파일 백업 이름. 바탕화면에 .old.exe 가
# 보이지 않게 하고, 다음 시작 때 패턴으로 찾아 정리한다.
BACKUP_PREFIX = "poe2-helper-old-"
# 새 이름/옛 이름 + 브라우저 중복 다운로드 복사본 "(2)" 까지 인식한다.
# 정확한 이름만 보면 "PoE2-Duelist-Helper (2).exe" 를 옛 이름으로
# 못 알아채서 그 자리에 교체되고 복사본이 계속 남는다(실기기 확인).
_APP_EXE_RE = re.compile(
    r"^PoE2-(?:Duelist-)?Helper(?: \(\d+\))?\.exe$", re.IGNORECASE)
_LEGACY_EXE_RE = re.compile(
    r"^PoE2-Duelist-Helper(?: \(\d+\))?\.exe$", re.IGNORECASE)
# 찌꺼기: 앱 파일 이름 뒤에 .old.exe/.update.exe/.tmp 류가 붙은 것.
_LEFTOVER_RE = re.compile(
    r"^PoE2-(?:Duelist-)?Helper(?: \(\d+\))?\.exe"
    r"(?:\.old\.exe|\.update\.exe|\.update\.tmp"
    r"|\.poe2-update-.+\.tmp|\.update\.tmp\.poe2-update-.+\.tmp)$",
    re.IGNORECASE)


def _is_app_exe_name(name: str) -> bool:
    """새/옛 이름 또는 "(숫자)" 복사본인 앱 파일 이름인지."""
    return bool(_APP_EXE_RE.match(os.path.basename(name or "")))


def _is_legacy_exe_name(name: str) -> bool:
    return bool(_LEGACY_EXE_RE.match(os.path.basename(name or "")))


def _is_leftover_name(name: str) -> bool:
    return bool(_LEFTOVER_RE.match(os.path.basename(name or "")))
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

    옛 이름이나 "(숫자)" 복사본으로 실행 중이면 새 이름 자리로 옮겨
    파일이 두 개로 남지 않게 한다. 그 외 이름(사용자가 바꾼 이름 등)은
    그 자리를 그대로 교체한다.
    """
    current = os.path.abspath(current_exe)
    if _is_app_exe_name(current):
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
    # 실기기에서 _MEI 경고가 다시 뜨면 로그로 리셋 적용 여부를 가린다.
    # PYINSTALLER_RESET_ENVIRONMENT 는 PyInstaller 6.10+ 에서만 동작하므로
    # 워크플로에서 버전을 그 이상으로 고정한다.
    _log(f"launch {exe_path} pyinstaller_reset=1 "
         f"inherited_pyi_keys={sorted(k for k in os.environ if k.startswith('_PYI_'))}")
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


def _rename_current_to_backup(current: str,
                              backup_dir: Optional[str] = None) -> str:
    """실행 중인 지금 파일을 백업 자리로 치우고 그 경로를 돌려준다.

    1순위는 임시 폴더의 고유 이름이다. EXE 옆에 .old.exe 로 두면 옛
    프로세스(와 _MEI 경고창에 막힌 부트로더 부모)가 잠그는 동안
    바탕화면에 파일이 두 개로 보이고, 정리 재시도가 끝나면 영영 남는다.
    임시 폴더가 다른 드라이브면 이름 변경이 안 되므로 그때만 옆자리
    .old.exe 로 폴백한다.
    """
    folder = backup_dir or tempfile.gettempdir()
    backup = os.path.join(
        folder, f"{BACKUP_PREFIX}{uuid.uuid4().hex}.exe")
    try:
        os.makedirs(folder, exist_ok=True)
        os.rename(current, backup)
        _log(f"backup moved to temp {backup}")
        return backup
    except OSError as exc:
        _log(f"backup to temp failed dir={folder} "
             f"error={_error_detail(exc)}; falling back beside exe")
    backup = current + ".old.exe"
    _remove_quietly(backup)
    os.rename(current, backup)  # 실패하면 호출한 쪽이 중단 처리한다
    _log(f"backup beside exe {backup}")
    return backup


def _restore_backup(backup: str, current: str) -> None:
    """롤백: 백업을 원래 자리로 되돌린다. 다른 드라이브면 복사한다."""
    try:
        os.rename(backup, current)
        return
    except OSError as exc:
        _log(f"rollback rename failed backup={backup} current={current} "
             f"error={_error_detail(exc)}; trying copy")
    shutil.copyfile(backup, current)
    _remove_quietly(backup)


def replace_and_restart(new_exe: str, current_exe: Optional[str] = None,
                        popen=None, backup_dir: Optional[str] = None) -> str:
    """새 파일을 제자리에 넣고 바로 다시 실행한다. 들어간 경로를 돌려준다.

    실행 중인 EXE 는 덮어쓸 수 없지만 이름 변경은 된다. 그래서 지금
    파일을 임시 폴더 백업으로 치우고, 새 파일을 제자리(옛 이름·복사본
    이면 새 이름 자리)에 넣은 뒤 실행한다. 중간에 실패하면 원래대로
    되돌린다. 백업과 남은 복사본은 새 버전이 cleanup_leftovers 로 지운다.
    """
    current = os.path.abspath(current_exe or current_exe_path())
    target = target_exe_path(current)
    _log(f"replace start current={current} target={target} new={new_exe}")
    try:
        backup = _rename_current_to_backup(current, backup_dir=backup_dir)
    except OSError as exc:
        _log(f"rename current failed: {exc!r}")
        raise UpdateError(
            "지금 파일을 치울 수 없어서 업데이트를 중단했어. "
            f"(원인: {_error_detail(exc)} · 로그: {update_log_path()})") from exc
    try:
        # 제자리에 옛 복사본이 있어도 덮어쓴다(파일 두 개 방지).
        # %TEMP% 폴백 파일이 다른 드라이브에 있어도 복사해서 넣는다.
        try:
            _move_new_file(new_exe, target)
        except OSError:
            if os.path.normcase(target) == os.path.normcase(current):
                raise
            # 새 이름 자리의 복사본이 다른 인스턴스로 실행 중이라 잠겨
            # 있으면, 방금 비운 지금 자리에라도 넣어서 업데이트를 살린다.
            _log(f"move to target failed, falling back to current {current}")
            _move_new_file(new_exe, current)
            target = current
    except OSError as exc:
        _log(f"move new failed: {exc!r}")
        try:
            _restore_backup(backup, current)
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
            _restore_backup(backup, current)
        except OSError as rollback_exc:
            _log(f"rollback failed: {rollback_exc!r}")
        raise UpdateError(
            "새 버전을 실행할 수 없어서 업데이트를 중단했어. "
            f"(원인: {_error_detail(exc)} · 로그: {update_log_path()})") from exc
    _log(f"launched ok target={target} backup={backup}")
    return target


def _cleanup_targets(current: str) -> list:
    """정리 대상 경로 목록. 실행 중인 파일 자체는 빼고 돌려준다.

    EXE 폴더에서 새/옛 이름과 "(숫자)" 복사본, 그 .old/.tmp 찌꺼기를
    패턴으로 찾는다. 정확한 이름만 찾으면 브라우저가 붙인 "(2)" 복사본을
    못 지워 파일이 계속 쌓인다(실기기 확인). 자기 자신은 절대 넣지 않는다.
    임시 폴더의 옛 파일 백업(poe2-helper-old-*.exe)도 함께 정리한다.
    """
    folder = os.path.dirname(current)
    current_name = os.path.basename(current)
    targets = []

    def add(path):
        if os.path.abspath(path).lower() == current.lower():
            return  # 자기 자신은 절대 지우지 않는다
        if os.path.abspath(path).lower() not in [
                os.path.abspath(item).lower() for item in targets]:
            targets.append(path)

    try:
        names = os.listdir(folder)
    except OSError as exc:
        _log(f"cleanup list failed folder={folder} "
             f"error={_error_detail(exc)}")
        names = []
    for name in names:
        if name.lower() == current_name.lower():
            continue
        if _is_leftover_name(name):
            add(os.path.join(folder, name))
        elif _is_app_exe_name(name):
            # 복사본·옛 이름 파일은 구버전 찌꺼기다. 단, 정식 이름
            # (PoE2-Helper.exe)은 복사본으로 실행 중이어도 지우지 않는다.
            # 새로 받아 둔 최신 파일일 수 있어서, 업데이트 때 그 자리로
            # 합쳐지는 쪽이 안전하다. 자기 자신은 위에서 이미 제외했다.
            if name.lower() == ASSET_NAME.lower():
                continue
            add(os.path.join(folder, name))
        elif name.startswith(current_name + ".poe2-update-") \
                and name.endswith(".tmp"):
            add(os.path.join(folder, name))
    # 목록 조회가 실패해도 아는 찌꺼기 이름은 시도한다.
    for name in (ASSET_NAME + ".old.exe", LEGACY_ASSET_NAME + ".old.exe",
                 current_name + ".old.exe",
                 ASSET_NAME + ".update.tmp", LEGACY_ASSET_NAME + ".update.tmp"):
        if os.path.exists(os.path.join(folder, name)):
            add(os.path.join(folder, name))
    # 임시 폴더 백업 찌꺼기.
    temp_dir = tempfile.gettempdir()
    try:
        for name in os.listdir(temp_dir):
            if name.startswith(BACKUP_PREFIX) and name.endswith(".exe"):
                add(os.path.join(temp_dir, name))
    except OSError as exc:
        _log(f"cleanup temp list failed dir={temp_dir} "
             f"error={_error_detail(exc)}")
    return targets


def _try_remove(path: str):
    """파일 하나를 지운다. (성공 여부, 실패 원인) 반환. 없으면 성공."""
    try:
        os.remove(path)
        return True, ""
    except FileNotFoundError:
        return True, ""
    except OSError as exc:
        first_error = exc
    # 읽기 전용 속성이면 삭제가 막힌다 — 속성을 풀고 한 번 더 시도한다.
    try:
        os.chmod(path, stat.S_IWRITE)
        os.remove(path)
        return True, ""
    except FileNotFoundError:
        return True, ""
    except OSError as exc:
        return False, _error_detail(exc) + f" (first: {_error_detail(first_error)})"


def _schedule_delete_on_reboot(path: str) -> bool:
    """윈도우 재부팅 때 지워지게 예약한다. .old/.tmp 찌꺼기 전용.

    plain .exe 복사본에는 쓰지 않는다. 나중에 같은 자리에 새 버전이
    들어가면 재부팅 때 그 새 파일까지 지워질 수 있기 때문이다.
    """
    if os.name != "nt":
        return False
    if not (_is_leftover_name(path)
            or os.path.basename(path).startswith(BACKUP_PREFIX)):
        return False
    try:
        import ctypes
        move_file_delay_until_reboot = 0x4
        ok = ctypes.windll.kernel32.MoveFileExW(
            path, None, move_file_delay_until_reboot)
        _log(f"cleanup schedule delete on reboot path={path} ok={bool(ok)}")
        return bool(ok)
    except Exception as exc:
        _log(f"cleanup schedule delete failed path={path} "
             f"error={_error_detail(exc)}")
        return False


def cleanup_leftovers(exe_path: Optional[str] = None, retries: int = 1,
                      delay=2.0, sleep=None) -> list:
    """업데이트 찌꺼기와 복사본을 정리한다. 지운 경로 목록 반환.

    - 새/옛 이름과 "(숫자)" 복사본, 그 .old.exe/.tmp 찌꺼기
    - 임시 폴더의 옛 파일 백업
    - 실행 중인 파일 자체는 지우지 않는다

    업데이트 직후엔 옛 프로세스가 살아 있어 백업이 잠겨 있고, _MEI
    경고창에 막힌 부트로더 부모는 사용자가 확인할 때까지 안 죽을 수
    있다. 짧게 재시도하고 포기하면 찌꺼기가 영영 남으므로, 호출한 쪽이
    긴 재시도를 걸 수 있게 delay 에 시도 번호를 받는 함수도 받는다.
    실패 원인은 시도마다 로그에 남기고, 끝내 못 지운 .old/.tmp 는
    재부팅 때 지워지게 예약한다.
    """
    if exe_path is None:
        if not is_frozen():
            return []
        exe_path = current_exe_path()
    current = os.path.abspath(exe_path)
    wait = sleep or time.sleep
    removed = []
    remaining = []
    for attempt in range(max(1, retries)):
        remaining = []
        errors = {}
        for path in _cleanup_targets(current):
            if not os.path.exists(path):
                continue
            ok, error = _try_remove(path)
            if ok:
                removed.append(path)
                _log(f"cleanup removed {path}")
            else:
                remaining.append(path)
                errors[path] = error
        if not remaining:
            break
        _log(f"cleanup attempt {attempt + 1}/{max(1, retries)} "
             f"remaining={remaining} errors={errors}")
        if attempt + 1 < max(1, retries):
            wait(delay(attempt) if callable(delay) else delay)
    if remaining:
        _log(f"cleanup gave up remaining={remaining}")
        for path in remaining:
            if _is_leftover_name(path) or os.path.basename(
                    path).startswith(BACKUP_PREFIX):
                _schedule_delete_on_reboot(path)
    return removed


def cleanup_leftovers_async(exe_path: Optional[str] = None,
                            retries: int = 40, delay=None):
    """정리를 백그라운드 스레드에서 오래 재시도하며 돌린다. 스레드 반환.

    처음 30초는 2초 간격(옛 프로세스 종료 대기), 그 뒤에는 30초 간격으로
    약 13분까지 시도한다. 경고창·백신 검사로 잠금이 길어져도, 앱을
    켜 둔 채로 찌꺼기가 사라진다. 시작 화면은 막지 않는다.
    """
    if exe_path is None and not is_frozen():
        return None
    if delay is None:
        delay = lambda attempt: 2.0 if attempt < 15 else 30.0  # noqa: E731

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
