# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""潮汐花火。低机位从椰林边缘望向一座海湾。"""

import bpy
import numpy as np
from numpy import cos, exp, pi, sin

from kit import mat, rig
from kit.geo import fbm, gridf, mesh, ss, tube

ASPECT = 1.6
BOUNCES = 2
CAMS = {
    "hero": {
        "loc": (0, 0, 1.35),
        "target": (0, 100, 16.35),
        "lens": 23.5,
        "fstop": 9,
        "focus": (0, 6, 1),
    },
    "macro": {
        "loc": (-1.6, 2, 1.06),
        "target": (-0.48, 6.56, 0.015),
        "lens": 48,
        "fstop": 10,
    },
}
LESSON_TAGS = ("地形", "云雾", "水", "植被", "逆光", "灯光", "景深", "随机")
SIZES = {"willow": (220, 220, 220)}
MUST_SEE = {"hero": ("willow", "lagoon", "trunk"), "macro": ("lagoon", "beach")}
CONTACT = {"trunk": 0.250165}
REVIEW_REGIONS = {
    "hero": {
        "金色主花与上缘": (0.343, 0, 0.71, 0.55),
        "椰树与左翼": (0, 0.02, 0.38, 0.69),
        "右翼火星与烟": (0.65, 0.10, 1, 0.65),
        "海平线和倒影": (0.28, 0.50, 1, 0.835),
        "前景沙面": (0, 0.69, 0.52, 1),
        "浪缘与水光": (0.44, 0.755, 1, 1),
    }
}
DEVELOP = {"ev": 0, "bloom": 0.23, "vig": 0.24, "grain": 0.012, "thr": 0.72}
BURSTS = [
    ("willow", (22, 420, 154), 108),
    ("jade", (-139, 500, 133), 65),
    ("rose", (197, 458, 148), 73),
    ("amber", (-64, 390, 75), 34),
    ("silver", (101, 418, 87), 39),
]


def shores(x, y):
    return 0.8 * x + 0.6 * y - 3.56, -0.6 * x + 0.8 * y


def field(x, y, scale=1, octaves=4):
    return fbm(np.stack([x, y, y * 0 + 5.18], -1), scale, octaves, 0.56).reshape(
        x.shape
    )


def sand_height(x, y):
    d, s = shores(x, y)
    return (
        -0.052 * d
        + ss(-1, -2.8, d)
        * (
            0.08 * field(x, y, 1.05, 5)
            + 0.013 * field(x, y, 6.7, 4)
            + 0.007 * sin(24 * s - 5 * d + 3 * field(x, y, 1.25))
        )
        + 0.004 * field(x, y, 6)
    )


def terrain(sand, water):
    for name, material in [("beach", sand), ("lagoon", water)]:
        land = name == "beach"
        y = np.r_[
            np.linspace(1, 10, 460), np.geomspace(10.04, 75 if land else 3200, 286)
        ]
        x, y = np.meshgrid(np.linspace(-1.07, 1.07, 620), y)
        x = x * y
        d, s = shores(x, y)
        if land:
            z = sand_height(x, y)
            attrs = {"strand": d}
        else:
            # The swash rides onto a sloping bed. Crests break at different phases alongshore.
            run = (
                0.31 * sin(1.51 * s + 1)
                + 0.27 * sin(s * 2.6)
                + 0.15 * sin(0.45 * s)
                + 0.13 * field(s, d, 2.3)
            )
            u = d - run
            z = -0.052 * run * (1 - ss(0.3, 2.6, u))
            z += 0.004 * field(x, y, 13, 4) * (1 - ss(0.12, 0.9, u))
            z += 0.015 * exp(-(((u - 0.14) / 0.22) ** 2))
            a = ss(0.13, 2.2, u)
            z += a * (
                0.019 * sin(3.5 * d + 0.64 * s + 0.8 * sin(2 * s))
                + 0.025 * sin(1.87 * d - 0.32 * s)
                + 0.023 * field(s, d * 2, 2)
            )
            z += ss(0.03, 0.65, u) * (
                0.006 * field(s, d * 2, 5.6) + 0.004 * sin(10 * d + 3.6 * s)
            )
            foam = np.zeros_like(x)
            for i, (offset, height, width) in enumerate(
                [
                    (1.38, 0.096, 0.23),
                    (3.96, 0.18, 0.33),
                    (8.8, 0.22, 0.54),
                    (15.7, 0.31, 0.75),
                    (27, 0.4, 1),
                ]
            ):
                a = 0.5 + 0.5 * sin(s * (1.17 - 0.17 * i) + 3.7 * i + sin(0.71 * s))
                v = (
                    d
                    - offset
                    - 0.36 * sin(0.81 * s - i * 1.9)
                    - 0.2 * sin(s * 1.9 + i)
                    - 0.28 * field(s, d, 0.85)
                ) / width
                z += (
                    height
                    * (0.54 + 0.48 * a)
                    * (
                        exp(-((v * np.where(v > 0, 0.63, 1.45)) ** 2))
                        - 0.17 * exp(-(((v + 2) / 1.42) ** 2))
                    )
                )
                foam = np.maximum(
                    foam, (0.46 + 0.63 * a) * exp(-(((v + 0.62) * 0.76) ** 2))
                )
            z += 0.013 * foam * field(x, y, 10) + ss(12, 43, d) * (
                0.076 * sin(d * 1.21 + s * 0.17)
                + 0.047 * sin(0.74 * d - 0.19 * s)
                + 0.068 * field(x, y, 0.44)
            )
            attrs = {"runup": u, "whitecap": foam}
        mesh(
            name,
            np.stack([x, y, z], -1),
            gridf(x.shape[1], len(x)),
            material,
            attrs=attrs,
        )


