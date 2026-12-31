# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later
"""Noon in a limewashed courtyard. Repeated arches, stairs and a shallow pool."""

import math
import numpy as np
from kit import geo as g, mat, rig

CAMS = {"hero": dict(loc=(2.15, -10.6, 2.02), target=(0, 1.8, 1.63), lens=35, fstop=11)}
DEVELOP = dict(ev=-0.35, bloom=0.14, vig=0.12, grain=0.007)


def build():
    def plaster(name, color):
        m, t, o = mat.new(name)
        pos = t.pos()
        n = t.noise(pos, 96, 4)
        mat.fin(
            t,
            o,
            t.tone(t.tone(t.mix(0, color, color), 0.29, pos, 2.3), 0.32, pos, 58),
            t.rng(n, 0.3, 0.7, 0.66, 0.86),
            t.bump(n, 0.4, 0.004),
        )
        return m

    lime = plaster("chalk", (0.93, 0.82, 0.63))
    peach = plaster("terracotta", (0.74, 0.225, 0.103))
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
    box((0, 3.27, -0.21), (26, 5.7, 0.42))
    for i in range(-4, 2):
        box((i * 0.85, 4.84, 3.54), (0.20, 4.77, 0.25), sand)
    box((0, 6.5, 1.8), (23, 0.42, 3.8))
    for i in range(-4, 2):
        box((i * 0.85, 3.96, 3.77), (0.16, 4.1, 0.22))
    box((-6.0, 2.8, 3.5), (3.1, 6.2, 7), lime)
    box((-5, -1.8, 0.02), (4, 8, 0.22))
    box((5.05, -1.8, -0.1), (4, 8, 0.2))
    for i in range(20):
        h = (i + 1) * 0.18
        box((4.15, -2.86 + i * 0.29, h / 2), (1.95, 0.308, h))
    box((5.43, 0.1, 2.4), (0.65, 7.5, 4.8), peach)
    box((3.38, 3.59, 1.8), (3.90, 1.66, 3.6))
    box((1.85, 2.145, 2.19), (0.84, 0.55, 4.38), peach)
    box((2.72, 2.145, 1.8), (0.9, 0.55, 3.6), peach)
    box((3.048, -0.49, 0.056), (0.33, 4.79, 0.132), sand)
    for i in range(10):
        box((-2.7 + i * 0.592, 0.16, -0.079), (0.588, 0.7, 0.183), sand)
    for d in [-1, 1]:
        box((3.1 * d, -3, -0.39), (0.52, 6.42, 0.8), sand)
    box((0, -3.2, -0.8), (7, 7, 0.27), mat.plain("aqua", (0.032, 0.40, 0.39), 0.66))
    water, t, o = mat.new("wind")
    ripple = t.noise(t.scale(t.pos(), (1, 3, 1)), 3.6, 5, 0.52, 0.19)
    mat.fin(
        t,
        o,
        (0.28, 0.86, 0.83),
        t.rng(ripple, 0.2, 0.8, 0.02, 0.085),
        t.bump(ripple, 0.6, 0.023),
        Transmission_Weight=0.94,
        IOR=1.33,
    )
    box((0, -3.2, -0.19), (6.1, 6.5, 0.14), water)

    def pot(x, y, z, r):
        clay = plaster("earth", (0.55, 0.13, 0.044))
        p = [
            (0.01, 0),
            (0.235, 0, 0.016),
            (0.235, 0.04, 0.016),
            (0.45, 0.42, 0.46),
            (0.24, 0.78, 0.12),
            (0.24, 0.798, 0.008),
            (0.27, 0.81, 0.009),
            (0.27, 0.85, 0.012),
            (0.20, 0.85),
            (0.19, 0.7),
            (0.01, 0.65),
        ]
        g.put(g.lathe("urn", [np.array(q) * r for q in p], clay), (x, y, z))
        leaf = mat.plain("sage", (0.085, 0.19, 0.06), 0.6)
        for k in range(37):
            a = k * 2.4
            b = k / 37
            d = np.array([math.cos(a), math.sin(a), 0])
            v = []
            for f in np.linspace(0, 1, 13):
                center = np.array([x, y, z]) + r * (
                    (0.12 + f**1.6 * (0.12 + b * 0.74)) * d
                    + [0, 0, 0.72 + f * (1.3 - b * 0.5) - b * 0.65 * f**3]
                )
                for i in [-1, 0, 1]:
                    v.append(
                        center
                        + r
                        * (1 - f**2)
                        * (
                            0.078 * i * np.cross(d, [0, 0, 1])
                            + np.array([0, 0, 0.029 * i * i])
                        )
                    )
            g.mesh("agave", v, g.gridf(3, 13), leaf)

    pot(-2.48, 0.63, 0.0, 1.18)
    pot(2.05, 1.13, 0, 0.72)
    rig.world(lambda *_: ((0.14, 0.43, 0.86), 0.74))
    rig.sun(-63, 37, 8, 0.54, (1, 0.875, 0.688))
    # A palm outside the frame casts broken shadows over the plaster.
    shade = mat.plain("palm", (0.04, 0.085, 0.02))
    for a in np.linspace(-1.1, 1.5, 8):

        def spine(f):
            return np.array(
                [
                    -6.92 + 3.4 * f * math.cos(a),
                    -2.46 + f * 2.8 * math.sin(a),
                    6.1 + 1.15 * math.sin(f * 3.9),
                ]
            )

        g.tube("stem", [spine(f) for f in np.linspace(0, 1, 36)], 0.022, shade)
        for f in np.linspace(0.06, 1, 36):
            for sign in [-1, 1]:
                offset = np.array([-math.sin(a), math.cos(a), 0]) * sign
                start = spine(f)
                end = spine(f + 0.14) + offset * (1.1 - f * 0.83) - [0, 0, 0.66]
                g.mesh("frond", [start, spine(f + 0.031), end], [(0, 1, 2)], shade)
