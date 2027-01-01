# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""Prepare or record the visual review of a stage=final render."""

import argparse
import json
from pathlib import Path

from kit import review
from kit.archive import scene_lock, write_manifest


def _legacy_review(png, record, records, later):
    # Initialize a historical final only via explicit preparation. It
    # must still be the image its challengers were compared with.
    state = review.candidate(
        png,
        record["cam"],
        review.DEFAULT_REGIONS,
        [r for r in records if r["n"] < record["n"]],
    )
    for row in later:
        ref = row.get("review", {}).get("baseline", {})
        if ref.get("file") == png.name and ref.get("sha256") != state["sha256"]:
            raise ValueError("Legacy comparison image changed since render")
    return state


def _is_current(png, record, records, later):
    current = all(r.get("review", {}).get("status") == "rejected" for r in later)
    if not current and later[-1].get("review", {}).get("status") in (
        "rejected",
        "accepted",
    ):
        # A skipped intermediate attempt may still need its own blind
        # comparison. It cannot lock out the actual winner of the last one.
        retained = review.baseline(png.parent, record["cam"], records)
        current = bool(retained and retained["file"] == png.name)
    return current


def submit(
    png,
    accept=False,
    fixes=None,
    *,
    findings=None,
    reviewer=None,
    picked=None,
    self_reviewed=None,
    high_quality=False,
):
    if not isinstance(high_quality, bool):
        raise TypeError("high_quality must be a boolean")
    if not isinstance(accept, bool):
        raise TypeError("accept must be a boolean")
    reviewing = findings is not None or reviewer is not None
    if self_reviewed is not None and not (
        accept and isinstance(self_reviewed, str) and self_reviewed.strip()
    ):
        raise ValueError("--self-reviewed needs --accept and a reason")
    if picked is not None and picked not in ("A", "B"):
        raise ValueError("Blind choice must be A or B")
    if fixes is not None and not isinstance(fixes, (list, tuple)):
        raise ValueError("Expected a list of fixes")
    actions = sum((accept, bool(fixes), picked is not None, reviewing))
    if actions + high_quality > 1:
        raise ValueError("Choose only one review action")
    if not png.is_file():
        raise ValueError(f"Missing candidate image: {png}")
    with scene_lock(png.parent):
        manifest = png.parent / "rounds.json"
        records = json.loads(manifest.read_text(encoding="utf-8"))
        record = next((r for r in records if r.get("file") == png.name), None)
        if not record or record.get("stage") != "final":
            raise ValueError("Expected an archived final candidate")
        later = [
            r
            for r in records
            if r.get("cam") == record["cam"]
            and r.get("stage") == "final"
            and r["n"] > record["n"]
        ]
        if "review" in record:
            state = review.with_stage(record["review"], records)
        elif actions:
            raise ValueError(
                "Prepare this legacy final with review.py before reviewing it"
            )
        else:
            state = _legacy_review(png, record, records, later)
        if not actions:
            upgrading_from = None
            if high_quality and review.mode(state) == "self":
                if state["status"] != "pending" or not _is_current(
                    png, record, records, later
                ):
                    raise ValueError("Only a current pending candidate can be upgraded")
                upgrading_from = state
                state = review.upgrade(
                    png,
                    state,
                    record["cam"],
                    [r for r in records if r["n"] < record["n"]],
                )
            draft = review.prepare(png, state, upgrading_from=upgrading_from)
            if review.mode(state) == "high":
                review.prepare_independent(png, state)
            if record.get("review") != state:
                record["review"] = state
                write_manifest(manifest, records)
            return draft

        current = _is_current(png, record, records, later)
        reopened = (
            state["status"] == "revise"
            and current
            and (reviewing or picked or (accept and later))
        )
        if state["status"] != "pending" and not reopened:
            if reviewing and not current:
                raise ValueError(
                    "A decision is already recorded. Review the latest candidate for this camera"
                )
            raise ValueError("A decision is already recorded for this candidate")
        if not current:
            raise ValueError("Review the latest candidate for this camera")
        if (reviewing or picked) and review.mode(state) == "self":
            raise ValueError("Prepare high-quality review first with --high-quality")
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
                review.check_acceptance(png, state, self_reviewed)
                # Returning to this frame does not fix what it was sent back for.
                if state.get("fixes"):
                    record["review"]["remaining"] = state["fixes"]
            if accept and review.mode(state) == "self":
                record["review"]["self_reviewed"] = self_reviewed or True
        write_manifest(manifest, records)
        status = record["review"]["status"]
        if record["review"].get("self_reviewed"):
            status += " (self-reviewed)"
        if remaining := record["review"].get("remaining"):
            status += " with known issues: " + "; ".join(remaining)
        return status


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("png", type=Path)
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument(
        "--high-quality",
        action="store_true",
        help="Upgrade a pending self-review to three independent reviews and any required blind choice",
    )
    actions.add_argument(
        "--accept",
        action="store_true",
        help="Accept after self-review (default) or the selected high-quality review",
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
        help="Record an independent JSON report with image_sha256, seen, severe and improve",
    )
    actions.add_argument(
        "--picked",
        choices=("A", "B"),
        help="Record the image chosen blind from review/<image>/blind",
    )
    parser.add_argument(
        "--reviewer",
        metavar="ID",
        help="With --findings, the reviewer ID. Each reviewer counts once per image.",
    )
    parser.add_argument(
        "--self-reviewed",
        metavar="REASON",
        help="Optional note for --accept in self-review mode only.",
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
        result = submit(
            args.png,
            args.accept,
            args.revise,
            findings=data,
            reviewer=args.reviewer,
            picked=args.picked,
            self_reviewed=args.self_reviewed,
            high_quality=args.high_quality,
        )
        print(result)
        if isinstance(result, Path):
            print("image_sha256", review.digest(args.png))
            if args.high_quality:
                print("Independent review", result.parent / "independent")
                if (result.parent / "blind").is_dir():
                    print("A/B", result.parent / "blind")
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
