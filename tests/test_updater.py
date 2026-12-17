# -*- coding: utf-8 -*-
"""자동 업데이트(updater.py) 테스트 — 네트워크는 가짜 응답으로 대체한다."""

import io
import json
import os
import sys
import tempfile
import unittest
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


class ReplaceScriptTest(unittest.TestCase):
    def test_script_waits_replaces_restarts(self):
        script = updater.build_replace_script(pid=1234)
        self.assertIn('set "PID=1234"', script)
        self.assertIn("tasklist", script)
        self.assertIn('move /y "%NEW%" "%CURRENT%"', script)
        self.assertIn('start "" /D "%DIR%" "%CURRENT%"', script)

    def test_script_wait_is_bounded_and_logged(self):
        # PID 숫자가 다른 프로세스 번호와 겹쳐도 영원히 기다리면 안 된다.
        script = updater.build_replace_script(pid=1)
        self.assertIn("if %WAITED% GEQ 60", script)
        self.assertIn("if %TRIES% GEQ 60", script)
        self.assertIn('>> "%LOG%"', script)
        self.assertIn("replace FAILED", script)
        # timeout 은 콘솔 없는 분리 프로세스에서 실패할 수 있어 ping 을 쓴다.
        self.assertNotIn("timeout /t", script)
        self.assertIn("ping -n 2", script)

    def test_paths_passed_via_environment_not_embedded(self):
        # 한글·공백·% 경로는 배치에 직접 적지 않고 환경변수로 넘긴다.
        script = updater.build_replace_script(pid=1)
        self.assertIn('set "CURRENT=%POE2_UPDATE_CURRENT%"', script)
        script.encode("ascii")  # 배치 내용은 ASCII 뿐이어야 한다
        calls = []
        bat = updater.launch_replacer(
            r"C:\100% 한글\new.exe", current_exe=r"C:\100% 한글\app.exe",
            pid=42, popen=lambda cmd, **kw: calls.append((cmd, kw)))
        self.addCleanup(lambda: os.path.exists(bat) and os.remove(bat))
        env = calls[0][1]["env"]
        self.assertEqual(env["POE2_UPDATE_CURRENT"], r"C:\100% 한글\app.exe")
        self.assertEqual(env["POE2_UPDATE_NEW"], r"C:\100% 한글\new.exe")
        self.assertTrue(env["POE2_UPDATE_LOG"].endswith("poe2-update.log"))

    def test_launch_replacer_writes_and_runs_bat(self):
        calls = []
        bat = updater.launch_replacer(
            r"C:\x\new.exe", current_exe=r"C:\x\app.exe", pid=42,
            popen=lambda cmd, **kw: calls.append(cmd))
        self.addCleanup(lambda: os.path.exists(bat) and os.remove(bat))
        self.assertEqual(calls[0][:2], ["cmd", "/c"])
        with open(bat, encoding="ascii") as fh:
            self.assertIn('set "PID=42"', fh.read())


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

    def test_apply_downloads_beside_exe_and_launches(self):
        tmp = tempfile.mkdtemp(prefix="poe2-apply-test-")
        self.addCleanup(lambda: __import__("shutil").rmtree(
            tmp, ignore_errors=True))
        exe = os.path.join(tmp, updater.ASSET_NAME)
        release = updater.ReleaseInfo(
            tag="v9.9.9", version="9.9.9",
            asset_url="https://github.com/skimgh20/Poe2-skill/releases/"
                      "download/v9.9.9/PoE2-Helper.exe",
            asset_size=4)
        calls = []
        bat = updater.apply_update(
            release, exe_path=exe,
            opener=lambda req, timeout=None: FakeResponse(b"MZ12"),
            popen=lambda cmd, **kw: calls.append(cmd))
        self.addCleanup(lambda: os.path.exists(bat) and os.remove(bat))
        # 새 파일은 지금 EXE 옆에 받아져 교체 대기 상태다.
        self.assertTrue(os.path.exists(exe + ".update.exe"))
        self.assertEqual(calls[0][:2], ["cmd", "/c"])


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

    def test_updater_stdlib_only(self):
        import ast
        path = os.path.join(ROOT, "poe2_helper", "updater.py")
        with open(path, encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        allowed = {"json", "os", "re", "subprocess", "time", "sys", "tempfile",
                   "urllib", "dataclasses", "typing", "__future__"}
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self.assertIn(alias.name.split(".")[0], allowed, alias.name)
            elif isinstance(node, ast.ImportFrom) and not node.level:
                self.assertIn((node.module or "").split(".")[0], allowed,
                              node.module)


if __name__ == "__main__":
    unittest.main()
