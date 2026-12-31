# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later
"""A sunlit riad with hand-plastered arches, a courtyard pool and cedar doors."""

import math
import numpy as np
from math import sin, cos, pi
from kit import geo as g, mat, rig

LESSON_TAGS = ("courtyard", "architecture", "paving", "vegetation")
CAMS = {
    "hero": dict(loc=(1.48, -10.96, 2.12), target=(0, 1.8, 1.68), lens=34, fstop=3.2)
}
# Keep the edges of the frame in the review, including the pool corner.
REVIEW_REGIONS = {
    "hero": {
        "Paving / joints and pool edge": (0.335, 0.605, 0.72, 0.94),
        "Olive tree / contact and shadow": (0.11, 0.35, 0.47, 0.808),
        "Aloes / leaf tips, pot and ground": (0.512, 0.515, 0.79, 0.87),
        "Foreground / foliage and flowers": (0, 0, 0.34, 0.35),
        "Steps / shadow and coping gaps": (0.72, 0.48, 1, 1),
    }
}
DEVELOP = dict(ev=-0.39, bloom=0.14, vig=0.152, grain=0.01)


def plaster(name, color):
    m, t, o = mat.new(name)
    pos = t.pos()
    n = t.noise(pos, 96, 4)
    # Pigment mottling and water marks collect near the foot of the wall.
    wet = t.rng(
        t.m("ADD", t.xyz(pos)[2], t.mul(0.24, t.noise(pos, 5, 6))),
        0.08,
        0.44,
        0.52,
        0,
    )
    aged = t.mix(wet, color, tuple(0.42 * v for v in color))
    mat.fin(
        t,
        o,
        t.tone(
            t.tone(t.tone(aged, 0.48, pos, 1.25), 0.31, pos, 8),
            0.33,
            pos,
            103,
        ),
        t.rng(n, 0.3, 0.7, 0.66, 0.86),
        t.bump(
            t.noise(pos, 480, 3),
            0.32,
            0.0008,
            t.bump(n, 0.55, 0.0049, t.bump(t.noise(pos, 3.4, 6), 0.48, 0.014)),
        ),
    )
    return m


