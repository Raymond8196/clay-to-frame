# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""Build an offline contact sheet and a comparison player for each camera."""

import argparse
import json
import re
from collections import defaultdict
from html import escape
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import quote, unquote

from PIL import Image

from kit.review import status


def _previous_assets(index):
    # Read the links from the last successful build, including pre-upgrade
    # galleries. Unlinked files in a shared output directory belong to the user.
    if not index.is_file():
        return set()
    html = index.read_text(encoding="utf-8")
    if "<title>ClayToFrame · Render journal</title>" not in html:
        return set()
    assets = set()
    for folder, pattern in (
        ("img", r'<img src="img/([^"/]+-[0-9]+\.jpg)"'),
        ("source", r'<a href="source/([^"/]+-[0-9]+\.py\.txt)"'),
    ):
        for url in re.findall(pattern, html):
            name = unquote(url)
            if Path(name).name == name:
                assets.add(Path(folder) / name)
    return assets


def build(src: Path, out: Path, include_source=False):
    """Publish a complete build, pruning only files from our previous gallery."""
    out.mkdir(parents=True, exist_ok=True)
    for name in ("img", "source", "index.html"):
        if (out / name).is_symlink():
            raise ValueError(f"Gallery output cannot be a symlink: {out / name}")

    if not src.is_dir():
        raise FileNotFoundError(f"Missing rounds directory: {src}")
    index = out / "index.html"
    previous = _previous_assets(index)
    with TemporaryDirectory(dir=out) as tmp:
        stage = Path(tmp)
        _generate(src, stage, include_source)
        for folder in ("img", "source"):
            for asset in (stage / folder).glob("*"):
                relative = asset.relative_to(stage)
                (out / folder).mkdir(exist_ok=True)
                asset.replace(out / relative)
                previous.discard(relative)
        for relative in previous:
            (out / relative).unlink(missing_ok=True)
        source_dir = out / "source"
        if source_dir.is_dir() and not any(source_dir.iterdir()):
            source_dir.rmdir()
        (stage / "index.html").replace(index)


def _generate(src, out, include_source):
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
            if record["stage"] == "final":
                caption = f"{record['n']:02d} / {escape(status(record, source))}"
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
