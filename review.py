# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""Prepare or record the visual review of a stage=final render."""

import argparse
import json
from pathlib import Path

from kit import review
from kit.archive import scene_lock, write_manifest


def submit(
    png,
    accept=False,
    fixes=None,
    *,
    findings=None,
    reviewer=None,
    picked=None,
    self_reviewed=None,
):
    if not png.is_file():
        raise ValueError(f"Missing candidate image: {png}")
    with scene_lock(png.parent):
        manifest = png.parent / "rounds.json"
        records = json.loads(manifest.read_text(encoding="utf-8"))
        record = next((r for r in records if r.get("file") == png.name), None)
        if not record or "review" not in record:
            raise ValueError("Expected an archived final candidate with a review")
        state = review.with_stage(record["review"], records)
        reviewing = findings is not None or reviewer is not None
        if not (accept or fixes or picked or reviewing):
            review.prepare_independent(png, state)
            return review.prepare(png, state)
        later = [
            r
            for r in records
            if r.get("cam") == record["cam"]
            and r.get("stage") == "final"
            and r["n"] > record["n"]
        ]
        lost = [r.get("review", {}).get("status") == "rejected" for r in later]
        # A revised frame can still collect reviews or its blind choice until another
        # candidate replaces it. Accept it only after every later attempt has lost.
        reopened = (
            state["status"] == "revise"
            and all(lost)
            and (reviewing or picked or (accept and later))
        )
        if state["status"] != "pending" and not reopened:
            raise ValueError("A decision is already recorded for this candidate")
        if not all(lost):
            raise ValueError("Review the latest candidate for this camera")
        if reviewing:
            record["review"] = review.findings(png, state, findings, reviewer)
        elif picked:
            record["review"] = review.picked(png, state, picked)
        else:
            fixes = list(fixes or [])
            if fixes:
                fixes += [x for x in review.severe(state) if x not in fixes]
            record["review"] = review.decide(png, state, fixes)
            if accept:
                review.check_acceptance(state, self_reviewed)
                # Returning to this frame does not fix what it was sent back for.
                if state.get("fixes"):
                    record["review"]["remaining"] = state["fixes"]
            if self_reviewed:
                record["review"]["self_reviewed"] = self_reviewed
        write_manifest(manifest, records)
        status = record["review"]["status"]
        if self_reviewed:
            status += " (self-reviewed)"
        if remaining := record["review"].get("remaining"):
            status += " with known issues: " + "; ".join(remaining)
        return status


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
    actions.add_argument(
        "--findings",
        type=Path,
        metavar="JSON",
        help="Record the findings of a reviewer who did not build the scene",
    )
    actions.add_argument(
        "--picked",
        choices=("A", "B"),
        help="Record the image chosen blind from review/<image>/blind",
    )
    parser.add_argument(
        "--reviewer",
        metavar="ID",
        help="With --findings, the agent or session that wrote them. Once per image.",
    )
    parser.add_argument(
        "--self-reviewed",
        metavar="REASON",
        help="With --accept, when no independent reviewer is available. Disclose it.",
    )
    args = parser.parse_args()
    if args.self_reviewed is not None and not (
        args.accept and args.self_reviewed.strip()
    ):
        parser.error("--self-reviewed needs --accept and a reason")
    if bool(args.findings) != bool(args.reviewer and args.reviewer.strip()):
        parser.error("--findings and --reviewer go together")
    try:
        data = None
        if args.findings:
            data = json.loads(args.findings.read_text(encoding="utf-8"))
        print(
            submit(
                args.png,
                args.accept,
                args.revise,
                findings=data,
                reviewer=args.reviewer,
                picked=args.picked,
                self_reviewed=args.self_reviewed,
            )
        )
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