def build():
    rng = np.random.default_rng(276)

    lime = plaster("chalk", (0.83, 0.695, 0.49))
    peach = plaster("terracotta", (0.68, 0.197, 0.084))
    sand = plaster("stone", (0.67, 0.48, 0.29))

    def box(pos, size, m=lime):
        return g.put(g.rbox("plaster", size, m, 0.022), pos)

    def arcade(x, y, z, m):
        # A single continuous profile avoids internal faces at the spring line.
        r = 1.14
        a = np.linspace(0, math.pi, 72)
        pts = [(-1.43, 0), (-1.43, 4.38), (1.43, 4.38), (1.43, 0)]
        pts.extend([(r, 0), *zip(r * np.cos(a), 2.12 + r * np.sin(a)), (-r, 0)])
        g.put(g.extrude("arch", pts, 0.55, m, 0.018), (x, y, z), (90, 0, 0))

    for i in range(-1, 1):
        arcade(i * 2.86, 2.42, 0, peach)
    # Bluestone floor and shaded passage behind the arcade.
    walnut = mat.wood(
        "oiled cedar", (0.04, 0.011, 0.003), (0.31, 0.091, 0.019), axis=2, s=3
    )
    iron = mat.metal("patinated iron", (0.048, 0.039, 0.029), 0.36, dirt=0.78, s=3)
    brass = mat.metal("brass", (0.66, 0.323, 0.097), 0.33, dirt=0.64, s=3)
    dark = mat.plain("door recess", (0.009, 0.005, 0.002), 0.91)
    ochre = plaster("apricot", (0.38, 0.112, 0.039))

    def trim(loc, size, m, r=0.005):
        return g.put(g.rbox("trim", size, m, r), loc)

    pots = [(-2.37, 0.94, 0.406), (1.791, 0.99, 0.337), (2.192, 0.696, 0.202)]
    # Sawn travertine. The cut face has elongated voids and iron-rich veins.
    stone, t, o = mat.new("honey travertine")
    p = t.obj()
    q = t.scale(p, (1.35, 5.45, 6.7), rot=(0.0, 0.12, 0.19))
    vein = t.noise(q, 3.42, 6, 0.67, 0.43)
    pore = t.noise(t.scale(p, (0.71, 1.25, 1.39)), 122, 3, 0.63)
    pits = t.mul(t.rng(pore, 0.58, 0.71), t.rng(vein, 0.41, 0.66))
    c = t.mix(t.rand(), (0.44, 0.334, 0.206), (0.742, 0.593, 0.405))
    c = t.mix(t.rng(vein, 0.23, 0.68, 0.57, 0), c, (0.289, 0.172, 0.071))
    c = t.mix(pits, c, (0.118, 0.066, 0.034))
    c = t.tone(c, 0.51, p, 7.5)
    edge = t.m("ADD", t.xyz(t.pos())[2], t.mul(0.105, t.noise(t.pos(), 13)))
    c = t.mix(t.rng(edge, -0.047, 0.063, 0.64, 0), c, (0.162, 0.115, 0.048))
    # Isolated damp patches near the pool darken the porous limestone.
    world = t.pos()
    x, y = t.xyz(world)[:2]
    shore = t.m(
        "MAXIMUM", t.m("ADD", y, 0.19), t.m("SUBTRACT", t.m("ABSOLUTE", x), 2.81)
    )
    waterline = t.m("ADD", shore, t.mul(0.49, t.noise(world, 3.61, 6, 0.69, 0.46)))
    damp = t.rng(waterline, 0.187, 0.353, 1, 0)
    c = t.mix(t.mul(0.45, damp), c, (0.152, 0.077, 0.047))
    # Old watering marks spread around porous clay feet. Break the rims
    # with the same grain that defines the travertine pores.
    for px, py, rim in pots:
        radius = rim * 0.55
        dist = t(
            "VectorMath", {0: world, 1: (px, py, 0)}, operation="DISTANCE"
        ).outputs["Value"]
        ring = t.m("ADD", dist, t.mul(0.071, vein))
        c = t.mix(
            t.rng(ring, radius + 0.024, radius + 0.094, 0.58, 0),
            c,
            (0.12, 0.069, 0.031),
        )
    # Darken the worn edges at grazing angles.
    uv = t.xyz(t("TexCoord").outputs["Generated"])
    edge = t.m("MINIMUM", *[t.m("MINIMUM", v, t.m("SUBTRACT", 1, v)) for v in uv[:2]])
    c = t.mix(
        t.mul(t.rng(edge, 0.001, 0.011, 0.39, 0), t.rng(t.nz(), 0.4, 0.76)),
        c,
        (0.176, 0.111, 0.066),
    )
    mat.fin(
        t,
        o,
        c,
        t.m("SUBTRACT", t.rng(vein, 0.29, 0.72, 0.51, 0.75), t.mul(0.329, damp)),
        t.bump(
            t.m("SUBTRACT", pore, t.mul(2, pits)),
            0.48,
            0.0021,
            t.bump(vein, 0.41, 0.0056),
        ),
    )
    grout = plaster("lime mortar", (0.302, 0.207, 0.143))
    mason = np.random.default_rng(526)

    def paving(x0, x1, y0, y1, top, rows, span, thickness=0.074):
        # Shallow filled joints stop the cavities reading as black lines.
        trim(
            ((x0 + x1) / 2, (y0 + y1) / 2, top - thickness / 2 - 0.0019),
            (x1 - x0 - 0.018, y1 - y0 - 0.018, thickness),
            grout,
            0.001,
        )
        dy = (y1 - y0) / rows
        for row in range(rows):
            x = x0
            while x < x1 - 0.001:
                length = span * mason.uniform(0.76, 1.31)
                if row % 2 and x == x0:
                    length *= 0.54
                if x1 - x - length < 0.26:
                    length = x1 - x
                gap = mason.uniform(0.0033, 0.0054)
                trim(
                    (
                        x + length / 2,
                        y0 + (row + 0.5) * dy,
                        top - thickness / 2 + mason.uniform(-0.001, 0.001),
                    ),
                    (length - gap, dy - 1.53 * gap, thickness),
                    stone,
                    mason.uniform(0.0019, 0.0038),
                )
                x += length

    paving(-5.4, 3.2, 0.49, 5.73, 0, 10, 0.793)
    box((-1.80, 5.47, 1.866), (7.42, 0.36, 3.732), ochre)
    box((-1.42, 3.84, 3.92), (6.31, 3.5, 0.28), ochre)
    for i in range(-7, 3):
        trim((i * 0.634, 3.8, 3.66), (0.18, 3.16, 0.264), walnut)
    for i in range(-6, 3):
        trim((i * 0.66, 1.81, 3.965), (0.173, 0.6, 0.20), walnut, 0.012)
    box((-1.015, 2.13, 4.429), (6.72, 0.79, 0.105), sand)
    box((-1.015, 2.15, 4.507), (6.61, 0.71, 0.065), peach)

    def door(x):
        # Offset the two leaves and bolt heads from the plaster reveal.
        trim((x, 5.246, 1.44), (1.97, 0.125, 2.89), dark)
        for j in range(14):
            u = x + (j - 6.5) * 0.122
            trim((u, 5.123, 1.36), (0.118, 0.14, 2.7), walnut)
            for z in [0.29, 0.48, 1.2, 1.74, 2.37, 2.56]:
                g.put(
                    g.lathe(
                        "stud",
                        [
                            (0.002, 0),
                            (0.016, 0),
                            (0.016, 0.007),
                            (0.009, 0.017),
                            (0.001, 0.017),
                        ],
                        brass,
                        seg=12,
                    ),
                    (u, 5.048, z),
                    (90, 0, 0),
                )
        for d in [-1, 1]:
            for dx in [0.886, 1.014]:
                trim((x + d * dx, 5.10, 1.44), (0.111, 0.29, 2.89), walnut)
            trim((x + d * 0.035, 5.034, 1.36), (0.06, 0.056, 2.7), walnut)
            for z in [0.19, 2.67]:
                trim((x + d * 0.441, 5.015, z), (0.74, 0.077, 0.095), walnut)
            u = x + d * 0.175
            trim((u, 4.992, 1.365), (0.127, 0.059, 0.185), iron)
            a = np.linspace(0, 2 * pi, 40)
            g.tube(
                "knocker",
                np.c_[u + 0.068 * np.cos(a), a * 0 + 4.95, 1.31 + 0.08 * np.sin(a)],
                0.012,
                brass,
            )
        for z in [2.743, 2.882]:
            trim((x, 5.08, z), (2.2, 0.32, 0.125), walnut)
        trim((x, 4.88, 0.046), (2.24, 0.57, 0.083), sand, 0.011)

    door(-0.62)
    door(-4.15)
    rig.area((-0.54, 2.68, 2.97), (-1.7, 5, 1.45), (3.51, 1.75), 81, (1, 0.713, 0.455))

    def lantern(x, y, z, chain):
        warm, t, o = mat.new("seed glass")
        mat.fin(
            t,
            o,
            t.mix(t.noise(t.pos(), 29), (0.48, 0.157, 0.041), (0.83, 0.53, 0.22)),
            t.rng(t.noise(t.pos(), 95), 0.29, 0.71, 0.22, 0.48),
            t.bump(t.noise(t.pos(), 84), 0.31, 0.002),
            Emission_Color=(1, 0.41, 0.091, 1),
            Emission_Strength=0.59,
        )
        g.put(
            g.lathe(
                "lamp",
                [(0.001, 0), (0.121, 0.092), (0.121, 0.41), (0.001, 0.535)],
                warm,
                seg=8,
            ),
            (x, y, z),
        )
        for h in [0.085, 0.11, 0.39, 0.42]:
            g.put(
                g.lathe(
                    "collar",
                    [
                        (0.001, h),
                        (0.133, h, 0.003),
                        (0.133, h + 0.022, 0.003),
                        (0.001, h + 0.022),
                    ],
                    iron,
                    seg=8,
                ),
                (x, y, z),
            )
        for a in np.arange(8) * pi / 4:
            g.tube(
                "cage",
                [
                    (x + r * cos(a), y + r * sin(a), z + h)
                    for r, h in [
                        (0, 0),
                        (0.124, 0.09),
                        (0.124, 0.42),
                        (0, 0.56),
                        (0, chain),
                    ]
                ],
                0.008,
                iron,
            )
        g.put(
            g.lathe(
                "finial",
                [(0.001, -0.08), (0.033, -0.024), (0.038, 0), (0.003, 0.025)],
                brass,
                seg=16,
            ),
            (x, y, z),
        )

    for x in [-3.04, -0.22]:
        lantern(x, 3.12, 2.42, 1.44)
    for x in [-4.29, -1.43, 1.43]:
        trim((x, 2.134, 0.111), (0.655, 0.645, 0.222), ochre, 0.013)
        trim((x, 2.134, 0.232), (0.64, 0.608, 0.046), sand)
        trim((x, 2.134, 2.112), (0.652, 0.635, 0.083), peach)
    box((-6.0, 2.8, 3.5), (3.1, 6.2, 7), lime)
    paving(-6.8, -2.95, -5.8, 2.18, 0.135, 14, 0.94, 0.224)
    paving(3.17, 6.57, -5.8, 1.93, 0, 14, 0.84, 0.183)
    # A narrow glazed insert sits behind the drip edge of each stone tread.
    mosaic, t, o = mat.new("cobalt glaze")
    n = t.noise(t.pos(), 58, 4)
    col = t.mix(t.rand(), (0.029, 0.099, 0.088), (0.113, 0.248, 0.217))
    mat.fin(
        t,
        o,
        t.tone(col, 0.45, t.pos(), 32),
        t.rng(n, 0.31, 0.68, 0.125, 0.329),
        t.bump(n, 0.26, 0.0019, t.bump(t.noise(t.obj(), 8, 4), 0.6, 0.009)),
    )
    for i in range(20):
        h = (i + 1) * 0.18
        box((4.15, -2.86 + i * 0.29, (h - 0.043) / 2), (1.95, 0.294, h - 0.043))
        for j in range(14):
            trim(
                (3.253 + j * 0.138, -3.012 + i * 0.29, h - 0.113),
                (0.135, mason.uniform(0.02, 0.026), 0.124),
                mosaic,
                0.004,
            )
        trim((4.15, -2.883 + i * 0.29, h - 0.0215), (1.956, 0.33, 0.047), stone, 0.004)
    for j in range(5):
        trim((5.11, -2.56 + 1.16 * j, 0.54 + 0.72 * j), (0.092, 0.296, 0.159), ochre)
        trim((5.064, -2.56 + 1.16 * j, 0.54 + 0.72 * j), (0.019, 0.225, 0.094), iron)
        for k in range(3):
            trim(
                (5.047, -2.56 + 1.16 * j, 0.51 + 0.72 * j + 0.029 * k),
                (0.022, 0.21, 0.009),
                brass,
            )
    box((5.43, 0.1, 2.4), (0.65, 7.5, 4.8), peach)
    box((3.38, 3.59, 1.8), (3.90, 1.66, 3.6))
    box((1.85, 2.145, 2.19), (0.84, 0.55, 4.38), peach)
    box((2.72, 2.145, 1.8), (0.9, 0.55, 3.6), peach)
    paving(-2.95, 2.92, -0.19, 0.49, 0.011, 1, 0.91, 0.182)
    paving(2.92, 3.17, -5.8, 1.86, 0.016, 10, 0.31, 0.183)
    for sign in [-1, 1]:
        x0, x1 = (-3.01, -2.81) if sign == -1 else (2.81, 2.92)
        paving(x0, x1, -5.8, -0.19, 0.011, 7, 0.29, 0.191)
        box((3.1 * sign, -3, -0.56), (0.52, 6.42, 0.76), sand)
    pool(box, rng)
    # Isolate the older vine and water seeds from changes to the pots.
    rng.bit_generator.advance(148)
    garden(pots, trim, dark, sand, rng)


