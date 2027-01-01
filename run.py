# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""python run.py SCENE.py [stage=clay|look|final] [cam=NAME] [w=960] [spp=32] [gpu=auto|metal|optix] [lang=en|zh-CN] [raw=latest|keep] [review=self|high] [note="what changed"] [note_alt="translation"] [blend=out/scene.blend]
Every render is archived in rounds/ next to the scene with its note, its lint report and a copy of the script."""

import argparse
import hashlib
import importlib.util
import io
import json
import linecache
import math
import shlex
import shutil
import sys
import time
import tokenize
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from kit.archive import next_round, scene_lock, write_manifest
from kit.options import OptionError, camera_settings, configure_device, parse_options


def toolkit_digest():
    """Identify the renderer even in a dirty checkout or an unpacked release."""
    digest = hashlib.sha256()
    for path in [ROOT / "run.py", *sorted((ROOT / "kit").rglob("*.py"))]:
        digest.update(path.relative_to(ROOT).as_posix().encode())
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def load_scene(path, source):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    scene = importlib.util.module_from_spec(spec)
    # inspect.getsource (used by simulation caches) must see the executed version too.
    filename = str(path)
    encoding, _ = tokenize.detect_encoding(io.BytesIO(source).readline)
    lines = source.decode(encoding).splitlines(keepends=True)
    linecache.cache[filename] = (len(source), None, lines, filename)
    exec(compile(source, filename, "exec"), scene.__dict__)  # noqa: S102 - run the supplied local script
    return scene


def configure_render(sc, scene, options):
    r, cy = sc.render, sc.cycles
    r.engine = "CYCLES"
    aspect = getattr(scene, "ASPECT", 16 / 9)
    if not math.isfinite(aspect) or aspect <= 0:
        raise OptionError("Scene ASPECT must be positive and finite")
    width = options["w"]
    height = int(width / aspect)
    for obj, key, value in (
        (r, "resolution_x", width),
        (r, "resolution_y", height),
        (cy, "samples", options["spp"]),
    ):
        prop = obj.bl_rna.properties[key]
        if not prop.hard_min <= value <= prop.hard_max:
            raise OptionError(
                f"{key}={value} outside Blender range {prop.hard_min}..{prop.hard_max}"
            )
        setattr(obj, key, value)
    r.resolution_percentage = 100
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.015
    cy.use_denoising = True
    cy.denoiser = "OPENIMAGEDENOISE"
    cy.max_bounces = getattr(scene, "BOUNCES", 8)
    cy.transmission_bounces = getattr(scene, "BOUNCES", 8)
    cy.transparent_max_bounces = 16
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    cy.sample_clamp_indirect = 6
    f = r.image_settings
    f.media_type = "MULTI_LAYER_IMAGE"
    f.file_format = "OPEN_EXR_MULTILAYER"
    f.color_depth = "16"


def render_still(render_op, cycles, preferences, gpu, selected):
    """A device can pass discovery but fail when Cycles loads its kernels."""
    try:
        render_op(write_still=True)
    except RuntimeError as exc:
        if (gpu or "").lower() != "auto" or cycles.device != "GPU":
            raise
        print(f"{selected[0]} render failed: {exc}. Retrying on CPU.", file=sys.stderr)
        selected = configure_device(cycles, preferences, None)
        render_op(write_still=True)
    return selected


def render(path, directory, options):
    import bpy

    from kit import lessons, lint, mat, post, review, rig

    start = time.monotonic()
    stage = options["stage"]
    manifest = directory / "rounds.json"
    records = (
        json.loads(manifest.read_text(encoding="utf-8")) if manifest.exists() else []
    )
    number = next_round(directory, records)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    source = path.read_bytes()
    toolkit = toolkit_digest()
    scene = load_scene(path, source)
    camera, required = camera_settings(scene, options)
    try:
        tags = lessons.tags_for(scene, path.stem)
    except ValueError as exc:
        raise OptionError(str(exc)) from exc
    if stage == "final":
        regions = review.regions_for(scene, camera)
    develop = dict(getattr(scene, "DEVELOP", {}))
    develop["ev"] = float(options.get("ev", develop.get("ev", 0)))
    if not math.isfinite(develop["ev"]):
        raise OptionError("ev must be finite")
    configure_render(sc, scene, options)
    preferences = bpy.context.preferences.addons["cycles"].preferences
    gpu = options.get("gpu")
    backend, devices = configure_device(sc.cycles, preferences, gpu)
    if "blend" in options:
        project = Path(options["blend"]).absolute()
        if project.is_dir():
            raise OptionError(f"Expected a Blender file, got a directory: {project}")
        try:
            project.parent.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            raise OptionError(
                f"Cannot prepare Blender output {project}: {exc}"
            ) from exc
    print(f"RENDER {backend}: {', '.join(devices)}", flush=True)

    # Only scan other scenes when starting this view or changing topics.
    previous = next((row for row in reversed(records) if row.get("cam") == camera), {})
    lang = options.get("lang", "en")
    if previous.get("lesson_tags") != tags or previous.get("lang", "zh-CN") != lang:
        for check in lessons.brief(tags, directory.parent, lang):
            print("LESSON", check, flush=True)
    scene.build()
    rig.camera(**scene.CAMS[camera])
    if stage == "clay":
        m, t, o = mat.new("clay")
        mat.fin(t, o, (0.42, 0.42, 0.42), 0.75)
        sc.view_layers[0].material_override = m
        hide = tuple(getattr(scene, "CLAY_HIDE", ()))
        for obj in sc.objects:
            if obj.name.startswith(hide):
                obj.hide_render = True
        if hasattr(scene, "light_clay"):
            scene.light_clay()
    build_time = time.monotonic() - start
    # Use the final crop and clay visibility for the projection and ray tests.
    bpy.context.view_layer.update()
    warnings = lint.run(
        getattr(scene, "SIZES", None),
        getattr(scene, "LINT_IGNORE", ()),
        getattr(scene, "CONTACT", None),
        required,
    )
    for kind, name, message in warnings:
        print(f"LINT {kind:<14} {name:<18} {message}")

    r = sc.render
    exr = directory / "last.exr"
    r.filepath = str(exr)
    backend, devices = render_still(
        bpy.ops.render.render, sc.cycles, preferences, gpu, (backend, devices)
    )
    if "blend" in options:
        # Factory workspaces can remember the local home in the file browser.
        # Blender serializes the whole fixed-size buffer, including bytes after
        # the terminator. Overwrite the old value before shortening the path.
        for screen in bpy.data.screens:
            for area in screen.areas:
                for space in area.spaces:
                    if space.type == "FILE_BROWSER" and space.params:
                        space.params.directory = b"/" * len(space.params.directory)
                        space.params.directory = b"//"
        r.filepath = "//renders/frame-"
        bpy.ops.wm.save_as_mainfile(filepath=str(project), compress=True)
    png = directory / f"{number:02d}_{stage}_{camera}.png"
    exposure = post.develop(str(exr), str(png), **develop)
    png.with_suffix(".py").write_bytes(source)
    record = {
        "n": number,
        "file": png.name,
        "stage": stage,
        "cam": camera,
        "lesson_tags": tags,
        "lang": lang,
        "w": r.resolution_x,
        "h": r.resolution_y,
        "spp": sc.cycles.samples,
        "ev": develop["ev"],
        "develop": develop,
        "device": sc.cycles.device,
        "backend": backend,
        "devices": devices,
        "blender_version": bpy.app.version_string,
        "kit_sha256": toolkit,
        "source_sha256": hashlib.sha256(source).hexdigest(),
        "note": options.get("note", ""),
        "lint": warnings,
        "exposure": exposure,
        "seconds": round(time.monotonic() - start),
        "build": round(build_time),
        "verts": sum(len(m.vertices) for m in bpy.data.meshes),
    }
    if "note_alt" in options:
        record["note_alt"] = options["note_alt"]
    if options.get("raw") == "keep":
        raw = png.with_suffix(".exr")
        with exr.open("rb") as src, raw.open("xb") as dest:
            shutil.copyfileobj(src, dest)
        record["raw"] = raw.name
    if stage == "final":
        record["review"] = review.candidate(
            png, camera, regions, records, mode=options.get("review", "self")
        )
    records.append(record)
    write_manifest(manifest, records)
    print("SAVED", png, exposure, record["seconds"], "s")
    if stage == "final":
        state = record["review"]
        draft = review.prepare(png, state)
        zh = lang == "zh-CN"
        print(
            "候选图 · 先看整图与编号裁片，再对照旧图。"
            if zh
            else "CANDIDATE · inspect the full frame and numbered crops, then compare."
        )
        print("记录观察" if zh else "Record evidence in", draft)
        revise, accept, issue = (
            ("需要修改", "确认通过", "问题")
            if zh
            else ("For changes", "If ready", "issue")
        )
        command = shlex.join([sys.executable, str(ROOT / "review.py"), str(png)])
        if review.mode(state) == "high":
            independent = review.prepare_independent(png, state)
            print(
                "高质量模式 · 独立验收材料" if zh else "High-quality review files",
                independent,
            )
            print("image_sha256", state["sha256"])
            if review.needs_pick(state):
                print("A/B", independent.parent / "blind")
                label = (
                    "盲选后按实际结果登记 A 或 B" if zh else "Record the blind choice"
                )
                print(f"{label} · {command} --picked LETTER")
            label = (
                "每位评审各登记一次，共三位" if zh else "Record each of three reviewers"
            )
            print(f"{label} · {command} --findings FILE.json --reviewer ID")
        else:
            print(
                "默认自查 · 可用 review=high 开启高质量模式"
                if zh
                else "Self-review · use review=high for high-quality review"
            )
        print(f'{revise} · {command} --revise "{issue}"')
        print(f"{accept} · {command} --accept")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene", type=Path)
    parser.add_argument("options", nargs="*", metavar="key=value")
    args = parser.parse_args()
    path = args.scene.absolute()
    if not path.is_file() or path.suffix != ".py":
        parser.error(f"Expected a Python scene file: {path}")
    try:
        options = parse_options(args.options)
        directory = path.parent / "rounds" / path.stem
        with scene_lock(directory):
            render(path, directory, options)
    except (OptionError, BlockingIOError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
