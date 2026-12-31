# SPDX-License-Identifier: GPL-3.0-or-later
"""Reshoot the RF-35 file saved by the quick start, without rebuilding the scene."""

import argparse
import hashlib
from pathlib import Path

import bpy
from mathutils import Vector

from kit import post
from scenes.rf import CAMS, DEVELOP

VIEWS = {
    "hero": CAMS["hero"],
    "overhead": {
        "loc": (0.068, -0.248, 0.482),
        "target": (0.020, -0.020, 0.020),
        "focus": (0.000, -0.016, 0.043),
        "lens": 52,
        "fstop": 14,
    },
    "macro": CAMS["macro"],
    "film": CAMS["film"],
}


def shoot(project: Path, output: Path, width: int, samples: int):
    digest = hashlib.sha256(project.read_bytes()).digest()
    bpy.ops.wm.open_mainfile(filepath=str(project.resolve()), use_scripts=False)
    scene = bpy.context.scene
    camera = scene.camera
    if camera is None or scene.objects.get("cartridge") is None:
        raise ValueError("Expected an RF-35 project with a camera and a film cartridge")
    output.mkdir(parents=True, exist_ok=False)

    def transforms():
        bpy.context.view_layer.update()
        return {
            obj.name: tuple(x for row in obj.matrix_world for x in row)
            for obj in scene.objects
            if obj != camera
        }

    baseline = transforms()
    scene.render.resolution_x = width
    scene.render.resolution_y = width * 9 // 16
    scene.render.resolution_percentage = 100
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    for name, view in VIEWS.items():
        loc = Vector(view["loc"])
        ray = Vector(view["target"]) - loc
        camera.location = loc
        camera.rotation_euler = ray.to_track_quat("-Z", "Y").to_euler()
        camera.data.lens = view["lens"]
        camera.data.dof.aperture_fstop = view["fstop"]
        camera.data.dof.focus_distance = (Vector(view["focus"]) - loc).dot(
            ray.normalized()
        )
        settings = scene.render.image_settings
        settings.media_type = "MULTI_LAYER_IMAGE"
        settings.file_format = "OPEN_EXR_MULTILAYER"
        settings.color_depth = "16"
        raw = str(output.resolve() / f"{name}.exr")
        scene.render.filepath = raw
        bpy.ops.render.render(write_still=True)
        post.develop(raw, str(output.resolve() / f"{name}.png"), **DEVELOP)
        if transforms() != baseline:
            raise RuntimeError(f"Non-camera transform changed in {name}")
        print(f"{name}: {len(baseline)} unchanged non-camera transforms", flush=True)
    if hashlib.sha256(project.read_bytes()).digest() != digest:
        raise RuntimeError("The project changed during the shoot")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("output", type=Path, help="A new directory")
    parser.add_argument(
        "--full", action="store_true", help="1920 px, 48 samples per pixel"
    )
    args = parser.parse_args()
    shoot(args.project, args.output, *((1920, 48) if args.full else (640, 8)))
