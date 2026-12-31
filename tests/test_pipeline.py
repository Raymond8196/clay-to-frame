# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""Small CPU renders in temporary directories. No existing rounds are touched."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


class PipelineTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def run_script(self, script, *args):
        result = subprocess.run(
            [sys.executable, ROOT / script, *args],
            cwd=self.root,
            capture_output=True,
            text=True,
            timeout=120,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_archive_and_page(self):
        scene = self.root / "template.py"
        shutil.copy(ROOT / "scenes" / scene.name, scene)
        archive = self.root / "rounds" / "template"
        archive.mkdir(parents=True)
        old = archive / "100_look_hero.png"
        Image.new("RGB", (2, 2)).save(old)
        original = old.read_bytes()
        for n in range(1, 100):
            (archive / f"{n:02d}_look_hero.png").write_bytes(original)
        self.run_script(
            "run.py", scene, "stage=look", "w=160", "spp=2", "note=陶杯 <test>"
        )
        (record,) = json.loads((archive / "rounds.json").read_text())
        self.assertEqual(record["n"], 101)
        self.assertEqual(old.read_bytes(), original)
        png = archive / record["file"]
        self.assertEqual(png.with_suffix(".py").read_bytes(), scene.read_bytes())
        with Image.open(png) as im:
            self.assertEqual(im.size, (160, 90))
            low, high = im.convert("L").getextrema()
            self.assertGreater(high, low)
        self.run_script("page.py", "rounds", "out")
        page = (self.root / "out/index.html").read_text()
        self.assertIn("陶杯 &lt;test&gt;", page)
        self.assertIn("img/template-101.jpg", page)
        with Image.open(self.root / "out/img/template-101.jpg") as im:
            im.verify()

    def test_portrait_visibility(self):
        # The side cube fits the factory landscape camera but falls outside a portrait crop.
        scene = self.root / "portrait.py"
        scene.write_text("""import bpy
ASPECT = 0.5
CAMS = {"front": dict(loc=(0,-1,0), target=(0,0,0), lens=36)}
MUST_SEE = ("side", "center")
def build():
    for name, x in [("side", 0.4), ("center", 0)]:
        bpy.ops.mesh.primitive_cube_add(size=0.08, location=(x,0,0))
        bpy.context.object.name = name
""")
        self.run_script("run.py", scene, "stage=clay", "w=64", "spp=1")
        archive = self.root / "rounds/portrait"
        (record,) = json.loads((archive / "rounds.json").read_text())
        self.assertEqual([w[1] for w in record["lint"] if w[0] == "hidden"], ["side"])
        with Image.open(archive / record["file"]) as image:
            self.assertEqual(image.size, (64, 128))
