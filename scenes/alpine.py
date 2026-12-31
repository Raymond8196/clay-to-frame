# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later
"""First light. A displaced alpine ridge with slope-dependent snow and aerial haze."""

import numpy as np
from kit import geo as g, mat, rig

CAMS = {"hero": dict(loc=(0, -19, 3.25), target=(0, 0, 4.99), lens=39, fstop=11)}
DEVELOP = dict(ev=-0.12, bloom=0.19, grain=0.012, vig=0.22)


def build():
    def sky(t, x, y, z, d):
        cloud = t.noise(t.scale(d, (2, 2, 10)), 2.3, 8, 0.63, 0.26)
        c = t.mix(t.rng(z, 0.02, 0.30), (1.9, 0.68, 0.23), (0.045, 0.115, 0.27))
        return t.mix(
            t.rng(cloud, 0.46, 0.69, 0, 0.68),
            c,
            t.mix(t.rng(z, 0.06, 0.32), (2.4, 0.84, 0.32), (0.38, 0.24, 0.32)),
        ), 1.1

    rig.world(sky)
    rig.sun(-89, 6, 14, 2.0, (1, 0.305, 0.094))
    for layer, (y0, height, peak, seed) in enumerate(
        [(9, 7.15, 5, 10), (0, 7.7, -1.75, 23), (-7, 4.45, 5.8, 5)]
    ):
        n, m = (1480, 960) if layer == 1 else (840, 500)
        x, y = np.meshgrid(np.linspace(-14, 14, n), np.linspace(-10, 6, m))
        x, y = x.ravel(), y.ravel()
        p = np.c_[x, y, x * 0 + seed]
        distance = np.hypot(x - peak, y * 1.13)
        relief = g.ridged(p, 0.32, 8, 0.515)
        z = height - distance * 0.91 + 1.25 * g.fbm(p, 0.48, 8, 0.58) + 0.84 * relief
        z = np.maximum(
            z,
            height
            - 1.52
            - abs(y + 0.5) * 0.94
            - 0.24 * abs(x - peak)
            + g.fbm(p, 0.28, 9, 0.54) * 1.7
            + relief * 0.85,
        )
        z += 0.22 * g.fbm(p, 3.55, 6, 0.55) + 0.085 * g.fbm(p, 12, 4, 0.62)
        if layer == 2:
            z -= 0.54
        rock, t, o = mat.new("gneiss")
        pos = t.pos()
        h = t.xyz(pos)[2]
        n1 = t.noise(t.scale(pos, (1.4, 1, 3.6)), 4, 8, 0.64, 0.16)
        n2 = t.noise(pos, 56, 5, 0.63)
        base = t.mix(t.rng(n1, 0.24, 0.66), (0.016, 0.014, 0.02), (0.17, 0.104, 0.078))
        accept = t.m(
            "ADD", t.nz(), t.m("ADD", t.mul(0.67, n1), t.rng(h, 2, 7, -0.36, 0.22))
        )
        snow = t.rng(accept, 0.80, 0.98)
        stone = t.mix(snow, base, t.mix(n2, (0.5, 0.56, 0.67), (0.98, 0.97, 0.92)))
        haze = t.rng(
            h, 1.0, 5.8, 0.22 if layer != 2 else 0.033, 0.21 if layer == 0 else 0.001
        )
        mat.fin(
            t,
            o,
            stone,
            t.rng(n2, 0.2, 0.8, 0.6, 0.86),
            t.bump(n2, 0.48, 0.014, t.bump(n1, 0.72, 0.066)),
            Emission_Color=(0.27, 0.38, 0.66, 1),
            Emission_Strength=haze,
        )
        g.mesh("summit", np.c_[x, y + y0, z], g.gridf(n, m), rock)
