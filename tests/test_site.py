# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""Exercise the static site as if only docs/ were mounted at a project URL."""

import re
import unittest
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urljoin, urlsplit
from zipfile import ZipFile

from tools.press import pack

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
HOME = "https://raymond8196.github.io/clay-to-frame/"
GITHUB = "https://github.com/Raymond8196/clay-to-frame/"


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.links = []
        self.ids = set()
        self.preview = None
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if attrs.get("property") == "og:image":
            self.preview = attrs["content"]
            self.links.append(self.preview)
        self.links.extend(attrs[k] for k in ("href", "src", "poster") if attrs.get(k))


class SiteTests(unittest.TestCase):
    def test_site_assets_stay_under_project_path(self):
        for path in DOCS.rglob("*.html"):
            page = Page(path)
            base = HOME + path.relative_to(DOCS).as_posix()
            for link in page.links:
                with self.subTest(page=path.name, link=link):
                    target = urljoin(base, link)
                    if target.startswith(GITHUB):
                        if target.startswith(GITHUB + "blob/main/"):
                            file = ROOT / unquote(
                                urlsplit(target.split("blob/main/", 1)[1]).path
                            )
                            self.assertTrue(file.is_file(), file)
                        continue
                    self.assertTrue(target.startswith(HOME), target)
                    url = urlsplit(target[len(HOME) :])
                    dest = (DOCS / unquote(url.path)).resolve()
                    self.assertTrue(dest.is_relative_to(DOCS) and dest.is_file(), dest)
                    if link.startswith("#"):
                        self.assertIn(unquote(url.fragment), page.ids)

    def test_bilingual_entry_points(self):
        for lang, other in (("", ".zh-CN"), (".zh-CN", "")):
            page = Page(DOCS / f"index{lang}.html")
            self.assertEqual(page.preview, HOME + f"gallery/social-preview{lang}.jpg")
            for link in (
                f"index{other}.html",
                f"gallery/demo{lang}.mp4",
                f"gallery/rf/index{lang}.html",
                "#try",
                "#prompt",
                GITHUB + "issues/new?template=visual_case.md",
            ):
                self.assertIn(link, page.links)
            scripts = {
                url
                for url in page.links
                if url.startswith(GITHUB + "blob/main/scenes/")
            }
            self.assertEqual(len(scripts), 10)
        self.assertTrue((ROOT / ".github/ISSUE_TEMPLATE/visual_case.md").is_file())

    def test_site_and_readme_have_the_same_steps_and_prompt(self):
        for suffix in (".zh-CN", ""):
            md = (ROOT / f"README{suffix}.md").read_text(encoding="utf-8")
            html = (DOCS / f"index{suffix}.html").read_text(encoding="utf-8")
            steps = re.findall(r"```bash\n(.*?)\n```", md, re.DOTALL)[:2]
            self.assertEqual(len(steps), 2)
            self.assertEqual(
                steps, re.findall("<pre>(.*?)</pre>", unescape(html), re.DOTALL)
            )
            prompt = re.search(r"^> (.+)$", md, re.MULTILINE)[1]
            self.assertIn(f"<blockquote>{prompt}</blockquote>", unescape(html))

    def test_press_files_match_notice(self):
        notice = (DOCS / "gallery/PRESS.md").read_text(encoding="utf-8")
        files = re.findall(r"\]\(([^)]+\.(?:jpg|mp4))\)", notice)
        allowed = {f"rf/img/{n:02}.jpg" for n in [1, 2, 3, 6, 7, 14]}
        for lang in ("", ".zh-CN"):
            allowed.update((f"demo{lang}.mp4", f"social-preview{lang}.jpg"))
        self.assertCountEqual(files, allowed)
        with TemporaryDirectory() as tmp:
            dest = Path(tmp) / "press.zip"
            pack(dest)
            with ZipFile(dest) as archive:
                self.assertCountEqual(
                    archive.namelist(), [*files, "COPYRIGHT.md", "PRESS.md"]
                )
                self.assertIsNone(archive.testzip())
            with self.assertRaises(FileExistsError):
                pack(dest)
        rights = (DOCS / "gallery/COPYRIGHT.md").read_text(encoding="utf-8")
        self.assertEqual(rights.count("](PRESS.md)"), 2)
