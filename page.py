# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""Build an offline contact sheet and a comparison player for each camera."""

import argparse
from collections import defaultdict
from html import escape
import json
from pathlib import Path
from urllib.parse import quote

from PIL import Image


def build(src: Path, out: Path, include_source=False):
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
                link = f'<a href="source/{quote(name)}.py.txt" target="_blank" rel="noopener">View script ↗</a>'
            warnings = "".join(
                f"<li>{escape(' · '.join(w))}</li>" for w in record["lint"]
            )
            checks = (
                f"<details><summary>{len(record['lint'])} checks flagged</summary><ul>{warnings}</ul></details>"
                if warnings
                else ""
            )
            caption = f"{record['n']:02d} / {escape(record['stage'])}"
            groups[scene, record["cam"]].append(f"""
            <article>
              <button class="pick"><img src="img/{quote(name)}.jpg" alt="{escape(scene)} {caption}" loading="lazy">
              <strong>{caption}</strong></button>
              <div class="meta">{escape(str(record.get("seconds", "–")))} s &nbsp; {link}</div>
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
    html = template.replace(
        "<!-- rounds -->", "".join(sections) or "<p>No renders found.</p>"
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
    args = parser.parse_args()
    build(args.src, args.out, args.include_source)
    print("wrote", args.out / "index.html")
