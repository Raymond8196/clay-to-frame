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
