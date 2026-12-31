# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from PIL import Image

from kit import review
from kit.archive import scene_lock, write_manifest
from page import build
from review import submit


class ReviewTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.directory = self.root / "rounds" / "study"
        self.directory.mkdir(parents=True)
        self.log = self.directory / "rounds.json"
        write_manifest(self.log, [])

    def records(self):
        return json.loads(self.log.read_text())

    def render(self, cam="hero", stage="final"):
        records = self.records()
        n = len(records) + 1
        png = self.directory / f"{n:02d}_{stage}_{cam}.png"
        Image.new("RGB", (90, 50), (40 * n, 0, 0)).save(png)
        row = {
            "n": n,
            "file": png.name,
            "cam": cam,
            "stage": stage,
            "lint": [],
            "note": "",
        }
        if stage == "final":
            state = review.candidate(png, cam, {"rock": (0, 0, 0.5, 1)}, records)
            row["review"] = state
            review.prepare(png, state)
        write_manifest(self.log, records + [row])
        return png

    def fill(self, png, resolved=True):
        p = review.folder(png) / "observations.json"
        form = json.loads(p.read_text())
        form.update(frame="主体明暗分开", challenge="边角有细碎噪点")
        form["regions"]["rock"] = "暗壁有裂隙"
        if "comparison" in form:
            form["comparison"] = "雪线降低，暗面层次保留"
        for item in form["recheck"].values():
            item.update(resolved=resolved, evidence="查验暗面层纹间隔")
        p.write_text(json.dumps(form))
        return p

    def test_regions_by_camera_and_validation(self):
        scene = SimpleNamespace(REVIEW_REGIONS={"hero": {"wall": (0, 0.25, 1, 1)}})
        self.assertEqual(list(review.regions_for(scene, "hero")), ["wall"])
        self.assertEqual(len(review.regions_for(scene, "macro")), 4)
        for bad in [
            {},
            {"": (0, 0, 1, 1)},
            {"x": (0, 0, 2, 1)},
            {"x": (0, 0, 0, 1)},
            {"x": "0123"},
        ]:
            scene.REVIEW_REGIONS = {"*": bad}
            with self.assertRaisesRegex(ValueError, "REVIEW_REGIONS"):
                review.regions_for(scene, "hero")

    def test_crops_can_be_rebuilt_without_losing_notes(self):
        png = self.render()
        draft = self.fill(png)
        crop = draft.parent / "01.png"
        crop.unlink()
        self.assertEqual(submit(png), draft)
        with Image.open(crop) as im:
            self.assertEqual(im.size, (45, 50))
        self.assertEqual(submit(png, accept=True), "accepted")
        evidence = json.loads(draft.read_text())
        draft.unlink()
        submit(png)
        self.assertEqual(json.loads(draft.read_text()), evidence)
        with self.assertRaisesRegex(ValueError, "already recorded"):
            submit(png, fixes=["change history"])

    def test_evidence_is_required_and_is_tied_to_this_image(self):
        png = self.render()
        with self.assertRaisesRegex(ValueError, "frame"):
            submit(png, accept=True)
        draft = self.fill(png)
        original = json.loads(draft.read_text())
        for key, value in (
            ("regions", {}),
            ("regions", {"rock": " "}),
            ("challenge", ""),
            ("sha256", "old"),
        ):
            draft.write_text(json.dumps({**original, key: value}))
            with self.assertRaises(ValueError):
                submit(png, accept=True)
            self.assertEqual(self.records()[0]["review"]["status"], "pending")
        draft.write_text(json.dumps(original))
        with scene_lock(self.directory), self.assertRaises(BlockingIOError):
            submit(png, accept=True)
        Image.new("RGB", (90, 50), "blue").save(png)
        with self.assertRaisesRegex(ValueError, "image changed"):
            submit(png, accept=True)

    def test_recheck_survives_drafts_and_other_cameras(self):
        old = self.render()
        self.fill(old)
        submit(old, fixes=["层纹过齐"])
        self.render(stage="look")
        macro = self.render(cam="macro")
        self.assertFalse(self.records()[-1]["review"]["recheck"])
        self.assertNotIn("baseline", self.records()[-1]["review"])
        self.fill(macro)
        submit(macro, accept=True)
        new = self.render()
        form = self.fill(new, resolved=False)
        self.assertEqual(self.records()[-1]["review"]["baseline"]["n"], 1)
        self.assertTrue((form.parent / "compare.jpg").is_file())
        with self.assertRaisesRegex(ValueError, "unresolved"):
            submit(new, accept=True)
        submit(new, fixes=["雾太厚"])
        last = self.render()
        self.assertEqual(
            self.records()[-1]["review"]["recheck"], ["层纹过齐", "雾太厚"]
        )
        draft = self.fill(last)
        form = json.loads(draft.read_text())
        for key, value in (("comparison", ""), ("recheck", {})):
            draft.write_text(json.dumps({**form, key: value}))
            with self.assertRaises(ValueError):
                submit(last, accept=True)
        draft.write_text(json.dumps(form))
        self.assertEqual(submit(last, accept=True), "accepted")

    def test_compare_to_last_accepted_and_reject_changed_baseline(self):
        best = self.render()
        self.fill(best)
        submit(best, accept=True)
        other = self.render()
        self.fill(other)
        submit(other, fixes=["lighting"])
        newest = self.render()
        self.fill(newest)
        self.assertEqual(self.records()[-1]["review"]["baseline"]["n"], 1)
        self.assertEqual(self.records()[-1]["review"]["recheck"], ["lighting"])
        Image.new("RGB", (90, 50), "white").save(best)
        with self.assertRaisesRegex(ValueError, "Comparison image changed"):
            submit(newest, accept=True)
        build(self.directory.parent, self.root / "web")
        page = (self.root / "web/index.html").read_text()
        for text in ("01 / changed", "02 / revise", "03 / pending"):
            self.assertIn(text, page)
        self.assertNotIn("主体明暗分开", page)

    def test_stale_candidate_cannot_change_a_newer_review(self):
        old = self.render()
        self.fill(old)
        self.render()
        with self.assertRaisesRegex(ValueError, "latest candidate"):
            submit(old, accept=True)

    def test_legacy_final_is_a_reference_but_not_an_approval(self):
        image = self.render()
        old = self.records()[0]
        old.pop("review")
        write_manifest(self.log, [old])
        build(self.directory.parent, self.root / "web")
        self.assertIn("01 / unreviewed", (self.root / "web/index.html").read_text())
        bad = self.directory / "02_final_hero.png"
        bad.write_bytes(b"broken")
        write_manifest(self.log, [old, {**old, "n": 2, "file": bad.name}, {"n": 3}])
        png = self.render()
        self.assertEqual(self.records()[-1]["review"]["baseline"]["file"], image.name)
        self.fill(png)
        self.assertEqual(submit(png, accept=True), "accepted")