def cape(m):
    x = np.linspace(-1100, -269, 1400)
    z = ss(-269, -740, x) ** 0.59 * (
        66 + 17 * sin(x * 0.029) + 11 * sin(x * 0.012) + 24 * field(x, x, 0.06, 7)
    ) + 4 * field(x, x, 0.6)
    mesh(
        "point",
        np.stack([np.tile(x, 2), np.full(2 * len(x), 1020), np.r_[0 * x - 12, z]], 1),
        gridf(len(x), 2),
        m,
    )
    x = np.linspace(-125, -51, 750)
    z = ss(-51, -104, x) ** 0.74 * (
        7 + 2 * sin(x * 0.24) + 3 * field(x, x, 0.34, 6)
    ) + 0.44 * field(x, x, 3)
    mesh(
        "grove",
        np.stack([np.tile(x, 2), np.full(2 * len(x), 122), np.r_[0 * x - 4, z]], 1),
        gridf(len(x), 2),
        m,
    )


def palm(m, base=(-7.85, 9), h=5.48, bend=0.66, seed=45):
    rng = np.random.default_rng(seed)
    w = np.linspace(0, 1, 95)
    x, y = base
    sc = h / 5.48
    root = float(sand_height(np.array(x), np.array(y)))
    for az in np.arange(0, 2 * pi, 0.58):
        t = np.linspace(0, 1, 8)
        q = np.array([x, y, root]) + np.outer(0.37 * sc * t, [cos(az), sin(az), -0.15])
        q[:, 2] += sc * (0.15 * (1 - t) ** 2 - 0.067 * t)
        tube("buttress", q, (0.102 - 0.077 * t) * sc, m, 8)
    p = np.stack([x + bend * (1.5 * w - 0.5 * w**3), y + 0.7 * w * sc, root + w * h], 1)
    rad = (0.134 + 0.056 * exp(-w * 17) - 0.059 * w + 0.005 * sin(124 * w)) * sc
    tube("trunk", p, rad, m)
    v = []
    # Each frond carries two rows of drooping, folded leaflets.
    for i in range(22):
        phi = i * 2.39996 + 0.22 * rng.normal()
        u = np.array([cos(phi), sin(phi), 0])
        side = np.array([-sin(phi), cos(phi), 0])
        up = np.array([0, 0, 1])
        spread = (i + 0.7) / 22
        beta = 1.5 - 1.82 * spread + rng.normal() * 0.21
        curve = rng.uniform(1.15, 1.93)
        length = sc * rng.uniform(2.1, 3.2)

        def rib(t, beta=beta, curve=curve, length=length, u=u, up=up):
            a = beta - curve * t
            return (
                p[-1]
                + length
                * (
                    (sin(beta) - sin(a))[..., None] * u
                    + (cos(a) - cos(beta))[..., None] * up
                )
                / curve
            )

        tube("midrib", rib(w[::2]), (0.034 * (1 - w[::2]) + 0.003) * sc, m, 9)
        for sign in (-1, 1):
            t = np.clip((np.arange(53) + rng.random(53) * 0.72) / 62 + 0.13, 0, 1)
            a = beta - curve * t
            tangent = cos(a[:, None]) * u + sin(a[:, None]) * up
            size = (
                (0.08 + 0.39 * sin(t * pi) ** 0.76)
                * sc
                * rng.uniform(0.74, 1.22, (len(t), 1)).ravel()
            )
            cross = side * sign * rng.uniform(0.42, 0.96, (len(t), 1))
            down = up * (rng.uniform(0.32, 1.32, (len(t), 1)) + 0.4 * spread)
            starts = rib(t)
            leaves = []
            for q in (0, 0.33, 0.72, 1):
                pos = starts + size[:, None] * (
                    (cross + tangent * 0.58) * q - down * q**1.55
                )
                width = (
                    (0.021 * (1 - q**2) + 0.0006)
                    * sc
                    * rng.uniform(0.73, 1.3, (len(t), 1))
                )
                leaves.append(
                    np.stack([pos - tangent * width, pos + tangent * width], 1)
                )
            v.append(np.stack(leaves, 1))
    v = np.concatenate(v)
    f = gridf(2, 4) + np.arange(len(v))[:, None, None] * 8
    mesh("pinnae", v, f.reshape(-1, 4), m)


