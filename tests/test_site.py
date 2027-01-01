# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""Exercise the static site as if only docs/ were mounted at a project URL."""

import ast
import json
import re
import unittest
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urljoin, urlsplit
from zipfile import ZipFile

from PIL import Image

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
                f"gallery/short{lang}.mp4",
                f"{GITHUB}blob/main/docs/gallery/PRESS{lang}.md",
                "gallery/clock/change.jpg",
                "gallery/tea/img/08.jpg",
                "views.js",
                *(
                    f"gallery/rf/views/{v}.jpg"
                    for v in ("hero", "overhead", "macro", "film")
                ),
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
            self.assertEqual(len(scripts), 11)
        self.assertTrue((ROOT / ".github/ISSUE_TEMPLATE/visual_case.md").is_file())

    def test_archive_translations_use_the_same_frames_and_scripts(self):
        for study in ("twin", "replay", "rf"):
            folder = DOCS / "gallery" / study
            en, zh = (
                Page(folder / name) for name in ("index.html", "index.zh-CN.html")
            )
            with self.subTest(study=study):
                self.assertIn("index.zh-CN.html", en.links)
                self.assertIn("index.html", zh.links)
                self.assertIn("../../index.html", en.links)
                self.assertIn("../../index.zh-CN.html", zh.links)
                if study == "rf":
                    # The RF-35 player creates image and script links at runtime.
                    continue

                def assets(page):
                    return [x for x in page.links if x.startswith(("img/", "source/"))]

                self.assertTrue(assets(en))
                self.assertEqual(assets(en), assets(zh))
                notes = re.findall(
                    r"<p>(.*?)</p>",
                    (folder / "index.zh-CN.html").read_text(encoding="utf-8"),
                )
                self.assertEqual(
                    len(notes), sum(link.startswith("img/") for link in en.links)
                )
                for note in notes:
                    self.assertRegex(note, r"[\u4e00-\u9fff]")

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

    def test_projects_show_the_same_evidence_in_both_languages(self):
        for case, count in (("clock", 12), ("tea", 8)):
            directory = DOCS / "gallery" / case
            for suffix in ("", ".zh-CN"):
                page = (directory / f"README{suffix}.md").read_text(encoding="utf-8")
                self.assertEqual(
                    re.findall(r"^\| \[[^\]]+\]\(img/(\d+)\.jpg\)", page, re.MULTILINE),
                    [f"{n:02d}" for n in range(1, count + 1)],
                )
                self.assertEqual(
                    re.findall(r"\]\(source/([^/]+?\.py)\)", page),
                    sorted(path.name for path in (directory / "source").glob("*.py")),
                )
            self.assertEqual(len(list((directory / "source").glob("*.py"))), count)
        en = (ROOT / "README.md").read_text(encoding="utf-8")
        tea = (DOCS / "gallery/tea/README.md").read_text(encoding="utf-8")
        self.assertEqual(
            re.search("^> (.+)$", en, re.MULTILINE)[1],
            re.search("^> (.+)$", tea, re.MULTILINE)[1],
        )
        for suffix in ("", ".zh-CN"):
            root = (ROOT / f"README{suffix}.md").read_text(encoding="utf-8")
            images = re.findall(r"!\[.*?\]\((.*?)\)", root)
            self.assertLessEqual(len(images), 9)
            for image in (
                "rf/shots.jpg",
                "rf/film-fix.jpg",
                "clock/change.jpg",
                "tea/img/08.jpg",
            ):
                self.assertIn(f"docs/gallery/{image}", images)

    def test_four_worlds_share_photos_scripts_and_localized_entries(self):
        folder = DOCS / "gallery/worlds"
        for suffix, other in (("", ".zh-CN"), (".zh-CN", "")):
            entry = f"index{suffix}.html"
            landing = Page(DOCS / entry)
            viewer = Page(folder / entry)
            self.assertIn(f"index{other}.html", viewer.links)
            self.assertIn(f"../../{entry}#worlds", viewer.links)
            film = f"four-worlds{suffix}.mp4"
            self.assertIn(film, viewer.links)
            self.assertIn("gallery/worlds/" + film, landing.links)
            self.assertEqual((folder / film).read_bytes()[4:8], b"ftyp")
            name = f"README{suffix}.md"
            notes = (folder / name).read_text(encoding="utf-8")
            for scene in ("city", "memory", "whale", "liner"):
                with self.subTest(scene=scene, lang=suffix):
                    self.assertIn(f"gallery/worlds/{entry}#{scene}", landing.links)
                    self.assertIn(f"{scene}/hero.jpg", viewer.links)
                    self.assertIn(f"scenes/{scene}.py", notes)
                    for path in (ROOT / name, folder.parent / name):
                        text = path.read_text(encoding="utf-8")
                        self.assertIn(f"worlds/{scene}/hero.jpg", text)
                        self.assertIn(f"worlds/{name}#{scene}", text)
        for photo in folder.rglob("*.jpg"):
            with Image.open(photo) as frame:
                frame.verify()
        for scene, variant in (("whale", "dawn"), ("liner", "closed")):
            with (
                Image.open(folder / scene / "hero.jpg") as hero,
                Image.open(folder / scene / f"{variant}.jpg") as other,
            ):
                self.assertEqual(hero.size, other.size)

    def test_city_replay_and_model_use_the_same_frozen_snapshot(self):
        folder = DOCS / "gallery/worlds"
        data = (folder / "data.js").read_text(encoding="utf-8")
        city = json.loads(data[data.index("{") : data.rindex("}") + 1])
        # Read the model constants without importing Blender or requiring Git history.
        tree = ast.parse((ROOT / "scenes/city.py").read_text(encoding="utf-8"))
        values = {
            s.targets[0].id: ast.literal_eval(s.value)
            for s in tree.body
            if isinstance(s, ast.Assign)
            and isinstance(s.targets[0], ast.Name)
            and s.targets[0].id in {"LOTS", "REVISION"}
        }
        lots = values["LOTS"]
        self.assertEqual(city["plots"], {p: list(v[:2]) for p, v in lots.items()})
        self.assertEqual(city["files"], {p: v[2] for p, v in lots.items()})
        stages = city["stages"]
        self.assertEqual(len({r["commit"] for r in stages}), 53)
        self.assertEqual(stages[-1]["commit"], values["REVISION"][:7])
        self.assertEqual(stages[-1]["count"], len(lots))
        self.assertEqual(stages[-1]["total"], sum(city["files"].values()))
        frames = {p.stem for p in (folder / "city/history").glob("*.jpg")}
        self.assertEqual(len(frames), 38)
        self.assertEqual(frames, {r["image"] for r in stages})

    def test_press_files_match_notice(self):
        allowed = {f"rf/img/{n:02}.jpg" for n in [1, 2, 3, 6, 7, 14]}
        allowed.update(
            f"rf/views/{v}.jpg" for v in ("hero", "overhead", "macro", "film")
        )
        allowed.update(
            {
                "rf/shots.jpg",
                "rf/build.jpg",
                "rf/film-fix.jpg",
                "clock/change.jpg",
                "clock/before.jpg",
                "clock/after.jpg",
                "alpine.jpg",
                "courtyard.jpg",
                "amber.jpg",
                "fireworks.jpg",
                "rain.jpg",
                "rain_drops.jpg",
                "tea/img/08.jpg",
            }
        )
        for lang in ("", ".zh-CN"):
            allowed.update(
                (
                    f"demo{lang}.mp4",
                    f"short{lang}.mp4",
                    f"social-preview{lang}.jpg",
                    f"tea/brief{lang}.jpg",
                )
            )
        gallery = DOCS / "gallery"
        rights = (gallery / "COPYRIGHT.md").read_text(encoding="utf-8")
        for lang in ("", ".zh-CN"):
            notice = (gallery / f"PRESS{lang}.md").read_text(encoding="utf-8")
            files = re.findall(r"\]\(([^)]+\.(?:jpg|mp4))\)", notice)
            self.assertCountEqual(files, allowed)
            self.assertIn(f"](PRESS{lang}.md)", rights)
            with Image.open(gallery / f"social-preview{lang}.jpg") as cover:
                self.assertEqual(cover.size, (1280, 640))
        for name in allowed:
            if name.endswith(".jpg"):
                with Image.open(gallery / name) as photo:
                    photo.verify()
                    if (
                        name.startswith(("rf/views/", "clock/"))
                        and name != "clock/change.jpg"
                    ):
                        self.assertEqual(photo.size, (1920, 1080))
            else:
                self.assertEqual((gallery / name).read_bytes()[4:8], b"ftyp")
        with TemporaryDirectory() as tmp:
            dest = Path(tmp) / "press.zip"
            pack(dest)
            with ZipFile(dest) as archive:
                self.assertCountEqual(
                    archive.namelist(),
                    [*allowed, "COPYRIGHT.md", "PRESS.md", "PRESS.zh-CN.md"],
                )
                for name in archive.namelist():
                    self.assertEqual(archive.read(name), (gallery / name).read_bytes())
            with self.assertRaises(FileExistsError):
                pack(dest)
