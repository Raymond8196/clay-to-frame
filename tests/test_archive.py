# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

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
                    dict(
                        n=i,
                        file=frame.name,
                        stage="look",
                        cam=cam,
                        note="<test>",
                        lint=[],
                        seconds=1,
                    )
                )
            (scene / "rounds.json").write_text(json.dumps(records))
            build(root / "rounds", root / "default")
            self.assertFalse((root / "default/source").exists())
            build(root / "rounds", root / "web", include_source=True)
            html = (root / "web/index.html").read_text()
            self.assertEqual(html.count("<section>"), 2)
            self.assertIn("&lt;test&gt;", html)
            self.assertEqual((root / "web/source/demo-03.py.txt").read_text(), "# test")
