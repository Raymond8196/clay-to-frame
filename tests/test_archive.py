# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from kit.archive import next_round


class ArchiveTests(unittest.TestCase):
    def test_gaps_and_partial_archives(self):
        with TemporaryDirectory() as tmp:
            directory = Path(tmp)
            self.assertEqual(next_round(directory, []), 1)
            for name in (
                "01_clay_front.png",
                "09_final_side.png",
                "notes.png",
                "last.exr",
            ):
                (directory / name).touch()
            self.assertEqual(next_round(directory, []), 10)
            self.assertEqual(next_round(directory, [{"n": 100}]), 101)
            (directory / "107_look_hero.py").touch()
            self.assertEqual(next_round(directory, [{"n": 100}]), 108)
            (directory / "108_clay_hero.exr").touch()
            self.assertEqual(next_round(directory, []), 109)


class JournalTests(unittest.TestCase):
    def test_grouping_and_optional_source(self):
        import json

        from PIL import Image

        from page import build

        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            scene = root / "rounds" / "demo"
            scene.mkdir(parents=True)
            records = []
            for i, cam in enumerate(("hero", "macro", "hero"), 1):
                frame = scene / f"{i:02d}_look_{cam}.png"
                Image.new("RGB", (10, 12)).save(frame)
                frame.with_suffix(".py").write_text("# test")
                records.append(
                    {
                        "n": i,
                        "file": frame.name,
                        "stage": "look",
                        "cam": cam,
                        "note": "<test>",
                        "lint": [],
                        "seconds": 1,
                    }
                )
            (scene / "rounds.json").write_text(json.dumps(records))
            build(root / "rounds", root / "default")
            self.assertFalse((root / "default/source").exists())
            build(root / "rounds", root / "web", include_source=True)
            html = (root / "web/index.html").read_text()
            self.assertEqual(html.count("<section>"), 2)
            self.assertIn("&lt;test&gt;", html)
            self.assertEqual((root / "web/source/demo-03.py.txt").read_text(), "# test")

    def test_rebuild_removes_obsolete_assets_only(self):
        import json

        from PIL import Image

        from page import build

        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            scene = root / "rounds" / "相机 test"
            scene.mkdir(parents=True)
            out = root / "out"
            records = []
            for n in (1, 2):
                frame = scene / f"{n:02d}_look_hero.png"
                Image.new("RGB", (4, 4)).save(frame)
                frame.with_suffix(".py").write_text("private")
                records.append(
                    {
                        "n": n,
                        "file": frame.name,
                        "stage": "look",
                        "cam": "hero",
                        "note": "",
                        "lint": [],
                    }
                )
            manifest = scene / "rounds.json"
            manifest.write_text(json.dumps(records))
            build(root / "rounds", out, include_source=True, lang="zh-CN")
            self.assertIn("查看源码", (out / "index.html").read_text())
            self.assertEqual(len(list((out / "source").glob("*.py.txt"))), 2)
            unrelated = out / "img/user-99.jpg"
            unrelated.write_bytes(b"original")
            manifest.write_text(json.dumps(records[:1]))
            build(root / "rounds", out)
            self.assertFalse((out / "source").exists())
            self.assertNotIn("View script", (out / "index.html").read_text())
            self.assertFalse((out / "img/相机 test-02.jpg").exists())
            self.assertTrue((out / "img/相机 test-01.jpg").is_file())
            self.assertEqual(unrelated.read_bytes(), b"original")
            with self.assertRaises(FileNotFoundError):
                build(root / "typo", out)
            self.assertTrue((out / "img/相机 test-01.jpg").is_file())

            # A failed build should preserve the last complete export.
            old_index = (out / "index.html").read_bytes()
            (scene / records[1]["file"]).unlink()
            manifest.write_text(json.dumps(records))
            with self.assertRaises(FileNotFoundError):
                build(root / "rounds", out, include_source=True)
            self.assertEqual((out / "index.html").read_bytes(), old_index)
            self.assertFalse((out / "source").exists())

    def test_symlinked_asset_directory_is_not_modified(self):
        from page import build

        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "out").mkdir()
            (root / "private").mkdir()
            (root / "out/source").symlink_to(root / "private", target_is_directory=True)
            with self.assertRaisesRegex(ValueError, "symlink"):
                build(root / "rounds", root / "out")
            self.assertTrue((root / "out/source").is_symlink())
