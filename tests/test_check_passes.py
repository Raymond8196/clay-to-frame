# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercise matched passes without starting Blender."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

from tools.check_passes import check


class PassChecks(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.manifest = self.root / "frames.json"
        self.journal = self.root / "rounds.json"
        self.files = {}
        self.rows = []
        for key, red in zip("AMLB", [0, 30, 90, 150]):
            name = f"{key}.png"
            self.files[key] = name
            Image.new("RGB", (3, 2), (red, 10, 10)).save(self.root / name)
            self.rows.append(
                {
                    "file": name,
                    "w": 3,
                    "h": 2,
                    "spp": 8,
                    "ev": 0,
                    "develop": {},
                    "backend": "CPU",
                    "blender_version": "5.3.1",
                    "kit_sha256": "test",
                }
            )
        self.manifest.write_text(json.dumps({"wide": self.files}))

    def test_pairs_average_all_channels_and_resolve_relative_paths(self):
        result = check(self.manifest)
        self.assertFalse(result["checked_rounds"])
        self.assertEqual(
            result["views"]["wide"]["mean_abs_rgb8"],
            {"AM": 10, "AL": 30, "LB": 20, "MB": 40, "AB": 50},
        )

    def test_partial_and_duplicate_frames(self):
        for files in [{}, dict(self.files, B="./M.png")]:
            self.manifest.write_text(json.dumps({"wide": files}))
            with self.assertRaisesRegex(ValueError, "wide"):
                check(self.manifest)

    def test_wrong_size_or_alpha(self):
        for mode, size in [("RGB", (3, 3)), ("RGBA", (3, 2))]:
            Image.new(mode, size).save(self.root / "L.png")
            with self.assertRaisesRegex(ValueError, "wide"):
                check(self.manifest)

    def test_journal_is_optional_and_mismatches_name_the_field(self):
        self.journal.write_text(json.dumps(self.rows))
        self.assertTrue(check(self.manifest, True)["checked_rounds"])
        self.rows[-1]["ev"] = 1
        self.journal.write_text(json.dumps(self.rows))
        with self.assertRaisesRegex(ValueError, "wide: B and A differ in ev"):
            check(self.manifest, True)
        self.journal.write_text(json.dumps(self.rows[:-1]))
        with self.assertRaisesRegex(ValueError, "one record for B.png"):
            check(self.manifest, True)
