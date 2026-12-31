# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

from page import build


class OutputOwnershipTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.src = root / "rounds"
        scene = self.src / "film"
        scene.mkdir(parents=True)
        self.out = root / "site"
        self.out.mkdir()
        self.frame = scene / "01.png"
        Image.new("RGB", (12, 16)).save(self.frame)
        self.frame.with_suffix(".py").write_text("# frame")
        self.rounds = scene / "rounds.json"
        self.rounds.write_text(
            json.dumps(
                [
                    {
                        "n": 1,
                        "file": "01.png",
                        "stage": "look",
                        "cam": "hero",
                        "note": "",
                        "lint": [],
                    }
                ]
            )
        )

    def snapshot(self):
        return {
            path.relative_to(self.out): path.read_bytes() if path.is_file() else None
            for path in self.out.rglob("*")
        }

    def assert_protected(self, **options):
        before = self.snapshot()
        with self.assertRaisesRegex(ValueError, "directory"):
            build(self.src, self.out, **options)
        self.assertEqual(before, self.snapshot())

    def test_warning_counts_in_both_languages(self):
        records = json.loads(self.rounds.read_text())
        for count, english in ((1, "1 check flagged"), (2, "2 checks flagged")):
            records[0]["lint"] = [["sharp-edge", "rim", "check"]] * count
            self.rounds.write_text(json.dumps(records))
            for lang, caption in (("en", english), ("zh-CN", f"{count} 项检查提醒")):
                build(self.src, self.out, lang=lang)
                html = (self.out / "index.html").read_text(encoding="utf-8")
                self.assertIn(f"<summary>{caption}</summary>", html)

    def test_unrelated_homepage_even_for_empty_input(self):
        self.rounds.write_text("[]")
        for html in ("personal site", '<meta name="generator" content="ClayToFrame">'):
            (self.out / "index.html").write_text(html)
            self.assert_protected()

    def test_foreign_assets_block_the_entire_build(self):
        for name in ("img/film-01.jpg", "source/film-01.py.txt"):
            with self.subTest(name=name):
                target = self.out / name
                target.parent.mkdir(exist_ok=True)
                target.write_bytes(b"important")
                self.assert_protected(include_source=True)
                target.unlink()

    def test_rebuild_never_overwrites_edits_or_prunes_changed_files(self):
        build(self.src, self.out, include_source=True)
        Image.new("RGB", (16, 12), "red").save(self.frame)
        for name in ("index.html", "img/film-01.jpg", "source/film-01.py.txt"):
            with self.subTest(name=name):
                target = self.out / name
                original = target.read_bytes()
                target.write_bytes(original + b"edited")
                self.assert_protected(lang="zh-CN")
                target.write_bytes(original)
        build(self.src, self.out, lang="zh-CN")
        self.assertIn("渲染记录", (self.out / "index.html").read_text())
        self.assertFalse((self.out / "source").exists())

    def test_corrupt_inventory_and_symlinks_fail_closed(self):
        build(self.src, self.out)
        marker = self.out / ".claytoframe.json"
        data = json.loads(marker.read_bytes())
        data["files"]["../private"] = "0" * 64
        marker.write_text(json.dumps(data))
        self.assert_protected()
        marker.unlink()
        marker.symlink_to(self.frame)
        self.assert_protected()

    def test_empty_user_directory_survives_rebuild(self):
        folder = self.out / "source"
        folder.mkdir()
        build(self.src, self.out, include_source=True)
        build(self.src, self.out)
        self.assertEqual(list(folder.iterdir()), [])

    def test_dangling_asset_symlink_is_not_replaced(self):
        img = self.out / "img"
        img.mkdir()
        target = img / "film-01.jpg"
        target.symlink_to(self.src / "missing")
        self.assert_protected()
        self.assertTrue(target.is_symlink())
