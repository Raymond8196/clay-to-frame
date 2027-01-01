# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""Small CPU renders in temporary directories. No existing rounds are touched."""

import hashlib
import json
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from kit import review
from kit.archive import scene_lock

ROOT = Path(__file__).resolve().parents[1]


class PipelineTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def run_script(self, script, *args, error=None):
        result = subprocess.run(
            [sys.executable, ROOT / script, *args],
            cwd=self.root,
            capture_output=True,
            check=False,
            text=True,
            timeout=120,
        )
        output = result.stdout + result.stderr
        if error is None:
            self.assertEqual(result.returncode, 0, output)
        else:
            self.assertNotEqual(result.returncode, 0, output)
            self.assertIn(error, output)
        return output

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
            "run.py",
            scene,
            "stage=look",
            "w=160",
            "spp=2",
            "note=陶杯 <test>",
            "lang=zh-CN",
            "note_alt=Ceramic cup",
            "raw=keep",
        )
        (record,) = json.loads((archive / "rounds.json").read_text())
        self.assertEqual(record["n"], 101)
        self.assertEqual(record["note_alt"], "Ceramic cup")
        self.assertEqual(record["raw"], "101_look_hero.exr")
        self.assertEqual(
            (archive / record["raw"]).read_bytes(), (archive / "last.exr").read_bytes()
        )
        self.assertFalse((archive / record["raw"]).samefile(archive / "last.exr"))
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
        self.assertIn(">Ceramic cup</p>", page)
        self.assertIn("img/template-101.jpg", page)
        self.assertIn("160 × 90 · 2 spp · 0.0 EV · CPU", page)
        with Image.open(self.root / "out/img/template-101.jpg") as im:
            im.verify()

    def test_saved_project_uses_portable_paths(self):
        scene = self.root / "template.py"
        shutil.copy(ROOT / "scenes" / scene.name, scene)
        self.run_script("run.py", scene, "w=96", "spp=1", "blend=out/工程 A/demo.blend")
        self.assertTrue((self.root / "rounds/template/last.exr").is_file())
        check = self.root / "check.py"
        check.write_text("""
import bpy
from pathlib import Path
bpy.ops.wm.open_mainfile(filepath=str(Path("out/工程 A/demo.blend").resolve()), use_scripts=False)
assert bpy.context.scene.camera
assert bpy.context.scene.render.filepath.startswith("//renders/")
for screen in bpy.data.screens:
    for area in screen.areas:
        for space in area.spaces:
            if space.type == "FILE_BROWSER" and space.params:
                assert space.params.directory == b"//", space.params.directory
""")

        self.run_script(check)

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

    def test_snapshot_and_render_parameters(self):
        scene = self.root / "edit.py"
        scene.write_text("""from pathlib import Path
import bpy, inspect
CAMS = {"front": dict(loc=(0,-1,0), target=(0,0,0))}
DEVELOP = dict(ev=0.1, grain=0.0)
def build():
    Path(__file__).write_text("# edited during render")
    assert "def build" in inspect.getsource(build)
    bpy.ops.mesh.primitive_cube_add(size=0.1)
""")
        original = scene.read_bytes()
        self.run_script("run.py", scene, "stage=final", "w=96", "spp=3", "ev=-0.75")
        archive = self.root / "rounds/edit"
        (record,) = json.loads((archive / "rounds.json").read_text())
        self.assertNotEqual(scene.read_bytes(), original)
        self.assertEqual(
            (archive / record["file"]).with_suffix(".py").read_bytes(), original
        )
        self.assertEqual(record["source_sha256"], hashlib.sha256(original).hexdigest())
        self.assertRegex(record["kit_sha256"], r"^[0-9a-f]{64}$")
        self.assertTrue(record["blender_version"])
        self.assertEqual((record["w"], record["h"], record["spp"]), (96, 54, 3))
        self.assertEqual(record["develop"], {"ev": -0.75, "grain": 0})
        self.assertEqual(record["ev"], -0.75)
        self.assertEqual(record["device"], "CPU")
        self.assertEqual(record["backend"], "CPU")
        self.assertTrue(record["devices"])
        self.assertIn("mean", record["exposure"])

    def test_default_self_review_cli_and_opt_in(self):
        scene = self.root / "template.py"
        shutil.copy(ROOT / "scenes" / scene.name, scene)
        archive = self.root / "rounds/template"
        for n in (1, 2):
            output = self.run_script("run.py", scene, "stage=final", "w=96", "spp=1")
            png = archive / f"{n:02d}_final_hero.png"
            self.assertIn("Self-review", output)
            self.assertNotIn("--findings", output)
            self.assertNotIn("--picked", output)
            folder = review.folder(png)
            draft = folder / "observations.json"
            self.assertFalse((folder / "independent").exists())
            self.assertFalse((folder / "blind").exists())
            data = json.loads(draft.read_text())
            data.update(
                frame="visible",
                challenge="edges",
                regions=dict.fromkeys(data["regions"], "visible"),
                comparison="unchanged",
            )
            draft.write_text(json.dumps(data))
            if n == 1:
                self.assertIn(
                    "self-reviewed", self.run_script("review.py", png, "--accept")
                )
            else:
                self.run_script("review.py", png, "--high-quality")
                self.assertTrue((folder / "blind" / "A.png").is_file())
                self.run_script("review.py", png, "--accept", error="0 of 3")
                self.run_script(
                    "review.py",
                    png,
                    "--accept",
                    "--self-reviewed",
                    "skip",
                    error="cannot use --self-reviewed",
                )

    def test_final_review_cli(self):
        scene = self.root / "work 样例" / "study.py"
        scene.parent.mkdir()
        scene.write_text("""import bpy
CAMS = {"hero": dict(loc=(0,-1,0), target=(0,0,0))}
REVIEW_REGIONS = {"hero": {"左侧": (0,0,0.5,1)}}
LESSON_TAGS = ("terrain", "fog")
def build():
    print("BUILD START",flush=True)
    bpy.ops.mesh.primitive_cube_add(size=0.1)
""")
        output = self.run_script(
            "run.py", scene, "stage=final", "w=96", "spp=1", "lang=zh-CN"
        )
        self.assertLess(output.index("岩层像波纹"), output.index("BUILD START"))
        archive = scene.parent / "rounds/study"
        png = archive / "01_final_hero.png"
        for flag in ("--accept", "--revise"):
            hint = next(line for line in output.splitlines() if flag in line)
            command = shlex.split(hint.split(" · ", 1)[1])
            self.assertEqual(
                command[:4], [sys.executable, str(ROOT / "review.py"), str(png), flag]
            )
        folder = archive / "review" / png.stem
        with Image.open(folder / "01.png") as crop:
            self.assertEqual(crop.size, (48, 54))
        draft = folder / "observations.json"
        self.run_script("review.py", png, "--accept", error="Missing visual evidence")
        data = json.loads(draft.read_text())
        self.assertEqual(data["regions"], {"左侧": ""})
        data.update(
            frame="主体居中", challenge="棱边过锐", regions={"左侧": "直角边缘可见"}
        )
        draft.write_text(json.dumps(data))
        self.run_script("review.py", png, "--revise", "缺少倒角")
        record = json.loads((archive / "rounds.json").read_text())[0]
        self.assertEqual(record["lesson_tags"], ["terrain", "fog"])
        self.assertEqual(record["review"]["status"], "revise")
        self.assertEqual(record["review"]["fixes"], ["缺少倒角"])
        self.run_script("page.py", archive.parent, "out")
        html = (self.root / "out/index.html").read_text()
        self.assertIn("01 / revise", html)
        self.run_script("page.py", archive.parent, "out", "--lang", "zh-CN")
        html = (self.root / "out/index.html").read_text()
        self.assertIn("01 / 需返修", html)
        self.assertIn('lang="zh-CN"', html)
        self.assertIn("拖动对比", html)
        self.assertNotIn("raw", record)
        result = self.run_script(
            "run.py", scene, "stage=clay", "w=96", "spp=1", "lang=en"
        )
        self.assertLess(
            result.index("Repeating rock strata"), result.index("BUILD START")
        )
        self.assertNotIn("缺少倒角", html)

        # Complete the actual CLI path with a second final after the clay pass.
        final = self.run_script(
            "run.py", scene, "stage=final", "review=high", "w=128", "spp=1", "lang=en"
        )
        row = json.loads((archive / "rounds.json").read_text())[-1]
        candidate = archive / row["file"]
        sha = hashlib.sha256(candidate.read_bytes()).hexdigest()
        self.assertIn(f"image_sha256 {sha}", final)
        self.assertIn("默认自查", output)
        self.assertNotIn("--findings", output)
        self.assertEqual(row["review"]["mode"], "high")
        self.assertIn("--findings FILE.json --reviewer ID", final)
        self.assertIn("--picked LETTER", final)
        self.assertNotIn("--picked", output)
        form_path = archive / "review" / candidate.stem / "observations.json"
        form = json.loads(form_path.read_text())
        form.update(
            frame="test frame",
            challenge="test challenge",
            comparison="test comparison",
            regions={"左侧": "test edge"},
        )
        form["recheck"]["缺少倒角"].update(
            approach="bevel", resolved=True, evidence="test evidence"
        )
        form_path.write_text(json.dumps(form))
        for i in range(3):
            response = self.root / f"review-{i}.json"
            response.write_text(
                json.dumps(
                    {
                        "image_sha256": sha,
                        "seen": f"fixture {i}",
                        "severe": [],
                        "improve": [],
                    }
                )
            )
            self.run_script(
                "review.py",
                candidate,
                "--findings",
                response,
                "--reviewer",
                f"reviewer-{i}",
            )
        self.run_script(
            "review.py", candidate, "--accept", error="Missing blind choice"
        )
        letter = "AB"[review._blind_order(row["review"]).index("candidate")]
        self.run_script("review.py", candidate, "--picked", letter)
        self.assertIn("accepted", self.run_script("review.py", candidate, "--accept"))

    def test_preflight_and_lock_prevent_build(self):
        scene = self.root / "locked.py"
        scene.write_text("""from pathlib import Path
CAMS = {"hero": dict(loc=(0,-1,0), target=(0,0,0))}
def build():
    Path("built").touch()
""")
        archive = self.root / "rounds/locked"
        (self.root / "occupied").write_text("keep")
        with scene_lock(archive):
            self.run_script("run.py", scene, "w=64", "spp=1", error="already running")
            with scene_lock(self.root / "rounds/other"):
                pass
        for option, error in [
            ("stage=bad", "Unknown stage"),
            ("cam=bad", "Invalid camera"),
            ("gpu=bad", "Unsupported Cycles backend"),
            ("w=1", "outside Blender range"),
            ("blend=occupied/test.blend", "Cannot prepare Blender output"),
            ("blend=rounds", "Expected a Blender file"),
        ]:
            with self.subTest(option=option):
                self.run_script("run.py", scene, option, "spp=1", error=error)
        self.assertFalse((self.root / "built").exists())
        self.assertFalse((archive / "last.exr").exists())
        self.assertFalse((archive / "rounds.json").exists())
        with scene_lock(archive):
            pass

    def test_clay_hide_and_camera_specific_checks(self):
        scene = self.root / "glass.py"
        scene.write_text("""import bpy
CAMS = {key: dict(loc=(0,-2,0), target=(0,0,0), lens=36) for key in ("hero","macro")}
MUST_SEE = {"hero": ("not_in_macro",), "macro": ("target","cover")}
CLAY_HIDE = ("cover",)
def build():
    for name, y, size in (("target", 0, 0.16), ("cover",-1,0.6)):
        bpy.ops.mesh.primitive_cube_add(size=size, location=(0,y,0))
        bpy.context.object.name = name
""")
        for stage, expected in (("look", ["target"]), ("clay", ["cover"])):
            self.run_script(
                "run.py", scene, "cam=macro", "stage=" + stage, "w=80", "spp=1"
            )
            latest = json.loads((self.root / "rounds/glass/rounds.json").read_text())[
                -1
            ]
            self.assertEqual(
                [w[1] for w in latest["lint"] if w[0] == "hidden"], expected
            )
