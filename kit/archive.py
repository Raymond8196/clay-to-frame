# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""Round numbers are shared across all stages and cameras of a scene."""

import json
import os
from contextlib import contextmanager
from pathlib import Path


@contextmanager
def scene_lock(directory: Path):
    """Hold the same OS lock from scene loading through publication of rounds.json.

    Keep the file in place so a second process cannot lock a different inode.
    Closing the descriptor (including process exit) releases the lock.
    """
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / ".render.lock").open("a+b") as lock:
        try:
            if os.name == "nt":
                import msvcrt

                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except (BlockingIOError, PermissionError) as exc:
            raise BlockingIOError(f"Render already running for {directory}") from exc
        yield


def next_round(directory: Path, records: list[dict]) -> int:
    """Keep numbers reserved even if a render or its manifest entry is missing."""
    highest = max((record["n"] for record in records), default=0)
    for path in directory.iterdir():
        prefix, separator, _ = path.stem.partition("_")
        if separator and prefix.isdecimal() and path.suffix in {".png", ".py", ".exr"}:
            highest = max(highest, int(prefix))
    return highest + 1


def write_manifest(manifest, records):
    """Publish a complete journal while holding the scene lock."""
    temporary = manifest.with_suffix(".json.tmp")
    temporary.write_text(
        json.dumps(records, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    temporary.replace(manifest)
