# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

import math

import bpy
import numpy as np

from kit import mat
from kit.geo import cells, fbm, gridf, lathe, link, mesh, ss, tube

D2R = math.radians


def glaze(name, col, speck=0.5):
    m, t, o = mat.new(name)
    co = t.obj()
    c = t.tone(t.mix(0.0, col, (0, 0, 0)), 0.35, co, 34, 0.88, 1.08)
    c = t.mix(
        t.rng(t.noise(co, 1100, 2), 0.70, 0.735, 0, speck), c, (0.10, 0.065, 0.04)
    )
    mat.fin(
        t,
        o,
        c,
        t.rng(t.noise(co, 45, 6), 0.3, 0.7, 0.12, 0.26),
        t.bump(t.noise(co, 95, 4), 0.06, 0.0004),
        **{
            "Subsurface Weight": 0.12,
            "Subsurface Scale": 0.0025,
            "Coat Weight": 0.3,
            "Coat Roughness": 0.05,
        },
    )
    return m


# ------------------------------------------------------------------ coffee
def latte(R, z, E):
    nr, na = 230, 900
    r = np.linspace(0, 1, nr)
    a = np.linspace(0, 2 * math.pi, na, endpoint=False)
    rr, aa = [g.ravel() for g in np.meshgrid(r, a, indexing="ij")]
    x, y = rr * np.cos(aa), rr * np.sin(aa)
    p = np.stack([x, y, 0 * x], 1)
    wx, wy = x + 0.040 * fbm(p, 2.6, 3) + 0.02, y + 0.036 * fbm(p + 7, 2.6, 3)
    # rosetta: milk laid down in arcs, then dragged into leaves by one stroke up the middle
    Y = (wy + 0.70) / 1.38
    ax = np.abs(wx)
    env = 0.60 * np.sin(np.pi * np.clip(Y, 0, 1) ** 0.80) ** 0.72 * (1 - 0.18 * Y)
    ph = (wy + 0.62 * ax**0.85 - 0.34 * np.exp(-((ax / 0.055) ** 2))) * (3.9 + 0.8 * Y)
    tri = np.abs((ph % 1) * 2 - 1)
    duty = 0.40 + 0.16 * Y
    leaf = (
        ss(duty - 0.12, duty + 0.14, 1 - tri - 0.35 * ss(0.10, 0, env - ax))
        * ss(0, 0.05, env - ax)
        * (Y > 0)
        * (Y < 1)
    )
    hx, hy = wx / 0.23, (wy - 0.50) / 0.21
    heart = ss(0.12, -0.10, (hx**2 + (hy - 0.62 * np.abs(hx) ** 0.72) ** 2) - 1.0)
    stem = ss(0.022, 0.010, ax) * ss(-0.78, -0.70, wy) * ss(0.58, 0.46, wy)
    milk = np.clip(np.maximum(leaf, heart) * (1 - 0.0 * stem) + stem * 0.9, 0, 1)
    milk = milk * (1 - ss(0.90, 0.97, rr))
    halo = np.clip(1 - np.abs(milk - 0.5) * 2, 0, 1)
    d, _ = cells(p, 0.026, 4, 2)
    bub = np.exp(-((d[:, 0] / 0.30) ** 2)) * (
        ss(0.86, 0.97, rr) * 0.9 + (fbm(p, 9, 2) > 0.42) * 0.35
    )
    z_ = 0.00022 * milk + 0.0003 * ss(0.93, 1.0, rr) - 0.00022 * bub
    o = mesh(
        "latte",
        np.stack([x * R, y * R, z + z_], 1),
        gridf(na, nr, wrap=True),
        None,
        attrs={"milk": milk, "halo": halo, "bub": bub, "rad": rr},
    )
    m, t, O = mat.new("crema")
    co = t.obj()
    mk, ha, bu, ra = [t.attr(k) for k in ("milk", "halo", "bub", "rad")]
    cr = t.mix(
        t.rng(t.noise(co, 150, 7, 0.7), 0.3, 0.7),
        (0.205, 0.075, 0.018),
        (0.40, 0.185, 0.058),
    )
    cr = t.mix(t.rng(ra, 0.80, 1.0), cr, (0.17, 0.060, 0.015))
    mi = t.mix(
        t.rng(t.noise(co, 260, 5), 0.3, 0.7), (0.76, 0.60, 0.42), (0.86, 0.73, 0.56)
    )
    c = t.mix(mk, cr, mi)
    c = t.mix(t.mul(ha, 0.35), c, (0.52, 0.27, 0.10))
    c = t.mix(t.mul(bu, 0.55), c, (0.62, 0.40, 0.20))
    mat.fin(
        t,
        O,
        c,
        t.rng(t.noise(co, 700, 3), 0.3, 0.7, 0.26, 0.40),
        t.bump(t.noise(co, 2600, 3), 0.15, 0.00005),
        **{
            "Subsurface Weight": 0.5,
            "Subsurface Scale": 0.0016,
            "Coat Weight": 0.25,
            "Coat Roughness": 0.12,
        },
    )
    o.data.materials.append(m)
    o.parent = E
    return o


