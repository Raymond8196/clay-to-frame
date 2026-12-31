# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""python run.py SCENE.py [stage=clay|look|final] [cam=NAME] [w=960] [spp=32] [note="what changed / what is still wrong"]
Every render is archived in rounds/ next to the scene with its note, its lint report and a copy of the script."""

import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from kit import lint, mat, post, rig
from kit.archive import next_round


def main():
    T = time.time()
    sp = os.path.abspath(sys.argv[1])
    A = dict(x.split("=", 1) for x in sys.argv[2:])
    stage = A.get("stage", "clay")
    root = os.path.dirname(sp)
    name = os.path.splitext(os.path.basename(sp))[0]
    rd = os.path.join(root, "rounds", name)
    os.makedirs(rd, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    spec = importlib.util.spec_from_file_location(name, sp)
    S = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(S)
    S.build()
    cam = A.get("cam", next(iter(S.CAMS)))
    rig.camera(**S.CAMS[cam])
    t1 = time.time() - T
    # Camera projection in lint.visible depends on the final image aspect ratio.
    r = sc.render
    cy = sc.cycles
    r.engine = "CYCLES"
    w = int(A.get("w", {"clay": 960, "look": 1100, "final": 1920}[stage]))
    asp = getattr(S, "ASPECT", 16 / 9)
    r.resolution_x = w
    r.resolution_y = int(w / asp)
    bpy.context.view_layer.update()
    W = lint.run(
        getattr(S, "SIZES", None),
        getattr(S, "LINT_IGNORE", ()),
        getattr(S, "CONTACT", None),
        getattr(S, "MUST_SEE", ()),
    )
    for w in W:
        print("LINT %-14s %-18s %s" % w)
    if stage == "clay":
        m, t, o = mat.new("clay")
        mat.fin(t, o, (0.42, 0.42, 0.42), 0.75)
        sc.view_layers[0].material_override = m
        for o_ in sc.objects:  # glass turns opaque under the clay override
            if o_.name.startswith(tuple(getattr(S, "CLAY_HIDE", ("\0",)))):
                o_.hide_render = True
        if hasattr(S, "light_clay"):
            S.light_clay()
    cy.samples = int(A.get("spp", {"clay": 16, "look": 40, "final": 160}[stage]))
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.015
    cy.use_denoising = True
    cy.denoiser = "OPENIMAGEDENOISE"
    cy.max_bounces = getattr(S, "BOUNCES", 8)
    cy.transmission_bounces = getattr(S, "BOUNCES", 8)
    cy.transparent_max_bounces = 16
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    cy.sample_clamp_indirect = 6
    if A.get("gpu"):
        p = bpy.context.preferences.addons["cycles"].preferences
        p.compute_device_type = A["gpu"].upper()
        p.get_devices()
        for d in p.devices:
            d.use = True
        cy.device = "GPU"
    f = r.image_settings
    f.media_type = "MULTI_LAYER_IMAGE"
    f.file_format = "OPEN_EXR_MULTILAYER"
    f.color_depth = "16"
    ex = os.path.join(rd, "last.exr")
    r.filepath = ex
    if A.get("blend"):
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A["blend"]), compress=True)
    bpy.ops.render.render(write_still=True)
    directory = Path(rd)
    manifest = directory / "rounds.json"
    records = (
        json.loads(manifest.read_text(encoding="utf-8")) if manifest.exists() else []
    )
    k = next_round(directory, records)
    b = f"{k:02d}_{stage}_{cam}"
    png = os.path.join(rd, b + ".png")
    dev = dict(getattr(S, "DEVELOP", {}))
    dev["ev"] = float(A.get("ev", dev.get("ev", 0)))
    q = post.develop(ex, png, **dev)
    shutil.copy(sp, os.path.join(rd, b + ".py"))
    records.append(
        dict(
            n=k,
            file=b + ".png",
            stage=stage,
            cam=cam,
            note=A.get("note", ""),
            lint=[list(w) for w in W],
            exposure=q,
            seconds=round(time.time() - T),
            build=round(t1),
            verts=sum(len(m.vertices) for m in bpy.data.meshes),
        )
    )
    temporary = manifest.with_suffix(".json.tmp")
    temporary.write_text(
        json.dumps(records, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    temporary.replace(manifest)
    print("SAVED", png, q, round(time.time() - T), "s")


if __name__ == "__main__":
    main()
