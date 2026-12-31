# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from PIL import Image

from kit import lessons, review
from kit.archive import write_manifest
from review import submit


class LessonTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_handbook_and_exact_tags(self):
        hits = "\n".join(lessons.brief(["TeRrAiN", "fog"], self.root))
        self.assertIn("岩层像波纹", hits)
        self.assertIn("山腰雾", hits)
        self.assertNotIn("地砖", hits)
        self.assertIn("灰浆", "\n".join(lessons.brief(["铺装"], self.root)))
        self.assertFalse(lessons.brief(["rainbow"], self.root))
        self.assertEqual(lessons.tags_for(SimpleNamespace(), "My Scene"), ["my scene"])
        self.assertEqual(
            lessons.tags_for(SimpleNamespace(LESSON_TAGS=["Paving", "paving"]), "x"),
            ["paving"],
        )
        with self.assertRaisesRegex(ValueError, "LESSON_TAGS"):
            lessons.tags_for(SimpleNamespace(LESSON_TAGS="paving"), "x")
        for row in lessons.PITFALLS.read_text().splitlines():
            if row.startswith("| "):
                self.assertEqual(len(row.split("|")), 6, row)

    def frame(self, scene, ok, *, pending=False):
        folder = self.root / scene
        folder.mkdir(exist_ok=True)
        log = folder / "rounds.json"
        records = json.loads(log.read_text()) if log.exists() else []
        n = len(records) + 1
        png = folder / f"{n:02d}_final_hero.png"
        Image.new("RGB", (45, 25), (n, 40, 80)).save(png)
        state = review.candidate(png, "hero", {"floor": (0, 0, 1, 1)}, records)
        draft = review.prepare(png, state)
        record = {
            "review": state,
            "lesson_tags": ["test-floor"],
            "file": png.name,
            "n": n,
            "cam": "hero",
            "stage": "final",
        }
        write_manifest(log, records + [record])
        form = json.loads(draft.read_text())
        form.update(
            frame="全图",
            challenge="边角",
            regions={"floor": "接缝"},
            comparison="保留构图",
        )
        area = "recheck" if form["recheck"] else "trials"
        form[area]["横缝消失"] = {
            "approach": "检查投影宽度",
            "resolved": ok,
            "evidence": "亮面可辨" if ok else "阴影处断线",
        }
        draft.write_text(json.dumps(form))
        if not pending:
            submit(png, accept=ok, fixes=[] if ok else ["横缝消失"])
        return png

    def test_cross_scene_evidence_and_failure_retention(self):
        self.frame("platform", False)
        self.frame("platform", True)
        self.frame("platform", True)
        self.frame("terrace", True)
        self.frame("garden", True, pending=True)
        lines = "\n".join(lessons.brief(["test-floor"], self.root))
        self.assertIn("有效 2 个场景，未解决 1 个场景", lines)
        self.assertEqual(lines.count("亮面可辨"), 2)
        self.assertIn("阴影处断线", lines)
        self.assertNotIn("garden", lines)
        english = "\n".join(lessons.brief(["test-floor"], self.root, "en"))
        self.assertIn("resolved in 2 scene(s), open in 1", english)
        self.assertIn("阴影处断线", english)
        self.assertIn("verified", english)
        self.assertFalse(lessons.brief(["other-topic"], self.root))

    def test_invalid_or_changed_files_are_not_evidence(self):
        png = self.frame("platform", True)
        (self.root / "bad").mkdir()
        (self.root / "bad" / "rounds.json").write_text("not json")
        self.assertTrue(lessons.brief(["test-floor"], self.root))
        png.write_bytes(b"edited")
        self.assertFalse(lessons.brief(["test-floor"], self.root))
        png.unlink()
        self.assertFalse(lessons.brief(["test-floor"], self.root))

    def test_unresolved_or_incomplete_prevention_trials_block_acceptance(self):
        png = self.frame("platform", False, pending=True)
        with self.assertRaisesRegex(ValueError, "unresolved"):
            submit(png, accept=True)
        draft = review.folder(png) / "observations.json"
        form = json.loads(draft.read_text())
        form["trials"]["横缝消失"].update(approach=" ", resolved=True)
        draft.write_text(json.dumps(form))
        with self.assertRaisesRegex(ValueError, "approach"):
            submit(png, accept=True)

    def test_older_observations_do_not_assert_an_approach(self):
        self.frame("platform", False)
        png = self.frame("platform", True, pending=True)
        draft = review.folder(png) / "observations.json"
        form = json.loads(draft.read_text())
        form.pop("trials")
        form["recheck"]["横缝消失"].pop("approach")
        draft.write_text(json.dumps(form))
        submit(png, accept=True)
        lines = "\n".join(lessons.brief(["test-floor"], self.root))
        self.assertIn("未记录方法", lines)
        self.assertIn("有效 0 个场景", lines)
