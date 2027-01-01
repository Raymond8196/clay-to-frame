# SPDX-License-Identifier: GPL-3.0-or-later

"""Chip city. All design dimensions in mm, model in metres."""

import math
import random
from math import cos, pi, sin
from pathlib import Path

import bpy
import numpy as np

from kit import mat, rig
from kit.geo import lathe, link, mesh, put, rbox, text, tube

LESSON_TAGS = ("city", "lettering", "light", "macro")
CAMS = {
    "hero": {
        "loc": (0.304, -0.607, 0.332),
        "target": (0, 0, 0.049),
        "lens": 62,
        "fstop": 18,
        "focus": (0.004, -0.018, 0.055),
    },
    "street": {
        "loc": (0.105, -0.25, 0.115),
        "target": (0, 0, 0.075),
        "lens": 68,
        "fstop": 10,
    },
    "map": {
        "loc": (0.0001, -0.0001, 0.8),
        "target": (0, 0, 0),
        "lens": 81,
        "fstop": 28,
    },
}
ASPECT = 1.6
DEVELOP = {"ev": -0.25, "bloom": 0.45, "grain": 0.008, "thr": 0.86, "vig": 0.34}
SIZES = {"Chip": (0.220, 0.175, 0.015)}
CONTACT = {"Chip": 0.003}
MUST_SEE = {"hero": ("Chip",)}
M = 0.001
# Frozen for replay in a shallow checkout or a saved scene script.
# Python path -> lot centre (mm) and physical lines at this commit, excluding docs/.
REVISION = "8fc88770fc8a5ae8468b61fd6b5059b25682f8af"
LOTS = {
    "scenes/camera.py": (0, 22, 1009),
    "scenes/courtyard.py": (-22, 0, 955),
    "scenes/fireworks.py": (22, 44, 852),
    "scenes/cafe.py": (-22, 44, 798),
    "scenes/rain.py": (44, 22, 790),
    "scenes/lemons.py": (22, 0, 759),
    "scenes/mushrooms.py": (0, 66, 638),
    "scenes/alpine.py": (-44, 22, 551),
    "scenes/head.py": (-22, 22, 540),
    "scenes/rf.py": (44, -22, 472),
    "scenes/twin.py": (0, 0, 266),
    "scenes/airlock.py": (-44, 0, 178),
    "scenes/amber.py": (0, 44, 107),
    "scenes/template.py": (44, 44, 106),
    "scenes/dahlia.py": (-44, 44, 105),
    "scenes/orbit.py": (22, 22, 68),
    "examples/castle/castle.py": (-66, 22, 996),
    "examples/castle/build.py": (-66, 44, 583),
    "examples/castle/mats.py": (-88, 0, 460),
    "examples/castle/lib.py": (-66, 0, 341),
    "examples/castle/before.py": (-88, 22, 173),
    "examples/castle/post.py": (-88, 44, 49),
    "kit/geo.py": (66, 22, 476),
    "kit/mat.py": (44, 0, 384),
    "kit/lint.py": (66, 44, 302),
    "kit/props/coffee.py": (44, -44, 250),
    "kit/review.py": (66, 0, 219),
    "kit/lessons.py": (88, 22, 198),
    "kit/props/book.py": (88, 0, 188),
    "kit/journal.py": (88, 44, 147),
    "kit/options.py": (44, 66, 123),
    "kit/rig.py": (66, 66, 95),
    "kit/post.py": (66, -22, 69),
    "kit/archive.py": (88, -22, 52),
    "kit/props/__init__.py": (88, -44, 4),
    "kit/__init__.py": (88, -66, 2),
    "tests/test_pipeline.py": (-44, -22, 266),
    "tests/test_site.py": (-66, -22, 231),
    "tests/test_distribution.py": (-88, -22, 227),
    "tests/test_review.py": (-66, -44, 187),
    "tests/test_blender.py": (-44, -44, 177),
    "tests/test_gallery.py": (-88, -44, 170),
    "tests/test_lessons.py": (-22, -44, 161),
    "tests/test_options.py": (-44, -66, 140),
    "tests/test_install.py": (-66, -66, 133),
    "tests/test_archive.py": (-88, -66, 132),
    "tests/test_reshoots.py": (-22, -66, 97),
    "run.py": (0, -22, 267),
    "page.py": (-22, -22, 245),
    "install.py": (22, -22, 242),
    "review.py": (0, -44, 57),
    "tools/rf_views.py": (22, -44, 84),
    "tools/press.py": (66, -44, 59),
}
CAMS["roof"] = {
    "loc": (0.073, -0.093, 0.100),
    "target": (0.044, -0.022, 0.079),
    "lens": 61,
    "fstop": 88,
    "focus": (0.044, -0.026, 0.083),
}
CAMS["platform"] = {
    "loc": (0.079, -0.209, 0.055),
    "target": (0.029, -0.079, 0.039),
    "lens": 66,
    "fstop": 56,
}
REVIEW_REGIONS = {
    "hero": {
        "天际线": (0.17, 0.034, 0.74, 0.46),
        "相机屋顶与街道": (0.44, 0.32, 0.83, 0.72),
        "引脚与站台": (0.08, 0.58, 0.835, 0.965),
    }
}


