# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

import json
import re
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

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

    def test_bilingual_search_keeps_row_specific_matches_and_no_duplicates(self):
        for lang in ("en", "zh-CN"):
            with self.subTest(lang=lang):
                rock = list(lessons.handbook({"rock"}, lang))
                strata = list(lessons.handbook({"岩层"}, lang))
                self.assertEqual(len(rock), 2)
                self.assertEqual(strata, [rock[1]])
                self.assertEqual(list(lessons.handbook({"岩层", "rock"}, lang)), rock)
                self.assertEqual(list(lessons.handbook({"岩"}, lang)), [])
                self.assertEqual(list(lessons.handbook({"01"}, lang)), [])

    def test_world_checks_find_the_matching_studies_in_either_language(self):
        for zh, en, studies in (
            ("舷窗", "portholes", {"whale"}),
            ("依赖图", "depsgraph", {"liner"}),
            ("数据可视化", "dataviz", {"city"}),
            ("键盘", "keyboard", {"memory", "liner"}),
            ("微距", "macro", {"memory", "city"}),
        ):
            for lang in ("en", "zh-CN"):
                with self.subTest(topic=en, lang=lang):
                    results = list(lessons.handbook({zh}, lang))
                    self.assertEqual(results, list(lessons.handbook({en}, lang)))
                    self.assertEqual(results, list(lessons.handbook({zh, en}, lang)))
                    handbook = "README.md" if lang == "en" else "README.zh-CN.md"
                    targets = re.findall(
                        rf"/worlds/{re.escape(handbook)}#(\w+)", "\n".join(results)
                    )
                    self.assertEqual(set(targets), studies)

    def test_translated_lookup_survives_reordering_and_partial_copies(self):
        zh = self.root / "pitfalls.md"
        en = self.root / "pitfalls.en.md"
        zh.write_text(
            "| 02 | 雪山、岩层 | 波纹 | 等距 | 错开 |\n| 01 | 岩石 | 鼓包 | 平滑 | 切面 |\n",
            encoding="utf-8",
        )
        en.write_text(
            "| 01 | rock | Puffy | Smooth | Facets |\n| 02 | rock, alpine | Bands | Even | Vary |\n"
        )
        with patch.object(lessons, "PITFALLS", zh):
            self.assertEqual(
                list(lessons.handbook({"岩层"}, "en")), ["Bands · Even → Vary"]
            )
            self.assertEqual(list(lessons.handbook({"alpine"})), ["波纹 · 等距 → 错开"])
            zh.unlink()
            self.assertEqual(
                list(lessons.handbook({"alpine"}, "en")), ["Bands · Even → Vary"]
            )
            self.assertEqual(list(lessons.handbook({"rock"})), [])
            en.write_text("| rock 岩石 | Puffy | Smooth | Facets |\n", encoding="utf-8")
            self.assertEqual(
                list(lessons.handbook({"岩石"}, "en")), ["Puffy · Smooth → Facets"]
            )

    def approve(self, png):
        state = json.loads((png.parent / "rounds.json").read_text())[-1]["review"]
        review.prepare_independent(png, state)
        if review.needs_pick(state):
            submit(png, picked="AB"[review._blind_order(state).index("candidate")])
        for i in range(3):
            submit(
                png,
                reviewer=f"reviewer-{i}",
                findings={
                    "image_sha256": state["sha256"],
                    "seen": f"view {i}",
                    "severe": [],
                    "improve": [],
                },
            )
        submit(png, accept=True)

    def frame(self, scene, ok, *, pending=False, mode="high"):
        folder = self.root / scene
        folder.mkdir(exist_ok=True)
        log = folder / "rounds.json"
        records = json.loads(log.read_text()) if log.exists() else []
        n = len(records) + 1
        png = folder / f"{n:02d}_final_hero.png"
        Image.new("RGB", (45, 25), (n, 40, 80)).save(png)
        state = review.candidate(
            png, "hero", {"floor": (0, 0, 1, 1)}, records, mode=mode
        )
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
            if ok:
                self.approve(png)
            else:
                submit(png, fixes=["横缝消失"])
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
            submit(png, accept=True, self_reviewed="unit test")
        draft = review.folder(png) / "observations.json"
        form = json.loads(draft.read_text())
        form["trials"]["横缝消失"].update(approach=" ", resolved=True)
        draft.write_text(json.dumps(form))
        with self.assertRaisesRegex(ValueError, "approach"):
            submit(png, accept=True, self_reviewed="unit test")

    def test_older_observations_do_not_assert_an_approach(self):
        self.frame("platform", False)
        png = self.frame("platform", True, pending=True)
        draft = review.folder(png) / "observations.json"
        form = json.loads(draft.read_text())
        form.pop("trials")
        form["recheck"]["横缝消失"].pop("approach")
        draft.write_text(json.dumps(form))
        self.approve(png)
        lines = "\n".join(lessons.brief(["test-floor"], self.root))
        self.assertIn("未记录方法", lines)
        self.assertIn("有效 0 个场景", lines)

    def test_self_review_and_known_issues_are_not_verified_successes(self):
        p = self.frame("platform", True, pending=True, mode="self")
        submit(p, accept=True, self_reviewed="offline")
        self.assertFalse(lessons.brief(["test-floor"], self.root))
        q = self.frame("other", True)
        row = json.loads((q.parent / "rounds.json").read_text())[0]
        row["review"]["remaining"] = ["横缝消失"]
        self.assertFalse(list(lessons._verified_checks(row, q.parent)))
