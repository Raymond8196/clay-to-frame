# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""Build an offline contact sheet and a comparison player for each camera."""

import argparse
import hashlib
import json
import re
from collections import defaultdict
from html import escape
from pathlib import Path
from string import Template
from tempfile import TemporaryDirectory
from urllib.parse import quote

from PIL import Image

from kit.review import status

# Only these fixed translations enter the HTML/JS template. Notes are user data.
TEXT = {
    "en": {
        "title": "Render journal",
        "heading": "RENDER JOURNAL",
        "drag": "Drag to compare renders",
        "reference": "Left reference",
        "left": "Left",
        "right": "Right",
        "play": "Replay",
        "pause": "Pause",
        "footer": "Generated locally",
        "script": "View script",
        "flag": "check flagged",
        "flags": "checks flagged",
        "empty": "No renders found.",
    },
    "zh-CN": {
        "title": "渲染记录",
        "heading": "渲染记录",
        "drag": "拖动对比两轮渲染",
        "reference": "左侧参考图",
        "left": "左侧",
        "right": "右侧",
        "play": "回放",
        "pause": "暂停",
        "footer": "本地生成",
        "script": "查看源码",
        "flag": "项检查提醒",
        "flags": "项检查提醒",
        "empty": "暂无渲染记录。",
        "clay": "灰模",
        "look": "材质",
        "accepted": "已通过",
        "pending": "待验收",
        "revise": "需返修",
        "unreviewed": "未验收",
        "changed": "原图已更改",
    },
}


INVENTORY = ".claytoframe.json"
ASSET = re.compile(r"(?:img/[^/\\]+-[0-9]+\.jpg|source/[^/\\]+-[0-9]+\.py\.txt)")


def _digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def _conflict(path):
    raise ValueError(f"Cannot safely replace {path}. Choose a new output directory.")


def _inventory(out):
    """Only a verified inventory can authorize replacements, never HTML links."""
    path = out / INVENTORY
    if not path.exists():
        return {}, False
    if not path.is_file():
        _conflict(path)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        files = data["files"]
        if (
            data["version"] != 1
            or not isinstance(data["owns_source"], bool)
            or not isinstance(files, dict)
            or "index.html" not in files
        ):
            _conflict(path)
        for name, digest in files.items():
            if (name != "index.html" and not ASSET.fullmatch(name)) or not re.fullmatch(
                "[0-9a-f]{64}", digest
            ):
                _conflict(path)
    except (KeyError, TypeError, UnicodeError, json.JSONDecodeError):
        _conflict(path)
    return files, data["owns_source"]


def build(src: Path, out: Path, include_source=False, lang="en"):
    """Check every replacement and deletion before publishing any staged file."""
    for path in (out, out / "img", out / "source", out / "index.html", out / INVENTORY):
        if path.is_symlink():
            raise ValueError(
                f"Gallery output cannot be a symlink: {path}. Choose a new output directory."
            )
    if not src.is_dir():
        raise FileNotFoundError(f"Missing rounds directory: {src}")
    out.mkdir(parents=True, exist_ok=True)
    for folder in (out / "img", out / "source"):
        if folder.exists() and not folder.is_dir():
            _conflict(folder)
    with TemporaryDirectory(dir=out) as tmp:
        stage = Path(tmp)
        _generate(src, stage, include_source, lang)
        current = {
            f.relative_to(stage).as_posix(): _digest(f)
            for f in stage.rglob("*")
            if f.is_file()
        }
        previous, owns_source = _inventory(out)
        for name in current.keys() | previous.keys():
            path = out / name
            if path.is_symlink() or (
                path.exists()
                and (
                    name not in previous
                    or not path.is_file()
                    or _digest(path) != previous[name]
                )
            ):
                _conflict(path)

        source = out / "source"
        export_source = (stage / "source").is_dir()
        inventory = {
            "version": 1,
            "files": current,
            "owns_source": export_source and (owns_source or not source.exists()),
        }
        (stage / INVENTORY).write_text(
            json.dumps(inventory, indent=2), encoding="utf-8"
        )
        for name in current.keys() - {"index.html"}:
            (out / name).parent.mkdir(exist_ok=True)
            (stage / name).replace(out / name)
        for name in previous.keys() - current.keys():
            (out / name).unlink(missing_ok=True)
        if (
            owns_source
            and not export_source
            and source.is_dir()
            and not any(source.iterdir())
        ):
            source.rmdir()
        for name in ("index.html", INVENTORY):
            (stage / name).replace(out / name)


