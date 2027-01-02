# SPDX-License-Identifier: GPL-3.0-or-later
"""Measure four aligned renders per view. See docs/retakes.md for the shot list."""

import argparse
import json
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

PASSES = "AMLB"
PAIRS = ("AM", "AL", "LB", "MB", "AB")
SETTINGS = (
    "w",
    "h",
    "spp",
    "ev",
    "develop",
    "backend",
    "blender_version",
    "kit_sha256",
)


def settings(path, size, journals):
    journal = path.with_name("rounds.json")
    if journal not in journals:
        journals[journal] = json.loads(journal.read_text(encoding="utf-8"))
    rows = journals[journal]
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise ValueError(f"Expected a list of records in {journal}")
    found = [row for row in rows if row.get("file") == path.name]
    if len(found) != 1:
        raise ValueError(f"Expected one record for {path.name} in {journal}")
    row = found[0]
    for key in SETTINGS:
        if row.get(key) is None:
            raise ValueError(f"{path.name}: missing {key}")
    if (row["w"], row["h"]) != size:
        raise ValueError(f"{path.name}: size disagrees with {journal}")
    return {key: row[key] for key in SETTINGS}


def compare(root, group, journals):
    if not isinstance(group, dict) or set(group) != set(PASSES):
        raise ValueError("Expected A (original), M (material), L (light) and B (both)")
    images = {}
    paths = set()
    for key in PASSES:
        name = group[key]
        if not isinstance(name, str) or not name:
            raise ValueError(f"Missing image path for {key}")
        path = (root / name).resolve()
        if path in paths:
            raise ValueError(f"{key} reuses an image path")
        paths.add(path)
        with Image.open(path) as image:
            if (
                image.format != "PNG"
                or image.mode != "RGB"
                or "transparency" in image.info
            ):
                raise ValueError(f"{name}: expected an opaque RGB PNG")
            if image.is_animated or image.getexif().get(274, 1) != 1:
                raise ValueError(
                    f"{name}: expected a single frame in display orientation"
                )
            if key != "A" and image.size != images["A"].size:
                raise ValueError(f"{key} and A have different dimensions")
            if journals is not None:
                current = settings(path, image.size, journals)
                if key == "A":
                    reference = current
                else:
                    for field in SETTINGS:
                        if current[field] != reference[field]:
                            raise ValueError(f"{key} and A differ in {field}")
            # Pillow exposes the upper eight bits of 16-bit RGB PNGs.
            images[key] = image.copy()
    changes = {}
    for a, b in PAIRS:
        diff = ImageChops.difference(images[a], images[b])
        changes[a + b] = round(sum(ImageStat.Stat(diff).mean) / 3, 3)
    return {"size": list(images["A"].size), "mean_abs_rgb8": changes}


def check(manifest, check_rounds=False):
    views = json.loads(manifest.read_text(encoding="utf-8"))
    if not isinstance(views, dict) or not views:
        raise ValueError("Expected at least one named view")
    journals = {} if check_rounds else None
    results = {}
    for view, group in views.items():
        try:
            results[view] = compare(manifest.parent, group, journals)
        except (ValueError, OSError) as error:
            raise ValueError(f"{view}: {error}") from error
    return {"checked_rounds": check_rounds, "views": results}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "manifest", type=Path, help="JSON listing four PNG paths per view"
    )
    parser.add_argument(
        "--check-rounds",
        action="store_true",
        help="Compare adjacent rounds.json settings",
    )
    args = parser.parse_args()
    try:
        print(
            json.dumps(
                check(args.manifest, args.check_rounds), ensure_ascii=False, indent=2
            )
        )
    except (ValueError, OSError) as error:
        parser.error(str(error))