GOLD = (1, 0.42, 0.065)
PEARL = (1, 0.77, 0.49)
RED = (1, 0.014, 0.075)
MINT = (0.018, 1, 0.78)
BLUE = (0.075, 0.27, 1)


def glowing(additive=True):
    m, t, o = mat.new("Incandescence")
    c = t("Attribute", attribute_name="radiance").outputs[0]
    # Only embers have local disc coordinates. Ribbons keep unit gain.
    u, v, _ = t.xyz(t("Attribute", attribute_name="disc").outputs["Vector"])
    gain = t.m("EXPONENT", t.mul(-6, add(t, t.mul(u, u), t.mul(v, v))))
    light = t("Emission", {0: c, 1: gain}).outputs[0]
    if additive:
        light = t("AddShader", {0: light, 1: t("BsdfTransparent").outputs[0]}).outputs[
            0
        ]
    t.l.new(light, o.inputs[0])
    m.cycles.emission_sampling = "NONE"
    return m


def radiant_mesh(name, matl, vertices, faces, rgb):
    obj = mesh(name, vertices, faces, matl, smooth=False)
    data = obj.data.color_attributes.new(
        name="radiance", type="FLOAT_COLOR", domain="POINT"
    )
    rgb = rgb.reshape(-1, 3)
    data.data.foreach_set(
        "color", np.column_stack([rgb, np.ones(len(rgb))]).astype("f").ravel()
    )
    obj.visible_shadow = False
    obj.visible_diffuse = False
    obj.visible_glossy = False
    return obj


def trails(name, m, path, width, rgb):
    direction = np.gradient(path, axis=1)
    side = np.cross(direction, path - [0, 0, 1.35])
    side /= np.maximum(np.linalg.norm(side, axis=2, keepdims=True), 0.0001)
    w = width[..., None] * side
    v = np.stack([path - w, path + w], 2)
    n, k = path.shape[:2]
    f = gridf(2, k) + np.arange(n)[:, None, None] * (2 * k)
    radiant_mesh(name, m, v, f.reshape(-1, 4), np.repeat(rgb, 2, axis=1))


def shell(m, name, pos, radius, n, drop, col, tip, rng, spangle=0.4):
    # A shell of stars disperses in 3D. Drag shortens late portions of the paths.
    dirs = rng.normal(size=(n, 1, 3))
    dirs /= np.linalg.norm(dirs, axis=2, keepdims=True)
    t = np.linspace(0, 1, 64)[None, :, None]
    age = rng.uniform(0.82, 1.055, (n, 1, 1))
    u = age * t
    travel = (1 - exp(-1.73 * u)) / (1 - exp(-1.73))
    speed = rng.normal(1, 0.052, (n, 1, 1))
    phase = rng.uniform(0, 2 * pi, (n, 1, 3))
    twirl = rng.normal(size=(n, 1, 3)) * 0.011
    flutter = twirl * sin(
        u * rng.uniform(5, 14, (n, 1, 1)) + phase
    ) + 0.00165 * rng.normal(size=(n, 64, 3))
    path = pos + radius * (
        dirs * speed * travel + u * flutter + u**2 * [0.035, 0, -drop]
    )
    v = ss(0.36, 0.69, t + rng.normal(0, 0.085, (n, 1, 1)))
    hue = (1 - v) * col + v * tip
    flicker = rng.lognormal(-0.18, 0.62, (n, 64, 1))
    power = ss(0, 0.095, t) * (
        0.35 + exp(-t * 2.7) + 1.8 * exp(-(((t - 0.92) / 0.088) ** 2))
    )
    power = power * flicker * rng.lognormal(0, 0.67, (n, 1, 1))
    power *= 1 - spangle * ss(0.04, 0.38, t) * rng.uniform(0, 1.4, (n, 64, 1)).clip(
        0, 1
    )
    # Breaks in the trails, a short luminous front and a long shower of sub-pixel fragments.
    specks = np.random.default_rng(215 + n + int(radius * 10))
    if name in ("rose", "jade", "heart"):
        power *= 0.05 + 0.94 * ss(0.18, 0.77, t)
    if name == "willow":
        power *= 0.37 + 0.6 * exp(-(((t - 0.35) / 0.24) ** 2))
    power *= 1 - ss(0.15, 0.92, t) * specks.uniform(0.04, 1, (n, 1, 1))
    power *= 1 - ss(0.62, 0.93, t) * 0.8
    fade = specks.uniform(0.65, 1.05, (n, 1, 1))
    power *= 1 - ss(fade - 0.14, fade, t)
    width = (
        0.158
        * (radius / 98) ** 0.33
        * rng.uniform(0.5, 1.46, (n, 1, 1))
        * (0.82 + 0.31 * t)
    )
    trails(name, m, path, width[..., 0], hue * power * 7)
    glitter(
        m,
        path,
        tip if name != "willow" else GOLD,
        specks,
        75 if name == "willow" else 34,
        radius,
        1.98,
    )
    return path