def mm(v):
    return np.array(v) * M


def shell(n, p, sz, m, r=0.25):
    return put(rbox(n, mm(sz), m, r * M, 4), mm(p))


def build():
    bpy.context.scene["revision"] = REVISION
    dark = mat.plain("Graphite", (0.011, 0.019, 0.032), 0.43, Metallic=0.48)
    steel = mat.metal("Titanium", (0.24, 0.37, 0.46), 0.27, dirt=0.2)
    glass = mat.plain("Low-e", (0.015, 0.054, 0.085), 0.18, Metallic=0.7)
    gold = mat.metal("Copper", (0.87, 0.45, 0.215), 0.225, dirt=0.16)
    shell("Board", (0, 0, -3), (1800, 1800, 6), dark)
    shell("Chip", (0, 0, 10.5), (220, 175, 15), dark, 3.25)
    shell("Edge", (0, 0, 18), (215, 170, 1), gold, 0.38)
    shell("Roads", (0, 0, 19), (212, 167, 1.5), glass, 0.54)
    from collections import defaultdict

    # Small facade elements are batched by building to keep individual towers editable.
    def glow(n, c, s):
        m, t, o = mat.new(n)
        sh = t("Emission", {"Color": (*c, 1), "Strength": s})
        t.l.new(sh.outputs[0], o.inputs[0])
        return m

    amber = glow("Sodium", (1, 0.34, 0.065), 5)
    jade = glow("Jade", (0.025, 0.95, 0.62), 4)
    ice = glow("Ice", (0.16, 0.69, 1), 5)
    milk = glow("Offices", (1, 0.82, 0.51), 3.4)
    scarlet = glow("Beacon", (1, 0.035, 0.012), 9)
    rose = glow("Rose", (1, 0.042, 0.19), 5)
    cobalt = glow("Cobalt", (0.036, 0.23, 1), 4)
    fluo = glow("Fluorescent", (0.36, 0.76, 1), 2.3)
    tungsten = glow("Tungsten", (1, 0.39, 0.082), 1.4)
    dim = glow("Night", (0.06, 0.22, 0.34), 0.49)
    shade = mat.plain("Blind", (0.006, 0.012, 0.025), 0.23, Metallic=0.71)
    alu = mat.metal("Anodized", (0.065, 0.102, 0.166), 0.29, dirt=0.19)

    bins = defaultdict(list)

    def cube(x, y, z, a, b, c, m, angle=0):
        bins[m].append((x, y, z, a, b, c, angle))

    def flush(name, parent=None):
        vs = []
        faces = []
        ids = []
        count = 0
        unit = (
            np.array(
                [
                    [-1, -1, -1],
                    [1, -1, -1],
                    [1, 1, -1],
                    [-1, 1, -1],
                    [-1, -1, 1],
                    [1, -1, 1],
                    [1, 1, 1],
                    [-1, 1, 1],
                ]
            )
            * 0.5
        )
        quad = np.array(
            [
                [0, 3, 2, 1],
                [4, 5, 6, 7],
                [0, 1, 5, 4],
                [1, 2, 6, 5],
                [2, 3, 7, 6],
                [3, 0, 4, 7],
            ]
        )
        for idx, (m, rows) in enumerate(bins.items()):
            d = np.array(rows)
            num = len(rows)
            v = d[:, None, 3:6] * unit
            u, w = v[:, :, 0].copy(), v[:, :, 1].copy()
            co = np.cos(d[:, 6:7])
            si = np.sin(d[:, 6:7])
            v[:, :, 0] = u * co - w * si
            v[:, :, 1] = u * si + w * co
            vs.append((d[:, None, :3] + v).reshape(-1, 3))
            faces.append(
                (quad + 8 * np.arange(count, count + num)[:, None, None]).reshape(-1, 4)
            )
            ids.extend([idx] * (6 * num))
            count += num
        o = mesh(
            "_" + name, mm(np.concatenate(vs)), np.concatenate(faces), smooth=False
        )
        for m in bins:
            o.data.materials.append(m)
        o.data.polygons.foreach_set("material_index", np.array(ids, dtype=np.int32))
        if parent:
            o.parent = parent
            o.matrix_parent_inverse = parent.matrix_world.inverted()
        bins.clear()
        return o

    def lettering(s, pos, size, m, rot=(90, 0, 0)):
        o = put(text(s, size * M, m, 0.000013), mm(pos), rot)
        o.data.space_character = 1.09
        return o

    palette = {
        "scenes": (ice, cobalt, fluo),
        "kit": (jade, ice, jade),
        "tools": (rose, rose, rose),
        "tests": (amber, tungsten, milk),
        "examples": (rose, amber, rose),
        "root": (milk, milk, amber),
    }

    def drum(n, x, y, z, r, h, m):
        return put(
            lathe(
                n,
                [mm(q) for q in [(0.001, 0), (r, 0, 0.058), (r, h, 0.058), (0.001, h)]],
                m,
                seg=56,
            ),
            mm((x, y, z)),
        )

    def wire(n, points, r, m):
        return tube(n, mm(points), r * M, m, 9)

    def tower_group(start, tower):
        for obj in list(bpy.context.scene.objects)[start:]:
            if obj != tower and obj.parent is None:
                obj.parent = tower
                obj.matrix_parent_inverse = tower.matrix_world.inverted()

    for p, (x, y, n) in LOTS.items():
        k = p.split("/")[0] if "/" in p else "root"
        start = len(bpy.context.scene.objects)
        rng = random.Random(p)
        is_rf = p == "scenes/rf.py"
        round_tower = p in {
            "examples/castle/castle.py",
            "scenes/lemons.py",
            "scenes/alpine.py",
            "kit/geo.py",
            "tests/test_site.py",
            "kit/props/coffee.py",
        }

        floors = max(1, math.ceil(n / 23))
        h = floors * 2.5
        neon = rng.choice(palette[k])
        typ = rng.randrange(4)
        a = rng.choice([12, 14, 15, 16, 17])
        b = rng.choice([13, 14, 15.5, 17])
        # Shift some towers off centre. Setbacks shape the taller silhouettes.
        if is_rf:
            a, b, typ, neon = 16, 15, 1, amber
        if p == "scenes/camera.py":
            a, b, typ, neon = 17, 17, 3, ice
        if p == "examples/castle/castle.py":
            neon = amber
        if p == "scenes/courtyard.py":
            neon = milk
        if p == "scenes/rain.py":
            neon = ice
        tower = shell(p, (x, y, 21.36), (19, 19, 3.22), alu, 0.43)
        tower["path"] = p
        tower["physical_lines"] = n
        tower["floors"] = floors
        tower["district"] = k
        bpy.context.view_layer.update()
        cube(x, y, 22.8, 18.1, 18.1, 0.54, steel)
        frame = gold if typ == 1 else steel if typ == 2 else alu
        tint = rng.choice([fluo, tungsten, milk, dim, neon])
        pane = rng.choice([0.29, 0.43, 0.65])
        if p == "scenes/camera.py":
            tint = fluo
            pane = 0.48
        if p == "scenes/rain.py":
            tint = dim
            pane = 0.27
        split = math.floor(floors * rng.uniform(0.56, 0.85))
        if round_tower:
            sides = 14
            r0 = rng.uniform(7.1, 8.9)
            for j in range(floors):
                z = 23.2 + 2.5 * j
                r = r0 * (1 - 0.16 * (j >= split and floors > 14))
                delta = pi * 2 / sides
                for side in range(sides):
                    ang = delta * side
                    co, si = cos(ang), sin(ang)
                    w = 2 * r * math.tan(delta / 2)

                    def panel(
                        u,
                        d,
                        h,
                        sz,
                        th,
                        height,
                        finish,
                        *,
                        x=x,
                        y=y,
                        z=z,
                        co=co,
                        si=si,
                        r=r,
                        ang=ang,
                    ):
                        cube(
                            x + co * (r + d) - si * u,
                            y + si * (r + d) + co * u,
                            z + h,
                            th,
                            sz,
                            height,
                            finish,
                            ang,
                        )

                    panel(0, -0.36, 1.16, w, 0.8, 2.54, glass)
                    panel(0, 0.023, 0, w + 0.06, 0.38, 0.26, frame)
                    panel(
                        -w * 0.49,
                        0.05,
                        1.19,
                        0.175,
                        0.35,
                        2.55,
                        steel if typ % 2 else gold,
                    )
                    if j % 10 == 0 or j == floors - 1:
                        panel(0, 0.068, 1.3, w - 0.26, 0.2, 0.54, neon)
                    else:
                        for dr in (-1, 1):
                            panel(
                                dr * w * 0.235,
                                0.057,
                                1.19,
                                w * 0.36,
                                0.16,
                                1.56,
                                rng.choice([tint, fluo, tungsten, dim])
                                if rng.random() < 0.45
                                else shade,
                            )
                if (j == split or j == 0) and floors > 14:
                    drum("Concourse", x, y, z - 0.28, r0 * 1.06, 0.56, frame)
            z = 23.2 + h
            drum("Roof", x, y, z - 0.08, r * 1.07, 0.54, steel)
            for level in range(4 if floors >= 19 else 2):
                radius = r * (1 - 0.21 * level)
                drum("Crown", x, y, z + 0.31 + level * 1.48, radius, 1.48, alu)
                drum(
                    "Crown strip",
                    x,
                    y,
                    z + 1.44 + level * 1.48,
                    radius + 0.06,
                    0.29,
                    neon,
                )
            if floors > 17:
                drum("Finial", x, y, z + 6, 0.63, 5, steel)
                drum("Beacon", x, y, z + 10.98, 0.42, 0.74, scarlet)
            flush("Facade " + p, tower)
            tower_group(start, tower)
            continue
        for j in range(floors):
            z = 23.2 + j * 2.5
            if j == split and floors > 14 and typ != 3 and not is_rf:
                a -= 3.2
                b -= 2.6
                cube(x, y, z, a + 4.1, b + 3.6, 0.55, frame)
            cube(x, y, z + 1.18, a, b, 2.56, glass if typ % 2 else shade)
            cube(x, y, z, a + 0.45, b + 0.45, 0.3 if typ != 2 else 0.61, frame)
            band = j == floors - 1 or j == 0 or (j % 9 == 3 and typ == 0)
            for row in (0, 1, 2, 3):
                width, depth = (a, b) if row % 2 == 0 else (b, a)

                def facade(
                    u, d, up, w, t, ht, ma, *, depth=depth, row=row, x=x, y=y, z=z
                ):
                    v = depth / 2 + d
                    sg = 1 if row < 2 else -1
                    if row % 2 == 0:
                        cube(x + u, y - sg * v, z + up, w, t, ht, ma)
                    else:
                        cube(x + sg * v, y + u, z + up, t, w, ht, ma)

                num = max(2, int((width - 1) / (1.81 if typ in [1, 2] else 2.68)))
                gap = (width - 1) / num
                if band:
                    facade(
                        0,
                        0.08,
                        1.15,
                        width - 0.4,
                        0.19,
                        0.62,
                        neon if row in [0, 1] else dim,
                    )
                else:
                    lit = rng.random() < pane
                    for jj in range(num):
                        on = rng.random() < (0.84 if lit else 0.19)
                        m = (
                            (
                                tint
                                if rng.random() < 0.7
                                else rng.choice([tungsten, fluo, dim])
                            )
                            if on
                            else (dim if rng.random() < 0.18 else shade)
                        )
                        facade(
                            (jj - (num - 1) / 2) * gap,
                            0.06,
                            1.22,
                            gap * (0.69 if typ == 1 else 0.84),
                            0.16,
                            1.24 if typ != 3 else 1.72,
                            m,
                        )
                for s in [-1, 1]:
                    facade(s * (width / 2 - 0.32), 0.16, 1.26, 0.59, 0.55, 2.51, frame)
                if typ in (1, 3):
                    facade(
                        -width / 2 + 0.42,
                        0.42,
                        1.26,
                        0.32,
                        0.12,
                        2.51,
                        neon if typ == 3 else gold,
                    )
        z = 23.2 + h
        cube(x, y, z, a + 0.7, b + 0.7, 0.66, steel)
        cube(x, y, z + 0.36, a - 0.9, b - 0.9, 0.52, dark)
        if is_rf:
            roof_camera(
                x,
                y,
                z,
                dark,
                steel,
                alu,
                gold,
                ice,
                amber,
                fluo,
                milk,
                glass,
                drum,
                shell,
                lettering,
                cube,
            )
            flush("Facade " + p, tower)
            tower_group(start, tower)
            continue
        if p in ("run.py", "tests/test_gallery.py", "kit/props/book.py"):
            drum("Pad", x, y, z + 0.58, 5.36, 0.41, steel)
            drum("Pad field", x, y, z + 0.99, 4.97, 0.06, shade)
            for t in np.linspace(0, 2 * pi, 40, endpoint=False):
                cube(
                    x + 4.46 * cos(t),
                    y + 4.46 * sin(t),
                    z + 1.109,
                    0.183,
                    0.59,
                    0.11,
                    neon,
                    t,
                )
            lettering("H", (x, y, z + 1.091), 6.9, milk, (0, 0, 0))
        elif floors < 12:
            for side in [-1, 1]:
                cube(x, y + side * (b / 2 - 0.55), z + 0.87, a - 0.34, 0.28, 0.7, frame)
                cube(x + side * (a / 2 - 0.49), y, z + 0.87, 0.29, b - 0.71, 0.7, frame)
            if typ % 2:
                for ix in range(5):
                    for iy in range(3):
                        cube(
                            x + (ix - 2) * 1.83,
                            y + (iy + 0.01) * 1.42,
                            z + 0.88,
                            1.75,
                            1.33,
                            0.52,
                            glass,
                        )
                        cube(
                            x + (ix - 2) * 1.83,
                            y + (iy + 0.01) * 1.42,
                            z + 1.154,
                            0.061,
                            1.29,
                            0.052,
                            steel,
                        )
            else:
                cube(x - 1, y + 2.51, z + 1.67, 6.5, 3.71, 2.56, frame)
                cube(x - 1, y + 2.51, z + 3.06, 6.68, 3.86, 0.27, steel)
        for i in range(
            0
            if p in ("run.py", "tests/test_gallery.py", "kit/props/book.py")
            else (1 + len(p) % 3)
        ):
            cube(x - a * 0.24 + i * 2.45, y - b * 0.24, z + 1.21, 2, 3, 1.46, alu)
            for t in range(4):
                cube(
                    x - a * 0.24 + i * 2.45,
                    y - b * 0.24 + t * 0.56 - 0.84,
                    z + 1.98,
                    1.62,
                    0.19,
                    0.13,
                    steel,
                )
        if floors >= 12 and p != "run.py":
            cube(x, y + 1.1, z + 1.5, a * 0.67, b * 0.51, 3, frame)
            cube(x, y + 1.1, z + 3.05, a * 0.69, b * 0.53, 0.31, neon)
            cube(x, y + 1.1, z + 3.93, a * 0.52, b * 0.42, 1.56, alu)
            for q in range(1 + (len(p) % 3)):
                t = rng.uniform(3.5, 10) + (9 if floors >= 43 else 0)
                tx = x + q * 1.75 - 1.2
                cube(tx, y + 1, z + 4 + t * 0.5, 0.36, 0.36, t, steel)
                cube(tx, y + 1, z + 4 + t, 0.65, 0.65, 0.72, scarlet)
        if p in ("scenes/camera.py", "scenes/courtyard.py", "scenes/fireworks.py"):
            # Architectural crowns composed of illuminated ribs.
            for side in [-1, 1]:
                for t in range(7):
                    length = (7 - abs(3 - t) * 1.6) * (
                        1.7 if p == "scenes/camera.py" else 0.83
                    )
                    xx = x + (t - 3) * a * 0.14
                    cube(
                        xx,
                        y + side * (b * 0.5 - 0.64),
                        z + length / 2,
                        0.64,
                        0.68,
                        length,
                        frame,
                    )
                    cube(
                        xx,
                        y + side * (b * 0.5 - 0.25),
                        z + length / 2,
                        0.28,
                        0.16,
                        length,
                        neon,
                    )
        if p in (
            "run.py",
            "kit/mat.py",
            "kit/lint.py",
            "scenes/rain.py",
            "scenes/courtyard.py",
            "tests/test_install.py",
            "kit/props/book.py",
        ):
            cube(x, y - b / 2 - 0.48, z - 2.91, a - 0.36, 1.23, 4.48, dark)
            key = Path(p).stem.upper().replace("TEST_", "")
            lettering(
                key,
                (x, y - b / 2 - 1.145, z - 2.95),
                min(3.54, a * 1.24 / len(key)),
                neon,
            )
        flush("Facade " + p, tower)
        tower_group(start, tower)
    rng = random.Random(310)
    rig.room(s=0.17)
    # Inlaid sign, status lights and the traces of the carrier board.
    shell("Plaque", (0, -87.56, 10.65), (105, 0.95, 11.4), shade, 0.43)
    lettering("clay-to-frame", (0, -88.08, 10.8), 10, fluo)
    for i in range(5):
        cube(41 + i * 1.75, -88.11, 10.6, 0.74, 0.15, 4.7, amber if i < 3 else dim)
    for i in range(3):
        cube(-42 + i * 2.4, -88.11, 10.6, 1.58, 0.15, 1.58, jade)
    for i in range(-4, 4):
        a = 22 * i + 11
        cube(a, 0, 19.82, 0.23, 151, 0.11, amber if i in [-2, 1] else gold)
    for j in range(-3, 3):
        b = 22 * j + 11
        cube(0, b, 19.82, 198, 0.24, 0.11, ice if j in [-2, 1] else gold)
    for i in range(-4, 5):
        for j in range(-3, 4):
            for s in [-1, 1]:
                cube(22 * i + 9.3 * s, 22 * j - 9.2, 19.979, 0.41, 0.41, 0.46, steel)
                cube(
                    22 * i + 9.3 * s,
                    22 * j - 9.2,
                    20.5,
                    0.82,
                    0.8,
                    0.7,
                    amber if i < 0 else ice,
                )
    # Elevated railway on the edge of the die. The four corners are actual arcs.
    ivory = mat.plain("Train enamel", (0.72, 0.73, 0.655), 0.22, Metallic=0.27)
    lacquer = mat.plain("Vermilion", (0.73, 0.03, 0.012), 0.27, Metallic=0.36)
    for j in (-1, 1):
        for u in range(-9, 10):
            for orientation in (0, 1):
                if orientation and abs(u) > 7:
                    continue
                xx, yy = (u * 10, 80 * j) if not orientation else (102 * j, 10 * u)
                cube(xx, yy, 22, 0.79, 0.82, 4.5, steel)
                cube(xx, yy, 23.91, 1.36, 1.42, 0.38, gold)
        cube(0, j * 80, 24.5, 188, 2.65, 0.92, alu)
        cube(102 * j, 0, 24.5, 2.65, 144, 0.92, alu)
        for i in (-1, 1):
            cube(0, 80 * j + i * 0.76, 25.1, 188, 0.24, 0.39, steel)
            cube(102 * j + i * 0.76, 0, 25.1, 0.24, 144, 0.39, steel)
            for corner in range(20):
                theta = (corner + 0.5) * pi / 40
                angle = math.atan2(i * cos(theta), -j * sin(theta))
                for radius, height, thick, finish in [
                    (8, 24.5, 2.65, alu),
                    (7.24, 25.12, 0.24, steel),
                    (8.76, 25.12, 0.24, steel),
                ]:
                    cube(
                        j * (94 + radius * cos(theta)),
                        i * (72 + radius * sin(theta)),
                        height,
                        (radius + thick / 2) * pi / 40 + 0.017,
                        thick,
                        0.92 if radius == 8 else 0.39,
                        finish,
                        angle,
                    )
        for u in range(-46, 47):
            cube(2 * u, 80 * j, 24.95, 0.41, 2.24, 0.24, gold if u % 4 == 0 else shade)
            if u % 4 == 0:
                cube(2 * u, 81.35 * j, 24.46, 1.6, 0.12, 0.32, tungsten)
            if abs(u) < 36:
                cube(102 * j, 2 * u, 24.95, 2.24, 0.41, 0.24, shade)
                if u % 4 == 0:
                    cube(103.35 * j, 2 * u, 24.44, 0.12, 1.6, 0.32, ice)
    # Local stop and steel pavilion. The sign is legible from the platform camera.
    shell("Platform", (29, -75.43, 24.62), (61, 4.88, 1.55), steel, 0.29)
    for i in range(-2, 3):
        for dy in [-1, 1]:
            cube(29 + i * 14.8, -75.43 + dy * 1.6, 21.85, 1.08, 1.18, 4.28, alu)
        cube(29 + i * 14.8, -74.2, 28.11, 0.43, 0.46, 6.21, gold)
        cube(29 + i * 14.8, -75.43, 31.17, 0.52, 5.22, 0.35, alu)
    for i in range(66):
        cube(29 - 29.25 + i * 0.9, -77.56, 25.43, 0.72, 0.26, 0.077, amber)
    for i in range(20):
        cube(29 - 28.5 + i * 3, -75.43, 31.55, 2.83, 5.46, 0.49, glass)
        cube(29 - 28.5 + i * 3, -77.96, 31.2, 2.8, 0.29, 0.22, milk)
    shell("Station", (29, -78.19, 31.28), (21, 0.55, 2.84), dark, 0.14)
    lettering("MAIN  /  01", (29, -78.53, 31.25), 2.29, milk)
    for j in range(4):
        xx = 6.5 + j * 15.32
        shell("City line / car", (xx, -80, 27.45), (14.92, 3.48, 3.89), ivory, 0.68)
        shell("Window gasket", (xx, -80, 27.82), (14.97, 3.55, 1.68), shade, 0.51)
        shell("Livery", (xx, -80, 26.62), (14.83, 3.59, 0.46), lacquer, 0.21)
        for direction in [-1, 1]:
            for u in range(-4, 5):
                m = (fluo if (u + j) % 5 == 0 else milk) if u not in [-3, 3] else dim
                cube(xx + u * 1.46, -80 + direction * 1.78, 27.9, 1.19, 0.064, 1.04, m)
                if abs(u) == 3:
                    cube(
                        xx + u * 1.46,
                        -80 + direction * 1.836,
                        27.21,
                        1.36,
                        0.078,
                        2.94,
                        steel,
                    )
                    cube(
                        xx + u * 1.46,
                        -80 + direction * 1.89,
                        27.86,
                        1.07,
                        0.05,
                        1.16,
                        dim,
                    )
                    cube(
                        xx + u * 1.46,
                        -80 + direction * 1.925,
                        27.23,
                        0.08,
                        0.03,
                        2.98,
                        dark,
                    )
            cube(xx + direction * 4, -80, 25.5, 2.5, 2.2, 0.47, shade)
            cube(xx + direction * 3.4, -80, 29.48, 2.74, 1.88, 0.33, alu)
            for slit in range(8):
                cube(
                    xx + direction * 3.4 + slit * 0.29 - 1,
                    -80,
                    29.68,
                    0.13,
                    1.62,
                    0.14,
                    steel,
                )
        if j != 0:
            cube(xx - 7.66, -80, 27.29, 0.77, 2.33, 2.91, dark)
        if j in [0, 3]:
            for side in (-1, 1):
                cube(
                    xx + (-7.47 if j == 0 else 7.47),
                    -80 + side * 1.04,
                    26.65,
                    0.175,
                    0.56,
                    0.39,
                    scarlet if not j else milk,
                )
        for d in (-1, 1):
            cube(xx + d * 2, -81.80, 26.009, 1.87, 0.029, 0.43, steel)
            for side in [-1, 1]:
                cube(
                    xx + d * 4.38 + side * 0.49, -81.925, 26.76, 0.08, 0.065, 0.38, gold
                )
        if j == 3:
            shell("Cab", (xx + 7.35, -80, 27.39), (0.69, 3.16, 3.23), lacquer, 0.31)
            shell("Windshield", (xx + 7.69, -80, 27.89), (0.29, 2.9, 1.5), shade, 0.14)
            for side in [-1, 1]:
                cube(xx + 7.72, -80 + side * 1.04, 26.58, 0.175, 0.5, 0.28, milk)
    # Street markings, traffic lights, and a plaza behind the station.
    rr = random.Random(521)
    for i in range(-4, 4):
        x = i * 22 + 11
        for j in range(-17, 18):
            if j % 11 not in (3, 4, 5, 6):
                cube(x + 0.71, j * 4, 19.865, 0.21, 1.8, 0.075, steel)
            if j % 11 in (4, 7):
                for u in range(4):
                    cube(x, j * 4 + u * 0.38, 19.936, 2.78, 0.24, 0.03, steel)
        for k in range(5):
            y = rr.choice([-62, -42, -23, 0, 20, 44, 66]) + rr.uniform(-2.9, 2.9)
            v = rr.choice([-1, 1])
            q = x + 0.75 * v
            cube(q, y, 20.26, 1.02, 2.23, 0.83, rr.choice([gold, steel, ivory, alu]))
            cube(q, y, 20.81, 0.93, 1.11, 0.35, glass)
            for l in [-0.28, 0.28]:
                cube(q + l, y + v * 1.08, 20.25, 0.21, 0.18, 0.21, milk)
                cube(q + l, y - v * 1.08, 20.25, 0.21, 0.18, 0.21, rose)
    flush("Skytrain")
    # Connect the platform to its access hub.
    for j in range(16):
        cube(60 - j * 0.64, -71.9, 20 + j * 0.338, 0.675, 1.56, 0.51, steel)
    for y in [-72.64, -71.16]:
        wire("Stair handrail", [(60, y, 21.26), (50.4, y, 26.33)], 0.078, steel)
    flush("Stairs")
    # Silk-screened die rim and etched pin numbers.
    for side in [-1, 1]:
        for q in range(14):
            cube(
                (62 + q * 2.6) * side,
                -87.52,
                14.85,
                0.25 if q % 4 else 0.61,
                0.09,
                1.35,
                steel,
            )
        lettering(
            "CTF  01" if side > 0 else "REV  A", (side * 76, -87.595, 8.48), 3, steel
        )
    for axis in (0, 1):

        def chip(x, y, z, dx, dy, dz, m, *, axis=axis):
            if axis:
                cube(y, x, z, dy, dx, dz, m)
            else:
                cube(x, y, z, dx, dy, dz, m)

        end = 110 if axis else 87.5
        for sign in [-1, 1]:
            for ix in range(-19 if axis else -24, 20 if axis else 25):
                x = ix * 4.23
                m = rng.choice([gold, gold, gold, steel])
                high = 6 if not axis and sign == -1 and abs(ix) < 13 else 11
                chip(x, sign * (end + 2.7), high, 2.47, 7.3, 1.1, m)
                chip(x, sign * (end + 5.85), high / 2 + 1, 2.43, 1.22, high - 1, m)
                chip(x, sign * (end + 9.45), 1.05, 2.5, 8, 1.96, m)
                chip(x, sign * (end + 10.55), 0.39, 3.8, 9, 0.73, steel)
                L = rng.uniform(40, 310)
                neon = (
                    rng.choice([ice, amber, rose, jade, cobalt])
                    if ix % 5 == 0
                    else rng.choice([gold, alu, alu])
                )
                chip(x, sign * (end + 12 + L / 2), 0.13, 0.42, L, 0.21, neon)
                chip(x, sign * (end + L + 12), 0.42, 1.6, 2.1, 0.77, gold)
                if ix % 4 == 1:
                    chip(x, sign * (end + 17.25), 1.16, 1.75, 3.6, 1.8, neon)
    # Via stitching and polarized bypass capacitors.
    for side in (-1, 1):
        for i in range(5):
            x = (69 + 10 * i) * side
            y = -119 - (i % 2) * 8
            cube(x, y, 0.41, 6, 4.23, 0.8, steel)
            cube(x, y, 1.74, 3.8, 3.73, 2.64, gold)
            for j in [-1, 1]:
                cube(x + j * 2.31, y, 1.65, 0.87, 3.81, 2.56, steel)
            lettering(
                "C" + str((13 if side < 0 else 18) + i),
                (x, y - 5, 0.34),
                2.63,
                ivory,
                (0, 0, 0),
            )
        for j in range(3):
            x = (116 + 9 * j) * side
            y = -91 + 6 * j
            drum("Bypass", x, y, 0.05, 4.4, 1.42, steel)
            drum("Bypass", x, y, 1.47, 3.92, 8.25, alu)
            drum("Cap", x, y, 9.72, 3.66, 0.5, steel)
            cube(x, y, 10.24, 4.7, 0.22, 0.04, shade)
            cube(x, y, 10.24, 0.22, 4.7, 0.04, shade)
    for i in range(14):
        for side in (-1, 1):
            x = side * 4.23 * (i + 1)
            y = -115 - 4 * (i % 4)
            drum("Via", x, y, 0.275, 1.02, 0.17, gold)
            drum("Bore", x, y, 0.445, 0.576, 0.025, dark)
    for i in range(600):
        x = rng.uniform(-540, 540)
        y = rng.uniform(-280, 600)
        if (abs(x) < 153 and abs(y) < 126) or (y < -90 and abs(x) < 210):
            continue
        q = rng.choice([4, 6, 12, 22, 29])
        x = math.floor(x / 12) * 12
        y = math.floor(y / 12) * 12
        ht = rng.uniform(2, 10) if y < 100 else rng.uniform(6, 48)
        cube(x, y, ht * 0.5, q, q * 0.72, ht, dark)
        for j in range(-3, 4):
            cube(x + q * 0.13 * j, y, ht + 0.3, q * 0.063, q * 0.65, 0.69, alu)
        if rng.random() < 0.48:
            cube(
                x,
                y - q * 0.365,
                ht * 0.59,
                q * 0.48,
                0.4,
                0.82,
                rng.choice([dim, tungsten, dim, dim, dim]),
            )
    flush("PCB")

    # Stable, individually editable, file-based collections.
    def move(o, col):
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)

    root = bpy.context.scene.collection
    groups = {}
    for t in list(bpy.context.scene.objects):
        if "path" not in t:
            continue
        key = t["district"]
        if key not in groups:
            groups[key] = bpy.data.collections.new("District • " + key)
            root.children.link(groups[key])
        col = bpy.data.collections.new(t["path"])
        groups[key].children.link(col)
        for child in [t, *t.children_recursive]:
            move(child, col)
    support = bpy.data.collections.new("Carrier board & transit")
    root.children.link(support)
    for o in list(root.objects):
        move(o, support)
    rig.area((-0.24, 0.11, 0.24), (0, 0, 0.06), (0.22, 0.15), 1.85, (0.42, 0.72, 1))
    rig.area((0.38, 0.15, 0.18), (0, 0, 0.03), (0.2, 0.16), 3.5, (1, 0.45, 0.19))
    rig.area((0.04, -0.32, 0.32), (0, 0, 0.035), (0.27, 0.19), 2.8, (0.51, 0.74, 1))


