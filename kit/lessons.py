# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""Look up modelling checks before writing a scene, without loading Blender."""

import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urljoin

PITFALLS = Path(__file__).resolve().parents[1] / "references" / "pitfalls.md"


def tags_for(scene, stem):
    if not hasattr(scene, "LESSON_TAGS"):
        return [stem.casefold()]
    tags = scene.LESSON_TAGS
    if not isinstance(tags, (tuple, list)) or not all(
        isinstance(t, str) and len(t.split()) == 1 for t in tags
    ):
        raise ValueError("LESSON_TAGS must be a list or tuple of single-word topics")
    return list(dict.fromkeys(t.strip().casefold() for t in tags))


def _entries(path):
    """Keep each translation's tags with the check they actually describe."""
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| "):
            continue
        fields = [part.strip() for part in line.strip("|").split("|")]
        if len(fields) == 5 and fields[0].isdecimal():
            key, tags, symptom, cause, action = fields
        elif len(fields) == 4 and fields[0] not in {"主题", "Topics"}:
            # Earlier copies store both languages in one column.
            key = None
            tags, symptom, cause, action = fields
        else:
            continue
        # The printed checks are read from arbitrary project directories.
        action = re.sub(
            r"\]\((\.\.?/[^)]+)\)",
            lambda match: "](" + urljoin(path.resolve().as_uri(), match[1]) + ")",
            action,
        )
        yield (
            key,
            set(re.split(r"[,、\s]+", tags.casefold())),
            f"{symptom} · {cause} → {action}",
        )


def handbook(topics, lang="zh-CN"):
    """Match either language by check ID without relying on table order."""
    local, other = PITFALLS, PITFALLS.with_name("pitfalls.en.md")
    if lang == "en":
        local, other = other, local
    translated = {
        key
        for key, tags, _ in _entries(other)
        if key is not None and topics.intersection(tags)
    }
    for key, tags, note in _entries(local):
        if key in translated or topics.intersection(tags):
            yield note


def _verified_checks(row, directory):
    state = row.get("review")
    if not isinstance(state, dict) or state.get("status") not in ("accepted", "revise"):
        return
    form = state.get("observations")
    if not isinstance(form, dict) or form.get("sha256") != state.get("sha256"):
        return
    checks = form.get("recheck", {})
    trials = form.get("trials", {})
    if not isinstance(checks, dict) or not isinstance(trials, dict):
        return
    if not (checks or trials) or not isinstance(row.get("file"), str):
        return
    png = directory / row["file"]
    try:
        if png.parent != directory or png.is_symlink():
            return
        with png.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != state.get("sha256"):
                return
    except (OSError, ValueError):
        return
    for issue, item in (checks | trials).items():
        if not isinstance(item, dict) or type(item.get("resolved")) is not bool:
            continue
        evidence = item.get("evidence")
        method = item.get("approach", "")
        if (
            not isinstance(evidence, str)
            or not evidence.strip()
            or not isinstance(method, str)
        ):
            continue
        # A known limitation is not a verified success. Never reuse a
        # contradictory "resolved" note as evidence of a failure either.
        if item["resolved"] and (
            state["status"] != "accepted"
            or state.get("self_reviewed")
            or issue in state.get("remaining", [])
        ):
            continue
        yield (
            directory.name,
            png.name,
            issue,
            method.strip(),
            item["resolved"],
            evidence,
        )


def _cases(directory, topics):
    """One damaged archive must not block unrelated scenes."""
    for path in sorted(directory.glob("*/rounds.json")):
        if path.is_symlink() or path.parent.is_symlink():
            continue
        try:
            records = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not isinstance(records, list):
            continue
        for row in records:
            if not isinstance(row, dict) or row.get("stage") != "final":
                continue
            tags = row.get("lesson_tags", [path.parent.name.casefold()])
            if isinstance(tags, list) and any(t in tags for t in topics):
                yield from _verified_checks(row, path.parent)


def brief(tags, directory, lang="zh-CN"):
    if lang not in ("en", "zh-CN"):
        raise ValueError(f"Unknown language: {lang}")
    zh = lang == "zh-CN"
    topics = {t.casefold() for t in tags}
    if not topics:
        return []
    lines = list(handbook(topics, lang))
    # A scene with ten revisions is still one example. Keep failures visible.
    groups = {}
    for scene, file, issue, method, resolved, evidence in _cases(directory, topics):
        key = (method, "" if method else issue)
        groups.setdefault(key, {})[scene, resolved] = (file, issue, evidence)
    for (method, issue), entries in groups.items():
        if method:
            passed = sum(ok for _, ok in entries)
            failed = len(entries) - passed
            lines.append(
                f"本地尝试 · {method} · 有效 {passed} 个场景，未解决 {failed} 个场景"
                if zh
                else f"Local trial · {method} · resolved in {passed} scene(s), open in {failed}"
            )
        else:
            lines.append(
                f"本地观察 · {issue} · 未记录方法"
                if zh
                else f"Local observation · {issue} · no approach recorded"
            )
        for (scene, ok), (file, symptom, evidence) in entries.items():
            outcome = (
                ("已复核" if ok else "未解决")
                if zh
                else ("verified" if ok else "unresolved")
            )
            lines.append(f"  {scene}/{file} · {outcome} · {symptom} · {evidence}")
    if lines:
        lines.insert(
            0,
            "按实际机位验证。历史数值只适用于当时的场景，观察记录不能证明因果。"
            if zh
            else "Check the current view. Measurements are scene-specific. Observations do not establish causation.",
        )
    return lines


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "topics",
        nargs="+",
        help="Space-separated topics in English or Chinese (see references/pitfalls.en.md)",
    )
    parser.add_argument("--rounds", type=Path, default=Path("scenes/rounds"))
    parser.add_argument("--lang", choices=("en", "zh-CN"), default="en")
    args = parser.parse_args()
    matches = brief(args.topics, args.rounds, args.lang)
    print(
        "\n".join(matches)
        or (
            "未匹配主题。请查阅 references/by-type.md 和 references/pitfalls.md。"
            if args.lang == "zh-CN"
            else "No matches. Check references/by-type.en.md and references/pitfalls.en.md."
        )
    )