def pool(box, rng):
    # A curved wave mesh refracts the tile bed. The caustic network is a
    # material approximation because the standard CPU rig disables caustics.
    tile, t, o = mat.new("celadon mosaic")
    pos = t.pos()
    tile_id = t.voro(pos, 7.2, out=1, rnd=0)
    glaze = t.mix(t.xyz(tile_id)[0], (0.024, 0.186, 0.167), (0.06, 0.331, 0.323))
    joint = t.voro(pos, 7.2, feature="DISTANCE_TO_EDGE", rnd=0)
    color = t.mix(t.rng(joint, 0, 0.024), (0.146, 0.366, 0.319), glaze)
    warp = t(
        "TexNoise", {"Vector": pos, "Scale": 2.83, "Detail": 3.8, "Roughness": 0.51}
    ).outputs[1]
    vec = t(
        "VectorMath", {0: pos, 1: t.scale(warp, (0.32, 0.32, 0.05))}, operation="ADD"
    ).outputs[0]
    caustics = t.rng(t.voro(vec, 3.91, feature="DISTANCE_TO_EDGE"), 0, 0.066, 1, 0)
    mat.fin(
        t,
        o,
        color,
        t.rng(warp, 0.2, 0.8, 0.22, 0.47),
        t.bump(joint, 0.32, 0.003),
        Emission_Color=color,
        Emission_Strength=t.m(
            "ADD",
            0.18,
            t.mul(caustics, t.rng(t.noise(pos, 1.88), 0.32, 0.7, 0.16, 1.47)),
        ),
    )
    box((0, -3.35, -0.923), (6.8, 7.06, 0.24), tile)
    box((0, -0.133, -0.486), (5.75, 0.09, 0.718), tile)
    for d in [-1, 1]:
        box((2.86 * d, -3.23, -0.484), (0.077, 6.25, 0.693), tile)
    water, t, o = mat.new("pool")
    ripple = t.noise(t.scale(t.pos(), (1.8, 4.2, 1)), 5, 4, 0.52, 0.21)
    shader = mat.fin(
        t,
        o,
        (0.51, 0.96, 0.97),
        t.rng(ripple, 0.24, 0.72, 0.005, 0.027),
        t.bump(ripple, 0.27, 0.0027),
        Transmission_Weight=1,
        IOR=1.333,
    )
    tr = t("BsdfTransparent", {0: (0.39, 0.83, 0.92, 1)})
    t.l.new(
        t(
            "MixShader",
            {
                0: t("LightPath").outputs["Is Shadow Ray"],
                1: shader.outputs[0],
                2: tr.outputs[0],
            },
        ).outputs[0],
        o.inputs[0],
    )
    x, y = np.meshgrid(np.linspace(-2.86, 2.86, 441), np.linspace(-6.21, -0.159, 492))
    z = np.zeros_like(x) - 0.098
    for j in range(26):
        a = rng.uniform(0, pi)
        k = rng.uniform(7, 41)
        z += 0.016 / k * np.sin((x * cos(a) + y * sin(a)) * k + rng.uniform(0, 2 * pi))
    g.mesh("ripples", np.stack((x, y, z), -1), g.gridf(441, 492), water)


