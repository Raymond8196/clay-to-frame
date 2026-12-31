# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later
"""No. 08: a backlit, fluted perfume flacon on a dark lacquer podium."""

from math import pi
import numpy as np
from kit import geo as g, mat, rig

CAMS = {
    "hero": dict(
        loc=(0.097, -0.432, 0.153),
        target=(0, 0, 0.061),
        lens=54,
        fstop=9,
        focus=(0, -0.036, 0.08),
    )
}
DEVELOP = dict(bloom=0.22, grain=0.009, vig=0.32)
BOUNCES = 14


def build():
    brass = mat.metal("polished gold", (0.92, 0.56, 0.19), 0.18, dirt=0.1)
    coal = mat.painted("ebony", (0.009, 0.006, 0.004), rough=0.23, wear=0.16)
    glass = mat.clear("crystal", (0.99, 0.96, 0.89), 1.51, smudge=0.09)
    oil = mat.clear("amber", (0.93, 0.38, 0.067), 1.35, smudge=0.03)
    label = mat.plain("cotton", (0.83, 0.72, 0.48), 0.61)
    ink = mat.plain("ink", (0.012, 0.007, 0.002))

    def spin(name, profile, m, grip=None):
        return g.lathe(
            name, [np.array(p) / 1000 for p in profile], m, seg=192, knurl=grip
        )

    spin("plinth", [(0.01, -50), (86, -50), (86, 0, 1), (0.01, 0)], coal)
    spin("inlay", [(85, -4), (86.2, -4, 0.1), (86.2, -3, 0.1), (85, -3)], brass)
    spin(
        "flacon",
        [
            (0.01, 0),
            (35, 0, 3),
            (35, 78, 4),
            (34, 81, 1),
            (13, 86, 3),
            (12, 92, 1),
            (8, 92),
            (8, 82),
            (31, 77, 3),
            (31, 10, 2),
            (0.01, 10),
        ],
        glass,
        (0.004, 0.078, 72, 0.00125),
    )
    spin("essence", [(0.01, 10.2), (30.8, 10.2, 2), (30.8, 72, 0.4), (0.01, 71.5)], oil)
    spin("neck", [(0.01, 84), (13, 84, 0.6), (13, 96, 0.5), (0.01, 96)], brass)
    spin(
        "lid",
        [(0.01, 96), (20, 96, 1.4), (20, 121, 1.2), (0.01, 121)],
        coal,
        (0.097, 0.12, 86, 0.00048),
    )
    spin(
        "crown",
        [(0.01, 120.85), (18.9, 120.85, 0.2), (18.9, 121.8, 0.25), (0.01, 121.8)],
        brass,
    )
    for name, m, w, h, y in [
        ("rim", brass, 47, 46, 35),
        ("plaque", coal, 45.8, 44.8, 35.58),
        ("paper", label, 43.8, 42.8, 35.95),
    ]:
        g.put(
            g.rbox(name, (w / 1000, 0.001, h / 1000), m, 0.00033), (0, -y / 1000, 0.044)
        )
    for text, z, size in [
        ("N °   0 8", 58, 3.25),
        ("A M B R E", 47, 7.4),
        ("B O I S   D O R É", 39, 2.9),
        ("EAU DE PARFUM", 30, 2.13),
    ]:
        g.put(
            g.text(text, size / 1000, ink, 0.000009),
            (0, -0.03649, z / 1000),
            (90, 0, 0),
        )
    for z in (0.053, 0.034):
        g.put(g.rbox("rule", (0.029, 0.00004, 0.0002), brass, 0.00001), (0, -0.0365, z))
    wall = mat.plain("ochre", (0.20, 0.042, 0.009), 0.83)
    g.put(g.rbox("backdrop", (2, 0.05, 2), wall), (-0.025, 0.29, 0))
    for i in range(8):
        a = np.linspace(0, pi, 120)
        r = 0.105 + i * 0.006
        path = np.c_[r * np.cos(a) - 0.037, a * 0 + 0.184, r * np.sin(a) + 0.003]
        g.tube(
            "arch",
            np.vstack([path[0] - [0, 0, 0.25], path, path[-1] - [0, 0, 0.25]]),
            0.00135,
            brass,
        )
    rig.world(lambda *_: ((0.13, 0.08, 0.045), 0.24))
    rig.area((-0.16, -0.135, 0.22), (0, 0, 0.06), (0.062, 0.21), 2.25, (1, 0.82, 0.57))
    rig.area((0.16, 0.09, 0.125), (0, 0, 0.065), (0.034, 0.18), 3.1, (1, 0.7, 0.32))
    rig.area((-0.075, 0.16, 0.07), (0, 0, 0.04), (0.074, 0.115), 2.5, (1, 0.6, 0.19))
    rig.area(
        (-0.085, 0.18, 0.053), (-0.09, 0.265, 0.03), (0.09, 0.09), 0.65, (1, 0.6, 0.23)
    )
