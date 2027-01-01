# SPDX-License-Identifier: GPL-3.0-or-later

"""Ship of lights. Original cutaway study, proportions adapted for a legible silhouette.
Design units correspond to centimetres on an approximately 2.7 m gallery model.
"""

import math
import random
import sys
from math import cos, pi, sin

import bpy
import numpy as np

from kit import mat, rig
from kit.geo import gridf, link, mesh, put, rbox, text, tube

ASPECT = 2.0
CAMS = {
    "hero": {
        "loc": (2.61, -4.68, 1.56),
        "target": (0.126, 0, 0.271),
        "lens": 67,
        "fstop": 22,
    },
    "detail": {
        "loc": (0.133, -1.03, 0.258),
        "target": (0.031, -0.12, 0.162),
        "lens": 53,
        "fstop": 17,
    },
    "extra": {
        "loc": (3.12, -2.36, 2.158),
        "target": (0.399, 0, 0.308),
        "lens": 59,
        "fstop": 17,
    },
    "interior": {
        "loc": (0.22, -1.36, 0.39),
        "target": (-0.14, -0.1, 0.18),
        "lens": 63,
        "fstop": 12,
    },
}
CAMS["closed"] = CAMS["hero"].copy()
MUST_SEE = {
    "closed": ("Foremast", "Funnel"),
    "hero": ("Foremast", "Funnel", "Steam drum"),
    "interior": ("Steam drum",),
    "detail": ("Grand clock", "Steam drum"),
    "extra": ("Funnel",),
}
DEVELOP = {"ev": 0, "bloom": 0.21, "vig": 0.42, "grain": 0.006}
LESSON_TAGS = ("liner", "lighting", "lettering", "cutaway")
SIZES = {"Funnel": (0.081, 0.162, 1.048)}
CONTACT = {"Plinth": -0.13}


def v(x):
    return np.asarray(x) * 0.01


cache = {}


def box(n, p, s, m, b=0.04, r=(0, 0, 0)):
    key = tuple(s), m.name, b
    if key not in cache:
        o = rbox(n, v(s), m, b * 0.01, 3)
        cache[key] = o
    else:
        o = cache[key].copy()
        o.name = n
        link(o)
    return put(o, v(p), r)


def line(n, P, r, m, k=8):
    return tube(n, v(P), v(r), m, k)


def pole(n, x, y, a, b, r, m, k=12):
    return line(n, [(x, y, a), (x, y, b)], r, m, k)


def band(n, X, profile, m, sm=True):
    return mesh(
        n, v([profile(x, j) for j in [0, 1] for x in X]), gridf(len(X), 2), m, sm
    )


def emission(n, c, strength):
    return mat.plain(n, c, 0.28, Emission_Color=(*c, 1), Emission_Strength=strength)


def depth(x):
    if x < -69:
        return 15.85 * max(0.00001, 1 - abs((x + 69) / 68) ** 2.69) ** 0.48
    u = max(0, (x - 68) / 72)
    return 15.85 * max(0.001, 1 - u * u * (1.68 - 0.68 * u))


def edge(x):
    return 29.5 + 6.5 * max(0, (abs(x) - 81) / 59) ** 2.1


def keel(x):
    return (
        18.1 * max(0, min(1, (-x - 104) / 33)) ** 1.55
        + 12 * max(0, (x - 126) / 14) ** 2.37
    )


REVIEW_REGIONS = {
    "hero": {
        "船尾与推进器": (0.04, 0.30, 0.254, 0.705),
        "右舷船名与锚": (0.664, 0.392, 0.97, 0.797),
        "梭形艇与烟囱": (0.18, 0.159, 0.71, 0.51),
        "客舱与机房": (0.188, 0.39, 0.454, 0.72),
        "双层厅与锅炉": (0.418, 0.42, 0.696, 0.75),
        "底座": (0.49, 0.706, 0.941, 0.979),
    }
}


