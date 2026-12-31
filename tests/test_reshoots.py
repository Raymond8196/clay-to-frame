# SPDX-License-Identifier: GPL-3.0-or-later

"""Smoke-test the two published scene edits in isolated Blender processes."""

import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]


class ReshootTests(unittest.TestCase):
    def check_example(self, script):
        with TemporaryDirectory() as tmp:
            result = subprocess.run(
                [sys.executable, "-c", script, tmp],
                cwd=ROOT,
                check=False,
                capture_output=True,
                text=True,
                timeout=120,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_four_saved_views(self):
        self.check_example("""
from pathlib import Path
import sys
from tools.rf_views import shoot
from PIL import Image
import bpy
from kit import rig
from scenes import rf

d = Path(sys.argv[1])
bpy.ops.wm.read_factory_settings(use_empty=True)
rf.build()
rig.camera(**rf.CAMS['film'])
bpy.context.scene.render.engine = 'CYCLES'
src = d / 'rf.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(src))
shoot(src, d / 'views', 128, 1)
images = set()
for name in ('hero', 'overhead', 'macro', 'film'):
    with Image.open(d / 'views' / (name + '.png')) as image:
        assert image.size == (128, 72)
        images.add(image.tobytes())
assert len(images) == 4
try:
    shoot(src, d / 'views', 128, 1)
except FileExistsError:
    pass
else:
    raise AssertionError('Reshoot would overwrite an existing set')
""")

    def test_clock_replay_preserves_the_window_clocks(self):
        self.check_example("""
import math
from pathlib import Path
import runpy
import sys
import bpy

d = Path(sys.argv[1])
root = Path('docs/gallery/clock')
bpy.ops.wm.read_factory_settings(use_empty=True)
runpy.run_path(str(root / 'source/12_final_hero.py'))['build']()
retime = runpy.run_path(str(root / 'retime.py'))['retime']
src, dst = d / 'a.blend', d / 'b.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(src), compress=True)
def rotations():
    return {obj.name: tuple(obj.rotation_euler) for obj in bpy.context.scene.objects}
before = rotations()
original = src.read_bytes()
retime(src, dst)
assert src.read_bytes() == original
bpy.ops.wm.open_mainfile(filepath=str(dst), use_scripts=False)
after = rotations()
assert before.keys() == after.keys()
assert {k for k in before if before[k] != after[k]} == {
    'arbor', 'arbor.001', 'arbor.002', 'arbor.003'
}
for suffix in ('', '.001'):
    for name, angle in [('long hand', 240), ('short hand', 140)]:
        pivot = bpy.context.scene.objects[name + suffix].parent
        assert pivot.parent.parent.name == 'station clock'
        assert abs(math.degrees(pivot.rotation_euler.y) - angle) < .001
try:
    retime(src, src)
except ValueError:
    pass
else:
    raise AssertionError('Input project would be overwritten')
""")
