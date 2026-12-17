# -*- coding: utf-8 -*-
"""자동 업데이트(updater.py) 테스트 — 네트워크는 가짜 응답으로 대체한다."""

import errno
import io
import json
import os
import sys
import tempfile
import unittest
from unittest import mock
import urllib.error

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from poe2_helper import __version__, updater  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def release_payload(tag="v9.9.9", size=4, name=updater.ASSET_NAME,
                    url="https://github.com/skimgh20/Poe2-skill/releases/"
                        "download/v9.9.9/PoE2-Helper.exe"):
    return {
        "tag_name": tag,
        "html_url": "https://github.com/skimgh20/Poe2-skill/releases/tag/" + tag,
        "assets": [{"name": name, "browser_download_url": url, "size": size}],
    }


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
        return False


def opener_returning(payload):
    body = json.dumps(payload).encode("utf-8")
    return lambda request, timeout=None: FakeResponse(body)


class VersionTest(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(updater.parse_version("v1.2.3"), (1, 2, 3))
        self.assertEqual(updater.parse_version("1.2"), (1, 2))
        self.assertEqual(updater.parse_version("v1.2.0-beta"), (1, 2, 0))
        self.assertIsNone(updater.parse_version("최신"))
        self.assertIsNone(updater.parse_version(""))
        self.assertIsNone(updater.parse_version(None))

    def test_is_newer(self):
        self.assertTrue(updater.is_newer("1.2.0", "1.1.9"))
        self.assertTrue(updater.is_newer("v2.0", "1.9.9"))
        self.assertTrue(updater.is_newer("1.1.1", "1.1"))
        self.assertFalse(updater.is_newer("1.1.0", "1.1.0"))
        self.assertFalse(updater.is_newer("1.0.9", "1.1.0"))
        self.assertFalse(updater.is_newer("이상한값", "1.0.0"))


class CheckTest(unittest.TestCase):
    def test_update_available(self):
        result = updater.check_for_update(
            "1.1.0", opener=opener_returning(release_payload("v1.2.0")))
        self.assertEqual(result.status, "update")
        self.assertEqual(result.release.version, "1.2.0")
        self.assertIn("v1.2.0", result.message)

    def test_latest(self):
        result = updater.check_for_update(
            "1.2.0", opener=opener_returning(release_payload("v1.2.0")))
        self.assertEqual(result.status, "latest")

    def test_no_release_404(self):
        def opener(request, timeout=None):
            raise urllib.error.HTTPError(request.full_url, 404, "nf", {}, None)
        result = updater.check_for_update("1.1.0", opener=opener)
        self.assertEqual(result.status, "no_release")

    def test_network_error_is_quiet_result(self):
        def opener(request, timeout=None):
            raise OSError("offline")
        result = updater.check_for_update("1.1.0", opener=opener)
        self.assertEqual(result.status, "error")

    def test_missing_exe_asset(self):
        result = updater.check_for_update(
            "1.1.0",
            opener=opener_returning(release_payload(name="other.zip")))
        self.assertEqual(result.status, "no_release")

    def test_legacy_asset_name_still_found(self):
        # 이름 교체 전 릴리스(옛 첨부 이름)도 업데이트로 받을 수 있어야 한다.
        result = updater.check_for_update(
            "1.1.0",
            opener=opener_returning(
                release_payload("v1.2.0", name=updater.LEGACY_ASSET_NAME)))
        self.assertEqual(result.status, "update")

    def test_new_asset_name_preferred_over_legacy(self):
        payload = release_payload("v1.2.0", name=updater.LEGACY_ASSET_NAME)
        payload["assets"].append({
            "name": updater.ASSET_NAME,
            "browser_download_url": "https://github.com/skimgh20/Poe2-skill/"
                                    "releases/download/v1.2.0/PoE2-Helper.exe",
            "size": 4})
        result = updater.check_for_update(
            "1.1.0", opener=opener_returning(payload))
        self.assertEqual(result.status, "update")
        self.assertTrue(result.release.asset_url.endswith("PoE2-Helper.exe"))

    def test_foreign_download_host_rejected(self):
        result = updater.check_for_update(
            "1.1.0",
            opener=opener_returning(
                release_payload(url="https://evil.example.com/x.exe")))
        self.assertEqual(result.status, "no_release")


class DownloadTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="poe2-update-test-")
        self.addCleanup(lambda: __import__("shutil").rmtree(
            self.tmp, ignore_errors=True))

    def release(self, size=6):
        return updater.ReleaseInfo(
            tag="v9.9.9", version="9.9.9",
            asset_url="https://github.com/skimgh20/Poe2-skill/releases/"
                      "download/v9.9.9/PoE2-Helper.exe",
            asset_size=size)

    def test_download_ok_and_progress(self):
        seen = []
        path = updater.download_update(
            self.release(), self.tmp,
            opener=lambda req, timeout=None: FakeResponse(b"MZ1234"),
            progress=lambda got, total: seen.append((got, total)))
        with open(path, "rb") as fh:
            self.assertEqual(fh.read(), b"MZ1234")
        self.assertEqual(seen[-1], (6, 6))

    def test_size_mismatch_removes_file(self):
        with self.assertRaises(updater.UpdateError):
            updater.download_update(
                self.release(size=100), self.tmp,
                opener=lambda req, timeout=None: FakeResponse(b"MZ1234"))
        self.assertEqual(os.listdir(self.tmp), [])

    def test_not_an_exe_removed(self):
        with self.assertRaises(updater.UpdateError):
            updater.download_update(
                self.release(size=4), self.tmp,
                opener=lambda req, timeout=None: FakeResponse(b"<htm"))
        self.assertEqual(os.listdir(self.tmp), [])

    def test_storage_failure_falls_back_to_temp_folder(self):
        # EXE 폴더에 쓸 수 없으면 %TEMP% 역할의 폴더에 다시 받는다.
        blocked = os.path.join(self.tmp, "blocked")
        with open(blocked, "wb") as fh:
            fh.write(b"not a folder")
        fallback = os.path.join(self.tmp, "fallback")
        os.makedirs(fallback)
        calls = []

        def opener(req, timeout=None):
            calls.append(req.full_url)
            return FakeResponse(b"MZ1234")

        path = updater.download_update(
            self.release(), blocked, opener=opener, fallback_dir=fallback)
        self.assertEqual(os.path.dirname(path), fallback)
        with open(path, "rb") as fh:
            self.assertEqual(fh.read(), b"MZ1234")
        self.assertEqual(len(calls), 1)

    def test_write_failure_retries_in_fallback_folder(self):
        fallback = os.path.join(self.tmp, "fallback")
        os.makedirs(fallback)
        real_fdopen = os.fdopen
        attempts = []

        def flaky_fdopen(fd, mode):
            attempts.append(fd)
            if len(attempts) == 1:
                raise PermissionError(errno.EACCES, "locked by scanner")
            return real_fdopen(fd, mode)

        with mock.patch.object(updater.os, "fdopen", flaky_fdopen):
            path = updater.download_update(
                self.release(), self.tmp,
                opener=lambda req, timeout=None: FakeResponse(b"MZ1234"),
                fallback_dir=fallback)
        self.assertEqual(os.path.dirname(path), fallback)
        self.assertEqual(len(attempts), 2)

    def test_locked_fixed_tmp_name_does_not_block_download(self):
        # 이전 방식의 고정 .tmp 가 잠겨 있어도 고유 이름으로 받는다.
        os.makedirs(os.path.join(
            self.tmp, updater.ASSET_NAME + ".update.tmp"))
        path = updater.download_update(
            self.release(), self.tmp,
            opener=lambda req, timeout=None: FakeResponse(b"MZ1234"),
            dest_name=updater.ASSET_NAME + ".update.tmp",
            fallback_dir="")
        self.assertNotEqual(
            os.path.basename(path), updater.ASSET_NAME + ".update.tmp")
        with open(path, "rb") as fh:
            self.assertEqual(fh.read(), b"MZ1234")

    def test_network_oserror_is_not_reported_as_storage_failure(self):
        fallback = os.path.join(self.tmp, "fallback")
        os.makedirs(fallback)
        log_path = os.path.join(self.tmp, "poe2-update.log")
        calls = []

        def opener(req, timeout=None):
            calls.append(req.full_url)
            raise urllib.error.URLError("connection reset")

        with mock.patch.object(updater, "update_log_path",
                               return_value=log_path):
            with self.assertRaises(updater.UpdateError) as ctx:
                updater.download_update(
                    self.release(), self.tmp, opener=opener,
                    fallback_dir=fallback)
        message = str(ctx.exception)
        self.assertIn("다운로드 연결에 실패", message)
        self.assertIn("URLError", message)
        self.assertIn("connection reset", message)
        self.assertIn(log_path, message)
        self.assertNotIn("저장", message)
        self.assertEqual(len(calls), 1)  # 폴더 바꿔 재시도하지 않는다
        self.assertEqual(os.listdir(fallback), [])
        with open(log_path, encoding="utf-8") as fh:
            log = fh.read()
        self.assertIn("download connect failed", log)
        self.assertIn("connection reset", log)

    def test_storage_failure_everywhere_reports_causes_and_log(self):
        blocked = os.path.join(self.tmp, "blocked")
        fallback_blocked = os.path.join(self.tmp, "fallback-blocked")
        for path in (blocked, fallback_blocked):
            with open(path, "wb") as fh:
                fh.write(b"not a folder")
        log_path = os.path.join(self.tmp, "poe2-update.log")
        calls = []

        def opener(req, timeout=None):
            calls.append(req.full_url)
            return FakeResponse(b"MZ1234")

        with mock.patch.object(updater, "update_log_path",
                               return_value=log_path):
            with self.assertRaises(updater.UpdateError) as ctx:
                updater.download_update(
                    self.release(), blocked, opener=opener,
                    fallback_dir=fallback_blocked)
        message = str(ctx.exception)
        self.assertIn("프로그램 폴더와 임시 폴더 모두", message)
        self.assertIn(blocked, message)
        self.assertIn(fallback_blocked, message)
        self.assertIn(log_path, message)
        self.assertEqual(calls, [])
        with open(log_path, encoding="utf-8") as fh:
            log = fh.read()
        self.assertIn("download fallback", log)
        self.assertIn("download storage failed everywhere", log)


