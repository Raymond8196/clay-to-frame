# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""Prepare evidence for a visual review. A human or vision agent makes the decision."""

import hashlib
import json
import math

from PIL import Image, ImageOps

from .archive import write_manifest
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


def mode(state):
    """Keep pre-mode reviews with votes or reports on the independent path."""
    if "independent" in state or "picked" in state:
        return "high"
    selected = state.get("mode", "self")
    if selected not in ("self", "high"):
        raise ValueError("Unexpected review mode")
    return selected


def _eligible(state):
    # An unpicked high-quality challenger cannot replace a retained frame.
    if state.get("status") == "rejected":
        return False
    return (
        not needs_pick(state)
        or state.get("picked") == "candidate"
        or (state.get("status") == "accepted" and not state.get("self_reviewed"))
    )


def baseline(directory, camera, records, *, high_quality=True):
    """Use the most recent retained final for this view, or a look as reference."""
    previous = [
        r
        for r in reversed(records)
        if r.get("cam") == camera and r.get("stage") in ("look", "final")
    ]

    # In self mode keep the latest approved revision. When returning to
    # high quality, a self-review cannot displace a blind winner.
    def priority(row):
        state = row.get("review", {})
        accepted = state.get("status") == "accepted"
        winner = state.get("picked") == "candidate"
        return (
            row["stage"] == "final",
            winner
            or (accepted and (not high_quality or not state.get("self_reviewed"))),
            high_quality and accepted and state.get("mode") == "self",
        )

    for r in sorted(previous, key=priority, reverse=True):
        state = with_stage(r.get("review", {}), records)
        if not _eligible(state):
            continue
        path = directory / r.get("file", "")
        if path.parent != directory or path.is_symlink() or not path.is_file():
            continue
        try:
            with Image.open(path) as image:
                image.verify()
            sha = digest(path)
            if state.get("sha256", sha) != sha:
                continue
            # An unfinished winner must itself still be reviewable.
            if state.get("status") in ("pending", "revise"):
                _check_reference(path, state)
        except (OSError, SyntaxError, ValueError):
            continue
        return {"n": r["n"], "file": path.name, "sha256": sha, "stage": r["stage"]}
    return None


def _open_issues(records, camera, ref):
    """Only the retained version may close prior issues. Keep later reports."""
    issues = []
    for row in records:
        if row.get("cam") != camera or row.get("stage") != "final":
            continue
        state = row.get("review", {})
        if state.get("status") == "rejected":
            continue
        if ref and row["n"] == ref["n"] and state:
            # An undecided winner has not yet resolved its inherited checks.
            if state.get("status") in ("accepted", "revise"):
                issues.clear()
            elif "recheck" in state:
                issues = list(state["recheck"])
        issues.extend(state.get("fixes", []))
        issues.extend(state.get("remaining", []))
        issues.extend(severe(state))
    return list(dict.fromkeys(issues))


def candidate(png, camera, regions, records, *, mode="self"):
    """Pin the image and its review obligations together at render time."""
    if mode not in ("self", "high"):
        raise OptionError("review must be self or high")
    ref = baseline(png.parent, camera, records, high_quality=mode == "high")
    result = {
        "status": "pending",
        "mode": mode,
        "sha256": digest(png),
        "regions": regions,
        "recheck": _open_issues(records, camera, ref),
    }
    if ref:
        result["baseline"] = ref
    return result


def upgrade(png, state, camera, previous):
    """Select the same reference as a new high-quality render, without rerendering."""
    _check_images(png, state)
    upgraded = candidate(png, camera, state["regions"], previous, mode="high")
    # Never lose outstanding checks when moving between retained versions.
    upgraded["recheck"] = list(dict.fromkeys(state["recheck"] + upgraded["recheck"]))
    return upgraded


def _crop(image, box):
    x0, y0, x1, y1 = box
    w, h = image.size
    return image.crop((int(w * x0), int(h * y0), math.ceil(w * x1), math.ceil(h * y1)))


def _check_images(png, review):
    if png.is_symlink() or digest(png) != review["sha256"]:
        raise ValueError("Candidate image changed since render")
    _check_reference(png, review)


def _check_reference(png, review):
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
    return (
        mode(review) == "high"
        and "baseline" in review
        and review["baseline"].get("stage") != "look"
    )