def glitter(m, path, color, rng, count, radius, intensity):
    n, k = path.shape[:2]
    indexes = np.repeat(np.arange(n), count)
    t = rng.uniform(0.13, 1.08, len(indexes))
    h = t * (k - 1)
    j = np.minimum(h.astype(int), k - 2)
    p0 = path[indexes, j]
    p = p0 + (path[indexes, j + 1] - p0) * (h - j)[:, None]
    scatter = rng.exponential(0.014, (len(t), 1)) * radius + 0.055
    p += rng.normal(size=p.shape) * scatter * t[:, None] ** 0.85
    p[:, 2] -= rng.exponential(0.016 * radius, len(t)) * t
    width = rng.lognormal(-1.53, 0.49, len(t)).clip(0.061, 0.6)
    strength = rng.lognormal(0.1, 1.42, (len(t), 1)) * intensity
    strength *= rng.uniform(0.06, 1.4, (n, 1))[indexes]
    luminous_dots("sparks", m, p, width, strength * color)


def fallout(m):
    # Older, wind-drifted shells have shed their continuous streaks.
    rng = np.random.default_rng(117)
    for p, r, n, c in [
        ((15, 430, 155), 101, 170, GOLD),
        ((204, 450, 124), 54, 79, GOLD),
        ((-87, 488, 114), 91, 80, GOLD),
        ((128, 446, 137), 63, 90, RED),
    ]:
        a = rng.normal(size=(n, 1, 3))
        a /= np.linalg.norm(a, axis=2, keepdims=True)
        t = np.linspace(0, 1, 30)[None, :, None]
        f = t * rng.uniform(0.42, 1, (n, 1, 1))
        path = p + r * (
            (0.88 + f * 0.21) * a * rng.normal(1, 0.076, (n, 1, 1))
            + [0.06, 0, -0.56] * f * f
        )
        glitter(m, path, c, rng, 37, r, 1.06)


def launch(m, rng):
    dust = np.random.default_rng(787)
    for j, (x, y) in enumerate(
        [(-131, 492), (-61, 390), (23, 420), (89, 420), (175, 458)]
    ):
        n = [13, 21, 11, 24, 15][j]
        t = np.linspace(0, 1, 52)[None, :, None]
        ang = np.linspace(-1, 1, n)[:, None, None] + rng.normal(0, 0.03, (n, 1, 1))
        scale = rng.uniform(0.65, 1.15, (n, 1, 1)) * [0.7, 1.06, 0.83, 1.25, 0.58][j]
        path = (
            np.array([x, y, 1])
            + t
            * (ang * [27, 0, 0] + [0, 0, 63] - abs(ang) * [0, 0, 23] - t * [0, 0, 14])
            * scale
        )
        path[:, :, 0] = (
            x
            + (path[:, :, 0] - x) * [1.1, 1.33, 1.72, 0.72, 1.72][j]
            + t[..., 0] * [4.8, -4.2, 0, 6.0, -4.5][j]
        )
        path[:, :, 2] *= [0.73, 1.12, 0.66, 1.04, 1.16][j]
        path += rng.normal(0, 0.093, path.shape) * t
        hue = np.where(
            rng.random((n, 1, 1)) > [0.24, 0.8, 0.44, 0.86, 0.29][j], RED, PEARL
        )
        power = rng.lognormal(0.1, 0.85, (n, 52, 1)) * (1 - 0.86 * t)
        trails("bouquet", m, path, (0.124 + t * 0.035)[..., 0], hue * power * 5)
        glitter(m, path, GOLD, dust, 65, 49, 4)
        sky = BURSTS[[1, 3, 0, 4, 2][j]][1]
        path = [x, y, 0] + t * (np.array(sky) - [x, y, 0]) + sin(t * 6.3) * [1.34, 0, 0]
        path += rng.normal(0, 0.16, path.shape)
        trails(
            "ascent",
            m,
            path,
            (0.19 - 0.09 * t)[..., 0],
            GOLD * rng.lognormal(1, 0.95, (1, 52, 1)),
        )