class ReplaceTest(unittest.TestCase):
    """이름 변경 방식 교체 — 배치 파일 없이 바로 교체·재실행한다."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="poe2-replace-test-")
        self.addCleanup(lambda: __import__("shutil").rmtree(
            self.tmp, ignore_errors=True))

    def write(self, name, data):
        path = os.path.join(self.tmp, name)
        with open(path, "wb") as fh:
            fh.write(data)
        return path

    def read(self, path):
        with open(path, "rb") as fh:
            return fh.read()

    def test_replace_current_path_and_restart(self):
        current = self.write(updater.ASSET_NAME, b"MZold")
        new = self.write(updater.ASSET_NAME + ".update.tmp", b"MZnew!")
        calls = []
        backup_dir = os.path.join(self.tmp, "backup")
        target = updater.replace_and_restart(
            new, current_exe=current, backup_dir=backup_dir,
            popen=lambda cmd, **kw: calls.append(cmd))
        self.assertEqual(target, current)
        self.assertEqual(self.read(current), b"MZnew!")
        # 옛 파일은 옆자리 .old.exe 가 아니라 임시 폴더 백업으로 치워져
        # 바탕화면에 파일이 두 개로 보이지 않는다.
        self.assertFalse(os.path.exists(current + ".old.exe"))
        backups = os.listdir(backup_dir)
        self.assertEqual(len(backups), 1)
        self.assertTrue(backups[0].startswith(updater.BACKUP_PREFIX))
        self.assertEqual(self.read(os.path.join(backup_dir, backups[0])),
                         b"MZold")
        self.assertEqual(calls, [[current]])
        self.assertFalse(os.path.exists(new))

    def test_legacy_name_moves_to_new_name_without_duplicate(self):
        # 바탕화면에 옛 이름(1.3)과 새 이름(1.4)이 같이 있던 상황 재현:
        # 옛 이름으로 실행해 업데이트하면 새 이름 자리에 들어가고,
        # 옛 이름 파일은 .old.exe 로만 남아 앱 파일이 두 개가 안 된다.
        legacy = self.write(updater.LEGACY_ASSET_NAME, b"MZ13")
        canonical = self.write(updater.ASSET_NAME, b"MZ14")
        new = self.write(updater.ASSET_NAME + ".update.tmp", b"MZ15!")
        calls = []
        backup_dir = os.path.join(self.tmp, "backup")
        target = updater.replace_and_restart(
            new, current_exe=legacy, backup_dir=backup_dir,
            popen=lambda cmd, **kw: calls.append(cmd))
        self.assertEqual(target, canonical)
        self.assertEqual(self.read(canonical), b"MZ15!")
        self.assertFalse(os.path.exists(legacy))
        self.assertFalse(os.path.exists(legacy + ".old.exe"))
        backups = os.listdir(backup_dir)
        self.assertEqual(len(backups), 1)
        self.assertEqual(self.read(os.path.join(backup_dir, backups[0])),
                         b"MZ13")
        self.assertEqual(calls, [[canonical]])

    def test_custom_name_replaced_in_place(self):
        current = self.write("내도우미.exe", b"MZold")
        new = self.write("tmp.tmp", b"MZnew")
        target = updater.replace_and_restart(
            new, current_exe=current, popen=lambda cmd, **kw: None)
        self.assertEqual(target, current)
        self.assertEqual(self.read(current), b"MZnew")

    def test_replace_from_other_drive_copies_then_restarts(self):
        # %TEMP% 가 다른 드라이브면 os.replace 가 EXDEV 로 실패한다.
        current = self.write(updater.ASSET_NAME, b"MZold")
        new = self.write("download.tmp", b"MZnew!")
        real_replace = os.replace
        calls = []

        def cross_device(src, dst):
            calls.append((src, dst))
            if len(calls) == 1:
                raise OSError(errno.EXDEV, "cross-device link")
            return real_replace(src, dst)

        with mock.patch.object(updater.os, "replace", cross_device):
            target = updater.replace_and_restart(
                new, current_exe=current, popen=lambda cmd, **kw: None)
        self.assertEqual(target, current)
        self.assertEqual(self.read(current), b"MZnew!")
        self.assertFalse(os.path.exists(new))
        self.assertEqual(
            [name for name in os.listdir(self.tmp)
             if name.endswith(".tmp")], [])

    def test_launch_failure_rolls_back(self):
        current = self.write(updater.ASSET_NAME, b"MZold")
        new = self.write("tmp.tmp", b"MZnew")

        def boom(cmd, **kw):
            raise OSError("cannot start")

        with self.assertRaises(updater.UpdateError):
            updater.replace_and_restart(new, current_exe=current, popen=boom)
        # 옛 파일이 원래 자리로 돌아와 있어야 한다.
        self.assertEqual(self.read(current), b"MZold")
        self.assertFalse(os.path.exists(current + ".old.exe"))

    def test_target_path(self):
        legacy = os.path.join(self.tmp, updater.LEGACY_ASSET_NAME)
        self.assertEqual(updater.target_exe_path(legacy),
                         os.path.join(self.tmp, updater.ASSET_NAME))
        custom = os.path.join(self.tmp, "x.exe")
        self.assertEqual(updater.target_exe_path(custom), custom)


class CleanupTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="poe2-cleanup-test-")
        self.addCleanup(lambda: __import__("shutil").rmtree(
            self.tmp, ignore_errors=True))

    def write(self, name):
        path = os.path.join(self.tmp, name)
        with open(path, "wb") as fh:
            fh.write(b"MZ")
        return path

    def test_cleanup_removes_leftovers_and_legacy_copy(self):
        current = self.write(updater.ASSET_NAME)
        legacy = self.write(updater.LEGACY_ASSET_NAME)
        leftovers = [self.write(updater.ASSET_NAME + ".old.exe"),
                     self.write(updater.LEGACY_ASSET_NAME + ".old.exe"),
                     self.write(updater.ASSET_NAME + ".update.exe"),
                     self.write(updater.ASSET_NAME + ".update.tmp")]
        keep = self.write("다른파일.exe")
        removed = updater.cleanup_leftovers(current)
        self.assertTrue(os.path.exists(current))
        self.assertTrue(os.path.exists(keep))
        self.assertFalse(os.path.exists(legacy))
        for path in leftovers:
            self.assertFalse(os.path.exists(path), path)
        self.assertEqual(len(removed), 5)

    def test_cleanup_removes_unique_download_leftovers(self):
        current = self.write(updater.ASSET_NAME)
        leftover = self.write(
            updater.ASSET_NAME + ".update.tmp.poe2-update-abc123.tmp")
        keep = self.write(updater.ASSET_NAME + ".poe2-update-keep.exe")
        removed = updater.cleanup_leftovers(current)
        self.assertIn(leftover, removed)
        self.assertFalse(os.path.exists(leftover))
        self.assertTrue(os.path.exists(keep))

    def test_cleanup_from_legacy_keeps_legacy(self):
        # 옛 이름으로 실행 중이면 자기 자신을 지우면 안 된다.
        legacy = self.write(updater.LEGACY_ASSET_NAME)
        canonical = self.write(updater.ASSET_NAME)
        updater.cleanup_leftovers(legacy)
        self.assertTrue(os.path.exists(legacy))
        self.assertTrue(os.path.exists(canonical))

    def test_cleanup_retries_until_old_process_releases_file(self):
        # 업데이트 직후: 옛 프로세스가 아직 살아 있어 .old.exe 가 잠겨 있다.
        # 한 번만 시도하면 찌꺼기가 남으므로, 잠금이 풀릴 때까지 재시도해야 한다.
        current = self.write(updater.ASSET_NAME)
        backup = self.write(updater.ASSET_NAME + ".old.exe")
        real_remove = os.remove
        attempts = {"n": 0}

        def flaky_remove(path):
            if path == backup:
                attempts["n"] += 1
                if attempts["n"] <= 4:
                    raise PermissionError(13, "locked", path)
            return real_remove(path)

        sleeps = []
        with mock.patch.object(updater.os, "remove", flaky_remove):
            removed = updater.cleanup_leftovers(
                current, retries=5, delay=2.0, sleep=sleeps.append)
        self.assertIn(backup, removed)
        self.assertFalse(os.path.exists(backup))
        self.assertTrue(os.path.exists(current))
        self.assertEqual(sleeps, [2.0, 2.0])

    def test_cleanup_async_retries_in_background(self):
        current = self.write(updater.ASSET_NAME)
        legacy = self.write(updater.LEGACY_ASSET_NAME)
        backup = self.write(updater.ASSET_NAME + ".old.exe")
        thread = updater.cleanup_leftovers_async(current, retries=3, delay=0.01)
        self.assertIsNotNone(thread)
        thread.join(timeout=5)
        self.assertFalse(thread.is_alive())
        self.assertFalse(os.path.exists(legacy))
        self.assertFalse(os.path.exists(backup))
        self.assertTrue(os.path.exists(current))

    def test_cleanup_from_renamed_copy_removes_legacy(self):
        # 사용자가 바꾼 이름(예: 다운로드 복사본)으로 실행해도 옛 이름
        # 복사본은 정리한다. 자기 자신은 지우지 않는다.
        current = self.write("PoE2-Helper (1).exe")
        legacy = self.write(updater.LEGACY_ASSET_NAME)
        removed = updater.cleanup_leftovers(current)
        self.assertIn(legacy, removed)
        self.assertFalse(os.path.exists(legacy))
        self.assertTrue(os.path.exists(current))


    def test_cleanup_numbered_copies_and_leftovers(self):
        # 실기기 상황: 브라우저 중복 다운로드 "(2)" 복사본과 그 .old 찌꺼기.
        current = self.write(updater.ASSET_NAME)
        copies = [self.write("PoE2-Helper (1).exe"),
                  self.write("PoE2-Helper (2).exe"),
                  self.write("PoE2-Duelist-Helper (2).exe"),
                  self.write(updater.LEGACY_ASSET_NAME)]
        leftovers = [self.write("PoE2-Duelist-Helper (2).exe.old.exe"),
                     self.write("PoE2-Helper (1).exe.old.exe"),
                     self.write("PoE2-Helper (2).exe.update.tmp")]
        keep = [self.write("PoE2-Helper 메모.exe"),
                self.write("다른파일 (2).exe"),
                self.write("PoE2-Helper (2).exe.bak")]
        removed = updater.cleanup_leftovers(current)
        self.assertTrue(os.path.exists(current))
        for path in copies + leftovers:
            self.assertFalse(os.path.exists(path), path)
            self.assertIn(path, removed)
        for path in keep:
            self.assertTrue(os.path.exists(path), path)

    def test_cleanup_from_numbered_copy_keeps_self_and_canonical(self):
        # "(2)" 복사본으로 실행 중이면 자기 자신과 정식 이름 파일은
        # 지우지 않고, 다른 복사본·찌꺼기만 정리한다.
        current = self.write("PoE2-Duelist-Helper (2).exe")
        canonical = self.write(updater.ASSET_NAME)
        other = self.write("PoE2-Duelist-Helper (1).exe")
        leftover = self.write("PoE2-Duelist-Helper (2).exe.old.exe")
        removed = updater.cleanup_leftovers(current)
        self.assertTrue(os.path.exists(current))
        self.assertTrue(os.path.exists(canonical))
        self.assertFalse(os.path.exists(other))
        self.assertFalse(os.path.exists(leftover))
        self.assertNotIn(current, removed)
        self.assertNotIn(canonical, removed)

    def test_cleanup_gives_up_logs_and_schedules_reboot_delete(self):
        current = self.write(updater.ASSET_NAME)
        backup = self.write(updater.ASSET_NAME + ".old.exe")
        plain_copy = self.write("PoE2-Helper (2).exe")
        scheduled = []
        with mock.patch.object(updater.os, "remove",
                               side_effect=PermissionError(13, "locked")), \
                mock.patch.object(updater, "_schedule_delete_on_reboot",
                                  lambda path: scheduled.append(path) or True), \
                mock.patch.object(updater, "_log") as log:
            removed = updater.cleanup_leftovers(
                current, retries=2, delay=0, sleep=lambda s: None)
        self.assertEqual(removed, [])
        # .old 찌꺼기만 재부팅 삭제 예약, plain 복사본은 예약하지 않는다
        # (같은 자리에 새 버전이 들어가면 지워질 수 있어서).
        self.assertEqual(scheduled, [backup, plain_copy][0:1])
        messages = " ".join(str(c) for c in log.call_args_list)
        self.assertIn("cleanup attempt", messages)
        self.assertIn("locked", messages)
        self.assertIn("cleanup gave up", messages)


class NumberedCopyReplaceTest(unittest.TestCase):
    """(2) 복사본으로 실행해 업데이트하면 정식 이름 하나로 합쳐진다."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="poe2-numbered-test-")
        self.addCleanup(lambda: __import__("shutil").rmtree(
            self.tmp, ignore_errors=True))

    def write(self, name, data=b"MZ"):
        path = os.path.join(self.tmp, name)
        with open(path, "wb") as fh:
            fh.write(data)
        return path

    def test_target_path_numbered_copies(self):
        for name in ("PoE2-Duelist-Helper (2).exe", "PoE2-Helper (1).exe",
                     updater.LEGACY_ASSET_NAME, updater.ASSET_NAME):
            self.assertEqual(
                updater.target_exe_path(os.path.join(self.tmp, name)),
                os.path.join(self.tmp, updater.ASSET_NAME), name)
        custom = os.path.join(self.tmp, "내도우미 (2).exe")
        self.assertEqual(updater.target_exe_path(custom), custom)

    def test_replace_numbered_legacy_leaves_single_file(self):
        current = self.write("PoE2-Duelist-Helper (2).exe", b"MZold")
        self.write(updater.ASSET_NAME, b"MZolder-copy")
        new = self.write("download.tmp", b"MZnew!")
        backup_dir = os.path.join(self.tmp, "backup")
        calls = []
        target = updater.replace_and_restart(
            new, current_exe=current, backup_dir=backup_dir,
            popen=lambda cmd, **kw: calls.append(cmd))
        canonical = os.path.join(self.tmp, updater.ASSET_NAME)
        self.assertEqual(target, canonical)
        with open(canonical, "rb") as fh:
            self.assertEqual(fh.read(), b"MZnew!")
        # 폴더에는 정식 이름 파일 하나와 백업 폴더만 남는다.
        self.assertEqual(sorted(os.listdir(self.tmp)),
                         sorted([updater.ASSET_NAME, "backup"]))
        self.assertEqual(calls, [[canonical]])

    def test_backup_falls_back_beside_exe_when_temp_unusable(self):
        # 임시 폴더가 다른 드라이브라 이름 변경이 안 되는 상황.
        current = self.write(updater.ASSET_NAME, b"MZold")
        new = self.write("download.tmp", b"MZnew!")
        real_rename = os.rename

        def cross_device(src, dst):
            if updater.BACKUP_PREFIX in dst:
                raise OSError(errno.EXDEV, "cross-device link")
            return real_rename(src, dst)

        with mock.patch.object(updater.os, "rename", cross_device):
            target = updater.replace_and_restart(
                new, current_exe=current,
                backup_dir=os.path.join(self.tmp, "backup"),
                popen=lambda cmd, **kw: None)
        self.assertEqual(target, current)
        with open(current + ".old.exe", "rb") as fh:
            self.assertEqual(fh.read(), b"MZold")


