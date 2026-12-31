# SPDX-License-Identifier: GPL-3.0-or-later
"""Replay the four local rotations on a trusted copy of the pass 12 scene."""

import argparse
import math
from pathlib import Path

import bpy


def hands(scene):
    clock = scene.objects["station clock"]
    for face in ("dial", "dial.001"):
        dial = scene.objects[face]
        if dial.parent != clock:
            raise ValueError(f"Unexpected dial parent for {face}")
        pivots = [obj for obj in dial.children if obj.name.split(".")[0] == "arbor"]
        if len(pivots) != 2:
            raise ValueError("Expected two pivots on each face")
        for name, old, new in (("long hand", 60, 240), ("short hand", 305, 140)):
            (pivot,) = [
                obj
                for obj in pivots
                if any(part.name.split(".")[0] == name for part in obj.children)
            ]
            if (
                pivot.rotation_mode != "XYZ"
                or pivot.animation_data
                or abs(math.degrees(pivot.rotation_euler.y) - old) > 0.001
            ):
                raise ValueError(f"Expected a static 10:10 clock at {face}")
            yield pivot, new


def retime(project: Path, output: Path):
    if output.suffix != ".blend" or output.exists() or output.is_symlink():
        raise ValueError("Choose a new .blend path")
    bpy.ops.wm.open_mainfile(filepath=str(project.resolve()), use_scripts=False)
    scene = bpy.context.scene
    for pivot, angle in list(hands(scene)):
        pivot.rotation_euler.y = math.radians(angle)
    bpy.context.view_layer.update()
    scene.render.filepath = "//renders/frame-"
    bpy.ops.wm.save_as_mainfile(filepath=str(output.resolve()), compress=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    retime(args.project, args.output)