def fireworks(m):
    rng = np.random.default_rng(1337)
    for burst, spec in zip(
        BURSTS,
        [
            (212, 0.32, GOLD, PEARL, 0.65),
            (122, 0.135, PEARL, MINT, 0.25),
            (161, 0.166, GOLD, RED, 0.16),
            (82, 0.31, RED, GOLD, 0.52),
            (108, 0.19, BLUE, PEARL, 0.42),
        ],
    ):
        shell(m, *burst, *spec[:4], rng, spec[-1])
    for (name, p, r), col in zip(BURSTS[:3], (RED, BLUE, PEARL)):
        shell(m, "heart", p, r * 0.46, 90, 0.15, col, col, rng, 0.68)
    centers = np.array([p for name, p, r in BURSTS])
    flares = np.array([PEARL, (0.44, 0.92, 1), (1, 0.43, 0.35), PEARL, (0.56, 0.69, 1)])
    luminous_dots("flash", m, centers, np.array([4, 3.8, 4.25, 1.6, 1.8]), flares * 3.2)
    luminous_dots(
        "flash", m, centers + [0, -0.05, 0], np.array([14, 10, 11, 5, 6]), flares * 0.32
    )
    launch(m, rng)
    fallout(m)


def light_clay():
    rig.world(lambda *_: ((0.34, 0.36, 0.39), 1))
    rig.sun(120, 32, 3, angle=12, col=(1, 1, 1))


def sky(m):
    # A far field of illuminated wind-blown smoke. Its angular extent exceeds both camera frusta.
    a, b = np.meshgrid(np.linspace(-1.05, 1.05, 1150), np.linspace(-0.05, 0.87, 510))
    haze = exp(-np.maximum(b, 0) * 6.1)
    bg = [0.007, 0.014, 0.044] + haze[..., None] * [0.052, 0.062, 0.129]
    bg += exp(-np.maximum(b, 0) * 22)[..., None] * [0.078, 0.029, 0.021]
    n = field(a, b, 7, 6)
    warp = field(a, b, 13, 5)
    x = a + 0.058 * n + 0.017 * warp
    z = b + 0.041 * warp + 0.009 * field(b, a, 27)
    fine = field(x, z, 42, 7)
    mist = field(x, z, 12, 7) + 0.37 * fine
    # The bright kernels are surrounded by separate, translucent-looking wisps.
    smoke = 0.0
    scatter = np.zeros_like(bg)
    for (_, p, r), color in zip(
        BURSTS,
        [
            (1, 0.32, 0.075),
            (0.05, 0.66, 0.92),
            (1, 0.027, 0.14),
            (1, 0.09, 0.05),
            (0.21, 0.24, 1),
        ],
    ):
        cx, cy = p[0] / p[1], p[2] / p[1]
        rad = r / p[1]
        d2 = ((x - cx) ** 2 + (z - cy) ** 2) / rad**2
        halo = exp(-d2 * 3.6) * 0.52 + exp(-d2 * 0.82) * 0.136
        spread = exp(
            -(
                (x - cx + 0.39 * (cy - z) + 0.02) ** 2 / (rad * 0.91) ** 2
                + (z - cy * 0.61) ** 2 / (cy * 0.78) ** 2
            )
            * 1.48
        )
        smoke = smoke + spread
        scatter += halo[..., None] * color
        cloud = exp(
            -((x - cx + 0.4 * (0.06 - z)) ** 2 / 0.009 + (z - 0.058) ** 2 / 0.0057)
        )
        scatter += cloud[..., None] * np.array(color) * 0.32
    smoke = smoke + 0.67 * exp(-(((z - 0.055) / 0.074) ** 2) - (x / 0.55) ** 4)
    density = ss(-0.65, 0.85, mist + 0.12) * np.minimum(1.7, smoke)
    bg = bg * (1 + 0.19 * n[..., None]) + scatter * (0.22 + 1.65 * density[..., None])
    bg += density[..., None] * [0.033, 0.017, 0.044]
    # Smoke fingers from the previous fan, shearing inland in the breeze.
    rng = np.random.default_rng(823)
    for j, cx in enumerate([-0.266, -0.156, 0.055, 0.212, 0.382]):
        h = [0.13, 0.15, 0.2, 0.16, 0.112][j]
        skirt = (abs(a - cx) < 0.183) & (b < h * 1.48)
        height = b[skirt] + 0.006 * mist[skirt]
        side = a[skirt] + 0.011 * warp[skirt] + 0.005 * fine[skirt] - cx + 0.28 * height
        trails = np.zeros_like(side)
        for slope in np.linspace(-0.53, 0.63, 12):
            wind = side - slope * height * (0.76 + height * 3)
            width = rng.uniform(0.0012, 0.004) + 0.024 * abs(height)
            trails += exp(-((wind / width) ** 2)) * (
                1 - ss(0.005, h * rng.uniform(0.77, 1.4), height)
            )
        plume = (0.47 + 0.42 * mist[skirt]).clip(0, 1) * np.sqrt(trails)
        bg[skirt] += plume[..., None] * ([0.089, 0.068, 0.081] + scatter[skirt] * 0.49)
    v = np.stack([a, np.ones_like(b), b], -1) * 1720
    radiant_mesh("_sky", m, v, gridf(a.shape[1], len(a)), bg)