def _blind_order(review):
    """Stable but unrelated to age, so rebuilt files keep the same letters."""
    pair = review["sha256"] + review["baseline"]["sha256"]
    swap = hashlib.sha256(pair.encode()).digest()[0] % 2
    return ("baseline", "candidate") if swap else ("candidate", "baseline")


def _material_names(review):
    groups = {
        "independent": ["frame.png", *(f"{i:02d}.png" for i in range(1, len(GRID) + 1))]
    }
    if needs_pick(review):
        groups["blind"] = ["A.png", "B.png"]
    return groups


def _checked_folder(png, review):
    """Preflight every destination before either preparation path writes a file."""
    out = folder(png)
    groups = _material_names(review) if mode(review) == "high" else {}
    for directory in [out.parent, out, *(out / name for name in groups)]:
        if directory.is_symlink() or (directory.exists() and not directory.is_dir()):
            raise ValueError("Expected an ordinary review directory, not a symlink")
    paths = [
        out / name
        for name in (
            "observations.json",
            "observations.json.tmp",
            "materials.json",
            "materials.json.tmp",
            "compare.jpg",
        )
    ]
    paths.extend(out / f"{i:02d}.png" for i in range(1, len(review["regions"]) + 1))
    paths.extend(
        out / group / name for group, names in groups.items() for name in names
    )
    for path in paths:
        if path.is_symlink() or (path.exists() and not path.is_file()):
            raise ValueError(f"Expected an ordinary review file: {path}")
    return out


def _sources(review):
    return {
        "image": review["sha256"],
        "reference": review.get("baseline", {}).get("sha256"),
        "order": list(_blind_order(review)) if needs_pick(review) else [],
    }


def _hashes(out, group, names):
    return {name: digest(out / group / name) for name in names}


def _verify_materials(png, review, group):
    """Validate the actual files shown to reviewers, including their A/B labels."""
    out = _checked_folder(png, review)
    try:
        manifest = json.loads((out / "materials.json").read_text(encoding="utf-8"))
        names = _material_names(review)[group]
        if manifest["sources"] == _sources(review) and manifest[group] == _hashes(
            out, group, names
        ):
            return
    except (OSError, ValueError, TypeError, KeyError):
        pass
    raise ValueError(
        f"Missing or changed {group} files. Rebuild with review.py and review again"
    )


def _rgb(path):
    with Image.open(path) as image:
        result = image.convert("RGB")
    result.info.clear()
    return result


def prepare_independent(png, review):
    """Publish an inventory outside the anonymized directories only after all saves."""
    if mode(review) != "high":
        raise ValueError("Independent materials require high-quality review")
    _check_images(png, review)
    out = _checked_folder(png, review)
    groups = _material_names(review)
    for group in groups:
        (out / group).mkdir(parents=True, exist_ok=True)
    inspect = out / "independent"
    current = _rgb(png)
    current.save(inspect / "frame.png")
    for n, box in enumerate(GRID, 1):
        _crop(current, box).save(inspect / f"{n:02d}.png")
    if needs_pick(review):
        previous = _rgb(png.parent / review["baseline"]["file"])
        width = min(current.width, previous.width)
        height = max(
            1, *(round(im.height * width / im.width) for im in (current, previous))
        )
        for letter, role in zip("AB", _blind_order(review)):
            image = current if role == "candidate" else previous
            # Keep the entire composition and identical canvases even across aspect ratios.
            ImageOps.pad(
                image, (width, height), method=Image.Resampling.LANCZOS, color="#191919"
            ).save(out / "blind" / f"{letter}.png")
    inventory = {group: _hashes(out, group, names) for group, names in groups.items()}
    write_manifest(out / "materials.json", dict(inventory, sources=_sources(review)))
    return inspect


def _plain(text):
    return " ".join(text.split()).casefold()


def _content(data):
    return [_plain(data.get("seen", ""))] + [
        sorted((_plain(x["part"]), _plain(x["what"])) for x in data[name])
        for name in ("severe", "improve")
    ]


def _reviewers(review):
    """Only count named responses tied to the candidate image."""
    return {
        _plain(r.get("reviewer", ""))
        for r in review.get("independent", [])
        if r.get("image_sha256") == review["sha256"]
    } - {""}