def build():
    cache.clear()
    rng = random.Random(1912)
    ivory = mat.plain("Warm porcelain", (0.8, 0.74, 0.63), 0.42)
    black = mat.plain("Midnight enamel", (0.009, 0.015, 0.026), 0.38)
    iron = mat.metal("Engine steel", (0.12, 0.16, 0.2), 0.32)
    steel = mat.metal("Polished steel", (0.58, 0.61, 0.63), 0.26)
    brass = mat.metal("Gilded brass", (0.9, 0.47, 0.093), 0.27)
    pipe = mat.metal("Copper", (0.72, 0.22, 0.06), 0.34)
    deck = mat.plain("Teak", (0.42, 0.204, 0.086), 0.49)
    buff = mat.plain("Buff paint", (0.95, 0.37, 0.046), 0.4)
    brick = mat.plain("Antifouling paint", (0.41, 0.022, 0.008), 0.43)
    cherry = mat.plain("Mahogany", (0.109, 0.022, 0.008), 0.35)
    blue = mat.plain("Oxford blue", (0.012, 0.053, 0.079), 0.29)
    celadon = mat.plain("Seafoam", (0.072, 0.27, 0.245), 0.34)
    wire = mat.plain("Rigging", (0.033, 0.041, 0.055), 0.39)
    candle = emission("Incandescent", (1, 0.44, 0.102), 4.6)
    lamp = emission("Ballroom lights", (1, 0.65, 0.25), 8)
    fire = emission("Furnaces", (1, 0.105, 0.01), 10)
    # Collect each finished group in its own Blender collection.
    root = bpy.context.scene.collection

    def group(name):
        dst = bpy.data.collections.new(name)
        root.children.link(dst)
        for obj in tuple(root.objects):
            dst.objects.link(obj)
            root.objects.unlink(obj)

    # Shell plating across the curved ends. The cutaway is on the starboard side.
    sea = mat.plain("Blue plate", (0.011, 0.024, 0.044), 0.32)
    seam = mat.metal("Belt steel", (0.026, 0.041, 0.055), 0.43)
    ox = mat.plain("Red oxide", (0.26, 0.018, 0.011), 0.46)
    linen = mat.plain("Canvas", (0.45, 0.36, 0.19), 0.71)
    amber = emission("Night lantern", (1, 0.38, 0.09), 1.8)
    for sgn in [-1, 1]:
        for a, b in [(-137, -69), (-69, 68), (68, 140)]:
            X = np.linspace(a, b, 116)

            def point(x, z, d=0, *, sgn=sgn):
                t = depth(x)
                lift = keel(x)
                return (
                    x,
                    sgn
                    * (
                        t
                        * (
                            1
                            - max(0, 10 - z) ** 2
                            * 0.000065
                            * min(70, max(abs(x) - 69, 0))
                        )
                        + d
                    ),
                    z + lift * max(0, 1 - z / 22) + (edge(x) - 29.5) * min(z / 28, 1),
                )

            for i, (z1, z2, m) in enumerate(
                [
                    (0, 1.26, ox),
                    (1.26, 3, brick),
                    (3, 6, ox),
                    (6, 9.78, brick),
                    (9.78, 10.25, iron),
                    (10.25, 13, black),
                    (13, 17, sea),
                    (17, 20.8, black),
                    (20.8, 24.8, sea),
                    (24.8, 28.7, black),
                    (28.7, 29.06, brass),
                    (29.06, 30.14, ivory),
                ]
            ):
                if a == -69 and sgn == -1 and 2 <= i <= 9:
                    continue

                def profile(x, j, *, z1=z1, z2=z2, i=i):
                    p = list(point(x, (z1, z2)[j]))
                    p[1] *= [0, 0.77, 0.94, 0.985, 1][min(4, i + j)]
                    return p

                band("Hull", X[::(-sgn)], profile, m)
                if z1 >= 10.25:
                    line(
                        "Shell strake",
                        [point(x, z1, 0.02) for x in X],
                        0.045,
                        brass if i == 10 else seam,
                    )
                    if z1 < 28:
                        for x in np.arange(a + 1 + 5 * (i % 2), b - 1, 10.4):
                            line(
                                "Plate edge", [point(x, z1), point(x, z2)], 0.038, seam
                            )
            for h in [15.32, 18.88, 22.87, 26.53]:
                if a == -69 and sgn == -1:
                    continue
                for ii, x in enumerate(np.arange(a + 2.1 + (h % 2), b - 1, 2.18)):
                    if (
                        (x > 102 and h >= 24)
                        or ii % 11 == 0
                        or x < -128
                        or x > 132
                        or (x > 118 and h <= 19)
                    ):
                        continue
                    c = point(x, h)
                    y, z = c[1:]
                    r = 0.315 if h < 18 else 0.428
                    line(
                        "Porthole",
                        [(x, y - 0.19 * sgn, z), (x, y + 0.155 * sgn, z)],
                        r,
                        brass,
                        12,
                    )
                    line(
                        "Window",
                        [(x, y + 0.14 * sgn, z), (x, y + 0.196 * sgn, z)],
                        r * 0.81,
                        rng.choice([candle, amber, black, black, black, lamp]),
                        12,
                    )
        X = np.linspace(-136.95, 139.95, 321)
        for h in [0.7, 1.32, 1.94]:
            line(
                "Bulwark",
                [(x, sgn * depth(x), edge(x) + h) for x in X],
                0.066,
                ivory if h < 1.9 else deck,
            )
        for x in np.arange(-136, 140, 2.4):
            pole(
                "Stanchion",
                x,
                sgn * depth(x),
                edge(x) + 0.35,
                edge(x) + 1.96,
                0.071,
                ivory,
            )
        for x in [-129, -119, -110, 109, 119, 128, 133]:
            h = edge(x)
            for dx in [-0.49, 0.49]:
                pole(
                    "Bollard",
                    x + dx,
                    sgn * (depth(x) - 1.54),
                    h + 0.2,
                    h + 1.74,
                    0.38,
                    iron,
                )
                pole(
                    "Bollard cap",
                    x + dx,
                    sgn * (depth(x) - 1.54),
                    h + 1.66,
                    h + 1.89,
                    0.51,
                    black,
                )
        # Twin propellers and a rudder at the swept stern.
        line("Shaft", [(-110, sgn * 3, 4.5), (-126, sgn * 5, 4.9)], 0.72, iron)
        line(
            "Bronze hub",
            [(-123, sgn * 5, 4.82), (-126, sgn * 5, 4.91)],
            [1.4, 0.39],
            brass,
            24,
        )
        for angle in [16, 136, 256]:
            a = math.radians(angle)
            box(
                "Blade",
                (-124.4, sgn * 5 - 2.63 * sin(a), 4.91 + 2.63 * cos(a)),
                (0.43, 2.54, 4.1),
                brass,
                0.21,
                (angle, 0, 32),
            )
    box("Rudder", (-130.1, 0, 8.7), (4.48, 0.6, 15.96), ox, 0.25, (0, -8, 0))
    band("Deck", X, lambda x, j: (x, (2 * j - 1) * depth(x), edge(x) + 0.25), deck)
    for y in np.arange(-14.5, 14.8, 0.65):
        for xs in [np.arange(-136, -86, 0.44), np.arange(87, 139, 0.44)]:
            p = [(x, y, edge(x) + 0.25) for x in xs if abs(y) < depth(x)]
            if len(p) > 2:
                line("Caulking", p, 0.026, cherry, 5)
    group("01 • Hull • Plating, portholes and running gear")
    # Scalloped galleries and open promenade.
    for level, (lo, hi, d) in enumerate(
        [(-94, 91, 14.6), (-87, 86, 14.32), (-77, 84, 11.61), (-64, 74, 7.78)]
    ):
        z = 29.79 + level * 4
        width = d if level != 2 else 14.15
        box("Promenade", ((lo + hi) / 2, 0, z + 2), (hi - lo, d * 2, 4), ivory, 0.39)
        box(
            "Floor trim",
            ((lo + hi) / 2, 0, z + 4),
            (hi - lo + 1.1, width * 2 + 1.1, 0.42),
            deck,
            0.13,
        )
        for side in [-1, 1]:
            box(
                "Stringer",
                ((lo + hi) / 2, side * (width + 0.46), z + 3.81),
                (hi - lo + 1, 0.26, 0.56),
                ivory,
                0.09,
            )
            for x in np.arange(lo + 1.9, hi - 1, [2.32, 2.95, 2.55, 3.61][level]):
                ww = [1.28, 1.94, 1.58, 1.84][level]
                hh = [1.47, 2.08, 1.91, 1.85][level]
                box(
                    "Window frame", (x, side * d, z + 2.1), (ww, 0.15, hh), black, 0.067
                )
                if rng.random() < 0.59:
                    box(
                        "Stateroom light",
                        (x, side * (d + 0.093), z + 2.1),
                        (ww - 0.29, 0.06, hh - 0.34),
                        rng.choice([lamp, amber, amber, candle]),
                        0.022,
                    )
                if level == 1:
                    box(
                        "Sash",
                        (x, side * (d + 0.15), z + 2.46),
                        (ww, 0.08, 0.12),
                        ivory,
                        0.022,
                    )
            if level == 2:
                for x in np.arange(lo + 0.48, hi, 3.11):
                    box(
                        "Promenade pillar",
                        (x, side * 14.1, z + 2),
                        (0.29, 0.39, 3.98),
                        ivory,
                        0.065,
                    )
                    box(
                        "Lintel",
                        (x, side * 14.1, z + 3.39),
                        (0.85, 0.38, 0.49),
                        ivory,
                        0.15,
                    )
                for h in [0.8, 1.21, 1.61]:
                    box(
                        "Railing",
                        ((lo + hi) / 2, side * 14.1, z + h),
                        (hi - lo, 0.12, 0.121),
                        ivory,
                        0.047,
                    )
            if level == 3:
                for x in np.arange(lo + 0.48, hi, 2.8):
                    pole(
                        "Boat deck posts",
                        x,
                        side * 14.21,
                        z + 0.22,
                        z + 1.67,
                        0.071,
                        ivory,
                    )
                for h in [0.63, 1.12, 1.67]:
                    line(
                        "Deck rails",
                        [(x, side * 14.21, z + h) for x in [lo, hi]],
                        0.076,
                        ivory if h < 1.6 else deck,
                    )
    group("02 • Promenade and balconies")
    # Anchor hawse and scroll at the bow.
    for side in [-1, 1]:
        x = 130
        d = depth(x)
        z = edge(x) - 4.3
        line(
            "Hawse",
            [(x, side * (d - 1.2), z), (x + 0.3, side * (d + 0.47), z)],
            1.54,
            iron,
            32,
        )
        line(
            "Anchor chain slot",
            [(x + 0.3, side * (d + 0.47), z), (x + 0.37, side * (d + 0.58), z)],
            1.19,
            black,
            32,
        )
        line(
            "Anchor shaft",
            [(x + 0.37, side * (d + 0.58), z), (x - 1.15, side * (d + 1.15), z - 5)],
            0.47,
            steel,
        )
        line(
            "Anchor stock",
            [
                (x - 4, side * (d + 2.3), z - 3.35),
                (x - 3, side * (d + 1.69), z - 5),
                (x - 1.15, side * (d + 1.15), z - 5.42),
                (x + 1, side * (d + 0.75), z - 5.1),
                (x + 2.68, side * (d + 0.42), z - 3.61),
            ],
            0.39,
            steel,
        )
        for j in [-1, 1]:
            box(
                "Fluke",
                (x - 1 + j * 3.36, side * (d + 1.28 - j * 0.88), z - 3.6),
                (1.15, 0.56, 2.52),
                iron,
                0.21,
                (0, j * 32, -side * 21),
            )
    group("03 • Ground tackle")
    # Elliptical funnels, ladders, raised seams and rigging.
    for i, x in enumerate([48, 17, -14, -45]):

        def loop(h, r=4.88, *, x=x):
            return [
                (x - (h - 46) * 0.133 + r * cos(t), 0.795 * r * sin(t), h)
                for t in np.linspace(0, 2 * pi, 49)
            ]

        for a, b, r0, r1, m in [
            (45.68, 46.84, 5.46, 5.46, black),
            (46.84, 60.6, 4.9, 4.9, buff),
            (60.6, 66.66, 4.9, 4.9, black),
            (66.66, 66.8, 4.99, 4.53, iron),
            (66.8, 61, 4.53, 4.54, wire),
        ]:
            mesh(
                "Funnel" if m == buff else "Cowl",
                v(loop(a, r0) + loop(b, r1)),
                gridf(49, 2),
                m,
            )
        pole("Soot", x - 2.03, 0, 60.5, 61.25, 4.23, wire, 48)
        for h in [47.6, 51.5, 55.6, 59.65, 60.55, 63.91, 66.65]:
            line("Rib", loop(h), 0.113 if h < 66 else 0.22, buff if h < 60 else iron)
        for j in [-1, 1]:
            for k in [-1, 1]:
                for f, h in enumerate([57.8, 61]):
                    line(
                        "Guy",
                        [
                            (x - (h - 46) * 0.13 + k * 2.26, 3.41 * j, h),
                            (x + k * (7.9 + f * 2.33), 11.74 * j, 42),
                        ],
                        0.044,
                        wire,
                    )
        for j in [-1, 1]:
            line(
                "Steam pipe",
                [(x + j * 5.16 - (h - 46) * 0.133, 0, h) for h in (45.2, 66.28)],
                0.465,
                buff,
                14,
            )
            for h in [47.4, 52.3, 58, 63.5, 65.9]:
                pole(
                    "Clamp",
                    x + j * 5.16 - (h - 46) * 0.133,
                    0,
                    h,
                    h + 0.27,
                    0.586,
                    brass,
                )
        for dx in [-0.463, 0.463]:
            line(
                "Ladder string",
                [(x + dx - (h - 46) * 0.133, -4.03, h) for h in (46, 66.8)],
                0.071,
                iron,
            )
        for h in np.arange(46.61, 66.71, 0.945):
            line(
                "Rung",
                [(x + dx - (h - 46) * 0.133, -4.08, h) for dx in [-0.47, 0.47]],
                0.058,
                iron,
                6,
            )
    group("04 • Funnels and ladders")
    # Lookout masts, cross trees and ratlines.
    for x in [-96, 98]:
        line(
            "Foremast" if x > 0 else "Mainmast",
            [(x, 0, 30), (x - 5, 0, 78)],
            [0.73, 0.22],
            deck,
            19,
        )
        pole("Lookout", x - 2.6, 0, 53, 54.8, [1.38, 1.93], ivory, 24)
        for hh in (54.74, 55.2):
            line(
                "Basket",
                [
                    (x - 2.6 + 1.88 * cos(a), 1.88 * sin(a), hh)
                    for a in np.linspace(0, 2 * pi, 29)
                ],
                0.09,
                deck,
            )
        for y in [-1, 1]:
            for off in [-20, 0, 20]:
                line(
                    "Stay",
                    [
                        (x - 4.35, 0, 71),
                        (x + off, depth(x + off) * y, edge(x + off) + 0.64),
                    ],
                    0.066,
                    wire,
                )
            for off in [-3.4, 3.4]:
                line(
                    "Shroud",
                    [(x - 2.56, 0, 54.15), (x + off, 8.5 * y, 30.52)],
                    0.071,
                    wire,
                )
            for u in np.arange(0.13, 0.98, 0.046):
                line(
                    "Ratline",
                    [
                        (x - 2.56 * (1 - u) + u * off, u * 8.5 * y, 54.15 - 23.63 * u)
                        for off in [-3.4, 3.4]
                    ],
                    0.044,
                    wire,
                    5,
                )
        line("Forestay", [(x - 5, 0, 78), (138 if x > 0 else -136, 0, 36)], 0.093, wire)
        for h in [62, 71, 75]:
            line(
                "Yard",
                [(x - (h - 30) * 0.103, -5.1, h), (x - (h - 30) * 0.103, 5.1, h)],
                0.137,
                deck,
            )
            for y in [-1, 1]:
                line(
                    "Lift",
                    [(x - 5, 0, h + 3), (x - (h - 30) * 0.103, 5.1 * y, h)],
                    0.052,
                    wire,
                )
        pole("Mast head", x - 5, 0, 77.7, 78.3, 0.375, lamp)
    for side in (-4.2, -1.5, 1.5, 4.2):
        line(
            "Wireless",
            [
                (x - 5, side, 75 - 0.00042 * (96 + x) * (98 - x))
                for x in np.linspace(-96, 98, 64)
            ],
            0.051,
            wire,
        )
    for x in [-83, 85]:
        h = 75 - 0.00042 * (96 + x) * (98 - x)
        line("Aerial spreader", [(x - 5, -4.2, h), (x - 5, 4.2, h)], 0.12, deck)
    for x in [-116.5, 121]:
        h = edge(x)
        pole("Flagstaff", x, 0, h, h + 10, 0.166, deck)
        u = np.linspace(0, 1, 47)
        for j, color in enumerate(
            [brick, brick, brick] if x < 0 else [blue, ivory, brass]
        ):
            band(
                "Pennant",
                u,
                lambda t, i, x=x, h=h, j=j: (
                    x - t * 8.28,
                    1.34 * t * sin(9.6 * t),
                    h
                    + 9.74
                    - 0.73 * t
                    + 0.34 * t * sin(8 * t)
                    - (i + j) * 1.35 * (1 - 0.98 * t),
                ),
                color,
            )
    group("05 • Masts, flags and rigging")
    # Display base, perimeter brass inlays and sculpted stands.
    walnut = mat.wood("Piano walnut", (0.028, 0.008, 0.003), (0.13, 0.05, 0.018))
    box("Plinth", (0, 0, -12), (263, 45.5, 2), blue, 0.82)
    for w, d, h, z, r, m in [
        (265, 47, 0.61, -11.16, 0.25, brass),
        (265.3, 47.3, 1.94, -10.15, 0.7, walnut),
        (264, 46.7, 0.36, -9.2, 0.16, brass),
        (266, 47.6, 1.1, -8.68, 0.49, blue),
        (264.4, 46.7, 0.27, -8.1, 0.134, brass),
        (263.91, 46.16, 0.63, -7.86, 0.31, blue),
    ]:
        box("Moulding", (0, 0, z), (w, d, h), m, r)
    for j in [-1, 1]:
        box("Inlay", (0, 21.47 * j, -7.528), (258, 0.16, 0.061), brass, 0.02)
        box("Inlay", (129 * j, 0, -7.528), (0.16, 43, 0.061), brass, 0.02)
    for x in [-85, -43, 0, 43, 85]:
        for a, b, r0, r1, m in [
            (-7.56, -7.14, 5.1, 5, iron),
            (-7.17, -6.67, 4.89, 4.56, brass),
            (-6.7, -6.23, 4.32, 4.32, brass),
            (-6.26, -5.95, 3.89, 3.89, black),
            (-6, -4.58, 3.71, 2.12, brass),
            (-4.59, -2.31, 2.13, 2.13, brass),
            (-4.47, -3.92, 2.47, 2.47, iron),
            (-2.89, -2.34, 2.49, 2.49, iron),
            (-2.34, -1.24, 2.12, 3.6, brass),
            (-1.26, -0.77, 3.87, 3.87, brass),
            (-0.78, 0.24, 4, 4.12, iron),
        ]:
            pole("Lathed pedestal", x, 0, a, b, [r0, r1], m, 32)
    group("06 • Museum stand")
    box(
        "Backdrop",
        (0, 0, -14.1),
        (4000, 4000, 2.2),
        mat.plain("Deep blue", (0.012, 0.025, 0.041), 0.38),
        0.35,
    )
    rig.room(s=0.19)
    rig.area((1.9, -1.8, 3.5), (0, 0, 0.2), (3.1, 1.7), 99, (0.96, 0.84, 0.7))
    rig.area((-1.5, -1.0, 1.65), (0, 0, 0.24), (2, 1.0), 38, (0.39, 0.58, 1))
    rig.area((-0.6, 1.38, 2.22), (0, 0, 0.55), (3, 0.85), 150, (0.33, 0.64, 1))
    group("07 • Studio")
    # Cabinet cutaway — three decks, lit enfilades, exposed machinery.
    for x in [-69, 68]:
        box("Bulkhead", (x, -8, 15.8), (0.46, 16, 26.8), brass)
    for z in [2.85, 14.6, 28.8]:
        box("Deck beam", (-0.5, -8, z), (137, 16, 0.57), cherry, 0.10)
        box("Gilt edge", (-0.5, -16, z), (137, 0.26, 0.28), brass)
    box("Engine back", (-0.5, -7, 8.7), (137, 1, 11.5), iron)
    group("08 • Internal structure")
    # Machinery seen from the starboard service alley.
    enamel = mat.plain("Enamel signs", (0.78, 0.61, 0.31), 0.29)
    teal = mat.metal("Blued steel", (0.071, 0.172, 0.217), 0.36)
    oldgold = mat.metal("Dark gold", (0.51, 0.21, 0.043), 0.36)
    crimson = mat.plain("Merlot velvet", (0.25, 0.008, 0.02), 0.7)
    claret = mat.plain("Carriage leather", (0.166, 0.019, 0.032), 0.46)
    green = mat.plain("Palm green", (0.031, 0.153, 0.078), 0.61)
    opal = emission("Opal glass", (1, 0.615, 0.205), 3.6)
    watch = emission("Cream clock dial", (0.91, 0.665, 0.294), 1.06)

    def disc(n, x, y, z, r, m, h=0.22, k=24):
        line(n, [(x, y + h, z), (x, y, z)], r, m, k)

    def ring(n, x, y, z, r, rd, m, k=35):
        line(
            n,
            [(x + cos(a) * r, y, z + sin(a) * r) for a in np.linspace(0, 2 * pi, k)],
            rd,
            m,
        )

    def wheel(x, y, z, r, color):
        ring("Rim", x, y, z, r, 0.094 * r, color)
        for a in np.arange(5) * pi / 5:
            line(
                "Spoke",
                [(x + j * r * cos(a), y, z + j * r * sin(a)) for j in [-1, 1]],
                r * 0.044,
                color,
            )
        disc("Boss", x, y - 0.085, z, r * 0.24, steel, r * 0.34)
        disc("Cap", x, y - 0.153, z, r * 0.14, brass, 0.19)

    for z in [4.22, 11.69, 12.57, 13.54]:
        line(
            "Manifold",
            [(-68.9, -8.5, z), (67.8, -8.5, z)],
            0.335,
            pipe if z > 12 else brass,
        )
        for xx in np.arange(-67, 67, 7.3):
            line("Joint", [(xx, -8.5, z), (xx + 0.33, -8.5, z)], 0.454, oldgold)
    for x in range(-68, 68, 5):
        box("Steel frame", (x, -8, 8.8), (0.38, 0.4, 11.35), iron)
    for i, x in enumerate([-62.6, -51.95, -40.5, -29.93]):
        r = [2.12, 3.16, 2.68, 2.33][i]
        for dx in [-2.3, 2.3]:
            for z, rad, h, m in [
                (3.08, 2.06, 0.45, brass),
                (3.5, 1.88, 0.87, teal),
                (4.34, 1, 0.37, brass),
                (4.67, 0.53, 4.3, steel),
                (8.37, 1.72, 0.46, brass),
                (8.81, 1.66, 3.39, teal if i % 2 == 0 else pipe),
                (11.81, 1.88, 0.3, brass),
                (12.26, 1.72, 0.45, steel),
                (12.65, 0.81, 0.73, steel),
            ]:
                pole("Cylinder", x + dx, -11.7, z, z + h, rad, m, 20)
            for h in [9.16, 9.67, 10.76, 11.27]:
                pole("Cylinder rib", x + dx, -11.7, h, h + 0.128, 1.75, oldgold, 20)
            sign = 1 if dx > 0 else -1
            line(
                "Bypass",
                [
                    (x + dx, -12, 13.05),
                    (x + dx, -12, 13.59),
                    (x + sign * 3.71, -12, 13.59),
                    (x + sign * 4.45, -12, 12.96),
                    (x + sign * 4.45, -12, 7.16),
                    (x + sign * 4.08, -12, 6.29),
                    (x + dx, -12, 5.8),
                ],
                0.267,
                pipe,
            )
            line(
                "Brace",
                [(x + dx * 1.88, -12.9, 3.39), (x + dx * 0.81, -12.9, 8.61)],
                0.212,
                teal,
            )
            wheel(x + dx * 1.79, -12.48, 8.29, 0.696, brick)
        h = 6.43 + i * 0.14
        wheel(x, -14.72, h, r, brass)
        ring("Flywheel", x, -14.59, h, r - 0.41, 0.093, oldgold)
        u = 1.03 * i
        line(
            "Connecting rod",
            [
                (x + 2.2, -14.99, 8.33),
                (x + cos(u) * r * 0.6, -14.99, h + sin(u) * r * 0.6),
            ],
            0.17,
            steel,
        )
        disc(
            "Crankpin",
            x + cos(u) * r * 0.6,
            -15.16,
            h + sin(u) * r * 0.6,
            0.33,
            brass,
            0.55,
        )
    group("09 • Steam engines")
    for i, x in enumerate([-18, -7, 4, 15, 26, 37, 48]):
        z = 7.75
        line("Steam drum", [(x, -7.5, z), (x, -13.5, z)], 4.41, teal, 40)
        disc("Lid", x, -13.75, z, 4.36, pipe, 0.32, 40)
        disc("Lid", x, -13.92, z, 4.02, iron, 0.22, 40)
        ring("Rim", x, -13.98, z, 3.82, 0.102, brass)
        for a in np.arange(14) * pi / 7:
            disc(
                "Rivet",
                x + cos(a) * 3.54,
                -14.08,
                z + sin(a) * 3.54,
                0.123,
                brass,
                0.22,
                8,
            )
        for j, dx in enumerate([-2.09, 0, 2.09]):
            disc("Firebox", x + dx, -14.28, 6.38, 1.018, brass, 0.53)
            disc("Furnace mouth", x + dx, -14.39, 6.38, 0.851, wire)
            if (i * 4 + j) % 7 != 1:
                disc(
                    "Coals",
                    x + dx,
                    -14.44,
                    6.38,
                    0.73,
                    fire if j == 1 or i % 2 else amber,
                )
            for bar in [-0.45, 0, 0.45]:
                box(
                    "Grate",
                    (x + dx + bar, -14.51, 6.38),
                    (0.132, 0.126, 1.54),
                    iron,
                    0.058,
                )
        for dx in [-1.22, 1.22]:
            disc("Hatch", x + dx, -14.11, 8.76, 0.92, pipe)
            disc("Ash", x + dx, -14.21, 8.76, 0.71, black)
            for dh in [-0.34, 0, 0.34]:
                box(
                    "Slat",
                    (x + dx, -14.29, 8.76 + dh),
                    (1.27, 0.154, 0.142),
                    oldgold,
                    0.06,
                )
        disc("Valve", x, -14.12, 10.12, 0.76, brass, 0.33)
        disc("Gauge", x, -14.26, 10.12, 0.592, enamel)
        line(
            "Needle",
            [(x, -14.3, 10.12), (x + 0.35 * cos(i), -14.32, 10.45)],
            0.059,
            black,
        )
        line(
            "Steam line",
            [
                (x, -11, 11.6),
                (x, -11, 12.65),
                (x + 1.1, -11, 13.32),
                (x + 4.66, -11, 13.32),
                (x + 5.35, -11, 12.64),
                (x + 5.35, -11, 3.5),
            ],
            0.371,
            pipe,
        )
        for h in [4.11, 9.97, 12.02]:
            pole("Flange", x + 5.35, -11, h, h + 0.33, 0.58, brass)
        line(
            "Control valve",
            [(x + 5.35, -11, 8.02), (x + 5.35, -14, 8.02)],
            0.181,
            steel,
        )
        wheel(x + 5.35, -14, 8.02, 0.853, brick)
        box("Foundation", (x, -10.81, 3.47), (8.3, 6.27, 0.88), iron, 0.21)
    for dx in [0, 4]:
        x = 57 + dx
        for z in [4.28, 7.26, 10.24]:
            line(
                "Pumping station",
                [
                    (x, -7.55, z),
                    (x, -11, z),
                    (x + 1, -12, z),
                    (x + 5.4, -12, z),
                    (x + 6.2, -11.32, z),
                    (x + 6.2, -9, z),
                ],
                0.52,
                pipe,
            )
            wheel(x + 1.61, -12.9, z, 0.82, brick)
    for x in [55, 64]:
        pole("Accumulator", x, -9, 3.21, 13.32, 1.32, steel, 24)
    for x in np.arange(-62, 68, 11):
        rig.area(
            v((x, -15, 13.8)),
            v((x, -12, 6)),
            (0.081, 0.025),
            0.114,
            (1, 0.387, 0.126) if x >= -19 else (0.39, 0.68, 1),
        )

    group("10 • Boiler room")

    # Distinct vignettes along both passenger decks.
    def chandelier(x, y, z, r):
        pole("Drop", x, y, z - 0.99, z + 0.05, 0.076, brass)
        pole("Shade", x, y, z - 1.68, z - 0.94, [0.55 * r, 0.267 * r], opal, 16)
        pole("Cap", x, y, z - 1.7, z - 1.59, 0.55 * r, brass, 16)

    def palm(x, y, z, h):
        pole("Jardiniere", x, y, z, z + h * 0.317, [h * 0.158, h * 0.217], oldgold, 19)
        pole("Planter rim", x, y, z + h * 0.31, z + h * 0.34, h * 0.222, brass, 19)
        for k in range(11):
            a = k * 2 * pi / 11
            line(
                "Palm",
                [
                    (
                        x + h * t * 0.34 * cos(a),
                        y + h * t * 0.34 * sin(a),
                        z + h * (0.29 + t * (1.35 - 0.035 * k) - 0.65 * t * t),
                    )
                    for t in np.linspace(0, 1, 7)
                ],
                [0.046, 0.088, 0.173, 0.22, 0.214, 0.157, 0.012],
                green,
                5,
            )

    def trunk(x, y, z, w, m, angle=0):
        box("Case", (x, y, z + 0.76), (w, 2, 1.5), m, 0.21, (0, 0, angle))
        a = math.radians(angle)
        for dx in [-0.284 * w, 0.284 * w]:
            box(
                "Strap",
                (x + dx * cos(a), y + dx * sin(a), z + 0.76),
                (0.192, 2.05, 1.54),
                brass,
                0.078,
                (0, 0, angle),
            )
        box(
            "Handle",
            (x + sin(a), y - cos(a), z + 0.94),
            (0.72, 0.22, 0.24),
            oldgold,
            0.09,
            (0, 0, angle),
        )

    def table_lamp(x, y, z):
        pole("Lamp foot", x, y, z, z + 0.123, 0.54, brass)
        pole("Stem", x, y, z + 0.08, z + 1.2, 0.098, brass)
        pole("Shade", x, y, z + 0.83, z + 1.78, [0.791, 0.428], opal, 18)

    def chair(x, y, z, color, side):
        for a in [-0.732, 0.732]:
            for b in [-0.721, 0.721]:
                line(
                    "Chair leg",
                    [(x + a, y + b, z), (x + a * 0.89, y + b * 0.89, z + 0.95)],
                    0.098,
                    cherry,
                )
        box("Seat", (x, y, z + 1.03), (1.97, 1.94, 0.537), color, 0.23)
        box(
            "Back",
            (x + side * 0.77, y, z + 2.09),
            (0.54, 1.87, 2.37),
            color,
            0.263,
            (0, side * 6.2, 0),
        )
        for dx in [-0.76, 0.76]:
            pole("Finial", x + side * 0.87, y + dx, z + 1.15, z + 3.29, 0.132, oldgold)

    def library(x, z):
        box("Cabinet", (x, -9.07, z + 2.69), (8.86, 1.68, 5.56), cherry, 0.16)
        for j in range(4):
            z0 = z + 0.218 + j * 1.328
            box("Shelf", (x, -9.88, z0), (8.77, 0.704, 0.151), brass, 0.064)
            dx = -4.1
            while dx < 3.86:
                w = rng.uniform(0.24, 0.54)
                h = rng.uniform(0.75, 1.17)
                box(
                    "Spine",
                    (x + dx + w / 2, -9.93, z0 + 0.07 + h / 2),
                    (w - 0.038, 0.45, h),
                    rng.choice([blue, crimson, linen, celadon, deck, cherry]),
                    0.047,
                )
                dx += w
        box("Writing desk", (x, -12.41, z + 2.01), (6.61, 2.67, 0.27), deck, 0.092)
        for j in [-1, 1]:
            box(
                "Drawers",
                (x + j * 2.21, -12.34, z + 1),
                (1.72, 2.31, 1.96),
                cherry,
                0.111,
            )
            for h in [0.48, 1.07, 1.64]:
                box(
                    "Pull",
                    (x + j * 2.21, -13.56, z + h),
                    (0.746, 0.164, 0.169),
                    brass,
                    0.08,
                )
        table_lamp(x - 2.25, -12.57, z + 2.14)
        box(
            "Open book",
            (x + 0.24, -12.54, z + 2.196),
            (1.75, 1.128, 0.099),
            ivory,
            0.04,
            (0, 0, -11),
        )

    def suite(x, z, shade):
        box("Headboard", (x - 3.07, -11.34, z + 1.61), (0.45, 4.46, 3.17), cherry, 0.21)
        box("Berth", (x, -11.34, z + 0.72), (6.4, 4.29, 1.44), cherry, 0.14)
        box("Sheets", (x, -11.34, z + 1.63), (6.21, 4.27, 0.73), ivory, 0.32)
        box("Quilt", (x + 0.93, -11.34, z + 1.99), (4.44, 4.42, 0.409), shade, 0.189)
        for dx in [1.39, 2.54]:
            box(
                "Braid", (x + dx, -11.34, z + 2.189), (0.153, 4.44, 0.047), brass, 0.021
            )
        for dy in [-1.01, 1.01]:
            box(
                "Pillow",
                (x - 2.02, -11.34 + dy, z + 2.29),
                (1.68, 1.98, 0.657),
                ivory,
                0.326,
                (0, 13, -6 * dy),
            )
        box("Nightstand", (x - 4.21, -11.65, z + 0.934), (1.74, 1.96, 1.87), deck, 0.11)
        table_lamp(x - 4.2, -11.65, z + 1.87)
        trunk(x + 2.87, -14.47, z, 3.78, claret, 4)
        pole("Coat rack", x + 4.61, -10.61, z, z + 4.61, 0.149, brass)
        pole("Hat brim", x + 4.61, -10.61, z + 4.57, z + 4.72, 1.06, black)
        pole("Top hat", x + 4.61, -10.61, z + 4.69, z + 5.65, 0.686, black)

    def dining(x, z, shade):
        y = -12.44
        pole("Pedestal foot", x, y, z, z + 0.189, 1.41, oldgold)
        pole("Table", x, y, z + 0.18, z + 2.05, 0.411, brass)
        pole("Cloth", x, y, z + 1.76, z + 2.12, [2.67, 2.51], ivory, 36)
        pole("Vase", x, y, z + 2.12, z + 2.94, [0.35, 0.234], celadon)
        for dx in [-1, 0, 1]:
            line(
                "Stem",
                [(x, y, z + 2.73), (x + 0.45 * dx, y, z + 3.44 - 0.19 * abs(dx))],
                0.071,
                green,
            )
            pole(
                "Rose",
                x + 0.45 * dx,
                y,
                z + 3.32 - 0.18 * abs(dx),
                z + 3.66 - 0.18 * abs(dx),
                [0.172, 0.24],
                crimson,
            )
        for j in [-1, 1]:
            chair(x + j * 3.23, y, z, shade, j)
            pole("Plate", x + j * 1.74, y, z + 2.12, z + 2.21, 0.549, enamel, 20)
            box(
                "Napkin",
                (x + j * 1.76, y, z + 2.24),
                (0.738, 0.28, 0.092),
                crimson,
                0.045,
            )
            for dy in [-1, 1]:
                pole(
                    "Glass stem",
                    x + j * 1.284,
                    y + dy,
                    z + 2.12,
                    z + 2.56,
                    0.055,
                    brass,
                )
                pole(
                    "Goblet",
                    x + j * 1.284,
                    y + dy,
                    z + 2.52,
                    z + 2.88,
                    [0.083, 0.198],
                    enamel,
                )

    for i, x in enumerate(range(-62, 67, 11)):
        if i in [5, 6, 7]:
            continue
        for j, z in enumerate([14.91, 22.02]):
            special = i in [1, 8] and j == 1 or i == 10 and j == 0
            suite_room = j == 1 and i in [2, 3, 10, 11] or j == 0 and i in [0, 1]
            wall = [celadon, cherry, blue, deck][(i // 3 + j) % 4]
            box("Paneling", (x, -8, z + 3.225), (11, 0.521, 6.55), wall, 0.122)
            for h in [0.41, 2.26, 5.96, 6.29]:
                box(
                    "Wainscot",
                    (x, -8.36, z + h),
                    (11, 0.23, 0.168),
                    brass if h > 5 else deck,
                    0.043,
                )
            for dx in [-4.86, -2.47, 0, 2.47, 4.86]:
                box(
                    "Panel bead",
                    (x + dx, -8.36, z + 1.25),
                    (0.104, 0.148, 1.87),
                    oldgold,
                    0.035,
                )
            pole("Upright", x - 5.5, -13.42, z, z + 6.51, 0.211, brass)
            for h in [0.02, 5.86]:
                pole("Moulding", x - 5.5, -13.42, z + h, z + h + 0.63, 0.39, ivory)
            if not special:
                for dx in [-1.41, 1.41]:
                    disc("Trim", x + dx, -8.43, z + 4.01, 1.044, brass)
                    disc("Glazing", x + dx, -8.53, z + 4.01, 0.87, blue)
                    disc("Reflection", x + dx, -8.59, z + 4.01, 0.674, teal)
                for dx in [-1, 1]:
                    for k in range(4):
                        pole(
                            "Drapery",
                            x + dx * (2.42 + k * 0.383),
                            -8.67 + 0.099 * (k % 2),
                            z + 2.33,
                            z + 5.93,
                            [0.266, 0.289],
                            crimson if i % 2 else linen,
                        )
            if suite_room:
                box(
                    "Partition",
                    (x + 5.43, -11.68, z + 3.212),
                    (0.242, 7.51, 6.45),
                    cherry,
                    0.085,
                )
                suite(x, z, celadon if i % 2 else crimson)
            elif special:
                library(x, z)
            elif (i, j) in [(11, 0), (0, 1)]:
                for k in [-1, 0, 1]:
                    trunk(
                        x + 3.31 * k,
                        -10.14,
                        z,
                        3.18,
                        [celadon, deck, claret][k + 1],
                        -8 * k,
                    )
                    trunk(
                        x + 3.12 * k,
                        -10.22,
                        z + 1.55,
                        2.81,
                        [claret, linen, blue][k + 1],
                        11 * k,
                    )
                trunk(x - 0.78, -13.62, z, 4.16, deck, -12)
                palm(x + 3.47, -13.48, z, 4.47)
            elif (i, j) in [(9, 0), (4, 1)]:
                box("Settee", (x, -10.98, z + 0.865), (6.85, 2.85, 1.56), claret, 0.61)
                box("Backrest", (x, -9.93, z + 2.08), (6.86, 0.91, 2.66), claret, 0.43)
                for jx in [-1, 1]:
                    box(
                        "Arm",
                        (x + 2.98 * jx, -10.98, z + 1.68),
                        (0.94, 2.84, 1.264),
                        claret,
                        0.46,
                    )
                    box(
                        "Cushion",
                        (x + 1.73 * jx, -10.94, z + 2.11),
                        (1.52, 0.592, 1.46),
                        linen,
                        0.29,
                        (-12, 14 * jx, 0),
                    )
                palm(x + 4.44, -12.15, z, 4.29)
                pole("Tea table", x, -13.54, z, z + 1.267, 0.361, brass)
                pole("Table top", x, -13.54, z + 1.26, z + 1.496, 1.698, deck, 24)
                pole("Coffee", x + 0.673, -13.46, z + 1.49, z + 2.16, 0.361, ivory)
            else:
                dining(x, z, crimson if i % 2 else celadon)
            chandelier(x, -11.97, z + 6.55, 1.49)
    group("11 • Passenger rooms and saloons")
    # Double-height entrance hall, clock, two mirrored flights and sweeping rails.
    for x1, x2 in [(-69, -12.5), (20.5, 68)]:
        box("Deck beam", ((x1 + x2) / 2, -8, 21.7), (x2 - x1, 16, 0.57), cherry, 0.1)
        box("Gilt edge", ((x1 + x2) / 2, -16, 21.7), (x2 - x1, 0.26, 0.28), brass)
    box("Hall backing", (4, -6, 21.7), (33, 1, 14), cherry)
    for z in [15.3, 18.77, 26.51, 27.1, 27.78, 28.15]:
        box(
            "Cornice",
            (4, -6.85, z),
            (33, 0.69, 0.304),
            oldgold if z == 26.51 or z == 15.3 else deck,
            0.129,
        )
    for dx in [-14.65, -10.68, -6.71, 6.71, 10.68, 14.65]:
        x = 4 + dx
        box("Alcove", (x, -6.71, 22.61), (3.43, 0.42, 7.21), blue, 0.194)
        for h in [19.33, 25.85]:
            box("Moulding", (x, -6.92, h), (3.18, 0.13, 0.137), brass, 0.06)
        for sign in [-1, 1]:
            box(
                "Moulding",
                (x + sign * 1.51, -6.92, 22.61),
                (0.137, 0.13, 6.69),
                brass,
                0.06,
            )
        disc("Cameo", x, -7.18, 23.26, 1.09, oldgold, 0.28)
        disc("Cameo", x, -7.24, 23.26, 0.934, celadon, 0.11)
        for a in np.arange(8) * pi / 4:
            line(
                "Star",
                [
                    (x + cos(a) * r, -7.31, 23.26 + sin(a) * r)
                    for r in [0.066, 0.81 if abs(sin(a) * cos(a)) < 0.2 else 0.48]
                ],
                0.079,
                brass,
            )
    for x in [-12, -8, -4, 0, 8, 12, 16, 20]:
        pole("Fluted pilaster", x, -7.15, 14.76, 28.47, 0.398, deck, 20)
        for dx in [-0.224, 0, 0.224]:
            pole("Flute", x + dx, -7.475, 15.33, 26.63, 0.058, brass)
        for z in [15.14, 15.34, 25.82, 26.13, 26.47, 26.72, 27.21]:
            pole("Moulding", x, -7.15, z, z + 0.19, 0.536, brass if z < 26.6 else deck)
    for j in [-1, 1]:
        x = 4 + j * 1.04
        box("Door", (x, -7.51, 16.946), (2.06, 0.31, 4.06), deck, 0.145)
        for dz in [-0.96, 0.96]:
            box(
                "Door moulding",
                (x, -7.69, 16.95 + dz),
                (1.54, 0.12, 1.47),
                brass,
                0.057,
            )
            box("Panel", (x, -7.773, 16.95 + dz), (1.34, 0.103, 1.26), cherry, 0.049)
        disc("Knob", 4 + 0.249 * j, -7.93, 16.92, 0.142, brass, 0.26)
    for side in [-1, 1]:
        x0 = 4 + side * 3.24
        rail = []
        for i in range(20):
            x = x0 + side * i * 0.696
            y = -10 - 0.00958 * i * i
            z = 14.946 + i * 0.351
            box("Tread", (x, y, z), (0.781, 4.43, 0.481), deck, 0.059)
            box("Carpet", (x, y, z + 0.199), (0.766, 3.33, 0.171), crimson, 0.061)
            box(
                "Stair rod",
                (x + side * 0.303, y, z + 0.291),
                (0.086, 3.58, 0.089),
                brass,
                0.033,
            )
            pole("Baluster", x, y - 2, z + 0.04, z + 1.69, 0.073, brass)
            for h in [0.51, 1.124]:
                pole("Turning", x, y - 2, z + h, z + h + 0.257, [0.11, 0.139], brass)
            rail.append((x, y - 2, z + 1.67))
        line("Handrail", rail, 0.14, cherry)
        line("Stair skirt", [(x, y, z - 1.82) for x, y, z in rail], 0.29, deck)
        for x, y, z in rail[::19]:
            pole("Newel", x, y, z - 1.57, z + 0.24, 0.283, cherry, 18)
            for h in [-1.3, -0.15, 0.11]:
                pole("Newel band", x, y, z + h, z + h + 0.112, 0.351, brass, 18)
            pole("Globe", x, y, z + 0.18, z + 0.99, [0.27, 0.42], opal, 16)
            pole("Lantern lid", x, y, z + 0.98, z + 1.36, [0.46, 0.012], brass, 16)
        for x in [4 + side * 11, 4 + side * 14.01]:
            pole("Column", x, -8.67, 14.85, 28.65, 0.409, ivory, 18)
            pole("Capital", x, -8.67, 27.72, 28.6, [0.47, 0.94], brass)
            for h in [15.14, 18.14, 26.65, 27.39]:
                pole("Bead", x, -8.67, h, h + 0.202, 0.539, brass, 18)
        for x in [4 + side * 6.3, 4 + side * 12.3]:
            y = -10.73
            pole("Pendant", x, y, 24.98, 28.74, 0.103, brass)
            pole("Bell", x, y, 25.49, 26.02, [0.82, 0.23], brass, 12)
            for a in np.arange(6) * pi / 3:
                u = x + 1.06 * cos(a)
                q = y + 1.06 * sin(a)
                line("Arm", [(x, y, 25.04), (u, q, 25.24), (u, q, 25.63)], 0.092, brass)
                pole("Glass", u, q, 25.58, 26.24, [0.284, 0.339], opal)
                pole("Prism", u, q, 24.71, 25.22, [0.015, 0.171], watch)
            pole("Crystal", x, y, 24.32, 25.11, [0.041, 0.49], opal)
        palm(4 + side * 7.2, -14.29, 14.93, 4.03)
        palm(4 + side * 13.34, -12.2, 14.93, 4.28)
    box("Runner", (4, -11.44, 14.916), (5.36, 7.54, 0.085), crimson, 0.035)
    for x in [1.66, 6.34]:
        box("Border", (x, -11.44, 14.968), (0.12, 7.5, 0.034), brass, 0.01)
    for y, r, m in [
        (-7.45, 3.81, deck),
        (-7.61, 3.55, brass),
        (-7.76, 3.32, black),
        (-8.07, 3.026, watch),
    ]:
        line("Grand clock", [(4, -6.48, 22.74), (4, y, 22.74)], r, m, 64)
    ring("Clock bead", 4, -7.97, 22.74, 3.12, 0.099, brass, 72)
    for a in np.arange(60) * pi / 30:
        line(
            "Tick",
            [
                (4 + sin(a) * r, -8.124, 22.74 + cos(a) * r)
                for r in [2.734 if abs(sin(6 * a)) < 0.01 else 2.831, 2.97]
            ],
            0.031,
            black,
        )
    for i, symbol in enumerate(
        ["XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI"]
    ):
        a = pi * i / 6
        put(
            text(symbol, 0.0092, black),
            v((4 + sin(a) * 2.315, -8.148, 22.74 + cos(a) * 2.315)),
            (90, 0, 0),
        )
    for a, h in [(-0.966, 1.485), (pi / 3, 1.938)]:
        line(
            "Hand",
            [
                (4 + sin(a) * r, -8.214, 22.74 + cos(a) * r)
                for r in [-0.5, 0.48, h - 0.37, h]
            ],
            [0.084, 0.097, 0.12, 0.011],
            black,
        )
    disc("Clock pin", 4, -8.34, 22.74, 0.17, brass, 0.24)
    for z in [19.65, 26.68]:
        for x in [-40.62, 44.1]:
            rig.area(
                v((x, -15.7, z)),
                v((x, -10, z - 3)),
                (0.536, 0.014),
                0.429,
                (1, 0.56, 0.27),
            )
    rig.area(
        v((4, -13.75, 26.71)),
        v((4, -7.56, 19.8)),
        (0.275, 0.018),
        0.194,
        (1, 0.56, 0.284),
    )
    group("12 • Grand staircase")
    # Clinker-sided lifeboats, thwart benches, canvas and davits.
    for side in [-1, 1]:
        for index, x in enumerate([-68, -55, -42, -29, 21, 34, 47, 60, 71]):
            y = side * 11.51
            uu = np.linspace(-1, 1, 33)
            for sy in [-1, 1]:
                for hei0, hei1, d0, d1, m in [
                    (0, 0.48, 0.12, 0.72, deck),
                    (0.48, 1.6, 0.72, 1, ivory),
                    (1.6, 1.88, 1, 1.06, deck),
                    (1.88, 0, 1.06, 0.12, linen),
                ]:
                    band(
                        "Lifeboat",
                        uu,
                        lambda t, j, x=x, y=y, sy=sy, d0=d0, d1=d1, hei0=hei0, hei1=hei1: (
                            x + 5.13 * t,
                            y
                            + sy
                            * 1.66
                            * (1 - t**2.6 if t > 0 else 1 - (-t) ** 2.6)
                            * [d0, d1][j],
                            42.94 + [hei0, hei1][j] + 0.69 * t**2,
                        ),
                        m,
                    )
                line(
                    "Gunwale",
                    [
                        (
                            x + 5.13 * t,
                            y + sy * 1.76 * (1 - abs(t) ** 2.6),
                            44.81 + 0.69 * t * t,
                        )
                        for t in uu
                    ],
                    0.097,
                    ivory,
                )
            for j in [-1, 1]:
                line(
                    "Davit",
                    [
                        (x + j * 3.88, y + side * 1.83, 42),
                        (x + j * 3.88, y + side * 1.83, 45.74),
                        (x + j * 3.88, y + side * 1.64, 46.36),
                        (x + j * 3.88, y, 47.26),
                    ],
                    0.166,
                    ivory,
                )
                line(
                    "Falls",
                    [(x + j * 3.88, y, 47.3), (x + j * 3.88, y, 43.66)],
                    0.074,
                    wire,
                )
                pole("Block", x + j * 3.88, y, 46.74, 47.27, 0.27, deck)
            for t in [-0.72, -0.45, -0.12, 0.19, 0.48, 0.75]:
                box(
                    "Thwart",
                    (x + 5.12 * t, y, 44.43 + 0.63 * t * t),
                    (0.58, 3 * (1 - abs(t) ** 2.6), 0.17),
                    deck,
                    0.06,
                )
            if index % 3 != 0:
                band(
                    "Canvas",
                    uu,
                    lambda t, j, x=x, y=y: (
                        x + 5.11 * t,
                        y + (j * 2 - 1) * 1.71 * (1 - abs(t) ** 2.6),
                        44.87 + 0.692 * t * t,
                    ),
                    linen,
                )
                for j in [-1, 0, 1]:
                    line(
                        "Lashing",
                        [
                            (
                                x + j * 2.8,
                                y + dy * (1 - abs(j * 0.55) ** 2.6),
                                45.0 + 0.2 * j * j - 0.106 * abs(dy),
                            )
                            for dy in [-1.8, 0, 1.8]
                        ],
                        0.052,
                        black,
                    )
        for x in [-106, -115, 106, 115]:
            h = edge(x) + 0.26
            pole("Winch", x, side * 4, h, h + 3.48, 1.32, iron)
            pole("Winch collar", x, side * 4, h + 2.94, h + 3.27, 1.46, brass)
            line(
                "Derrick", [(x, side * 4, h + 3), (x * 0.87, side * 3, 44)], 0.32, deck
            )
            line(
                "Boom",
                [(x, side * 4, h + 3.96), (x * 0.87, side * 3, 44)],
                0.106,
                black,
            )
            line("Block", [(x * 0.87, side * 3, 44), (x * 0.9, 0, 56)], 0.073, wire)
            line(
                "Hoist",
                [(x * 0.87, side * 3, 44), (x * 0.87, side * 3, 38.66)],
                0.06,
                wire,
            )
        for x in [-62, -38, -24, -5, 7, 30, 38, 61, 68]:
            y = side * 5
            pole("Vent", x, y, 45, 48.86, 1.01, ivory)
            pole("Vent skirt", x, y, 45.84, 46.54, [1.56, 1.12], ivory)
            line(
                "Intake",
                [
                    (x, y, 48.5),
                    (x + 0.2, y, 49.22),
                    (x + 0.74, y, 49.65),
                    (x + 1.81, y, 49.87),
                ],
                [1.02, 1.18, 1.28, 1.56],
                ivory,
                24,
            )
            line(
                "Vent interior",
                [(x + 1.81, y, 49.87), (x + 1.87, y, 49.88)],
                1.31,
                brick,
                24,
            )
            line(
                "Lip",
                [
                    (
                        x + 1.83 - 0.277 * cos(a),
                        y + 1.45 * sin(a),
                        49.87 + 1.441 * cos(a),
                    )
                    for a in np.linspace(0, 2 * pi, 32)
                ],
                0.107,
                ivory,
            )
        for x in [-21, -8, 5, 15, 56]:
            y = side * 2.94
            box("Skylight", (x, y, 46.48), (4.41, 2.23, 1.42), ivory, 0.17)
            for j in [-1, 0, 1]:
                box(
                    "Glass roof",
                    (x + 1.4 * j, y, 47.21),
                    (1.11, 1.79, 0.19),
                    blue,
                    0.079,
                )
    for x in [-2, 31]:
        pole("Trunk", x, 0, 45.94, 46.78, 2.28, deck)
        for j in range(9):
            pole(
                "Rooflight",
                x,
                0,
                46.78 + j * 0.17,
                46.78 + (j + 1) * 0.17,
                [
                    2.29 * (1 - (j / 9) ** 2) ** 0.5,
                    2.29 * (1 - ((j + 1) / 9) ** 2) ** 0.5 + 0.001,
                ],
                brass if j == 0 else blue,
                36,
            )
    box("Wheelhouse", (80, 0, 44.3), (8.5, 31.9, 4.63), ivory, 0.5)
    for y in range(-14, 15, 2):
        box(
            "Bridge window",
            (84.27, y, 44.7),
            (0.16, 1.71, 1.98),
            amber if y in [-12, 4] else blue,
        )
    for j in [-1, 1]:
        for x in [77, 79, 81, 83]:
            box("Bridge window", (x, 15.94 * j, 44.67), (1.49, 0.16, 1.82), blue)
        pole(
            "Bridge lantern",
            83,
            15.16 * j,
            47.02,
            48.52,
            0.47,
            amber if j > 0 else celadon,
        )
    box("Bridge roof", (80, 0, 46.79), (9.6, 32.9, 0.54), deck, 0.18)
    for x in [-122, -106, 104, 115, 124]:
        h = edge(x) + 1
        box("Hatch", (x, 0, h), (6.7, 6.7, 1.67), deck, 0.27)
        for dx in np.arange(-2.7, 3, 0.64):
            box("Slat", (x + dx, 0, h + 0.88), (0.38, 6, 0.15), linen, 0.045)
    group("13 • Boat deck")
    # Bronze name painted on the starboard bow.
    for i, c in enumerate("TITANIC"):
        x = [106, 108.36, 110.72, 113.77, 117.1, 119.6, 122.02][i]
        a = math.atan2(depth(x - 0.1) - depth(x + 0.1), 0.2)
        put(
            text(c, 0.038, emission("Gold " + str(i), (1, 0.69, 0.25), 0.75)),
            v((x, -depth(x) - 0.14, edge(x) - 3.38)),
            (90, 0, math.degrees(a)),
        )
    rig.area((0.45, -1.2, 0.25), (0, 0, 0.19), (2.4, 0.34), 10, (0.74, 0.85, 1))
    rig.area(
        (-1.2, 2.9, 2.2),
        (-1, 2.8, -0.12),
        (3.3, 2.1),
        659,
        (0.119, 0.363, 0.59),
        visible=False,
    )

    rig.area((0.83, 0.73, 0.97), (0.72, 0, 0.51), (0.86, 0.29), 10.4, (1, 0.601, 0.251))
    rig.area((-2.07, 0.62, 1.15), (-0.77, 0, 0.417), (0.94, 0.29), 24, (0.537, 0.70, 1))
    for xx in [-63, -28, 6, 40, 69]:
        for j in [-1, 1]:
            pole("Deck lantern", xx, j * 13.57, 42, 44.32, 0.107, brass)
            pole("Light", xx, j * 13.57, 44.32, 44.99, 0.275, lamp)
            pole("Cap", xx, j * 13.57, 44.98, 45.27, [0.382, 0.047], brass)
    group("14 • Name and lights")
    # In Blender, enable the collection in both viewport and render to close the cutaway.
    lid = bpy.data.collections.new("00 • Starboard cover")
    sc = bpy.context.scene
    sc.collection.children.link(lid)

    def transfer(o):
        lid.objects.link(o)
        sc.collection.objects.unlink(o)

    for z0, z1, m in [
        (2.48, 6, ox),
        (6, 9.78, brick),
        (9.78, 10.25, iron),
        (10.25, 13, black),
        (13, 17, sea),
        (17, 20.8, black),
        (20.8, 24.8, sea),
        (24.8, 28.83, black),
    ]:
        transfer(
            box(
                "Side plate",
                (-0.5, -16.21, (z0 + z1) / 2),
                (137.77, 0.22, z1 - z0),
                m,
                0.083,
            )
        )
    for j, z in enumerate([10.25, 13, 17, 20.8, 24.8]):
        transfer(
            line("Panel rib", [(-69.35, -16.32, z), (68.35, -16.32, z)], 0.053, seam)
        )
        for x in np.arange(-68 + 5 * (j % 2), 67, 10.4):
            transfer(
                line(
                    "Panel join",
                    [(x, -16.32, z), (x, -16.32, [13, 17, 20.8, 24.8, 28.8][j])],
                    0.043,
                    seam,
                )
            )
    for x in np.arange(-67, 68, 2.18):
        for z in [15.32, 18.88, 22.87, 26.53]:
            if int(x + 67) % 23 == 3:
                continue
            transfer(line("Scuttle", [(x, -16.3, z), (x, -16.44, z)], 0.42, brass, 12))
            transfer(
                line(
                    "Glass",
                    [(x, -16.44, z), (x, -16.48, z)],
                    0.325,
                    rng.choice([lamp, black, black, black, amber, candle]),
                    12,
                )
            )
    lid.hide_viewport = lid.hide_render = "cam=closed" not in sys.argv