def luminous_dots(name, m, pos, size, color):
    square = np.array([[-1, 0, -1], [-1, 0, 1], [1, 0, 1], [1, 0, -1]], dtype="f")
    v = pos[:, None, :] + size[:, None, None] * square * [1.57, 1, 1.64]
    obj = radiant_mesh(
        name,
        m,
        v,
        np.arange(len(v) * 4).reshape(-1, 4),
        np.broadcast_to(color * 1.46, (len(v), 3)).copy()[:, None, :].repeat(4, 1),
    )
    local = obj.data.attributes.new("disc", "FLOAT_VECTOR", "POINT")
    local.data.foreach_set("vector", np.tile(square[:, [0, 2, 1]], (len(v), 1)).ravel())


def shore_lights(m):
    rng = np.random.default_rng(9997)
    for i in range(14):
        n = rng.integers(8, 42)
        x = rng.normal(rng.uniform(-793, -298), rng.uniform(5, 36), n)
        z = rng.uniform(1, 3.9, n) + rng.exponential(2.7, n) * ss(-310, -550, x)
        pos = np.stack([x, x * 0 + 970, z], 1)
        cols = np.array(
            [(1, 0.39, 0.062), (1, 0.75, 0.38), (0.32, 0.78, 1), (1, 0.048, 0.014)]
        )
        luminous_dots(
            "port",
            m,
            pos,
            rng.uniform(0.12, 0.86, n),
            rng.lognormal(1.7, 1.3, (n, 1))
            * cols[rng.choice(4, n, p=[0.44, 0.33, 0.19, 0.04])],
        )
    for x in [473, 518, 706]:
        a = rng.uniform(-6, 6, 8)
        pos = np.stack([x + a, 0 * a + 985, rng.uniform(1, 3, len(a))], 1)
        luminous_dots(
            "boats",
            m,
            pos,
            rng.uniform(0.24, 0.67, len(a)),
            rng.lognormal(0.56, 0.93, (len(a), 1)) * [1, 0.54, 0.18],
        )
    for x, y in ((-131, 492), (-61, 390), (23, 420), (89, 420), (175, 458)):
        n = 20
        p = np.array([x, y - 2, 1]) + rng.uniform([-7, 0, -0.55], [7, 1, 0.45], (n, 3))
        luminous_dots(
            "barges",
            m,
            p,
            rng.uniform(0.08, 0.48, n),
            rng.lognormal(2.5, 1.67, (n, 1)) * [1, 0.155, 0.02],
        )


def add(t, *values):
    z = values[0]
    for v in values[1:]:
        z = t.m("ADD", z, v)
    return z


def reflected(t, normal, rough):
    # Integrate the fireworks' extended light sources over glossy lobes on the moving water.
    def vec(op, a, b):
        return t("VectorMath", {0: a, 1: b}, operation=op).outputs[0]

    inc = t("NewGeometry").outputs["Incoming"]
    ray = vec("REFLECT", vec("MULTIPLY", inc, (-1, -1, -1)), normal)
    x, y, z = t.xyz(ray)
    inv = t.m("DIVIDE", 1, t.m("MAXIMUM", y, 0.3))
    x, z = t.mul(x, inv), t.mul(z, inv)
    out = (0.0, 0.0, 0.0)

    def spot(x, c, w):
        a = t.mul(add(t, x, -c), 1 / w)
        return t.m("EXPONENT", t.mul(-1, a, a))

    for (_, p, r), color in zip(
        BURSTS,
        [
            (1, 0.38, 0.075),
            (0.016, 0.64, 0.86),
            (1, 0.017, 0.095),
            (1, 0.13, 0.032),
            (0.24, 0.27, 1),
        ],
    ):
        cx, cz = p[0] / p[1], p[2] / p[1]
        w = r / p[1]
        a = t.mul(spot(x, cx, w * 0.78), spot(z, cz, w * 0.83 + 0.045))
        b = t.mul(spot(x, cx, 0.023 + rough), spot(z, 0.134, 0.185))
        c = t.mul(spot(x, cx, 0.013 + rough), spot(z, cz, 0.084))
        power = add(t, t.mul(a, 0.13), t.mul(b, 0.89), t.mul(c, 2.6))
        out = t.mix(1, out, t.mix(1, power, color, "MULTIPLY"), "ADD")
    return out


def glints(t, o, p, nrm, weight, blur):
    c = reflected(t, nrm, blur)
    lamp = t("Emission", {0: c, 1: weight})
    t.l.new(
        t("AddShader", {0: p.outputs[0], 1: lamp.outputs[0]}).outputs[0], o.inputs[0]
    )