def roof_camera(
    x,
    y,
    z,
    dark,
    steel,
    alu,
    gold,
    ice,
    amber,
    fluo,
    milk,
    glass,
    drum,
    shell,
    lettering,
    cube,
):
    # This is the actual geometry generator used in the project's RF-35 shoot.
    from scenes import rf

    shell("Studio sign", (x, y - 8.1, z - 2.7), (17.1, 1.1, 5.36), dark, 0.23)
    lettering("rf.py", (x, y - 8.685, z - 2.55), 4.32, milk)
    for dx in [-1, 1]:
        for dy in [-1, 1]:
            cube(x + dx * 6.5, y + dy * 4.4, z + 1.17, 0.94, 0.94, 1.78, steel)
        for j in range(2):
            cube(x + dx * (5.35 + j * 0.85), y - 8.69, z - 2.61, 0.39, 0.16, 2.21, ice)
    shell("Sky studio", (x, y, z + 2.11), (18.9, 13.8, 0.93), gold, 0.24)
    shell("Sky studio rim", (x, y, z + 2.54), (18.54, 13.58, 0.17), ice, 0.079)
    shell("Velvet", (x, y, z + 2.82), (18.4, 13.54, 0.51), dark, 0.16)
    rigroot = put(
        link(bpy.data.objects.new("RF-35 / exhibit", None)),
        mm((x, y + 1.53, z + 3.075)),
        (0, 0, 1),
        0.121,
    )
    rigroot.empty_display_size = 0.025
    case, tree, out = mat.new("Brushed alloy")
    satin = tree.noise(tree.scale(tree.obj(), (40, 4200, 3700)), 1, 3, 0.45)
    mat.fin(
        tree,
        out,
        tree.mix(satin, (0.54, 0.505, 0.435), (0.80, 0.777, 0.735)),
        tree.rng(satin, 0.2, 0.8, 0.218, 0.31),
        Metallic=0.92,
    )
    skin = mat.leather("RF cover", (0.012, 0.011, 0.013))
    lens = mat.glass("RF optics", (0.88, 0.96, 1), 1.54, 0.02)
    before = set(bpy.context.scene.objects)
    rf.housing(case, case, gold, skin, dark, lens)
    rf.controls(case, case, gold, dark)
    for i in range(23):
        rf.block("Meter", (-17 + i * 0.63, -19.83, 68), (0.43, 0.65, 6.62), steel, 0.13)
    for dx in (-54, 55):
        for ht in (2.1, 63):
            rf.block(
                "Screw slot",
                (dx, -18.259, ht),
                (1.96, 0.086, 0.31),
                dark,
                0.03,
                (0, 22, 0),
            )
    rf.block("Badge", (-47, -17.83, 52.9), (25, 0.55, 8.1), dark, 0.22)
    lettering("RF-35", (-47, -18.19, 52.85), 6.12, milk)
    for u in range(0, 180, 6):
        t = math.radians(u)
        rf.block(
            "Focal scale",
            (3.5 + 23.69 * cos(t), -28.47, 34.25 + 23.69 * sin(t)),
            (0.19, 1.7 if u % 24 == 0 else 0.69, 0.13),
            case,
            0.034,
            (0, -u, 0),
        )
    rf.lens(alu, case, dark, lens)
    rf.annulus("Iris reflection", (3.5, -37, 34.25), 12.15, 10.94, 0.21, ice)
    rf.plug("Coating", (3.5, -35, 34.25), 11.95, 0.21, glass)
    for label, start, end in [("1:2   f=50mm", -62, 9), ("204817", 37, 94)]:
        for ch, deg in zip(label, np.linspace(start, end, len(label))):
            if ch != " ":
                a = math.radians(deg)
                put(
                    text(ch, 0.00162, fluo, 0.000013),
                    mm((3.5 + 16.66 * sin(a), -50.13, 34.25 + 16.66 * cos(a))),
                    (90, deg, 0),
                )
    for obj in set(bpy.context.scene.objects) - before:
        obj.parent = rigroot
    rig.area(
        mm((x - 11, y - 14, z + 18)),
        mm((x, y, z + 6)),
        (0.013, 0.012),
        0.008,
        (1, 0.83, 0.59),
    )
    rig.area(
        mm((x + 7, y + 9, z + 17)),
        mm((x, y, z + 5)),
        (0.012, 0.007),
        0.021,
        (0.38, 0.74, 1),
    )
