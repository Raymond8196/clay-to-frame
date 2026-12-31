# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""Prepare evidence for a visual review. A human or vision agent makes the decision."""

import hashlib
import json
import math

from PIL import Image

from .options import OptionError

# Overlap so that a seam or intersection on the centre line stays in context.
DEFAULT_REGIONS = {
    "top left": (0, 0, 0.55, 0.55),
    "top right": (0.45, 0, 1, 0.55),
    "bottom left": (0, 0.45, 0.55, 1),
    "bottom right": (0.45, 0.45, 1, 1),
}


def regions_for(scene, camera):
    views = getattr(scene, "REVIEW_REGIONS", {})
    if not isinstance(views, dict):
        raise OptionError("REVIEW_REGIONS must map camera names to regions")
    regions = views.get(camera, views.get("*", DEFAULT_REGIONS))
    if not isinstance(regions, dict) or not regions:
        raise OptionError(f"Expected named REVIEW_REGIONS for {camera}")
    for name, box in regions.items():
        if not (
            isinstance(name, str)
            and name.strip()
            and isinstance(box, (list, tuple))
            and len(box) == 4
            and all(type(x) in (int, float) for x in box)
            and 0 <= box[0] < box[2] <= 1
            and 0 <= box[1] < box[3] <= 1
        ):
            raise OptionError(f"Invalid REVIEW_REGIONS entry for {camera}: {name!r}")
    return regions


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def candidate(png, camera, regions, records):
    """Pin the comparison at render time. Drafts never clear previous findings."""
    previous = [
        r
        for r in reversed(records)
        if r.get("cam") == camera and r.get("stage") in ("look", "final")
    ]
    reviewed = [
        r["review"]
        for r in previous
        if r.get("review", {}).get("status") in ("accepted", "revise")
    ]
    result = {
        "status": "pending",
        "sha256": digest(png),
        "regions": regions,
        "recheck": reviewed[0]["fixes"] if reviewed else [],
    }
    # Prefer the best retained version to a newer unsuccessful experiment.
    for r in sorted(
        previous,
        key=lambda r: (
            r.get("review", {}).get("status") == "accepted",
            r["stage"] == "final",
        ),
        reverse=True,
    ):
        path = png.parent / r.get("file", "")
        if path.parent != png.parent or path.is_symlink() or not path.is_file():
            continue
        try:
            # Older journals may still list missing or incomplete renders.
            with Image.open(path) as image:
                image.verify()
            sha = digest(path)
        except (OSError, SyntaxError):
            continue
        if r.get("review", {}).get("sha256", sha) == sha:
            result["baseline"] = {"n": r["n"], "file": path.name, "sha256": sha}
            break
    return result


def _crop(image, box):
    x0, y0, x1, y1 = box
    w, h = image.size
    return image.crop((int(w * x0), int(h * y0), math.ceil(w * x1), math.ceil(h * y1)))


def _check_images(png, review):
    if png.is_symlink() or digest(png) != review["sha256"]:
        raise ValueError("Candidate image changed since render")
    if ref := review.get("baseline"):
        path = png.parent / ref["file"]
        if (
            path.parent != png.parent
            or path.is_symlink()
            or digest(path) != ref["sha256"]
        ):
            raise ValueError("Comparison image changed since render")


def folder(png):
    return png.parent / "review" / png.stem


def prepare(png, review):
    """Native crops first. Keep the old image and its notes out of the first pass."""
    _check_images(png, review)
    out = folder(png)
    if out.parent.is_symlink() or out.is_symlink():
        raise ValueError("Review output cannot be a symlink")
    out.mkdir(parents=True, exist_ok=True)
    form = {"sha256": review["sha256"], "frame": "", "regions": {}, "challenge": ""}
    with Image.open(png) as current:
        for n, (name, box) in enumerate(review["regions"].items(), 1):
            path = out / f"{n:02d}.png"
            if path.is_symlink():
                raise ValueError("Review crop cannot be a symlink")
            _crop(current, box).save(path)
            form["regions"][name] = ""
        if ref := review.get("baseline"):
            form["comparison"] = ""
            boxes = list(review["regions"].values())
            sheet = Image.new("RGB", (1280, 364 * len(boxes)), "#191919")
            with Image.open(png.parent / ref["file"]) as previous:
                for row, box in enumerate(boxes):
                    for col, image in enumerate((previous, current)):
                        tile = _crop(image, box)
                        tile.thumbnail((636, 360))
                        sheet.paste(
                            tile,
                            (
                                640 * col + (640 - tile.width) // 2,
                                364 * row + (364 - tile.height) // 2,
                            ),
                        )
            if (out / "compare.jpg").is_symlink():
                raise ValueError("Review comparison cannot be a symlink")
            sheet.save(out / "compare.jpg", quality=95)
    form["recheck"] = {
        issue: {"approach": "", "resolved": None, "evidence": ""}
        for issue in review["recheck"]
    }
    form["trials"] = {}
    draft = out / "observations.json"
    if draft.is_symlink():
        raise ValueError("Review draft cannot be a symlink")
    if not draft.exists():
        with draft.open("x", encoding="utf-8") as f:
            json.dump(review.get("observations", form), f, ensure_ascii=False, indent=2)
            f.write("\n")
    return draft


def decide(png, review, fixes):
    """Require explicit findings. Never infer visual quality from a lint result."""
    _check_images(png, review)
    form = json.loads((folder(png) / "observations.json").read_text(encoding="utf-8"))
    if not isinstance(form, dict) or form.get("sha256") != review["sha256"]:
        raise ValueError("These observations are for another image")

    def required(value, field):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Missing visual evidence for {field}")

    for name in ("frame", "challenge"):
        required(form.get(name), name)
    regions = form.get("regions")
    if not isinstance(regions, dict) or regions.keys() != review["regions"].keys():
        raise ValueError("Review every named region")
    for name, text in regions.items():
        required(text, name)
    if "baseline" in review:
        required(form.get("comparison"), "comparison")
    for fix in fixes:
        required(fix, "requested change")
    open_issues = []
    recheck = form.get("recheck")
    if not isinstance(recheck, dict) or set(recheck) != set(review["recheck"]):
        raise ValueError("Recheck all prior issues")
    # A preventive check can be tested on the first frame, before any revision.
    trials = form.get("trials", {})
    if not isinstance(trials, dict) or trials.keys() & recheck.keys():
        raise ValueError("New trials must be distinct from prior issues")
    for issue, item in (recheck | trials).items():
        required(issue, "issue")
        if not isinstance(item, dict) or type(item.get("resolved")) is not bool:
            raise ValueError(f"Set resolved to true or false for {issue}")
        # Earlier archives have no approach. Preserve evidence without inferring one.
        if issue in trials or item.get("approach", "") != "":
            required(item.get("approach"), f"approach for {issue}")
        required(item.get("evidence"), issue)
        if not item["resolved"]:
            open_issues.append(issue)
    if open_issues and not fixes:
        raise ValueError("Cannot accept with unresolved issues")
    return dict(
        review,
        status="revise" if fixes else "accepted",
        observations=form,
        fixes=list(dict.fromkeys(open_issues + fixes)),
    )


def status(record, image):
    review = record.get("review")
    if not review:
        return "unreviewed"
    if digest(image) != review["sha256"]:
        return "changed"
    return review["status"]
