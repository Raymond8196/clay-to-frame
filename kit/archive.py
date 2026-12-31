# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""Round numbers are shared across all stages and cameras of a scene."""

from pathlib import Path


def next_round(directory: Path, records: list[dict]) -> int:
    """Keep numbers reserved even if a render or its manifest entry is missing."""
    highest = max((record["n"] for record in records), default=0)
    for path in directory.iterdir():
        prefix, separator, _ = path.stem.partition("_")
        if separator and prefix.isdecimal() and path.suffix in {".png", ".py"}:
            highest = max(highest, int(prefix))
    return highest + 1
