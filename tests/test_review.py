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

    def letter(self, role):
        state = self.records()[-1]["review"]
        return "AB"[review._blind_order(state).index(role)]

    def critique(self, png, severe=(), **changes):
        """One more reviewer with their own name and words."""
        self.critics = getattr(self, "critics", 0) + 1
        data = {
            "seen": f"rock wall, view {self.critics}",
            "severe": list(severe),
            "improve": [],
        }
        reviewer = changes.pop("reviewer", f"critic {self.critics}")
        return submit(png, findings=data | changes, reviewer=reviewer)

    def accept(self, png, severe=()):
        """The complete path: independent findings, a blind choice, then acceptance."""
        for found in (list(severe), [], []):
            self.critique(png, found)
        if review.needs_pick(self.records()[-1]["review"]):
            submit(png, picked=self.letter("candidate"))
        return submit(png, accept=True)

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
        self.assertEqual(self.accept(png), "accepted")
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
        self.accept(macro)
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
        self.assertEqual(self.accept(last), "accepted")

    def test_compare_to_last_accepted_and_reject_changed_baseline(self):
        best = self.render()
        self.fill(best)
        self.accept(best)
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
        self.assertEqual(self.accept(png), "accepted")

    def test_author_cannot_pass_their_own_frame(self):
        png = self.render()
        self.fill(png)
        with self.assertRaisesRegex(ValueError, "independent findings"):
            submit(png, accept=True)
        handle = {"part": "cup handle", "what": "lower end floats off the wall"}
        for bad in (
            [],
            {"severe": [], "improve": []},
            {"seen": " ", "severe": [], "improve": []},
            {"seen": "cup", "severe": [{"part": "cup"}], "improve": []},
            {"seen": "cup", "severe": [], "improve": [handle] * 4},
        ):
            with self.assertRaises(ValueError):
                submit(png, findings=bad, reviewer="critic")
        with self.assertRaisesRegex(ValueError, "severe"):
            self.accept(png, severe=[handle])
        with self.assertRaisesRegex(ValueError, "severe"):
            submit(png, accept=True, self_reviewed="no reviewer")
        # A severe finding follows the scene even if the author leaves it out.
        submit(png, fixes=["steam"])
        self.render()
        self.assertEqual(
            self.records()[-1]["review"]["recheck"],
            ["steam", "cup handle · lower end floats off the wall"],
        )

    def test_self_review_is_possible_but_recorded(self):
        png = self.render()
        self.fill(png)
        result = submit(png, accept=True, self_reviewed="no second agent here")
        self.assertEqual(result, "accepted (self-reviewed)")
        self.assertIn("no second agent", self.records()[0]["review"]["self_reviewed"])

    def test_independent_files_hide_the_process(self):
        old = self.render()
        self.assertFalse((review.folder(old) / "blind").exists())
        self.fill(old)
        submit(old, fixes=["layers"])
        new = self.render()
        submit(new)
        out = review.folder(new)
        names = sorted(p.name for p in (out / "independent").iterdir())
        self.assertEqual(names, [f"{n:02d}.png" for n in range(1, 10)] + ["frame.png"])
        blind = {p.stem: p for p in (out / "blind").iterdir()}
        self.assertEqual(sorted(blind), ["A", "B"])
        for role, png in (("candidate", new), ("baseline", old)):
            with Image.open(png) as source, Image.open(blind[self.letter(role)]) as im:
                self.assertEqual(im.getpixel((0, 0)), source.getpixel((0, 0)))

    def test_losing_candidate_returns_to_the_best_frame(self):
        best = self.render()
        self.fill(best)
        for _ in range(review.REVIEWERS):
            self.critique(best)
        submit(best, fixes=["flat steam"])
        worse = self.render()
        self.fill(worse)
        self.critique(worse)
        with self.assertRaisesRegex(ValueError, "1 of 3"):
            submit(worse, accept=True)
        for _ in range(review.REVIEWERS - 1):
            self.critique(worse)
        with self.assertRaisesRegex(ValueError, "blind choice"):
            submit(worse, accept=True)
        self.assertEqual(submit(worse, picked=self.letter("baseline")), "rejected")
        with self.assertRaisesRegex(ValueError, "already recorded"):
            submit(worse, accept=True)
        # A third attempt starts again from the best frame and its open issues.
        third = self.render()
        state = self.records()[-1]["review"]
        self.assertEqual(state["baseline"]["n"], 1)
        self.assertEqual(state["recheck"], ["flat steam"])
        with self.assertRaisesRegex(ValueError, "already recorded|latest"):
            submit(best, accept=True)
        submit(third, picked=self.letter("baseline"))
        self.assertIn("accepted", submit(best, accept=True))

    def test_blind_winner_becomes_the_next_baseline(self):
        first = self.render()
        self.fill(first)
        self.accept(first)
        second = self.render()
        self.fill(second)
        submit(second, picked=self.letter("candidate"))
        submit(second, fixes=["grain"])
        self.render()
        self.assertEqual(self.records()[-1]["review"]["baseline"]["n"], 2)

    def test_one_review_counts_once(self):
        png = self.render()
        self.fill(png)
        self.critique(png, seen="Dark wall", reviewer="a1")
        for reviewer, seen in (
            ("a1", "another text"),
            (" A1 ", "another text"),
            ("b2", "dark  wall "),  # identical in every field
            ("", "another text"),
            (None, "another text"),
        ):
            with self.assertRaises(ValueError):
                self.critique(png, seen=seen, reviewer=reviewer)
        self.assertEqual(len(self.records()[0]["review"]["independent"]), 1)
        with self.assertRaisesRegex(ValueError, "1 of 3"):
            submit(png, accept=True)
        # The same reviewer may still look at another image.
        self.critique(self.render(), seen="Dark wall", reviewer="a1")

    def test_best_frame_can_complete_its_reviews(self):
        best = self.render()
        self.fill(best)
        self.critique(best)
        submit(best, fixes=["flat steam"])
        worse = self.render()
        with self.assertRaisesRegex(ValueError, "already recorded"):
            self.critique(best)
        submit(worse, picked=self.letter("baseline"))
        with self.assertRaisesRegex(ValueError, "1 of 3"):
            submit(best, accept=True)
        with self.assertRaisesRegex(ValueError, "already recorded"):
            submit(best, fixes=["replace the record"])
        self.critique(best)
        self.critique(best)
        # The frame is the best one, yet what it was sent back for is still there.
        self.assertEqual(
            submit(best, accept=True), "accepted with known issues: flat steam"
        )
        self.assertEqual(self.records()[0]["review"]["remaining"], ["flat steam"])

    def test_late_severe_finding_on_the_best_frame_is_carried(self):
        best = self.render()
        self.fill(best)
        submit(best, fixes=["flat steam"])
        submit(self.render(), picked=self.letter("baseline"))
        self.critique(best, [{"part": "cliff", "what": "melted"}])
        with self.assertRaisesRegex(ValueError, "severe"):
            submit(best, accept=True)
        self.render()
        self.assertEqual(
            self.records()[-1]["review"]["recheck"], ["flat steam", "cliff · melted"]
        )

    def test_best_frame_can_make_a_skipped_blind_choice(self):
        first = self.render()
        self.fill(first)
        submit(first, fixes=["grain"])
        second = self.render()
        self.fill(second)
        letter = self.letter("candidate")
        submit(second, fixes=["steam"])
        third = self.render()
        # The second frame never beat the first, so the first stays the reference.
        self.assertEqual(self.records()[-1]["review"]["baseline"]["n"], 1)
        submit(third, picked=self.letter("baseline"))
        for _ in range(review.REVIEWERS):
            self.critique(second)
        with self.assertRaisesRegex(ValueError, "blind choice"):
            submit(second, accept=True)
        submit(second, picked=letter)
        with self.assertRaisesRegex(ValueError, "already recorded"):
            submit(second, picked=letter)
        self.assertIn("accepted", submit(second, accept=True))

    def test_severe_findings_survive_without_a_decision(self):
        first = self.render()
        self.fill(first)
        submit(first, fixes=["grain"])
        self.critique(self.render(), [{"part": "handle", "what": "floats"}])
        self.critique(
            self.render(),
            [{"part": "handle", "what": "floats"}, {"part": "cliff", "what": "melted"}],
        )
        self.render(cam="macro")
        self.assertEqual(self.records()[-1]["review"]["recheck"], [])
        last = self.render()
        issues = ["grain", "handle · floats", "cliff · melted"]
        self.assertEqual(self.records()[-1]["review"]["recheck"], issues)
        # Once a later frame is decided, resolved issues do not come back.
        self.fill(last)
        submit(last, fixes=["steam"])
        self.render()
        self.assertEqual(self.records()[-1]["review"]["recheck"], ["steam"])

    def test_duplicates_never_hide_a_severe_finding(self):
        handle = {"part": "handle", "what": "floats"}
        png = self.render()
        self.fill(png)
        self.critique(png, seen="A cup", reviewer="a")
        self.critique(png, [handle], seen="A cup", reviewer="b")
        cliff = {"part": "cliff", "what": "melted"}
        self.critique(png, [cliff], seen="A cup", reviewer="a")
        state = self.records()[0]["review"]
        self.assertEqual(review.severe(state), ["handle · floats", "cliff · melted"])
        self.assertEqual(review._reviewers(state), {"a", "b"})
        with self.assertRaisesRegex(ValueError, "repeat"):
            self.critique(png, [handle], seen="a  cup", reviewer="c")

    def test_reviews_arriving_after_a_revision_are_kept(self):
        png = self.render()
        self.fill(png)
        submit(png, fixes=["grain"])
        self.critique(png, [{"part": "handle", "what": "floats"}])
        with self.assertRaisesRegex(ValueError, "already recorded"):
            submit(png, accept=True)
        self.render()
        self.assertEqual(
            self.records()[-1]["review"]["recheck"], ["grain", "handle · floats"]
        )

    def test_older_archives_cannot_skip_the_blind_choice(self):
        for stage, known in (("final", True), ("final", False), ("look", True)):
            cam = f"{stage}{known}"
            self.render(cam=cam, stage=stage)
            png = self.render(cam=cam)
            self.fill(png)
            records = self.records()
            del records[-1]["review"]["baseline"]["stage"]
            # Unnamed reviews come from an earlier version and do not count.
            records[-1]["review"]["independent"] = [{"severe": [], "improve": []}] * 3
            if not known:
                del records[-2]["stage"]
            write_manifest(self.log, records)
            submit(png)
            blind = review.folder(png) / "blind"
            self.assertEqual(blind.exists(), stage == "final")
            with self.assertRaisesRegex(ValueError, "0 of 3"):
                submit(png, accept=True)
            for _ in range(review.REVIEWERS):
                self.critique(png)
            if stage == "final":
                with self.assertRaisesRegex(ValueError, "blind choice"):
                    submit(png, accept=True)
                submit(png, picked=self.letter("candidate"))
            self.assertEqual(submit(png, accept=True), "accepted")

    def test_blind_choice_is_final(self):
        first = self.render()
        self.fill(first)
        submit(first, fixes=["grain"])
        second = self.render()
        submit(second, picked=self.letter("candidate"))
        for role in ("baseline", "candidate"):
            with self.assertRaisesRegex(ValueError, "already recorded"):
                submit(second, picked=self.letter(role))
        state = self.records()[-1]["review"]
        self.assertEqual((state["status"], state["picked"]), ("pending", "candidate"))

    def test_empty_findings_file_is_an_error(self):
        with self.assertRaisesRegex(ValueError, "three fields"):
            submit(self.render(), findings=None, reviewer="critic")