def coffee():
    E = bpy.data.objects.new("_cupset", None)
    link(E)
    E.location = (-0.055, -0.070, 0)
    E.rotation_euler = (0, 0, D2R(14))
    G = glaze("stoneware", (0.70, 0.655, 0.575), 0.55)

    def L(n, P, m=G, **k):
        o = lathe(n, P, m, seg=200, **k)
        o.parent = E
        return o

    L(
        "saucer",
        [
            (1e-5, 0.0030),
            (0.026, 0.0030, 0.001),
            (0.0275, 0, 0.0008),
            (0.0315, 0, 0.0010),
            (0.0330, 0.0030, 0.0015),
            (0.060, 0.0075, 0.012),
            (0.0775, 0.0165, 0.003),
            (0.0780, 0.0188, 0.0010),
            (0.0762, 0.0190, 0.0010),
            (0.058, 0.0110, 0.012),
            (0.0355, 0.0070, 0.004),
            (0.0300, 0.0062, 0.001),
            (0.0285, 0.0050, 0.0006),
            (1e-5, 0.0050),
        ],
    )
    z = 0.0052
    L(
        "cup",
        [
            (1e-5, z + 0.0035),
            (0.0225, z + 0.0035, 0.0008),
            (0.0235, z, 0.0007),
            (0.0268, z, 0.0009),
            (0.0282, z + 0.0042, 0.0015),
            (0.0425, z + 0.0190, 0.016),
            (0.0485, z + 0.0420, 0.014),
            (0.0490, z + 0.0605, 0.0012),
            (0.0480, z + 0.0618, 0.0009),
            (0.0466, z + 0.0605, 0.0010),
            (0.0455, z + 0.0420, 0.014),
            (0.0395, z + 0.0210, 0.015),
            (0.0200, z + 0.0075, 0.006),
            (1e-5, z + 0.0070),
        ],
    )
    a = np.linspace(-1.50, 1.50, 70)
    X = 0.0430 + 0.0280 * np.cos(a) ** 0.72
    Z = z + 0.0375 + 0.0185 * np.sin(a) - 0.0035 * np.cos(a)
    e = np.linspace(0, 1, 70)
    X[:6] -= np.linspace(0.005, 0, 6)
    w = (
        0.0037
        + 0.0013 * np.exp(-((e / 0.10) ** 2))
        + 0.0013 * np.exp(-(((e - 1) / 0.10) ** 2))
    )
    h = tube("handle", np.stack([X, 0 * X, Z], 1), w, G, 24)
    h.parent = E
    latte(0.0463, z + 0.0520, E)
    sp = spoon()
    sp.parent = E
    sp.location = (0.004, -0.0585, 0.0163)
    sp.rotation_euler = (0, D2R(4.2), D2R(-4))
    # a dried drip on the saucer
    m, t, o = mat.new("coffee_stain")
    co = t.obj()
    mat.fin(
        t,
        o,
        t.mix(t.noise(co, 400, 4), (0.16, 0.065, 0.02), (0.30, 0.14, 0.05)),
        t.rng(t.noise(co, 300), 0.3, 0.7, 0.12, 0.3),
    )
    u = np.linspace(0, 2 * math.pi, 40, endpoint=False)
    for x, y, r in (
        (-0.046, -0.030, 0.0031),
        (-0.052, -0.020, 0.0016),
        (-0.0405, -0.041, 0.0011),
    ):
        q = np.linspace(0, 1, 7)
        V = np.stack(
            [
                np.outer(q, np.cos(u)) * r * (1 + 0.12 * np.sin(3 * u + x * 900)),
                np.outer(q, np.sin(u)) * r,
                np.repeat((0.00035 * np.sqrt(np.clip(1 - q**2, 0, 1)))[:, None], 40, 1),
            ],
            -1,
        ).reshape(-1, 3)
        b = mesh("drip", V, gridf(40, 7, wrap=True), m)
        b.parent = E
        b.location = (x, y, 0.0090 + 0.0 * r)
        b.rotation_euler = (D2R(9) * (-y / 0.055), D2R(9) * (x / 0.055), 0)


def spoon():
    n, k = 150, 28
    u = np.linspace(0, 1, n)
    x = -0.030 + u * 0.140
    bw = 0.0148 * np.sqrt(np.clip(1 - ((x + 0.004) / 0.0262) ** 2, 0, 1)) ** 0.95
    hw = 0.0021 + 0.0033 * ss(0.45, 1, u) ** 1.5
    nk = np.where(
        x > -0.004, 0.0020 * (1 - ss(0.012, 0.05, x)) + hw * ss(0.012, 0.05, x), 0
    )
    w = 0.0010 * np.logaddexp(bw / 0.0010, nk / 0.0010) - 0.0010 * np.log(2) * np.exp(
        -(((x + 0.030) / 0.004) ** 2)
    )
    w = np.maximum(w, 0.0002)
    w[-6:] *= np.linspace(1, 0.45, 6) ** 0.5
    zc = 0.0105 * ss(0.014, 0.055, x) - 0.0040 * ss(0.055, 0.11, x)
    v = np.linspace(-1, 1, k)
    deep = 0.0062 * np.clip(1 - ((x + 0.004) / 0.0262) ** 2, 0, 1)
    V = np.stack(
        [
            np.repeat(x[:, None], k, 1),
            w[:, None] * v,
            zc[:, None]
            - deep[:, None] * (1 - v**2)
            + 0.0005 * (1 - v**2) * (x[:, None] > 0.03),
        ],
        -1,
    ).reshape(-1, 3)
    o = mesh(
        "spoon",
        V,
        gridf(k, n),
        mat.metal("steel", (0.66, 0.655, 0.64), 0.13, dirt=0.25),
    )
    s = o.modifiers.new("s", "SOLIDIFY")
    s.thickness = 0.0013
    s.offset = 0
    b = o.modifiers.new("b", "BEVEL")
    b.width = 0.0005
    b.segments = 3
    b.limit_method = "ANGLE"
    b.angle_limit = D2R(50)
    return o
