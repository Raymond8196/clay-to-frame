# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""Check the files a new user receives. No network or installed skill required."""

import os
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urlsplit

from kit import lessons

ROOT = Path(__file__).resolve().parents[1]


class DistributionTests(unittest.TestCase):
    def test_lesson_links_work_from_another_project(self):
        with TemporaryDirectory() as project:
            for lang in ("en", "zh-CN"):
                output = subprocess.check_output(
                    [
                        sys.executable,
                        "-S",
                        ROOT / "kit/lessons.py",
                        "terrain",
                        "camera",
                        "paving",
                        "--lang",
                        lang,
                    ],
                    cwd=project,
                    text=True,
                )
                links = re.findall(r"\]\(([^)]+)\)", output)
                self.assertTrue(links)
                self.assertTrue(
                    any(urlsplit(link).fragment == "alpine" for link in links)
                )
                for link in links:
                    url = urlsplit(link)
                    self.assertEqual(url.scheme, "file")
                    target = Path(unquote(url.path))
                    self.assertTrue(target.is_file() and target.is_relative_to(ROOT))

    @unittest.skipUnless(shutil.which("git"), "Git is required to check ignore rules")
    def test_local_rounds_and_previews_are_ignored_but_scenes_can_be_committed(self):
        with TemporaryDirectory() as folder:
            shutil.copy(ROOT / ".gitignore", folder)
            subprocess.run(["git", "init", "-q"], cwd=folder, check=True)
            ignored = subprocess.check_output(
                [
                    "git",
                    "check-ignore",
                    "scenes/rounds/new/01_clay_main.png",
                    "out/journal/index.html",
                    "scenes/new.py",
                    "docs/gallery/new.jpg",
                ],
                cwd=folder,
                text=True,
            )
            self.assertEqual(
                ignored.splitlines(),
                ["scenes/rounds/new/01_clay_main.png", "out/journal/index.html"],
            )

    @unittest.skipUnless(shutil.which("bash"), "The castle wrapper uses Bash")
    def test_castle_stops_on_render_failure_and_propagates_post_exit(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "tmp_sun rise.exr").write_text("old")
            (root / "castle.py").write_text(
                "import sys\nassert sys.argv[1:] == ['sun rise.png','cam=wide','w=80','spp=1','clay=1']\n"
                "sys.exit(17)\n"
            )
            (root / "post.py").write_text(
                "import pathlib,sys\npathlib.Path('called').touch()\n"
                "assert sys.argv[1:]==['tmp_sun rise.exr','sun rise.png','ev=0']\nsys.exit(23)\n"
            )

            def run():
                return subprocess.run(
                    [
                        "bash",
                        ROOT / "examples/castle/r.sh",
                        "sun rise",
                        "wide",
                        "80",
                        "1",
                        "clay=1",
                        "--",
                        "ev=0",
                    ],
                    cwd=root,
                    env={
                        **os.environ,
                        "PATH": str(Path(sys.executable).parent)
                        + os.pathsep
                        + os.environ["PATH"],
                    },
                    check=False,
                ).returncode

            self.assertEqual(run(), 17)
            self.assertFalse((root / "called").exists())
            (root / "castle.py").write_text("")
            self.assertEqual(run(), 23)
            self.assertTrue((root / "called").exists())

    def test_handbooks_have_local_topics_and_matching_ids(self):
        def rows(file, pattern):
            ids = set()
            for line in file.read_text(encoding="utf-8").splitlines():
                if not line.startswith("| ") or line.startswith(("| # |", "| ID |")):
                    continue
                fields = [f.strip() for f in line.strip("|").split("|")]
                self.assertEqual(len(fields), 5, line)
                self.assertTrue(all(fields), line)
                key, tags = fields[:2]
                self.assertRegex(key, r"^[0-9]+$")
                self.assertNotIn(key, ids)
                self.assertRegex(tags, pattern)
                ids.add(key)
            return ids

        zh = rows(lessons.PITFALLS, r"^[\u4e00-\u9fff]+(?:、[\u4e00-\u9fff]+)*$")
        en = rows(
            lessons.PITFALLS.with_name("pitfalls.en.md"),
            r"^[a-z0-9-]+(?:, [a-z0-9-]+)*$",
        )
        self.assertTrue(zh)
        self.assertEqual(zh, en)

    def test_english_pages_keep_chinese_only_in_language_switches(self):
        docs = [
            ROOT / "README.md",
            ROOT / "CONTRIBUTING.md",
            ROOT / "docs/guide.md",
            ROOT / "docs/gallery/README.md",
            ROOT / "docs/gallery/PRESS.md",
            *ROOT.glob("references/*.en.md"),
            *ROOT.glob("docs/gallery/*/README.md"),
            *ROOT.glob("docs/gallery/*/index.html"),
            ROOT / "docs/index.html",
            ROOT / "examples/castle/README.md",
        ]
        for path in docs:
            with self.subTest(path=path.relative_to(ROOT)):
                text = path.read_text(encoding="utf-8")
                # The studies player selects a single language at runtime.
                text = re.sub(r"<script\b[^>]*>.*?</script>", "", text, flags=re.DOTALL)
                text = text.replace("简体中文", "")
                self.assertIsNone(re.search(r"[\u4e00-\u9fff]", text), path)

    def test_chinese_command_examples_request_chinese_output(self):
        for path in [
            ROOT / "references/by-type.md",
            ROOT / "references/pitfalls.md",
            *ROOT.glob("references/*.zh-CN.md"),
            *ROOT.glob("docs/**/*.zh-CN.md"),
            ROOT / "README.zh-CN.md",
        ]:
            body = path.read_text(encoding="utf-8")
            for command in re.findall(
                r"python (?:kit/lessons|page|run)\.py [^`\n|]+", body
            ):
                with self.subTest(path=path.relative_to(ROOT), command=command):
                    flag = (
                        "lang=zh-CN"
                        if command.startswith("python run.py")
                        else "--lang zh-CN"
                    )
                    self.assertIn(flag, command)

    def test_lookup_languages_without_blender(self):
        def lookup(*args):
            return subprocess.check_output(
                [
                    sys.executable,
                    "-S",
                    ROOT / "kit/lessons.py",
                    *args,
                    "--rounds",
                    ROOT / "tests",
                ],
                encoding="utf-8",
            )

        self.assertIn("Repeating rock strata", lookup("岩层"))
        self.assertIn("岩层像波纹", lookup("terrain", "--lang", "zh-CN"))
        self.assertIn("No matches", lookup("topics"))
        self.assertIn("未匹配主题", lookup("主题", "--lang", "zh-CN"))

    def test_local_document_links(self):
        docs = [
            *ROOT.glob("*.md"),
            *(ROOT / "references").glob("*.md"),
            *(ROOT / "docs").rglob("*.md"),
            *(ROOT / "examples").rglob("*.md"),
        ]
        for file in docs:
            text = file.read_text(encoding="utf-8")
            for href in re.findall(r"\]\(([^)\s]+)\)", text):
                url = urlsplit(href)
                if url.scheme or url.netloc:
                    continue
                target = (
                    (file.parent / unquote(url.path)).resolve() if url.path else file
                )
                with self.subTest(doc=file.relative_to(ROOT), href=href):
                    self.assertTrue(
                        target.is_relative_to(ROOT) and target.exists(), target
                    )
                    if url.fragment and target.suffix == ".md":
                        content = target.read_text(encoding="utf-8")
                        headings = re.findall(r"^#{1,6} (.*)$", content, re.MULTILINE)
                        ids = [
                            re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-")
                            for h in headings
                        ]
                        ids.extend(re.findall(r'(?:name|id)="([^"]+)"', content))
                        self.assertIn(unquote(url.fragment), ids)
