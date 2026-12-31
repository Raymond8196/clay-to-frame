# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later
"""Station 07. Modular service tunnel with recessed strip lights and a circular hatch."""

from math import pi, cos, sin
import numpy as np
from kit import geo as g, mat, rig

CAMS = {"hero": dict(loc=(0, -7, 1.06), target=(0, 5, 1.88), lens=24, fstop=8)}
DEVELOP = dict(bloom=0.44, vig=0.3, grain=0.014, ev=-0.94)


def build():
    def lamp(name, rgb, power):
        m, t, o = mat.new(name)
        t.l.new(t("Emission", {0: (*rgb, 1), 1: power}).outputs[0], o.inputs[0])
        return m

    fire = lamp("plasma", (1, 0.095, 0.009), 21)
    ice = lamp("tube", (0.19, 0.7, 1), 9)
    coal = mat.metal("graphite", (0.042, 0.065, 0.088), 0.33, dirt=0.57, s=5)
    steel = mat.metal("hull", (0.18, 0.208, 0.24), 0.34, brushed=(130, 9, 150), s=9)
    chrome = mat.metal("rib", (0.19, 0.205, 0.22), 0.24, s=8)
    amber = mat.painted(
        "safety orange", (0.77, 0.112, 0.019), rough=0.32, wear=0.67, s=5
    )
    deck, t, o = mat.new("deck")
    dirt = t.noise(t.scale(t.pos(), (1, 3, 1)), 2, 7, 0.68, 0.23)
    mat.fin(
        t,
        o,
        t.mix(dirt, (0.038, 0.043, 0.054), (0.125, 0.143, 0.16)),
        t.rng(dirt, 0.31, 0.64, 0.09, 0.43),
        t.bump(t.noise(t.pos(), 128, 4), 0.22, 0.0008),
        Metallic=0.74,
    )

    def box(pos, dim, m, angle=0, r=0.018):
        return g.put(g.rbox("module", dim, m, r), pos, (0, angle, 0))

    def band(y, r, w, d, m):
        for j in range(8):
            if j == 4 and r < 2.5:
                continue
            a = j * pi / 4
            box(
                (r * sin(a), y, 2.42 + r * cos(a)),
                (0.83 * r, d, w),
                m,
                45 * j,
                min(0.024, w * 0.18),
            )

    for i in range(7):
        y = i * 2.7 - 5.4
        band(y, 2.62, 0.18, 2.693, coal)
        band(y - 1.33, 2.43, 0.19, 0.23, chrome)
        band(y - 1.33, 2.318, 0.057, 0.126, coal)
        for sign in [-1, 1]:
            for row in range(3):
                z = 1.78 + row * 0.64
                box((sign * 2.504, y, z), (0.125, 2.36, 0.623), steel)
                box((sign * 2.43, y - 0.81, z), (0.022, 0.30, 0.12), coal)
                for j in range(3):
                    box(
                        (sign * 2.414, y - 0.9 + 0.08 * j, z),
                        (0.015, 0.036, 0.083),
                        amber if row == 1 else chrome,
                    )
                for dy in [-0.44, 0.86]:
                    box((sign * 2.435, y + dy, z), (0.02, 0.018, 0.42), chrome)
            for dy in [-1.07, 1.07]:
                for dz in [-0.24, 0.24]:
                    box((sign * 2.431, y + dy, z + dz), (0.017, 0.035, 0.035), coal)
            for z in [1.34, 3.50]:
                box((sign * 2.265, y, z), (0.17, 2.42, 0.24), coal)
                box(
                    (sign * 2.173, y, z),
                    (0.024, 2.05, 0.047),
                    fire if i % 3 == 1 and z < 2 else ice,
                )
            for z, tilt in [(0.69, -45), (4.15, 45)]:
                box((1.74 * sign, y, z), (1.75, 2.36, 0.13), steel, tilt * sign)
                box(
                    (1.658 * sign, y, z + (0.082 if z < 2 else -0.082)),
                    (0.52, 2.38, 0.11),
                    coal,
                    tilt * sign,
                )
                for j in [-1, 1]:
                    box(
                        (
                            (1.6 + j * 0.103) * sign,
                            y,
                            z + (0.14 + j * 0.103) * (1 if z < 2 else -1),
                        ),
                        (0.09, 2.13, 0.036),
                        chrome if z < 2 else ice,
                        tilt * sign,
                    )
            box((sign * 0.806, y, 0.029), (0.35, 2.68, 0.09), chrome)
            box((sign * 0.735, y, 0.079), (0.047, 2.47, 0.012), amber)
            for j in range(14):
                box(
                    (sign * 0.868, y - 1.17 + j * 0.18, 0.077),
                    (0.16, 0.057, 0.009),
                    coal,
                )
            for z in [1.02, 3.85]:
                g.tube(
                    "conduit",
                    [(2.028 * sign, y - 1.35, z), (2.028 * sign, y + 1.35, z)],
                    0.052,
                    chrome,
                    seg=20,
                )
            for k in range(9):
                box(
                    (sign * 2.425, y + 0.2 + k * 0.055, 2.43),
                    (0.035, 0.028, 0.28),
                    coal,
                )
            box((sign * 2.417, y - 0.12, 1.79), (0.04, 0.45, 0.083), amber)
        box((0, y, -0.026), (1.26, 2.677, 0.17), deck)
        box((0, y, 4.86), (1.67, 2.4, 0.17), steel)
        box((0, y, 4.74), (0.84, 2.18, 0.10), coal)
        for j in range(9):
            box((0, y - 0.92 + j * 0.23, 4.685), (0.76, 0.097, 0.052), chrome)
        if i < 5:
            rig.area((0, y, 4.44), (0, y, 0), (2.7, 1.85), 113, (0.14, 0.58, 1))
    box((0, 10.9, 2.42), (6, 0.24, 6), coal)
    for r, z, d, m in [
        (2.23, 10.73, 0.3, chrome),
        (2.11, 10.56, 0.31, coal),
        (1.94, 10.36, 0.23, amber),
        (1.86, 10.2, 0.15, chrome),
        (1.75, 10.12, 0.1, fire),
        (1.61, 10.03, 0.15, coal),
        (1.53, 9.92, 0.18, steel),
    ]:
        g.put(
            g.lathe(
                "hatch",
                [(0.001, 0), (r, 0, 0.027), (r, d, 0.026), (0.001, d)],
                m,
                seg=160,
            ),
            (0, z, 2.12),
            (90, 0, 0),
        )
    for a in np.arange(32) * pi / 16:
        box(
            (2.027 * sin(a), 10.297, 2.12 + 2.027 * cos(a)),
            (0.18, 0.092, 0.11),
            coal,
            a * 180 / pi,
        )
    box((0, 9.711, 2.12), (0.027, 0.065, 3.05), coal)
    g.put(g.text("07", 0.873, coal, 0.012), (0.63, 9.707, 2.17), (90, 0, 0))
    g.put(g.text("A I R L O C K", 0.128, coal, 0.005), (0.63, 9.708, 1.78), (90, 0, 0))
    box((-0.68, 9.7, 2.1), (0.51, 0.08, 0.22), coal)
    for i in range(5):
        box(
            (-0.84 + i * 0.08, 9.65, 2.1),
            (0.047, 0.02, 0.092),
            ice if i == 0 else amber,
        )
    for s in [-1, 1]:
        for j in range(6):
            box((s * (0.21 + j * 0.092), 9.722, 1.16), (0.054, 0.038, 0.17), coal, 25)
    for s in [-1, 1]:
        rig.area(
            (1.79 * s, 9.69, 2.44), (0, 6.7, 1.55), (0.49, 3.12), 399, (1, 0.096, 0.018)
        )
        rig.area(
            (1.17 * s, 8.8, 1.89), (0, 10, 2.08), (0.3, 2.8), 113, (1, 0.32, 0.078)
        )
    rig.world(lambda *_: ((0.013, 0.024, 0.035), 0.17))
