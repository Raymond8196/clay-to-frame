# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""Prepare or record the visual review of a stage=final render."""

import argparse
import json
from pathlib import Path

from kit import review
from kit.archive import scene_lock, write_manifest


def submit(png, accept=False, fixes=None):
    if not png.is_file():
        raise ValueError(f"Missing candidate image: {png}")
    with scene_lock(png.parent):
        manifest = png.parent / "rounds.json"
        records = json.loads(manifest.read_text(encoding="utf-8"))
        record = next((r for r in records if r.get("file") == png.name), None)
        if not record or "review" not in record:
            raise ValueError("Expected an archived final candidate with a review")
        state = record["review"]
        if not accept and not fixes:
            return review.prepare(png, state)
        if state["status"] != "pending":
            raise ValueError("A decision is already recorded for this candidate")
        if any(
            r.get("cam") == record["cam"]
            and r.get("stage") == "final"
            and r["n"] > record["n"]
            for r in records
        ):
            raise ValueError("Review the latest candidate for this camera")
        record["review"] = review.decide(png, state, fixes or [])
        write_manifest(manifest, records)
        return record["review"]["status"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("png", type=Path)
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument(
        "--accept", action="store_true", help="Accept after visual review"
    )
    actions.add_argument(
        "--revise",
        action="append",
        metavar="ISSUE",
        help="Carry a specific issue to the next candidate. Repeat for more issues.",
    )
    args = parser.parse_args()
    try:
        print(submit(args.png, args.accept, args.revise))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
