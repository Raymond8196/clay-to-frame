# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""Check the files a new user receives. No network or installed skill required."""

import re
import subprocess
import sys
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit

from kit import lessons

ROOT = Path(__file__).resolve().parents[1]


class DistributionTests(unittest.TestCase):
    def test_same_topics_in_both_handbooks(self):
        def rows(file):
            tags = []
            for line in file.read_text(encoding="utf-8").splitlines():
                if line.startswith("| ") and not line.startswith(
                    ("| 主题 |", "| Topics |")
                ):
                    fields = [f.strip() for f in line.strip("|").split("|")]
                    self.assertEqual(len(fields), 4, line)
                    self.assertTrue(all(fields), line)
                    tags.append(fields[0].split())
            return tags

        topics = rows(lessons.PITFALLS)
        self.assertTrue(topics)
        self.assertEqual(topics, rows(lessons.PITFALLS.with_name("pitfalls.en.md")))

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
