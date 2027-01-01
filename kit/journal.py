# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""Format the two offline journal views without changing archived notes."""

import json
import re
from html import escape

# Only these fixed translations enter the HTML/JS template. Notes are user data.
TEXT = {
    "en": {
        "title": "Render journal",
        "language": "English",
        "heading": "RENDER JOURNAL",
        "drag": "Drag to compare renders",
        "reference": "Left reference",
        "left": "Left",
        "right": "Right",
        "play": "Replay",
        "pause": "Pause",
        "footer": "Generated locally",
        "flag": "check flagged",
        "flags": "checks flagged",
        "empty": "No renders found.",
    },
    "zh-CN": {
        "title": "渲染记录",
        "language": "简体中文",
        "heading": "渲染记录",
        "drag": "拖动对比两轮渲染",
        "reference": "左侧参考图",
        "left": "左侧",
        "right": "右侧",
        "play": "回放",
        "pause": "暂停",
        "footer": "本地生成",
        "flag": "项检查提醒",
        "flags": "项检查提醒",
        "empty": "暂无渲染记录。",
        "clay": "灰模",
        "look": "材质",
        "accepted": "已通过",
        "self-reviewed": "仅自查通过",
        "accepted with known issues": "已通过（有遗留问题）",
        "self-reviewed with known issues": "仅自查通过（有遗留问题）",
        "pending": "待验收",
        "revise": "需返修",
        "rejected": "未入选",
        "unreviewed": "未验收",
        "changed": "原图已更改",
    },
}


def paired(tag, lang, en, zh):
    """User text stays in HTML text nodes and quoted attributes, never in JS."""
    shown, alternate = (en, zh) if lang == "en" else (zh, en)
    attr = f' data-other="{escape(alternate)}"' if shown != alternate else ""
    return f"<{tag}{attr}>{escape(shown)}</{tag}>"


def translations_for(manifest):
    path = manifest.with_name("journal-notes.json")
    if path.is_symlink():
        raise ValueError(f"Expected a local translation file: {path}")
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or any(
        not isinstance(notes, dict)
        or set(notes) != TEXT.keys()
        or any(
            not isinstance(value, str) or not value.strip() for value in notes.values()
        )
        for notes in data.values()
    ):
        raise ValueError(f"Expected a pair of en and zh-CN notes per image in {path}")
    return data


def notes_for(record, translations, required):
    name = record["file"]
    if name in translations:
        pair = translations[name]
        return pair["en"], pair["zh-CN"]
    original = record.get("note", "")
    alternate = record.get("note_alt", "")
    if required and original.strip() and not alternate.strip():
        raise ValueError(
            f"Missing translation for {name}. Add both notes to journal-notes.json."
        )
    if not alternate:
        return original, original
    return (
        (alternate, original)
        if record.get("lang") == "zh-CN"
        else (original, alternate)
    )


def metadata_for(record, zh):
    details = [f"{record.get('seconds', '–')} {'秒' if zh else 's'}"]
    if "w" in record and "h" in record:
        details.append(f"{record['w']} × {record['h']}")
    for field, unit in (
        ("spp", "次采样" if zh else "spp"),
        ("ev", "EV"),
        ("backend", ""),
    ):
        if field in record:
            details.append(f"{record[field]} {unit}".rstrip())
    return " · ".join(details)


# Render diagnostics keep their machine-readable IDs in the archive. Only
# translate known messages for display. Preserve unrecognized custom checks.
_WARNING_TEXT = {
    "no material at all": "没有材质",
    "object not found": "未找到物体",
    "not found": "未找到物体",
    "no mesh vertices": "没有网格顶点",
    "no depth of field": "未启用景深",
    "constant Base Color": "基础色为常数",
    "constant Roughness": "粗糙度为常数",
    "constant Base Color and Roughness": "基础色和粗糙度均为常数",
}
_WARNING_PATTERNS = (
    (
        r"([\d.]+)x its own size in unbevelled edges",
        r"未倒角边长之和为物体尺寸的 \1 倍",
    ),
    (r"(\d+) copies with identical rotation and scale", r"\1 个副本的旋转和缩放相同"),
    (r"is (\[.*\]) m, reference (\[.*\]) m", r"实际尺寸 \1 米，参考尺寸 \2 米"),
    (r"floats ([\d.]+) mm", r"悬空 \1 毫米"),
    (r"sinks ([\d.]+) mm", r"下陷 \1 毫米"),
    (r"only (\d+)% of it can be seen from this camera", r"从该机位只能看到 \1%"),
)


def warning_zh(kind, name, message):
    translated = _WARNING_TEXT.get(message)
    if not translated:
        for pattern, text in _WARNING_PATTERNS:
            match = re.fullmatch(pattern, message)
            if match:
                translated = match.expand(text)
                break
    if not translated:
        return f"{kind} · {name} · {message}"
    return f"{name} · {translated}"