def garden(pots, trim, dark, sand, rng):
    grow = np.random.default_rng(1059)
    up = np.array([0.0, 0.0, 1.0])

    def vessel(x, y, r, h, base, high, bowl=False):
        m, t, o = mat.new("kiln-fired earthenware")
        p = t.obj()
        mottling = t.noise(p, 8, 6, 0.63, 0.34)
        n = t.noise(p, 164, 5, 0.68)
        band = t.noise(t.scale(p, (1, 1, 46)), 5.68, 4, 0.56)
        c = t.mix(t.rng(mottling, 0.21, 0.74), base, high)
        z = t.xyz(p)[2]
        salt = t.m(
            "ADD", t.mul(0.51, n), t.noise(t.scale(p, (2, 2, 0.52)), 10, 6, 0.61)
        )
        salt = t.m("ADD", salt, t.rng(z, 0, h, 0.11, -0.039))
        c = t.mix(t.rng(salt, 0.898, 1.118, 0, 0.68), c, (0.755, 0.583, 0.41))
        c = t.mix(t.rng(z, 0, 0.115, 0.58, 0), c, (0.078, 0.024, 0.012))
        mat.fin(
            t,
            o,
            t.tone(c, 0.38, p, 86),
            t.rng(n, 0.2, 0.74, 0.48, 0.81),
            t.bump(
                n,
                0.55,
                0.002,
                t.bump(band, 0.24, 0.0025, t.bump(mottling, 0.41, 0.009)),
            ),
        )
        profile = [
            (0.002, 0.0),
            (0.55, 0.0, 0.022),
            (0.55, 0.067, 0.016),
            (0.918, 0.47, 0.27) if bowl else (0.754, 0.361, 0.19),
            (0.925, 0.795, 0.1),
            (0.943, 0.817, 0.016),
            (0.96, 0.83, 0.011),
            (0.942, 0.85, 0.009),
            (0.941, 0.874, 0.007),
            (1, 0.883, 0.024),
            (1, 1, 0.034),
            (0.854, 1, 0.025),
            (0.81, 0.79),
            (0.001, 0.76),
        ]
        shell = g.lathe(
            "rolled lip",
            [(a * r, b * h, *[v * h for v in f]) for a, b, *f in profile],
            m,
            seg=140,
            seg_f=13,
        )
        v = g.coords(shell)
        v[:, :2] *= (1 + 0.011 * g.fbm(v, 4, 4) + 0.002 * np.sin(v[:, 2] * 164))[
            :, None
        ]
        g.set_coords(shell, v)
        g.put(shell, (x, y, -0.001))
        soil = mat.plain("compost", (0.033, 0.017, 0.007), 0.93)
        g.put(
            g.lathe(
                "earth",
                [
                    (0.001, h * 0.89),
                    (r * 0.827, h * 0.88, 0.006),
                    (r * 0.81, h * 0.916, 0.006),
                    (0.001, h * 0.934),
                ],
                soil,
                seg=64,
            ),
            (x, y, 0),
        )
        return np.array([x, y, h * 0.914])

    root = vessel(*pots[0], 0.629, (0.235, 0.053, 0.021), (0.626, 0.232, 0.096))
    bark = mat.wood(
        "olive wood", (0.042, 0.027, 0.016), (0.225, 0.153, 0.079), axis=2, s=2
    )

    def olive_stem(pts, start, end, finish=bark):
        pts = np.array(pts)
        pts[1:-1] = pts[1:-1] * 0.6 + 0.2 * (pts[:-2] + pts[2:])
        g.tube(
            "branch",
            pts,
            np.linspace(start, end, len(pts)),
            finish,
            seg=9 if start > 0.006 else 8,
            cap=False,
        )

    # Opposite leaves sit in pairs on a flexible shoot. Twist the two halves
    # about the midrib so they catch alternating sky and sun reflections.
    blades = []

    def spray(start, vec, width=1.0, droop=0.035, finish=bark):
        steps = grow.integers(6, 11)
        t = np.linspace(0, 1, steps + 1)
        pts = (
            start
            + t[:, None] * vec
            + np.outer(np.sin(t * pi), up * droop)
            + grow.normal(0, 0.002, (steps + 1, 3))
        )
        pts[0] = start
        olive_stem(pts, 0.0033, 0.00064, finish)
        a = grow.random() * 2 * pi
        for k in range(1, steps + 1):
            a += grow.uniform(1.04, 1.84)
            for sign in [-1, 1]:
                d = vec / np.linalg.norm(vec) * 0.76 + np.array(
                    [cos(a) * sign, sin(a) * sign, grow.uniform(-0.58, 0.81)]
                )
                d /= np.linalg.norm(d)
                w = np.cross(d, [0, 0, 1.0]) + grow.normal(0, 0.27, 3)
                w /= np.linalg.norm(w)
                blades.append(
                    (
                        pts[k],
                        d * grow.uniform(0.058, 0.111) * width,
                        w * grow.uniform(0.007, 0.014) * width,
                    )
                )

    def flush_leaves():
        p, d, w = np.array(blades).transpose(1, 0, 2)
        n = len(p)
        v = []
        for f in np.linspace(0, 1, 7):
            for side in [-1, 0, 1]:
                v.append(
                    p
                    + f * d
                    + sin(pi * f) ** 0.76 * (side * w + up * (0.003 * side**2 + 0.009))
                    - up * 0.011 * f**2
                )
        faces = (g.gridf(3, 7)[None] + np.arange(n)[:, None, None] * 21).reshape(-1, 4)
        m, t, o = mat.new("two-tone olive foliage")
        col = t.mix(t.attr("tint"), (0.013, 0.042, 0.006), (0.272, 0.353, 0.099))
        col = t.mix(
            t.mul(0.53, t("NewGeometry").outputs["Backfacing"]),
            col,
            (0.255, 0.329, 0.177),
        )
        bs = mat.fin(
            t,
            o,
            col,
            t.rng(t.noise(t.pos(), 61), 0.24, 0.76, 0.29, 0.54),
            t.bump(t.noise(t.pos(), 307, 2), 0.24, 0.00015),
        )
        mat.add_translucent(t, o, bs, col, 0.31)
        g.mesh(
            "olive",
            np.stack(v, axis=1),
            faces,
            m,
            attrs={"tint": np.repeat(grow.random(n) ** 1.85, 21)},
        )
        blades.clear()

    trunk = root + np.array(
        [
            [0, 0, -0.05],
            [-0.032, 0.022, 0.09],
            [0.032, 0.02, 0.262],
            [0.017, 0, 0.39],
            [-0.054, 0.019, 0.473],
            [-0.123, 0.0, 0.715],
            [-0.081, 0.03, 0.86],
            [-0.15, 0, 1.11],
        ]
    )
    olive_stem(trunk, 0.06, 0.014)
    for k in range(12):
        a = k * 2.4
        axis = np.array([cos(a), sin(a), 0])
        joint = trunk[min(7, 3 + k // 2)]
        tip = joint + axis * grow.uniform(0.264, 0.606) + up * grow.uniform(0.093, 0.46)
        bough = (
            joint
            + np.outer(np.linspace(0, 1, 8), tip - joint)
            + grow.normal(0, 0.021, (8, 3))
        )
        bough[0] = joint
        olive_stem(bough, 0.019, 0.004)
        for j in range(7):
            base = bough[grow.integers(2, 8)]
            b = grow.uniform(-1.8, 1.8) + a
            end = base + np.array(
                [cos(b), sin(b), grow.uniform(0.4, 1.25)]
            ) * grow.uniform(0.064, 0.235)
            olive_stem([base, (end + base) / 2 + up * 0.021, end], 0.006, 0.002)
            for i in range(3):
                b += 2.37
                spray(
                    end,
                    np.array(
                        [0.151 * cos(b), 0.151 * sin(b), grow.uniform(-0.11, 0.255)]
                    )
                    + axis * 0.067,
                )
    flush_leaves()

    def rosette(center, r, count):
        m, t, o = mat.new("aloe")
        c = t.mix(t.rand(), (0.016, 0.058, 0.033), (0.152, 0.292, 0.172))
        c = t.mix(t.rng(t.attr("margin"), 0.82, 1, 0, 0.68), c, (0.496, 0.333, 0.124))
        freckles = t.rng(t.noise(t.pos(), 134, 3), 0.624, 0.74, 0, 0.34)
        c = t.mix(freckles, c, (0.376, 0.47, 0.207))
        c = t.mix(t.rng(t.attr("tip"), 0.937, 1.0), c, (0.217, 0.061, 0.014))
        bs = mat.fin(
            t,
            o,
            t.tone(c, 0.47, t.pos(), 22),
            t.rng(t.noise(t.pos(), 31), 0.22, 0.78, 0.31, 0.5),
            t.bump(t.noise(t.pos(), 144, 3), 0.22, 0.0008),
        )
        mat.add_translucent(t, o, bs, c, 0.14)
        for i in range(count):
            a = i * 2.399 + grow.normal(0, 0.12)
            b = (i + 0.5) / count
            d = np.array([cos(a), sin(a), 0])
            side = np.cross(d, up)
            length = r * grow.uniform(0.81, 1.18)
            curl = grow.uniform(-0.19, 0.21)
            v = []
            for f in np.linspace(0, 1, 17):
                mid = center + length * (
                    d * (0.122 * b + f**1.4 * (0.146 + b * 1.04))
                    + up
                    * (
                        (1.56 - 0.68 * b) * f
                        - (0.953 + 0.184 * sin(a * 4.7)) * b * f**3
                    )
                    + side * curl * f * f
                )
                for u in [-1, -0.887, -0.48, 0, 0.48, 0.887, 1]:
                    v.append(
                        mid
                        + length
                        * (0.096 + 0.037 * sin(f * pi))
                        * (1 - f**2)
                        * (
                            side * u * (1 + 0.057 * sin(31 * f + a))
                            + (up * b - d * (1 - b))
                            * (0.49 * u * u + u * curl + 0.197 * u * sin(f * 5 + a))
                        )
                    )
            g.mesh(
                "aloe leaf",
                v,
                g.gridf(7, 17),
                m,
                attrs={
                    "tip": np.repeat(np.linspace(0, 1, 17), 7),
                    "margin": np.tile([1, 0.83, 0.42, 0, 0.42, 0.83, 1], 17),
                },
            )

    c = vessel(*pots[1], 0.427, (0.259, 0.096, 0.039), (0.61, 0.307, 0.137), True)
    rosette(c, 0.45, 46)
    c = vessel(*pots[2], 0.266, (0.187, 0.052, 0.017), (0.458, 0.114, 0.037))
    for i in range(3):
        rosette(
            c + 0.078 * np.array([cos(i * 2.1), sin(i * 2.1), 0]), 0.131 + 0.025 * i, 19
        )

    # The foreground boughs share the vine bark in the original render.
    foreground = vine_beds(trim, dark, sand, rng)

    # An olive branch dips into the frame in front of the left wall.
    # Keep space between the lower sprays so the stucco shows through.
    boughs = [
        [
            (-0.93, -7.38, 3.12),
            (-0.41, -7.47, 3.025),
            (-0.17, -7.46, 2.972),
            (0.09, -7.54, 2.952),
            (0.32, -7.63, 2.86),
        ],
        [
            (-0.41, -7.47, 3.025),
            (-0.354, -7.64, 2.948),
            (-0.31, -7.77, 2.797),
            (-0.287, -7.88, 2.63),
        ],
        [(-0.17, -7.46, 2.972), (-0.032, -7.32, 2.851), (0.103, -7.21, 2.778)],
        [(-0.93, -7.38, 3.12), (-0.792, -7.14, 2.688), (-0.678, -7.04, 2.489)],
    ]
    for i, anchors in enumerate(boughs):
        points = np.array(anchors) + [-0.311, 0, 0.133]
        olive_stem(points, 0.022 if i == 0 else 0.009, 0.0025, foreground)
        for a, b in zip(points, points[1:]):
            for f in np.linspace(0.12, 1, 4):
                q = a + (b - a) * f
                direction = np.array(
                    [
                        grow.uniform(-0.02, 0.234),
                        grow.uniform(-0.188, 0.204),
                        grow.uniform(-0.195, 0.126),
                    ]
                )
                spray(q, direction, 1.14, 0.03, foreground)
                if grow.random() < 0.49:
                    spray(
                        q + direction,
                        direction * 0.48 + [0.061, 0, -0.082],
                        1.18,
                        0.026,
                        foreground,
                    )
    flush_leaves()


def vine_beds(trim, dark, sand, rng):
    up = np.array([0.0, 0.0, 1.0])
    rig.world(
        lambda t, x, y, z, d: (
            t.mix(t.rng(z, -0.12, 0.32), (0.52, 0.75, 0.97), (0.036, 0.25, 0.642)),
            0.709,
        )
    )
    rig.sun(-46, 32, 11.1, 0.91, (1, 0.822, 0.58))
    # Shallow soil beds around the vine bases and a scatter of fallen bracts.
    for x in [-4.23, 2.54]:
        offset = 0.136 if x < 0 else 0
        trim((x, 1.5, offset + 0.012), (0.454, 0.425, 0.037), dark)
        for d in [-1, 1]:
            trim((x + 0.23 * d, 1.50, offset + 0.046), (0.047, 0.52, 0.12), sand)
            trim((x, 1.5 + 0.233 * d, offset + 0.046), (0.451, 0.049, 0.12), sand)
    shade = mat.plain("canopy shade", (0.04, 0.085, 0.02))
    # Off-camera crowns cast diffuse leaf patterns across the stone.
    wind = np.random.default_rng(326)
    masks = []
    for center in [(-1.31, -7.65, 5.17), (-6.31, -4.76, 4.31), (-5.75, -5.35, 3.17)]:
        for j in range(62):
            origin = center + wind.normal(size=3) * [0.91, 0.79, 0.44]
            for k in range(18):
                pt = origin + wind.normal(size=3) * [0.21, 0.21, 0.14]
                a = wind.random() * pi
                d = np.array(
                    [cos(a), sin(a), wind.uniform(-0.65, 0.65)]
                ) * wind.uniform(0.052, 0.127 if center[0] > -2 else 0.145)
                w = np.cross(up, d) * 0.44
                masks.extend([pt + d, pt + w, pt - d, pt - w])
    g.mesh(
        "outer canopy", masks, np.arange(len(masks)).reshape(-1, 4), shade, smooth=False
    )
    bark = bougainvillea(rng)
    # Poolside bounce catches the inside of the arch.
    rig.area(
        (-0.4, -1.68, 0.13),
        (-0.6, 1.94, 2.16),
        (3.6, 1.1),
        114,
        (0.39, 0.89, 1),
        visible=False,
    )
    return bark


def bougainvillea(rng):
    # Bougainvillea: wood, leaf clusters and papery, backlit bracts.
    bark, t, o = mat.new("old vine")
    grooves = t.noise(t.scale(t.pos(), (8, 8, 0.52)), 11, 5, 0.66, 0.38)
    wood = t.mix(
        t.rng(grooves, 0.309, 0.628), (0.027, 0.014, 0.009), (0.211, 0.108, 0.041)
    )
    mat.fin(
        t, o, wood, t.rng(grooves, 0.21, 0.81, 0.53, 0.89), t.bump(grooves, 0.76, 0.009)
    )

    def foliage(name, lo, hi, transmission):
        m, t, o = mat.new(name)
        p = t.pos()
        n = t.noise(p, 177, 3)
        c = t.mix(t.attr("colour"), lo, hi)
        bs = mat.fin(
            t,
            o,
            t.tone(c, 0.34, p, 72),
            t.rng(n, 0.25, 0.74, 0.36, 0.67),
            t.bump(n, 0.32, 0.0006),
        )
        mat.add_translucent(t, o, bs, c, transmission)
        return m

    green = foliage("vine foliage", (0.009, 0.028, 0.003), (0.178, 0.265, 0.014), 0.29)
    flower = foliage("bougainvillea", (0.385, 0.0014, 0.041), (1, 0.039, 0.255), 0.39)
    leaves, bracts, twigs = [], [], []

    def sprig(points, radius):
        g.tube("cane", points, radius, bark, seg=8)

    # The trained plant climbs the right jamb and drapes across the lintel.
    for side in [1, -1]:
        foot = 2.54 if side == 1 else -4.26
        height = 4.26 if side == 1 else 4.55
        trunks = []
        for j in range(4):
            a = np.linspace(0, 1, 40)
            path = np.c_[
                foot + 0.054 * np.sin(10 * a + j) + 0.15 * j * (a**2) * -side,
                1.5 + 0.054 * np.cos(17 * a + j),
                a * height,
            ]
            trunks.append(path)
            sprig(path, 0.031 - j * 0.004)
        for j in range(45 if side == 1 else 19):
            h = rng.uniform(2.62, height)
            run = rng.uniform(0.35, 3.63 if side == 1 else 1.94) * rng.choice(
                [-0.32, 1, 1, 1, 1]
            )
            if j < 9:
                h = rng.uniform(1.47, 3.07)
                run = rng.uniform(-0.34, 1.025)
            droop = rng.uniform(0.3, 1.34)
            if j < 7:
                droop += 0.93
            a = np.linspace(0, 1, 18)
            x = foot - side * (run * a + 0.11 * np.sin(9 * a + j) * a)
            y = 1.47 - 0.53 * a * rng.random() + 0.122 * np.sin(7 * a + 2 * j)
            z = (
                h
                + (height - h) * a**0.83
                + (0.28 + 0.17 * sin(j)) * np.sin(pi * a)
                - droop * a**3
            )
            path = np.c_[x, y, z]
            stem = trunks[j % 4]
            path[0] = stem[np.argmin(abs(stem[:, 2] - h))]
            sprig(path, 0.012)
            for u, p in enumerate(path[3:]):
                if rng.random() > 0.76:
                    continue
                direction = rng.normal(size=3) * [0.121, 0.086, 0.102]
                tip = p + direction
                sprig([p, tip], 0.0035)
                for k in range(14):
                    leaf = tip + rng.uniform(-1, 1, 3) * [0.113, 0.085, 0.113]
                    leaves.append(leaf)
                    twigs.append((tip, leaf))
                if rng.random() < (0.68 if side == 1 else 0.51):
                    center = tip + [0, -0.129, 0.036]
                    twigs.append((tip, center))
                    for k in range(rng.integers(7, 14)):
                        bloom = center + rng.uniform(-1, 1, 3) * [0.111, 0.064, 0.101]
                        twigs.append((center, bloom))
                        bracts.extend([bloom] * 3)

    # Batch the fine petioles as slender tubes.
    start, end = np.array(twigs).transpose(1, 0, 2)
    axis = end - start
    axis /= np.linalg.norm(axis, axis=1)[:, None]
    u = np.cross(axis, [0, 0, 1])
    u /= np.maximum(1e-7, np.linalg.norm(u, axis=1))[:, None]
    v = np.cross(axis, u)
    verts = [
        q + 0.0017 * (u * cos(a) + v * sin(a))
        for q in [start, end]
        for a in np.arange(8) * pi / 4
    ]
    faces = (
        g.gridf(8, 2, wrap=True)[None, :, :] + np.arange(len(start))[:, None, None] * 16
    ).reshape(-1, 4)
    g.mesh("petioles", np.stack(verts, axis=1), faces, bark)

    def canopy(points, finish, size):
        p = np.asarray(points)
        n = len(p)
        angle = rng.uniform(0, 2 * pi, n)
        pitch = rng.uniform(-1.08, 1.35, n)
        length = rng.uniform(0.61, 1.27, n)[:, None] * size
        d = (
            np.c_[
                np.cos(angle) * np.cos(pitch),
                np.sin(angle) * np.cos(pitch),
                np.sin(pitch),
            ]
            * length
        )
        cross = np.c_[-np.sin(angle), np.cos(angle), angle * 0] * length
        up = np.cross(d, cross) / length
        verts = []
        for u in np.linspace(0, 1, 6):
            w = 0.354 * np.sin(u * pi) ** 0.78
            for i in [-1, 0, 1]:
                verts.append(
                    p
                    + u * d
                    + w * i * cross
                    + up * (0.128 * np.sin(pi * u) + 0.32 * w * i * i)
                )
        faces = (g.gridf(3, 6)[None, :, :] + np.arange(n)[:, None, None] * 18).reshape(
            -1, 4
        )
        g.mesh(
            "leaf spray",
            np.stack(verts, axis=1),
            faces,
            finish,
            attrs={"colour": np.repeat(rng.uniform(0, 1, n), 18)},
        )

    canopy(leaves, green, 0.109)
    canopy(bracts, flower, 0.075)

    petals = []
    for x, y, z in [(2.34, 0.27, 0.014), (-2.35, 0.23, 0.014), (2.26, 1.32, 0.003)]:
        for j in range(23):
            u = x + rng.normal() * 0.296
            v = y + rng.normal() * 0.119
            if abs(u) > 2.74 or v < -0.11:
                continue
            a = rng.random() * pi * 2
            along = np.array([0.043 * cos(a), 0.043 * sin(a), 0.002])
            across = np.array([-0.013 * sin(a), 0.013 * cos(a), 0.006])
            base = np.array([u, v, z])
            petals.extend(
                [
                    base,
                    base + 0.53 * along + across,
                    base + along,
                    base + 0.53 * along - across + [0, 0, 0.014],
                ]
            )
    g.mesh(
        "fallen bracts",
        petals,
        np.arange(len(petals)).reshape(-1, 4),
        flower,
        attrs={"colour": rng.random(len(petals))},
    )
    return bark
