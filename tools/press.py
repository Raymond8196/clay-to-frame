# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""Pack the approved media, bilingual press notes and rights notice."""

import argparse
from pathlib import Path
from zipfile import ZipFile

GALLERY = Path(__file__).resolve().parents[1] / "docs/gallery"
MEDIA = (
    "demo.mp4",
    "demo.zh-CN.mp4",
    "short.mp4",
    "short.zh-CN.mp4",
    "social-preview.jpg",
    "social-preview.zh-CN.jpg",
    "rf/shots.jpg",
    "rf/build.jpg",
    "rf/film-fix.jpg",
    *(f"rf/views/{name}.jpg" for name in ("hero", "overhead", "macro", "film")),
    *(f"rf/img/{n:02}.jpg" for n in (1, 2, 3, 6, 7, 14)),
    "clock/change.jpg",
    "clock/before.jpg",
    "clock/after.jpg",
    "tea/brief.jpg",
    "tea/brief.zh-CN.jpg",
    "tea/img/08.jpg",
    "alpine.jpg",
    "courtyard.jpg",
    "amber.jpg",
    "rain.jpg",
    "rain_drops.jpg",
    "fireworks.jpg",
)


def pack(destination: Path):
    files = ("PRESS.md", "PRESS.zh-CN.md", "COPYRIGHT.md", *MEDIA)
    for name in files:
        path = GALLERY / name
        if path.resolve() != path or not path.is_file():
            raise ValueError(f"Expected a regular file: {path}")

    destination.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(destination, "x") as archive:
        for name in files:
            archive.writestr(name, (GALLERY / name).read_bytes())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    try:
        pack(args.destination)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print("wrote", args.destination)
