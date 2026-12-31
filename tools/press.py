# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""Pack only the media approved in docs/gallery/PRESS.md, plus both notices."""

import argparse
from pathlib import Path
from zipfile import ZipFile

GALLERY = Path(__file__).resolve().parents[1] / "docs/gallery"
MEDIA = (
    "demo.mp4",
    "demo.zh-CN.mp4",
    "social-preview.jpg",
    "social-preview.zh-CN.jpg",
    *(f"rf/img/{n:02}.jpg" for n in (1, 2, 3, 6, 7, 14)),
)


def pack(destination: Path):
    files = ("PRESS.md", "COPYRIGHT.md", *MEDIA)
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
