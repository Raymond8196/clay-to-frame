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

from feedback import describe, panel
from kit.journal import (
    TEXT,
    metadata_for,
    notes_for,
    paired,
    translations_for,
    warning_zh,
)
from kit.review import status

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


def build(
    src: Path, out: Path, include_source=False, lang="en", *, require_translations=False
):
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
        _generate(src, stage, include_source, lang, require_translations)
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


def _generate(src, out, include_source, lang, require_translations):
    labels = TEXT[lang]
    targets = []
    images = out / "img"
    images.mkdir(parents=True, exist_ok=True)
    groups = defaultdict(list)
    for manifest in sorted(src.glob("*/rounds.json")):
        scene = manifest.parent.name
        translations = translations_for(manifest)
        for record in json.loads(manifest.read_text(encoding="utf-8")):
            notes = notes_for(record, translations, require_translations)
            source = manifest.parent / record["file"]
            if (
                source.resolve().parent != manifest.parent.resolve()
                or source.suffix != ".png"
            ):
                raise ValueError(f"Invalid round image: {source}")
            name = f"{scene}-{record['n']:02d}"
            preview = images / (name + ".jpg")
            with Image.open(source) as image:
                image.thumbnail((1400, 1400))
                image.convert("RGB").save(preview, quality=93)
            targets.append(
                describe(
                    source,
                    f"img/{name}.jpg",
                    source.relative_to(src).as_posix(),
                    preview_sha256=_digest(preview),
                    scene=scene,
                    cam=record["cam"],
                    round=record["n"],
                    stage=record["stage"],
                )
            )
            script = source.with_suffix(".py")
            link = ""
            if include_source and script.is_file() and not script.is_symlink():
                (out / "source").mkdir(exist_ok=True)
                (out / "source" / (name + ".py.txt")).write_bytes(script.read_bytes())
                text = paired("span", lang, "View script", "查看源码")
                link = f'<a href="source/{quote(name)}.py.txt" target="_blank" rel="noopener">{text} ↗</a>'
            warnings = "".join(
                paired("li", lang, " · ".join(w), warning_zh(*w))
                for w in record["lint"]
            )
            count = len(record["lint"])
            flag_label = labels["flag" if count == 1 else "flags"]
            checks = (
                f'<details data-count="{count}"><summary>{count} {flag_label}</summary><ul>{warnings}</ul></details>'
                if warnings
                else ""
            )
            state = (
                status(record, source)
                if record["stage"] == "final"
                else record["stage"]
            )
            number = f"{record['n']:02d}"
            caption = paired(
                "strong",
                lang,
                f"{number} / {state}",
                f"{number} / {TEXT['zh-CN'].get(state, state)}",
            )
            metadata = paired(
                "span", lang, metadata_for(record, False), metadata_for(record, True)
            )
            note = paired("p", lang, *notes)
            groups[scene, record["cam"]].append(f"""
            <article>
              <button class="pick"><img src="img/{quote(name)}.jpg" alt="{escape(scene)} {number}" loading="lazy">
              {caption}</button>
              <div class="meta">{metadata} &nbsp; {link}</div>
              {note}{checks}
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
        .substitute(
            lang=lang,
            messages=json.dumps(TEXT, ensure_ascii=False),
            feedback=panel(targets),
            **labels,
        )
        .replace(
            "<!-- rounds -->",
            "".join(sections) or f'<p data-ui="empty">{labels["empty"]}</p>',
        )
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
    parser.add_argument(
        "--lang",
        choices=TEXT,
        default="en",
        help="Initial journal language. Readers can switch offline.",
    )
    parser.add_argument(
        "--require-translations",
        action="store_true",
        help="Fail before publishing if a non-empty note lacks a translation.",
    )
    args = parser.parse_args()
    try:
        build(
            args.src,
            args.out,
            args.include_source,
            args.lang,
            require_translations=args.require_translations,
        )
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print("wrote", args.out / "index.html")
