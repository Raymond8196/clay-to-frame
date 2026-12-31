# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later
"""Daybreak. Compressed landscape scale, one scene unit per kilometre."""

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from kit import geo as g, mat, rig

CAMS = {"hero": dict(loc=(0, -19, 3.25), target=(0, 0, 4.99), lens=39, fstop=11)}
DEVELOP = dict(ev=-0.08, bloom=0.22, grain=0.009, vig=0.19)


def rock(layer):
    m, t, o = mat.new("granite and wind-packed snow")
    pos = t.pos()
    h = t.xyz(pos)[2]
    striation = t.noise(
        t.scale(pos, (1, 1, 5.5), rot=(0.08, -0.24, 0.05)), 5, 7, 0.59, 0.21
    )
    mineral = t.noise(pos, 83, 5, 0.59)
    col = t.mix(
        t.rng(striation, 0.26, 0.71), (0.018, 0.023, 0.029), (0.129, 0.096, 0.083)
    )
    snow = t.rng(t.m("ADD", t.attr("pack"), t.mul(0.62, striation)), 0.66, 0.84)
    albedo = t.mix(snow, col, t.mix(mineral, (0.70, 0.78, 0.87), (0.99, 0.988, 0.96)))
    relief = t.rng(snow, 0, 1, 0.004, 0.00014)
    bump = t.bump(mineral, 0.48, relief, t.bump(striation, 0.49, t.mul(relief, 4)))
    veil = t.rng(
        h, 1.4, 6.1, 0.18 if layer == 1 else 0.012, 0.012 if layer == 1 else 0.004
    )
    if layer == 0:
        veil = t.rng(h, 2, 7, 0.47, 0.17)
    mat.fin(
        t,
        o,
        albedo,
        t.rng(mineral, 0.22, 0.75, 0.59, 0.83),
        bump,
        Emission_Color=(0.19, 0.32, 0.57, 1),
        Emission_Strength=veil,
    )
    return m


def ridge(layer, y0, peaks, n, m):
    # Warp the bedrock before carving fins. Long, narrow ribs follow the fall line.
    rng = np.random.default_rng(40 + layer)
    x, y = np.meshgrid(
        np.linspace(-13, 13, n, dtype="f"), np.linspace(-8, 5, m, dtype="f")
    )

    def noise(x, y, scale, stretch=1):
        return map_coordinates(
            rng.standard_normal((384, 384), dtype="f"),
            (x * scale, y * scale / stretch),
            order=1,
            mode="grid-wrap",
        )

    wx = (
        x
        + 0.31 * noise(x, y, 0.58)
        + 0.084 * noise(x, y, 1.43)
        + 0.023 * noise(x, y, 4.2)
    )
    wy = (
        y
        + 0.25 * noise(x, y, 0.46)
        + 0.09 * noise(x, y, 1.65)
        + 0.042 * noise(x, y, 4.85)
    )
    z = np.full_like(x, -100)
    for cx, cy, top, wide, steep, tilt in peaks:
        u = wx - cx - (wy - cy) * tilt
        v = wy - cy
        # The summit is the intersection of unequal rock faces, not a radial cone.
        drop = np.maximum.reduce(
            [
                wide * u + 0.41 * abs(v),
                -wide * 0.84 * u + 0.52 * abs(v),
                -v * steep + abs(u) * 0.19,
                v * 1.2 + abs(u) * 0.24,
            ]
        )
        z = np.maximum(z, top - drop)
    cross = wx * 0.65 + x * 0.35 - 0.32 * y
    flutes = np.zeros_like(x)
    for k in range(6):
        f = 1.78 * 2.04**k
        flutes += (0.48 - abs(noise(cross, y, f, 4.8))) * 0.22 * 0.485**k
    z += (
        flutes
        + 0.056 * noise(x, y, 4)
        + 0.024 * noise(x, y, 10)
        + 0.011 * noise(x, y, 23)
    )
    # Snow smooths the bottoms of gullies, without filling exposed cliffs.
    step = 26 / (n - 1)
    sm = gaussian_filter(z, 0.076 / step)
    dy, dx = np.gradient(sm, 13 / (m - 1), step)
    grade = np.hypot(dx, dy)
    pack = np.clip(
        1.15
        - 0.425 * grade
        + 0.10 * (z - 4.35)
        + 2.05 * (sm - z)
        + 0.09 * noise(x, y, 3.4),
        0,
        1,
    )
    if layer == 2:
        pack *= 0.3
    z += np.maximum(sm - z, 0) * pack * 0.84
    z += 0.013 * noise(x, y, 33) * (1 - 0.92 * pack)
    g.mesh(
        "ridge",
        np.stack([x, y + y0, z], -1),
        g.gridf(n, m),
        rock(layer),
        attrs={"pack": pack},
    )


def build():
    def sky(t, x, y, z, d):
        cloud = t.noise(t.scale(d, (1, 1, 4)), 5.4, 9, 0.61, 0.34)
        c = t.mix(t.rng(z, 0.108, 0.275), (2.45, 0.79, 0.32), (0.023, 0.105, 0.254))
        clouds = t.mix(t.rng(z, 0.095, 0.263), (2.37, 0.91, 0.42), (0.16, 0.185, 0.29))
        sky = t.mix(t.rng(cloud, 0.435, 0.59, 0, 0.83), c, clouds)
        return t.mix(
            t("LightPath").outputs["Is Camera Ray"], (0.108, 0.18, 0.337), sky
        ), 1

    rig.world(sky)
    rig.sun(-71, 4.5, 14, 0.52, (1, 0.349, 0.113))
    ridge(
        0,
        7,
        [
            (i, 0.75 * np.sin(i), 6.9 + 1.05 * np.cos(i * 2.3), 1.03, 0.91, 0.24)
            for i in range(-14, 15, 3)
        ],
        690,
        324,
    )
    ridge(
        1,
        0,
        [
            (-10, 1, 6, 0.83, 1.1, -0.55),
            (-6, 0.15, 5.2, 1, 1, 0.27),
            (-4.03, 0.22, 6.37, 1.3, 0.93, -0.03),
            (-1.45, 0.62, 8.77, 1.01, 1.03, -0.34),
            (-0.55, 1.9, 7.22, 1.32, 1.14, -0.31),
            (1.8, 1.96, 5.67, 0.89, 0.86, -0.5),
            (5.67, 1, 5.05, 0.81, 0.78, -0.42),
            (9, 1, 5.9, 0.76, 0.78, 0.14),
        ],
        1350,
        728,
    )
    ridge(
        2,
        -6,
        [(-7, -1, 3.29, 0.62, 0.83, -0.52), (6.8, -1, 3.34, 0.67, 0.91, 0.38)],
        620,
        335,
    )
