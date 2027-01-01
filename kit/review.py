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
# A reviewer who did not build the scene gets a finer, fixed grid. They must not
# inherit the author's idea of which regions matter.
GRID = [
    (
        max(0, col / 3 - 0.03),
        max(0, row / 3 - 0.03),
        min(1, (col + 1) / 3 + 0.03),
        min(1, (row + 1) / 3 + 0.03),
    )
    for row in range(3)
    for col in range(3)
]
MAX_SUGGESTIONS = 3
# One reviewer once passed a cliff that three later reviewers all called severe.
REVIEWERS = 3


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


def _open_issues(previous):
    """Issues since the last decision, including severe findings nobody decided on."""
    issues = []
    for r in previous:
        state = r.get("review", {})
        # A rejected attempt is abandoned. Work resumes from the frame that beat it.
        if state.get("status") == "rejected":
            continue
        decided = state.get("status") in ("accepted", "revise")
        issues = (state["fixes"] if decided else []) + severe(state) + issues
        if decided:
            break
    return list(dict.fromkeys(issues))


def _standing(record):
    """Rank a possible baseline: proven winner, then finals, then drafts."""
    state = record.get("review", {})
    won = state.get("status") == "accepted" or state.get("picked") == "candidate"
    # A final that skipped its blind choice must not displace the frame it owed one
    # to. Archives without a stage predate blind choices and keep their order.
    skipped = state.get("baseline", {}).get("stage") == "final" and not won
    return won, record["stage"] == "final", not skipped


def candidate(png, camera, regions, records):
    """Pin the comparison at render time. Drafts never clear previous findings."""
    previous = [
        r
        for r in reversed(records)
        if r.get("cam") == camera and r.get("stage") in ("look", "final")
    ]
    result = {
        "status": "pending",
        "sha256": digest(png),
        "regions": regions,
        "recheck": _open_issues(previous),
    }
    # Prefer the best retained version to a newer unsuccessful experiment.
    for r in sorted(
        (r for r in previous if r.get("review", {}).get("status") != "rejected"),
        key=_standing,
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
            result["baseline"] = {
                "n": r["n"],
                "file": path.name,
                "sha256": sha,
                "stage": r["stage"],
            }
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


def with_stage(review, records):
    """Older archives pinned a baseline without its stage. Recover it by file."""
    ref = review.get("baseline")
    if not ref or "stage" in ref:
        return review
    row = next((r for r in records if r.get("file") == ref["file"]), {})
    # If in doubt ask for the blind choice instead of skipping it.
    return dict(review, baseline={**ref, "stage": row.get("stage", "final")})


def needs_pick(review):
    """Drafts are not deliverable, so only an earlier final can win a blind choice."""
    return "baseline" in review and review["baseline"].get("stage") != "look"


def _blind_order(review):
    """Stable but unrelated to age, so rebuilt files keep the same letters."""
    pair = review["sha256"] + review["baseline"]["sha256"]
    swap = hashlib.sha256(pair.encode()).digest()[0] % 2
    return ("baseline", "candidate") if swap else ("candidate", "baseline")


def prepare_independent(png, review):
    """Files for reviewers who did not build the scene. No notes, rounds or dates."""
    _check_images(png, review)
    inspect, blind = folder(png) / "independent", folder(png) / "blind"
    for out in (inspect, blind) if needs_pick(review) else (inspect,):
        if out.is_symlink():
            raise ValueError("Review output cannot be a symlink")
        out.mkdir(parents=True, exist_ok=True)
    with Image.open(png) as image:
        current = image.convert("RGB")
    # Re-encoding from RGB also drops any metadata.
    _save(current, inspect / "frame.png")
    for n, box in enumerate(GRID, 1):
        _save(_crop(current, box), inspect / f"{n:02d}.png")
    if needs_pick(review):
        with Image.open(png.parent / review["baseline"]["file"]) as image:
            previous = image.convert("RGB")
        # A size difference would reveal which one is newer.
        width = min(current.width, previous.width)
        for letter, role in zip("AB", _blind_order(review)):
            image = current if role == "candidate" else previous
            size = (width, round(image.height * width / image.width))
            _save(image.resize(size, Image.Resampling.LANCZOS), blind / f"{letter}.png")
    return inspect


def _save(image, path):
    if path.is_symlink():
        raise ValueError("Review image cannot be a symlink")
    image.save(path)


def _plain(text):
    return " ".join(text.split()).casefold()


def _content(data):
    return [_plain(data.get("seen", ""))] + [
        sorted((_plain(x["part"]), _plain(x["what"])) for x in data[name])
        for name in ("severe", "improve")
    ]


def _reviewers(review):
    """Distinct names. Entries without one, from earlier versions, do not count."""
    return {_plain(r.get("reviewer", "")) for r in review.get("independent", [])} - {""}


def findings(png, review, data, reviewer):
    """Add one independent reviewer. A severe finding from anyone blocks acceptance.

    The name is taken on trust. This stops one review from counting more than once,
    not an author who invents reviewers.
    """
    _check_images(png, review)
    if not isinstance(reviewer, str) or not reviewer.strip():
        raise ValueError("Name the reviewer who wrote these findings")
    if not isinstance(data, dict) or set(data) != {"seen", "severe", "improve"}:
        raise ValueError("Findings need exactly three fields: seen, severe and improve")
    if not isinstance(data["seen"], str) or not data["seen"].strip():
        raise ValueError("seen must describe what the reviewer saw in the image")
    if not all(isinstance(data[name], list) for name in ("severe", "improve")):
        raise ValueError("severe and improve must be lists")
    for name in ("severe", "improve"):
        for item in data[name]:
            if not isinstance(item, dict) or not all(
                isinstance(item.get(k), str) and item[k].strip()
                for k in ("part", "what")
            ):
                raise ValueError(f"Each {name} entry needs part and what")
    if len(data["improve"]) > MAX_SUGGESTIONS:
        raise ValueError(f"Keep at most {MAX_SUGGESTIONS} entries in improve")
    earlier = review.get("independent", [])
    if any(_content(r) == _content(data) for r in earlier):
        raise ValueError("These findings repeat an earlier review of this image")
    # Never turn away a new severe finding. The reviewer still counts only once.
    if _plain(reviewer) in _reviewers(review) and not data["severe"]:
        raise ValueError(f"{reviewer.strip()} already reviewed this image")
    entry = {"reviewer": reviewer.strip(), **data}
    return dict(review, independent=[*earlier, entry])


def picked(png, review, letter):
    """Resolve a blind A/B choice. A candidate that loses is rejected at once."""
    _check_images(png, review)
    if not needs_pick(review):
        raise ValueError("There is no earlier final to compare with")
    if "picked" in review:
        raise ValueError("A blind choice is already recorded for this candidate")
    winner = _blind_order(review)["AB".index(letter)]
    state = dict(review, picked=winner)
    if winner == "baseline":
        state["status"] = "rejected"
    return state


def severe(review):
    return [
        f"{item['part']} · {item['what']}"
        for reviewer in review.get("independent", [])
        for item in reviewer["severe"]
    ]


def check_acceptance(review, self_reviewed):
    """The author cannot pass their own frame unless they say so on the record."""
    if severe(review):
        raise ValueError("Cannot accept with severe independent findings")
    if self_reviewed:
        return
    count = len(_reviewers(review))
    if count < REVIEWERS:
        raise ValueError(f"Missing independent findings: {count} of {REVIEWERS}")
    if needs_pick(review) and review.get("picked") != "candidate":
        raise ValueError("Missing blind choice against the earlier final")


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