class LaunchEnvTest(unittest.TestCase):
    def test_launch_resets_pyinstaller_environment(self):
        # _PYI_* 를 상속하면 새 버전이 옛 _MEI 폴더를 공유해
        # "Failed to remove temporary directory" 경고가 뜬다.
        calls = []
        fake_env = {"PATH": "x", "_PYI_ARCHIVE_FILE": "old.exe",
                    "_PYI_APPLICATION_HOME_DIR": "C:/Temp/_MEI123",
                    "_PYI_PARENT_PROCESS_LEVEL": "1", "_MEIPASS2": "C:/Temp/_MEI123"}
        with mock.patch.dict(os.environ, fake_env, clear=True):
            updater._launch("C:/app/PoE2-Helper.exe",
                            popen=lambda cmd, **kw: calls.append((cmd, kw)))
        self.assertEqual(len(calls), 1)
        env = calls[0][1]["env"]
        self.assertEqual(env.get("PYINSTALLER_RESET_ENVIRONMENT"), "1")
        self.assertEqual(env.get("PATH"), "x")
        for key in fake_env:
            if key != "PATH":
                self.assertNotIn(key, env)


class ApplyTest(unittest.TestCase):
    def test_not_frozen_refuses_with_release_link(self):
        release = updater.ReleaseInfo(
            tag="v9.9.9", version="9.9.9",
            asset_url="https://github.com/x/y.exe",
            html_url="https://github.com/skimgh20/Poe2-skill/releases/tag/v9.9.9")
        if updater.is_frozen():
            self.skipTest("EXE 실행 중에는 해당 없음")
        with self.assertRaises(updater.UpdateError) as ctx:
            updater.apply_update(release)
        self.assertIn("EXE", str(ctx.exception))

    def test_apply_replaces_legacy_and_restarts_new_name(self):
        tmp = tempfile.mkdtemp(prefix="poe2-apply-test-")
        self.addCleanup(lambda: __import__("shutil").rmtree(
            tmp, ignore_errors=True))
        exe = os.path.join(tmp, updater.LEGACY_ASSET_NAME)
        with open(exe, "wb") as fh:
            fh.write(b"MZ13")
        release = updater.ReleaseInfo(
            tag="v9.9.9", version="9.9.9",
            asset_url="https://github.com/skimgh20/Poe2-skill/releases/"
                      "download/v9.9.9/PoE2-Helper.exe",
            asset_size=4)
        calls = []
        target = updater.apply_update(
            release, exe_path=exe,
            opener=lambda req, timeout=None: FakeResponse(b"MZ99"),
            popen=lambda cmd, **kw: calls.append(cmd))
        canonical = os.path.join(tmp, updater.ASSET_NAME)
        self.assertEqual(target, canonical)
        with open(canonical, "rb") as fh:
            self.assertEqual(fh.read(), b"MZ99")
        # 옛 이름 앱 파일, .old.exe, .tmp 찌꺼기가 폴더에 남지 않는다.
        # 백업은 임시 폴더로 치워져 눈에 보이지 않는다.
        self.assertFalse(os.path.exists(exe))
        self.assertEqual(os.listdir(tmp), [updater.ASSET_NAME])
        self.assertEqual(calls, [[canonical]])


