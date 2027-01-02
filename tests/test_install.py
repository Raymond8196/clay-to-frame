# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""Exercise bootstrap safeguards without downloading any dependencies."""

import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import install


class InstallTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "skill with spaces"
        self.root.mkdir()
        self.env = self.root / ".venv"
        # Use the actual entry point with all its paths resolved from the copy.
        shutil.copyfile(install.ROOT / "install.py", self.root / "install.py")

    def run_installer(self):
        result = subprocess.run(
            [sys.executable, self.root / "install.py", "--lang", "zh-CN"],
            cwd=self.root.parent,
            text=True,
            capture_output=True,
            check=False,
            timeout=20,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("安装失败", result.stderr)
        return result.stderr

    def test_incomplete_copy_reports_missing_files_before_installing(self):
        message = self.run_installer()
        self.assertIn("kit/options.py", message)
        self.assertIn("git clone", message)
        self.assertFalse(self.env.exists())

    def test_existing_unrelated_folder_or_link_is_never_replaced(self):
        for item in install.REQUIRED:
            path = self.root / item
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()
        self.env.mkdir()
        sentinel = self.env / "mine"
        sentinel.touch()
        self.assertIn("Cannot safely use", self.run_installer())
        self.assertTrue(sentinel.exists())
        self.env.rename(self.root / "actual")
        self.env.symlink_to("actual", target_is_directory=True)
        self.assertIn("Cannot safely use", self.run_installer())
        self.assertTrue(sentinel.exists())

    def test_smoke_cache_invalidates_on_update_and_failed_recheck(self):
        self.env.mkdir()
        (self.env / "clay-to-frame.png").touch()
        with (
            patch.object(install, "ENV", self.env),
            patch.object(install, "prepare_checkout"),
            patch.object(install, "prepare_python"),
            patch.object(install, "fingerprint", return_value="v1") as fingerprint,
            patch.object(install, "smoke_test", return_value="CPU") as smoke,
        ):
            install.setup("en", False)
            install.setup("zh-CN", False)
            smoke.assert_called_once_with("en")
            fingerprint.return_value = "v2"
            install.setup("en", False)
            self.assertEqual(smoke.call_count, 2)
            smoke.side_effect = RuntimeError("test failure")
            with self.assertRaisesRegex(RuntimeError, "test failure"):
                install.setup("en", True)
            self.assertFalse((self.env / "clay-to-frame.txt").exists())

    @unittest.skipUnless(shutil.which("git"), "The lightweight install needs Git")
    def test_partial_clone_recovers_root_files_only_without_fetching_media(self):
        source = self.root.parent / "source"
        source.mkdir()

        def git(*args, cwd=source):
            return subprocess.check_output(["git", *args], cwd=cwd, text=True).strip()

        git("init", "-q")
        git("config", "uploadpack.allowFilter", "true")
        for item in (
            *install.REQUIRED,
            "docs/guide.md",
            "docs/gallery/test.jpg",
            "tools/check_passes.py",
        ):
            path = source / item
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(item, encoding="utf-8")
        git("add", ".")
        git(
            "-c",
            "user.name=Fixture",
            "-c",
            "user.email=fixture@users.noreply.github.com",
            "-c",
            "commit.gpgsign=false",
            "commit",
            "-qm",
            "Fixture",
        )
        media = git("rev-parse", "HEAD:docs/gallery/test.jpg")
        skill = self.root / "clone"
        git(
            "clone",
            "-q",
            "--sparse",
            "--depth=1",
            "--filter=blob:none",
            source.as_uri(),
            skill,
        )
        git("sparse-checkout", "set", "scenes", cwd=skill)
        with self.assertRaisesRegex(RuntimeError, "Missing"):
            install.prepare_checkout(skill)
        self.assertEqual(git("sparse-checkout", "list", cwd=skill), "scenes")
        git("sparse-checkout", "set", ".", cwd=skill)
        self.assertFalse((skill / "kit").exists())
        install.prepare_checkout(skill)
        self.assertTrue((skill / "kit/options.py").is_file())
        self.assertTrue((skill / "docs/guide.md").is_file())
        self.assertTrue((skill / "tools/check_passes.py").is_file())
        self.assertFalse((skill / "docs/gallery/test.jpg").exists())
        self.assertIn(
            "?" + media,
            git("rev-list", "--objects", "--missing=print", "HEAD", cwd=skill),
        )
        self.assertEqual(git("status", "--porcelain", cwd=skill), "")
