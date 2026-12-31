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
        t.scale(pos, (2.2, 1, 3.8), rot=(0.07, -0.48, 0.18)), 5, 7, 0.59, 0.21
    )
    mineral = t.noise(pos, 83, 5, 0.59)
    col = t.mix(
        t.rng(striation, 0.26, 0.71), (0.018, 0.023, 0.029), (0.129, 0.096, 0.083)
    )
    snow = t.rng(t.m("ADD", t.attr("pack"), t.mul(0.44, striation)), 0.557, 0.68)
    albedo = t.mix(snow, col, t.mix(mineral, (0.70, 0.78, 0.87), (0.99, 0.988, 0.96)))
    relief = t.rng(snow, 0, 1, 0.003, 0.00018)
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
        flutes += (0.48 - abs(noise(cross, y, f, 4.8))) * 0.235 * 0.505**k
    z += (
        flutes
        + 0.056 * noise(x, y, 4)
        + 0.024 * noise(x, y, 10)
        + 0.011 * noise(x, y, 23)
    )
    # Snow smooths the bottoms of gullies, without filling exposed cliffs.
    step = 26 / (n - 1)
    sm = gaussian_filter(z, 0.041 / step)
    dy, dx = np.gradient(sm, 13 / (m - 1), step)
    grade = np.hypot(dx, dy)
    pack = np.clip(
        1.055
        - 0.472 * grade
        + 0.10 * (z - 4.35)
        + 2.79 * (sm - z)
        + 0.12 * noise(x + 0.17 * y, y, 5.4, 2.8),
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


def vapour(y, level, width, density, seed):
    # A bank of camera-visible wisps. Noise is sampled in world space on
    # separated planes so each band can pass behind a different rock face.
    m, t, o = mat.new("valley mist")
    p = t.pos()
    h = t.xyz(p)[2]
    n = t.noise(t.scale(p, (0.38, 0.45, 1.33)), 1.0, 8, 0.62, 0.34)
    contour = t.m("ADD", h, t.mul(width * 1.64, t.m("SUBTRACT", n, 0.5)))
    dist = t.m("ABSOLUTE", t.m("SUBTRACT", contour, level))
    mask = t.rng(dist, 0.08 * width, width, 1, 0)
    q = t.noise(t.scale(p, (0.68, 0.56, 2.76)), 1.3, 8, 0.62, 0.36)
    opacity = t.rng(t.m("ADD", t.mul(mask, 0.326), q), 0.696, 0.988, 0, density)
    tint = t.mix(t.rng(q, 0.36, 0.64), (0.109, 0.17, 0.30), (0.289, 0.368, 0.54))
    bright = t.mix(t.rng(h, level - 0.4, level + width), tint, (0.77, 0.484, 0.347))
    a = t("BsdfTransparent")
    b = t("Emission", {0: bright, 1: 1})
    out = t("MixShader", {0: opacity, 1: a.outputs[0], 2: b.outputs[0]})
    t.l.new(out.outputs[0], o.inputs[0])
    ob = g.mesh(
        "mist",
        [(-18, y, -3), (18, y, -3), (18, y, 12), (-18, y, 12)],
        [(0, 1, 2, 3)],
        m,
    )
    ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False


def build():
    def sky(t, x, y, z, d):
        cloud = t.noise(t.scale(d, (1, 1, 3.3)), 7.3, 10, 0.65, 0.34)
        c = t.mix(t.rng(z, 0.105, 0.301), (1.25, 0.461, 0.173), (0.026, 0.083, 0.166))
        clouds = t.mix(t.rng(z, 0.128, 0.32), (1.8, 0.59, 0.241), (0.109, 0.119, 0.182))
        sky = t.mix(t.rng(cloud, 0.438, 0.615, 0, 0.85), c, clouds)
        sky = t.mix(
            t.rng(z, 0.176, 0.336, 0, 0.76),
            sky,
            t.mix(cloud, (0.016, 0.047, 0.089), (0.162, 0.238, 0.374)),
        )
        return t.mix(
            t("LightPath").outputs["Is Camera Ray"], (0.067, 0.137, 0.26), sky
        ), 1

    rig.world(sky)
    rig.sun(-76, 4.5, 11, 1.08, (1, 0.245, 0.073))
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
        1840,
        974,
    )
    ridge(
        2,
        -6,
        [(-7, -1, 3.29, 0.62, 0.83, -0.52), (6.8, -1, 3.34, 0.67, 0.91, 0.38)],
        620,
        335,
    )

    # An out-of-frame ridge shades the base before sunrise.
    g.put(
        g.rbox(
            "western ridge",
            (0.2, 60, 8.74),
            mat.plain("shadow caster", (0.03, 0.035, 0.04)),
        ),
        (-20, -7, 0.1),
    )
    for i, (y, h, w, opacity) in enumerate(
        [
            (3.4, 5.53, 1.61, 0.72),
            (-2.4, 4.33, 1.07, 0.29),
            (-4.5, 3.09, 1.48, 0.44),
            (-5.8, 1.64, 1.66, 0.81),
            (-6.25, 2.28, 1.18, 0.46),
        ]
    ):
        vapour(y, h, w, opacity, i)