class VersionSourceTest(unittest.TestCase):
    """버전은 한 곳(__init__.py)에서만 관리하고 CI 가 태그와 대조한다."""

    def test_version_shape(self):
        self.assertIsNotNone(updater.parse_version(__version__))

    def test_ci_checks_tag_against_version(self):
        for rel in ("ci/build-exe.yml", ".github/workflows/build-exe.yml"):
            with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
                workflow = fh.read()
            self.assertIn("from poe2_helper import __version__", workflow, rel)
            self.assertIn("github.ref_name", workflow, rel)
            # 릴리스 첨부 파일 이름은 업데이터가 찾는 이름과 같아야 한다.
            self.assertIn("dist/" + updater.ASSET_NAME, workflow, rel)
            # 옛 이름으로 업데이트를 찾는 기존 사용자용 복사본도 첨부한다.
            self.assertIn("dist/" + updater.LEGACY_ASSET_NAME, workflow, rel)
            # PYINSTALLER_RESET_ENVIRONMENT 는 6.10+ 에서만 동작한다.
            self.assertIn("pyinstaller>=6.10", workflow, rel)

    def test_updater_stdlib_only(self):
        import ast
        path = os.path.join(ROOT, "poe2_helper", "updater.py")
        with open(path, encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        allowed = {"errno", "json", "os", "re", "shutil", "stat",
                   "subprocess", "threading", "time", "sys", "tempfile",
                   "urllib", "uuid", "ctypes", "dataclasses", "typing",
                   "__future__"}
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self.assertIn(alias.name.split(".")[0], allowed, alias.name)
            elif isinstance(node, ast.ImportFrom) and not node.level:
                self.assertIn((node.module or "").split(".")[0], allowed,
                              node.module)


if __name__ == "__main__":
    unittest.main()