def shell_grit():
    # The previous high tide left a thin seam of shell fragments and coarse grains.
    bpy.context.view_layer.update()
    beach = bpy.context.scene.objects["beach"]

    def bed(x, y):
        ok, pt, *_ = beach.ray_cast((x, y, 2), (0, 0, -1))
        if not ok:
            raise ValueError("Shell outside the beach")
        return pt.z

    rng = np.random.default_rng(3200)
    for j, albedo in enumerate(
        [(0.69, 0.51, 0.31), (0.096, 0.057, 0.045), (0.83, 0.72, 0.52)]
    ):
        x = rng.uniform(-7.9, 1.6, 12500)
        y = rng.uniform(2.45, 10.6, len(x))
        d, along = shores(x, y)
        band = exp(
            -(
                ((d + 1.85 + 0.22 * sin(along * 2.28) + 0.15 * field(x, y, 3)) / 0.22)
                ** 2
            )
        )
        mask = (d < -0.54) & (rng.random(len(x)) < 0.21 + band * 0.76) & (x > -0.89 * y)
        x, y = x[mask], y[mask]
        a = np.linspace(0, 2 * pi, 10, endpoint=False)
        theta = rng.uniform(-pi, pi, (len(x), 1))
        rad = rng.lognormal(-4.98, 0.75, (len(x), 1)).clip(0.002, 0.026)
        rad *= 0.58 + 0.65 * band[mask, None]
        if j == 2:
            rad *= 0.64
        major = cos(a) * rad
        minor = sin(a) * rad * rng.uniform(0.36, 0.94, (len(x), 1))
        dx = cos(theta) * major - sin(theta) * minor
        dy = sin(theta) * major + cos(theta) * minor
        level = np.array([bed(px, py) for px, py in zip(x, y)])
        h = rng.uniform(0.15, 0.77, rad.shape) * rad
        rings = []
        for scale, z in [
            (1.04, -0.53),
            (1, 0.25),
            (0.8, 0.59),
            (0.48, 0.8),
            (0.02, 0.88),
        ]:
            variation = rng.uniform(0.88, 1.08, dx.shape) * scale
            rings.append(
                np.stack(
                    [
                        x[:, None] + variation * dx,
                        y[:, None] + variation * dy,
                        level[:, None] + h * (z + rng.normal(0, 0.055, dx.shape)),
                    ],
                    -1,
                )
            )
        # Bury the bottom rim, including on the steep side of a ripple.
        for chip in rings[0]:
            for point in chip:
                point[2] = min(point[2], bed(*point[:2]) - 0.0003)
        faces = gridf(len(a), len(rings), wrap=True) + np.arange(len(x))[
            :, None, None
        ] * len(a) * len(rings)
        mesh(
            "coquina",
            np.stack(rings, 1),
            faces.reshape(-1, 4),
            mat.plain("Shell chips", albedo, 0.6, 0.16),
            smooth=True,
        )


def sand_mat():
    m, t, o = mat.new("Tide marks | sand")
    co = t.pos()
    d = add(
        t,
        t.attr("strand"),
        t.rng(t.noise(co, 2.4, 6), 0.3, 0.7, -0.12, 0.12),
        t.rng(t.noise(co, 0.78, 5), 0.25, 0.72, -0.49, 0.49),
    )
    wet = t.rng(d, -2.61, -1.35)
    polish = t.rng(d, -1.92, -0.45)
    grit = t.noise(co, 385, 3, 0.68)
    patch = t.noise(co, 5, 6, 0.66)
    sand = t.mix(t.rng(patch, 0.21, 0.79), (0.26, 0.134, 0.058), (0.64, 0.46, 0.235))
    sand = t.mix(wet, sand, (0.14, 0.074, 0.039))
    sand = t.tone(sand, 0.99, co, 170, 0.13, 1.9)
    flecks = t.voro(co, 92)
    sand = t.mix(t.rng(flecks, 0.092, 0.035), sand, (0.074, 0.039, 0.014))
    sand = t.mix(t.rng(grit, 0.65, 0.725), sand, (0.056, 0.029, 0.011))
    rough = add(
        t, t.rng(grit, 0.27, 0.73, 0.63, 0.88), t.mul(wet, -0.27), t.mul(polish, -0.275)
    )
    n = t.bump(patch, 0.38, 0.012)
    n = t.bump(t.noise(co, 58, 5, 0.68), t.rng(wet, 0, 1, 0.54, 0.09), 0.004, n)
    n = t.bump(grit, t.rng(wet, 0, 1, 0.57, 0.045), 0.0017, n)
    p = mat.fin(t, o, sand, rough, n, IOR=1.38)
    glints(t, o, p, n, t.mul(0.33, polish, polish), 0.023)
    return m