def findings(png, review, data, reviewer):
    """Add one independent reviewer. A severe finding from anyone blocks acceptance.

    The name is taken on trust. This stops one review from counting more than once,
    not an author who invents reviewers.
    """
    _check_images(png, review)
    if not isinstance(reviewer, str) or not reviewer.strip():
        raise ValueError("Name the reviewer who wrote these findings")
    if not isinstance(data, dict) or set(data) != {
        "image_sha256",
        "seen",
        "severe",
        "improve",
    }:
        raise ValueError("Findings need image_sha256, seen, severe and improve")
    if data["image_sha256"] != review["sha256"]:
        raise ValueError("These findings are for another image")
    _verify_materials(png, review, "independent")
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
    if any(
        r.get("image_sha256") == review["sha256"] and _content(r) == _content(data)
        for r in earlier
    ):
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
    if letter not in ("A", "B"):
        raise ValueError("Blind choice must be A or B")
    _verify_materials(png, review, "blind")
    winner = _blind_order(review)["AB".index(letter)]
    state = dict(review, picked=winner)
    if winner == "baseline":
        state["status"] = "rejected"
        draft = folder(png) / "observations.json"
        if "observations" not in state and draft.is_file():
            state["observations"] = _read_form(png, review)
    return state


def _issue_field(text):
    # Escape the separator inside each field so distinct pairs remain distinct
    # even when represented as human-readable keys in observations.json.
    return text.replace("\\", "\\\\").replace("·", "\\·")


def severe(review):
    return [
        f"{_issue_field(item['part'])} · {_issue_field(item['what'])}"
        for reviewer in review.get("independent", [])
        for item in reviewer["severe"]
    ]


def check_acceptance(png, review, self_reviewed):
    """Require the evidence selected for this frame, even after a restart."""
    if severe(review):
        raise ValueError("Cannot accept with severe independent findings")
    if mode(review) == "self":
        return
    if self_reviewed:
        raise ValueError("High-quality review cannot use --self-reviewed")
    count = len(_reviewers(review))
    if count < REVIEWERS:
        raise ValueError(f"Missing independent findings: {count} of {REVIEWERS}")
    if needs_pick(review) and review.get("picked") != "candidate":
        raise ValueError("Missing blind choice against the earlier final")
    _verify_materials(png, review, "independent")
    if needs_pick(review):
        _verify_materials(png, review, "blind")


def prepare(png, review, *, upgrading_from=None):
    """Native crops first. Keep the old image and its notes out of the first pass."""
    _check_images(png, review)
    out = _checked_folder(png, review)
    out.mkdir(parents=True, exist_ok=True)
    form = {"sha256": review["sha256"], "frame": "", "regions": {}, "challenge": ""}
    with Image.open(png) as current:
        for n, (name, box) in enumerate(review["regions"].items(), 1):
            path = out / f"{n:02d}.png"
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
            sheet.save(out / "compare.jpg", quality=95)
    form["recheck"] = {
        issue: {"approach": "", "resolved": None, "evidence": ""}
        for issue in review["recheck"]
    }
    form["trials"] = {}
    draft = out / "observations.json"
    if not draft.exists():
        with draft.open("x", encoding="utf-8") as f:
            json.dump(review.get("observations", form), f, ensure_ascii=False, indent=2)
            f.write("\n")
    elif upgrading_from is not None:
        # Keep the self-review notes. A comparison of a different pair is
        # not evidence for this one, so require a fresh comparison.
        saved = _read_form(png, review)
        if upgrading_from.get("baseline") != review.get("baseline"):
            if saved.get("comparison"):
                saved["self_comparison"] = saved["comparison"]
            saved["comparison"] = ""
        elif upgrading_from["recheck"] == review["recheck"]:
            return draft
        if not isinstance(saved.get("recheck", {}), dict):
            raise ValueError("Expected a recheck object in observations.json")
        saved["recheck"] = form["recheck"] | saved.get("recheck", {})
        write_manifest(draft, saved)
    return draft


def _read_form(png, review):
    path = _checked_folder(png, review) / "observations.json"
    form = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(form, dict) or form.get("sha256") != review["sha256"]:
        raise ValueError("These observations are for another image")

    return form


def decide(png, review, fixes):
    """A reopened decision uses its archived evidence, never a later draft edit."""
    _check_images(png, review)
    if review["status"] == "revise":
        form = review.get("observations")
        if not isinstance(form, dict) or form.get("sha256") != review["sha256"]:
            raise ValueError("Missing original review evidence")
    else:
        form = _read_form(png, review)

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
    if review["status"] == "accepted":
        label = "self-reviewed" if review.get("self_reviewed") else "accepted"
        return label + " with known issues" if review.get("remaining") else label
    return review["status"]