def _generate(src, out, include_source, lang):
    labels = TEXT[lang]
    images = out / "img"
    images.mkdir(parents=True, exist_ok=True)
    groups = defaultdict(list)
    for manifest in sorted(src.glob("*/rounds.json")):
        scene = manifest.parent.name
        for record in json.loads(manifest.read_text(encoding="utf-8")):
            source = manifest.parent / record["file"]
            if (
                source.resolve().parent != manifest.parent.resolve()
                or source.suffix != ".png"
            ):
                raise ValueError(f"Invalid round image: {source}")
            name = f"{scene}-{record['n']:02d}"
            with Image.open(source) as image:
                image.thumbnail((1400, 1400))
                image.convert("RGB").save(images / (name + ".jpg"), quality=93)
            script = source.with_suffix(".py")
            link = ""
            if include_source and script.is_file() and not script.is_symlink():
                (out / "source").mkdir(exist_ok=True)
                (out / "source" / (name + ".py.txt")).write_bytes(script.read_bytes())
                link = f'<a href="source/{quote(name)}.py.txt" target="_blank" rel="noopener">{labels["script"]} ↗</a>'
            warnings = "".join(
                f"<li>{escape(' · '.join(w))}</li>" for w in record["lint"]
            )
            count = len(record["lint"])
            flag_label = labels["flag" if count == 1 else "flags"]
            checks = (
                f"<details><summary>{count} {flag_label}</summary><ul>{warnings}</ul></details>"
                if warnings
                else ""
            )
            state = (
                status(record, source)
                if record["stage"] == "final"
                else record["stage"]
            )
            caption = f"{record['n']:02d} / {escape(labels.get(state, state))}"
            details = [f"{record.get('seconds', '–')} s"]
            if "w" in record and "h" in record:
                details.append(f"{record['w']} × {record['h']}")
            for field, unit in (("spp", "spp"), ("ev", "EV"), ("backend", "")):
                if field in record:
                    details.append(f"{record[field]} {unit}".rstrip())
            metadata = escape(" · ".join(details))
            groups[scene, record["cam"]].append(f"""
            <article>
              <button class="pick"><img src="img/{quote(name)}.jpg" alt="{escape(scene)} {caption}" loading="lazy">
              <strong>{caption}</strong></button>
              <div class="meta">{metadata} &nbsp; {link}</div>
              <p>{escape(record["note"])}</p>{checks}
            </article>""")
    sections = []
    for (scene, cam), cards in groups.items():
        sections.append(
            f'<section><h2>{escape(scene)} <span>/ {escape(cam)}</span></h2><div class="cards">{"".join(cards)}</div></section>'
        )
    template = (
        Path(__file__)
        .with_name("kit")
        .joinpath("gallery.html")
        .read_text(encoding="utf-8")
    )
    html = (
        Template(template)
        .substitute(lang=lang, **labels)
        .replace("<!-- rounds -->", "".join(sections) or f"<p>{labels['empty']}</p>")
    )
    (out / "index.html").write_text(html, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("src", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument(
        "--include-source",
        action="store_true",
        help="Copy archived scripts into the gallery. Review for private information first.",
    )
    parser.add_argument("--lang", choices=TEXT, default="en")
    args = parser.parse_args()
    try:
        build(args.src, args.out, args.include_source, args.lang)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print("wrote", args.out / "index.html")