def ocean_mat():
    m, t, o = mat.new("Swash | spindrift")
    co = t.pos()
    u = t.attr("runup")
    crest = t.attr("whitecap")
    ripple = t.noise(t.scale(co, (0.73, 1.68, 1), (0, 0, 0.87)), 5.4, 4, 0.58)
    cap = t.noise(co, 41, 3, 0.64)
    n = t.bump(ripple, 0.53, 0.04)
    n = t.bump(cap, 0.2, 0.004, n)
    bubbles = t.noise(co, 18, 5, 0.67, 0.25)
    lace = t.noise(co, 4.8, 6, 0.65, 0.31)
    f = add(
        t,
        t.rng(u, -0.09, 0.12, 1, 0.1),
        t.mul(0.71, crest),
        t.rng(u, 0.015, 0.53, 0.42, 0),
        t.rng(lace, 0.25, 0.73, -0.52, 0.51),
        t.rng(bubbles, 0.29, 0.72, -0.32, 0.36),
    )
    foam = t.rng(f, 0.47, 0.76)
    void = t.voro(co, 56)
    froth = t.rng(void, 0.22, 0.36, 0.18, 1)
    foam = t.mul(foam, t.rng(cap, 0.28, 0.57, 0.09, 1), froth)
    water = t.mix(
        t.rng(ripple, 0.24, 0.74), (0.002, 0.012, 0.027), (0.012, 0.065, 0.079)
    )
    water = t.mix(t.rng(crest, 0.18, 0.7), water, (0.038, 0.19, 0.225))
    albedo = t.mix(foam, water, (0.82, 0.88, 0.95))
    rough = add(t, t.rng(ripple, 0.23, 0.76, 0.16, 0.32), t.mul(foam, 0.47))
    p = mat.fin(t, o, albedo, rough, n, IOR=1.34)
    rim = t.rng(u, 0.062, 0.28, 1, 0)
    spill = t.mix(rim, (0.083, 0.085, 0.146), (0.29, 0.25, 0.36))
    t.l.new(t.mix(foam, (0, 0, 0), spill), p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = 1
    glints(t, o, p, n, t.rng(foam, 0, 1, 1.02, 0.065), 0.004)
    return m


def build():
    bpy.context.scene.cycles.use_denoising = True
    bpy.context.scene.cycles.transparent_max_bounces = 56
    m = mat.plain("coconut", (0.042, 0.053, 0.023))
    terrain(sand_mat(), ocean_mat())
    shell_grit()
    cape(mat.plain("Distant land", (0.027, 0.031, 0.048)))
    palm(m)
    palm(m, (-16.4, 23), 5.9, 1.29, 87)
    palm(m, (-17.85, 23.6), 7.3, 0.27, 42)
    palm(m, (-23.7, 32), 6.2, 2.6, 72)
    stars = glowing()
    fireworks(stars)
    shore_lights(stars)
    sky(glowing(additive=False))
    rig.world(lambda *_: ((0.048, 0.077, 0.175), 1))
    rig.sun(143, 19, 1.65, angle=19, col=(1, 0.35, 0.115)).visible_glossy = False
    rig.area(
        (-3.8, 4.9, 1.82), (-1, 3, 0), (2.7, 1.8), 14, (1, 0.53, 0.25), visible=False
    )
    rig.sun(213, 32, 0.42, angle=32, col=(0.4, 0.55, 1)).visible_glossy = False
    organize_scene()


def organize_scene():
    """Keep the editable file navigable, including the procedural reflection graphs."""
    scene = bpy.context.scene
    groups = {
        "01 · 焰火": {
            "flash",
            "willow",
            "jade",
            "rose",
            "amber",
            "silver",
            "bouquet",
            "ascent",
            "sparks",
            "heart",
        },
        "02 · 沙滩与海": {"beach", "coquina", "lagoon"},
        "03 · 椰林": {"trunk", "midrib", "pinnae", "buttress"},
        "04 · 夜空与远岸": {"_sky", "point", "grove", "port", "barges", "boats"},
    }
    for name, parts in groups.items():
        group = bpy.data.collections.new(name)
        scene.collection.children.link(group)
        for obj in list(scene.collection.objects):
            if obj.name.partition(".")[0] in parts:
                group.objects.link(obj)
                scene.collection.objects.unlink(obj)
    for item in [*bpy.data.materials, scene.world]:
        tree = item.node_tree
        if not tree:
            continue
        depths = {}

        def visit(node, depth, depths=depths):
            if depths.get(node, -1) >= depth:
                return
            depths[node] = depth
            for socket in node.inputs:
                for link in socket.links:
                    visit(link.from_node, depth + 1)

        for node in tree.nodes:
            if node.type in {"OUTPUT_MATERIAL", "OUTPUT_WORLD"}:
                visit(node, 0)
        row = {}
        for node, depth in depths.items():
            node.location = (340 - 310 * depth, -row.get(depth, 0))
            row[depth] = row.get(depth, 0) + (
                880 if node.type == "BSDF_PRINCIPLED" else 480
            )
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active
                view.clip_end = 5000
                view.region_3d.view_perspective = "CAMERA"
                view.overlay.show_overlays = False
