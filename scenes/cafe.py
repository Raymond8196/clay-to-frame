# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""an afternoon cafe table: cappuccino, croissant, iced latte, book and glasses, chamomile"""

import math, numpy as np, bpy
from mathutils import Matrix, Vector
from kit.geo import *
from kit import mat, rig
from kit.props.book import book
from kit.props.coffee import coffee, glaze, latte as latte, spoon as spoon

ASPECT = 3 / 2
SIZES = {
    "saucer": (0.156, 0.156, 0.019),
    "cup": (0.098, 0.098, 0.062),
    "croissant": (0.150, 0.085, 0.058),
    "tumbler": (0.076, 0.076, 0.135),
}
CONTACT = {
    "saucer": 0.0,
    "plate": 0.0,
    "tumbler": 0.0,
    "vase": 0.0,
    "cover_bottom": 0.0,
}
MUST_SEE = {
    "hero": ("cup", "latte", "croissant", "tumbler", "iced", "cover_top", "spoon"),
    "cup": ("cup", "latte", "spoon"),
    "croissant": ("croissant",),
}
CAMS = {
    "hero": dict(
        loc=(0.035, -0.70, 0.285),
        target=(0.005, 0.03, 0.052),
        lens=50,
        fstop=5.0,
        focus=(-0.045, -0.085, 0.055),
    ),
    "cup": dict(
        loc=(-0.10, -0.36, 0.215),
        target=(-0.050, -0.060, 0.050),
        lens=62,
        fstop=6.3,
        focus=(-0.055, -0.085, 0.060),
    ),
    "croissant": dict(
        loc=(0.10, -0.26, 0.150),
        target=(0.136, -0.010, 0.030),
        lens=62,
        fstop=7.1,
        focus=(0.134, -0.030, 0.045),
    ),
}
DEVELOP = dict(ev=0.0, bloom=0.45)
BOUNCES = 10
LINT_IGNORE = ("_", "room", "flake", "petal")
D2R = math.radians


# ------------------------------------------------------------------ croissant
def croissant():
    nu, na = 900, 520
    u = np.linspace(0, 1, nu)
    a = np.linspace(0, 2 * math.pi, na, endpoint=False)
    uu, aa = [g.ravel() for g in np.meshgrid(u, a, indexing="ij")]
    th = (u - 0.5) * 2.30
    Rs = 0.0740
    C = np.stack([Rs * np.sin(th), Rs * np.cos(th) - Rs * 0.70, 0 * th], 1)
    T = np.stack([np.cos(th), -np.sin(th), 0 * th], 1)
    O = np.stack([np.sin(th), np.cos(th), 0 * th], 1)
    c = np.abs(uu - 0.5) * 2
    sgn = np.sign(uu - 0.5)
    body = 0.0295 * np.clip(1 - c**1.75, 0, 1) ** 0.80 * (
        1 + 0.10 * np.exp(-((c / 0.30) ** 2))
    ) + 0.0052 * np.sqrt(np.clip(1 - c**14, 0, 1))
    # rolled dough: each turn steps down toward the tip; its edge runs slightly slanted round the body
    q0 = np.stack([uu * 6, np.cos(aa), np.sin(aa)], 1)
    turn = (
        c * 3.55 + 0.17 * np.cos(aa + sgn * 0.9) * sgn + 0.09 * fbm(q0, 0.8, 3) + 0.42
    )
    k = np.floor(turn)
    f = turn - k
    step = ss(-0.05, 0.62, f) * (1 - ss(0.955, 1.0, f))
    lam = np.sin((f * 7 + 0.3 * fbm(q0 + 5, 2, 2)) * 2 * math.pi) * ss(0.45, 0.95, f)
    edge = np.exp(-(((f - 0.965) / 0.025) ** 2)) * 0.8 + np.exp(
        -(((f - 0.02) / 0.07) ** 2)
    )
    q = np.stack([uu * 9, np.cos(aa) * 1.4, np.sin(aa) * 1.4], 1)
    r = (
        body * (0.86 + 0.17 * step)
        + 0.00026 * lam * (1 - c)
        + 0.0009 * fbm(q, 0.8, 3) * (1 - 0.6 * c)
        + 0.00030 * fbm(q, 6, 3)
        + 0.00022 * fbm(q, 19, 4)
        - 0.00045
        * np.clip(
            ridged(np.stack([uu * 30, np.cos(aa) * 2.2, np.sin(aa) * 2.2], 1), 1.3, 4)
            - 0.55,
            0,
            1,
        )
        * (1 - c)
    )
    bl, _ = cells(q, 0.55, 8, 2)
    r = r + 0.0004 * np.exp(-((bl[:, 0] / 0.35) ** 2)) * (fbm(q + 3, 1.5, 2) > 0.1)
    si, co_ = np.sin(aa), np.cos(aa)
    up = np.where(si > 0, 0.92, 0.72) * si
    V = (
        np.repeat(C, na, 0)
        + np.repeat(O, na, 0) * (r * co_ * 1.06)[:, None]
        + np.array([0, 0, 1.0]) * (r * up)[:, None]
    )
    V[:, 2] += 0.0 * V[:, 2]
    mn = np.percentile(V[:, 2], 2)
    V[:, 2] = np.where(
        V[:, 2] < mn + 0.004,
        mn + 0.004 * np.tanh((V[:, 2] - mn) / 0.004) * 0.6 + 0.0,
        V[:, 2],
    )
    V[:, 2] -= V[:, 2].min()
    brown = np.clip(
        0.44
        + 0.40 * si
        + 0.34 * (step - 0.55)
        - 0.40 * c**3 * 0
        + 0.25 * fbm(q, 1.3, 4),
        0,
        1,
    )
    o = mesh(
        "croissant",
        V,
        gridf(na, nu, wrap=True),
        None,
        attrs={
            "brown": brown,
            "edge": np.clip(edge * (1 - 0.6 * c), 0, 1),
            "lam": 0.5 + 0.5 * lam,
        },
    )
    m, t, O_ = mat.new("pastry")
    p = t.obj()
    b = t.m(
        "ADD", t.attr("brown"), t.rng(t.noise(p, 120, 7, 0.7), 0.3, 0.7, -0.16, 0.16)
    )
    c_ = t.mix(t.rng(b, 0.10, 0.45), (0.74, 0.47, 0.19), (0.56, 0.250, 0.060))
    c_ = t.mix(t.rng(b, 0.45, 0.85), c_, (0.285, 0.088, 0.018))
    c_ = t.mix(t.rng(b, 0.90, 1.2), c_, (0.095, 0.026, 0.008))
    c_ = t.mix(t.mul(t.attr("edge"), 0.62), c_, (0.78, 0.54, 0.25))
    c_ = t.mix(
        t.rng(t.noise(p, 310, 6, 0.75), 0.60, 0.70, 0, 0.30), c_, (0.80, 0.55, 0.27)
    )
    c_ = t.mix(
        t.rng(t.noise(p, 170, 7, 0.75), 0.62, 0.70, 0, 0.6), c_, (0.12, 0.035, 0.009)
    )
    c_ = t.mix(t.mul(t.rng(t.attr("lam"), 0.35, 0.0), 0.35), c_, (0.20, 0.07, 0.018))
    mat.fin(
        t,
        O_,
        c_,
        t.rng(t.noise(p, 140, 7, 0.7), 0.3, 0.7, 0.29, 0.56),
        t.bump(
            t.noise(p, 1300, 6, 0.72),
            0.45,
            0.00035,
            t.bump(
                t.voro(p, 420, "SMOOTH_F1"),
                0.45,
                -0.0006,
                t.bump(t.noise(p, 230, 7, 0.70), 0.6, 0.0009),
            ),
        ),
        **{
            "Subsurface Weight": 0.18,
            "Subsurface Scale": 0.0018,
            "Coat Weight": 0.22,
            "Coat Roughness": 0.24,
        },
    )
    o.data.materials.append(m)
    put(o, (0.134, -0.006, 0.0084), (0, 0, -16))
    rg = np.random.default_rng(6)
    FL = []
    for i in range(6):
        g = np.linspace(-1, 1, 14)
        X, Y = [z.ravel() for z in np.meshgrid(g, g)]
        w = 0.75 + 0.25 * fbm(np.stack([X + i * 5, Y, 0 * X], 1), 1.2, 3)
        z = 0.35 * X**2 * rg.uniform(-1, 1) + 0.25 * fbm(
            np.stack([X, Y, 0 * X + i], 1), 1.4, 3
        )
        FL.append(
            mesh(
                "flakep",
                np.stack([X * w, Y * w * rg.uniform(0.4, 0.8), z], 1),
                gridf(14, 14),
                m,
                attrs={
                    "brown": np.full(196, rg.uniform(0.2, 0.8)),
                    "edge": 0 * X,
                    "lam": 0 * X + 0.5,
                },
                linked=False,
            )
        )
    n = 95
    an = rg.uniform(0, 6.28, n)
    d = np.abs(rg.normal(0.060, 0.024, n))
    P = np.stack([0.134 + d * np.cos(an), -0.006 + d * np.sin(an) * 0.95, 0 * d], 1)
    rp = np.hypot(P[:, 0] - 0.134, P[:, 1] + 0.002)
    P[:, 2] = np.where(
        rp < 0.070, 0.0088, np.where(rp < 0.098, 0.0095 + (rp - 0.070) * 0.32, 0.0012)
    )
    s = np.exp(rg.normal(-6.55, 0.55, n)).clip(0.0004, 0.0042)
    scatter(
        "flakes",
        P,
        np.stack([rg.normal(0, 0.25, n), rg.normal(0, 0.25, n), an], 1),
        np.stack([s, s, s], 1),
        FL,
    )


# ------------------------------------------------------------------ glass
def iced():
    E = bpy.data.objects.new("_glass", None)
    link(E)
    E.location = (-0.172, 0.112, 0)
    G = mat.clear("tumbler_glass", (0.985, 0.995, 0.99), 1.5, 0.35)
    o = lathe(
        "tumbler",
        [
            (1e-5, 0.0012),
            (0.0270, 0, 0.002),
            (0.0320, 0, 0.0035),
            (0.0345, 0.012, 0.02),
            (0.0380, 0.1335, 0.0008),
            (0.0374, 0.1350, 0.0006),
            (0.0364, 0.1338, 0.0006),
            (0.0325, 0.014, 0.006),
            (0.0290, 0.0105, 0.004),
            (1e-5, 0.0100),
        ],
        G,
        seg=200,
    )
    o.parent = E
    R = lambda z: np.interp(z, [0.0100, 0.0145, 0.1335], [0.0292, 0.0326, 0.0364])
    z = np.linspace(0.0101, 0.1120, 90)
    P = (
        [(1e-5, 0.0101)]
        + [(float(R(q)) + 0.00012, float(q)) for q in z]
        + [(float(R(0.1120)) - 0.0008, 0.1118), (1e-5, 0.1116)]
    )
    l = lathe("iced", P, None, seg=200, seg_f=1)
    l.parent = E
    m, t, O = mat.new("milk_coffee")
    co = t.obj()
    q = t.scale(co, (1, 1, 0.45))
    w = t.m(
        "ADD",
        t.xyz(co)[2],
        t.rng(t.noise(q, 46, 6, 0.62, 1.4), 0.3, 0.7, -0.024, 0.024),
    )
    w = t.m(
        "ADD",
        w,
        t.rng(
            t.noise(t.scale(co, (1, 1, 0.22)), 120, 5, 0.6, 1.0),
            0.3,
            0.7,
            -0.010,
            0.010,
        ),
    )
    c = t.mix(t.rng(w, 0.022, 0.050), (0.80, 0.66, 0.49), (0.52, 0.285, 0.125))
    c = t.mix(t.rng(w, 0.050, 0.088), c, (0.165, 0.058, 0.017))
    c = t.mix(t.rng(w, 0.090, 0.112), c, (0.085, 0.027, 0.009))
    mat.fin(
        t,
        O,
        c,
        t.rng(t.noise(co, 200), 0.3, 0.7, 0.08, 0.18),
        **{"Subsurface Weight": 0.7, "Subsurface Scale": 0.006},
    )
    l.data.materials.append(m)
    I = mat.clear("ice", (0.97, 0.985, 0.99), 1.31, 0.0)
    rg = np.random.default_rng(2)
    for x, y, zz, rot in (
        (-0.012, -0.012, 0.1130, (12, 24, 20)),
        (0.015, -0.008, 0.1165, (38, -14, 65)),
        (0.001, 0.015, 0.1125, (-20, 10, 40)),
        (-0.017, 0.012, 0.1200, (55, 20, 10)),
        (0.013, 0.013, 0.1050, (8, 60, 0)),
    ):
        b = rbox("ice", (0.0215, 0.0205, 0.0200), I, 0.0042, 5)
        sb = b.modifiers.new("ss", "SUBSURF")
        sb.levels = sb.render_levels = 2
        V = coords(b)
        set_coords(
            b, V + np.stack([fbm(V + k * 3 + x, 60, 3) for k in range(3)], 1) * 0.0011
        )
        b.parent = E
        b.location = (x, y, zz)
        b.rotation_euler = [D2R(v) for v in rot]
    ST = mat.metal("straw", (0.72, 0.52, 0.30), 0.20, brushed=(1800, 1800, 30))
    s = tube(
        "straw",
        [(0.012, 0.004, 0.030), (0.0215, 0.010, 0.150), (0.0295, 0.015, 0.215)],
        0.0031,
        ST,
        28,
        cap=False,
    )
    s.parent = E
    so = s.modifiers.new("s", "SOLIDIFY")
    so.thickness = 0.0004
    WA = mat.clear("dew", (1, 1, 1), 1.33, 0.0, 0.96)
    DR = []
    for k in range(4):
        n = 26
        u, v = np.meshgrid(
            np.linspace(0, 2 * math.pi, n, endpoint=False), np.linspace(0, 1, 10)
        )
        r = np.sin(v * math.pi / 2) ** 0.8
        w = 1 + 0.12 * np.sin(u * 2 + k) + 0.07 * np.sin(3 * u + k)
        DR.append(
            mesh(
                "_dewp",
                np.stack(
                    [
                        r * np.cos(u) * w,
                        r * np.sin(u) * w * 1.15,
                        np.cos(v * math.pi / 2) * 0.42,
                    ],
                    -1,
                ).reshape(-1, 3),
                gridf(n, 10, wrap=True),
                WA,
            )
        )
    n = 1500
    a = rg.uniform(0, 6.28, n)
    zz = 0.010 + 0.108 * rg.random(n) ** 0.9
    s = np.exp(rg.normal(-7.75, 0.50, n)).clip(0.00016, 0.0017)
    rr = np.interp(zz, [0.012, 0.1335], [0.0345, 0.0380])
    P = np.stack([rr * np.cos(a), rr * np.sin(a), zz], 1) + np.array([-0.172, 0.112, 0])
    N = np.stack([np.cos(a), np.sin(a), 0 * a - 0.03], 1)
    scatter("_dew", P, align(N, math.pi / 2), np.stack([s, s, s], 1), DR)
    # wet ring where it stood before
    m2 = mat.clear("ring_water", (1, 1, 1), 1.33, 0.0, 0.97)
    u = np.linspace(0, 2 * math.pi, 220)
    u = u[(u < 4.3) | (u > 4.9)]
    rad = 0.0009 * (
        1 + 0.7 * fbm(np.stack([np.cos(u) * 2, np.sin(u) * 2, 0 * u], 1), 1.5, 3)
    ).clip(0.2, 2.0)
    o = tube(
        "_wetring",
        np.stack([-0.122 + 0.0315 * np.cos(u), 0.150 + 0.0315 * np.sin(u), 0 * u], 1),
        rad,
        m2,
        10,
    )
    o.scale = (1, 1, 0.35)


# ------------------------------------------------------------------ flowers
def flowers():
    E = (0.022, 0.190)
    G = mat.clear("amber_glass", (0.62, 0.28, 0.07), 1.5, 0.3, 0.7)
    lathe(
        "vase",
        [
            (1e-5, 0.001),
            (0.0200, 0, 0.002),
            (0.0245, 0, 0.003),
            (0.0255, 0.006, 0.006),
            (0.0255, 0.055, 0.012),
            (0.0130, 0.074, 0.010),
            (0.0125, 0.088, 0.002),
            (0.0148, 0.0895, 0.0010),
            (0.0148, 0.0930, 0.0010),
            (0.0112, 0.0932, 0.0008),
            (0.0104, 0.074, 0.010),
            (0.0232, 0.054, 0.012),
            (0.0232, 0.007, 0.005),
            (1e-5, 0.0055),
        ],
        G,
        seg=160,
    ).location = (*E, 0)
    m, t, o = mat.new("petal_white")
    co = t.obj()
    c = t.mix(
        t.rng(t.noise(t.scale(co, (300, 20, 1)), 1.0, 4), 0.3, 0.7),
        (0.74, 0.72, 0.64),
        (0.88, 0.87, 0.82),
    )
    p = mat.fin(t, o, c, t.rng(t.noise(co, 200), 0.3, 0.7, 0.45, 0.6))
    mat.add_translucent(t, o, p, (0.85, 0.84, 0.72), 0.35)
    PW = m
    m, t, o = mat.new("disc_yellow")
    co = t.obj()
    v = t.voro(co, 900)
    mat.fin(
        t,
        o,
        t.mix(t.rng(v, 0.1, 0.6), (0.72, 0.36, 0.015), (0.36, 0.13, 0.005)),
        t.rng(v, 0, 0.6, 0.6, 0.85),
        t.bump(v, 0.8, -0.0005),
    )
    DY = m
    GR = mat.plain("stem_green", (0.085, 0.135, 0.035), 0.55)
    rg = np.random.default_rng(3)
    PT = []
    for k in range(5):
        a, b = np.meshgrid(np.linspace(0, 1, 12), np.linspace(-1, 1, 7))
        a, b = a.ravel(), b.ravel()
        w = 0.0021 * np.sin(np.pi * np.clip(a, 0.02, 1) ** 0.62 * 0.93) ** 0.6
        PT.append(
            mesh(
                "petalp",
                np.stack(
                    [
                        0.0022 + a * 0.0088,
                        b * w,
                        -0.0022 * a**2 * rg.uniform(0.3, 1.6)
                        + 0.0006 * b**2
                        + rg.uniform(-0.0005, 0.0005) * np.sin(a * 5),
                    ],
                    1,
                ),
                gridf(12, 7),
                PW,
                linked=False,
            )
        )
    pts = []
    rot = []
    scl = []
    for i in range(9):
        an = i * 2.4 + rg.normal(0, 0.3)
        sp = rg.uniform(0.012, 0.050)
        h = rg.uniform(0.120, 0.172)
        tip = np.array([E[0] + sp * math.cos(an), E[1] + sp * math.sin(an), h])
        b = np.array([E[0] - 0.006 * math.cos(an), E[1] - 0.006 * math.sin(an), 0.012])
        n_ = np.array([E[0] + 0.006 * math.cos(an), E[1] + 0.006 * math.sin(an), 0.090])
        u = np.linspace(0, 1, 24)[:, None]
        C = (1 - u) ** 2 * b + 2 * u * (1 - u) * n_ + u**2 * tip
        tube("stalk", C, 0.00075, GR, 8)
        d = tip - C[-3]
        d /= np.linalg.norm(d)
        d = d * 0.55 + UP * 0.35 + np.array([-0.25, -0.35, 0]) + rg.normal(0, 0.12, 3)
        d /= np.linalg.norm(d)
        S = rg.uniform(0.85, 1.2)
        dk = lathe(
            "disc",
            [
                (1e-5, -0.0008),
                (0.0030, -0.0004, 0.0006),
                (0.0036, 0.0008, 0.001),
                (0.0024, 0.0026, 0.0012),
                (1e-5, 0.0032),
            ],
            DY,
            seg=36,
        )
        dk.location = tip
        dk.rotation_euler = align([d])[0]
        dk.scale = (S,) * 3
        M = Matrix.Identity(3)
        from mathutils import Euler

        B = Euler(align([d])[0]).to_matrix()
        npt = rg.integers(13, 18)
        for j in range(npt):
            pts.append(tip)
            rot.append(
                tuple(
                    (
                        B
                        @ Matrix.Rotation(
                            j * 2 * math.pi / npt + rg.normal(0, 0.05), 3, "Z"
                        )
                        @ Matrix.Rotation(rg.normal(0.12, 0.10), 3, "Y")
                    ).to_euler()
                )
            )
            scl.append((S * rg.uniform(0.9, 1.08),) * 3)
        for j in range(5):
            q = C[rg.integers(13, 21)]
            z = rg.uniform(0, 6.28)
            tube(
                "leaflet",
                [
                    q,
                    q + np.array([math.cos(z) * 0.006, math.sin(z) * 0.006, 0.004]),
                    q + np.array([math.cos(z) * 0.013, math.sin(z) * 0.013, 0.005]),
                ],
                [0.0005, 0.0004, 0.0001],
                GR,
                6,
            )
    scatter("petals", np.array(pts), np.array(rot), np.array(scl), PT)


# ------------------------------------------------------------------ table and room
def plate():
    lathe(
        "plate",
        [
            (1e-5, 0.0035),
            (0.050, 0.0035, 0.001),
            (0.052, 0, 0.0008),
            (0.056, 0, 0.001),
            (0.058, 0.0035, 0.0015),
            (0.078, 0.0075, 0.012),
            (0.1010, 0.0190, 0.003),
            (0.1016, 0.0212, 0.0010),
            (0.0996, 0.0214, 0.0010),
            (0.076, 0.0110, 0.012),
            (0.066, 0.0088, 0.006),
            (1e-5, 0.0086),
        ],
        glaze("plate_glaze", (0.165, 0.205, 0.215), 0.25),
        seg=220,
    ).location = (0.134, -0.002, 0)


def table():
    m, t, o = mat.new("marble")
    co = t.obj()
    w = t(
        "VectorMath",
        {
            0: co,
            1: t(
                "VectorMath",
                {
                    0: t(
                        "TexNoise", {"Vector": co, "Scale": 5.0, "Detail": 5.0}
                    ).outputs[1],
                    "Scale": 0.22,
                },
                operation="SCALE",
            ).outputs[0],
        },
        operation="ADD",
    ).outputs[0]
    v = lambda sc, wd, q=w: t.rng(
        t.m("ABSOLUTE", t.m("SUBTRACT", t.noise(q, sc, 4, 0.55, 0.6), 0.5)), 0, wd, 1, 0
    )
    a = t.mul(v(3.1, 0.020), t.rng(t.noise(co, 6, 3), 0.38, 0.62))
    b = t.mul(v(8.5, 0.022), t.rng(t.noise(co, 9, 3), 0.45, 0.65))
    c = t.mix(
        t.rng(t.noise(w, 3.2, 7, 0.62), 0.3, 0.7),
        (0.52, 0.505, 0.48),
        (0.76, 0.745, 0.715),
    )
    c = t.mix(t.mul(a, 0.70), c, (0.20, 0.195, 0.19))
    c = t.mix(t.mul(b, 0.42), c, (0.33, 0.29, 0.23))
    c = t.tone(c, 0.25, co, 90, 0.85, 1.1)
    sm = t.rng(t.noise(co, 13, 7, 0.7, 0.8), 0.35, 0.7)
    cr = t.rng(t.noise(t.scale(co, (3, 60, 1), (0, 0, 0.7)), 7, 3, 0.6), 0.715, 0.735)
    mat.fin(
        t,
        o,
        c,
        t.m("ADD", t.rng(sm, 0, 1, 0.13, 0.27), t.mul(cr, 0.15)),
        t.bump(cr, 0.2, -0.00006),
        **{"Specular IOR Level": 0.5},
    )
    lathe(
        "table_top",
        [
            (1e-5, -0.024),
            (0.418, -0.024, 0.002),
            (0.4215, -0.020, 0.003),
            (0.4215, -0.004, 0.003),
            (0.4180, 0, 0.003),
            (1e-5, 0),
        ],
        m,
        seg=300,
    ).location = (0, 0.10, 0)
    lathe(
        "table_band",
        [
            (0.4205, -0.0225),
            (0.4240, -0.0225, 0.0006),
            (0.4240, -0.0050, 0.0006),
            (0.4205, -0.0050),
        ],
        mat.metal("band_brass", (0.66, 0.47, 0.22), 0.24),
        seg=300,
    ).location = (0, 0.10, 0)
    SG = mat.plain("sugar", (0.82, 0.78, 0.70), 0.7)
    rg = np.random.default_rng(9)
    g = rbox("_grain", (1, 1, 1), SG, 0.12, 2)
    n = 170
    p = np.stack(
        [rg.normal(0.035, 0.020, n), rg.normal(-0.142, 0.011, n), np.full(n, 0.0003)], 1
    )
    s = rg.uniform(0.00028, 0.0006, n)
    scatter(
        "_sugar",
        p,
        rg.uniform(0, 6, (n, 3)),
        np.stack([s, s * rg.uniform(0.7, 1.2, n), s], 1),
        [g],
    )


def room():
    WD = mat.wood(
        "room_floor", (0.060, 0.030, 0.014), (0.205, 0.115, 0.058), 0.45, axis=1, s=3.0
    )
    put(rbox("room_floor", (9, 9, 0.04), WD, 0.003, 2), (0, 2.2, -0.76))
    m, t, o = mat.new("room_wall")
    co = t.obj()
    pn = t.m("PINGPONG", t.mul(t.xyz(co)[0], 1.0), 0.09)
    gr = t.rng(pn, 0.0, 0.006, 1, 0)
    c = t.tone(t.mix(0.0, (0.040, 0.072, 0.060), (0, 0, 0)), 0.4, co, 3, 0.7, 1.2)
    mat.fin(
        t,
        o,
        t.mix(gr, c, (0.010, 0.018, 0.015)),
        t.rng(t.noise(co, 6), 0.3, 0.7, 0.4, 0.6),
        t.bump(gr, 0.6, -0.004),
    )
    put(rbox("room_back", (9, 0.1, 3.6), m, 0.003, 2), (0, 4.1, 1.0))
    CW = mat.wood(
        "room_chair", (0.035, 0.016, 0.008), (0.150, 0.070, 0.030), 0.40, axis=2, s=1.5
    )
    TW = mat.plain("room_top", (0.60, 0.57, 0.52), 0.25)
    LG = mat.metal("room_leg", (0.05, 0.05, 0.05), 0.4)
    rg = np.random.default_rng(4)
    CU = glaze("room_cup", (0.70, 0.66, 0.58), 0.2)
    for x, y in ((-0.75, 1.55), (0.80, 1.75), (0.10, 2.95), (-1.9, 2.9), (1.9, 3.0)):
        lathe(
            "room_table",
            [(1e-5, -0.03), (0.33, -0.03, 0.006), (0.33, 0, 0.006), (1e-5, 0)],
            TW,
            seg=80,
        ).location = (x, y, -0.01)
        tube("room_post", [(x, y, -0.03), (x, y, -0.74)], 0.028, LG, 16)
        lathe(
            "room_c",
            [
                (1e-5, 0),
                (0.03, 0, 0.004),
                (0.045, 0.06, 0.02),
                (0.043, 0.06),
                (1e-5, 0.01),
            ],
            CU,
            seg=40,
        ).location = (x + 0.08, y - 0.06, -0.008)
        for q in (rg.uniform(0.3, 1.0), rg.uniform(3.4, 4.2)):
            c, s = math.cos(q), math.sin(q)
            cx, cy = x + 0.50 * c, y + 0.50 * s
            lathe(
                "room_seat",
                [(1e-5, 0), (0.20, 0, 0.012), (0.20, 0.028, 0.012), (1e-5, 0.028)],
                CW,
                seg=60,
            ).location = (cx, cy, -0.30)
            a = np.linspace(0, math.pi, 40)
            px, py = cx + 0.17 * c, cy + 0.17 * s
            tube(
                "room_hoop",
                np.stack(
                    [
                        px - s * 0.19 * np.cos(a),
                        py + c * 0.19 * np.cos(a),
                        -0.28 + 0.46 * np.sin(a) ** 0.6,
                    ],
                    1,
                ),
                0.013,
                CW,
                14,
            )
            tube(
                "room_hoop2",
                np.stack(
                    [
                        px - s * 0.12 * np.cos(a),
                        py + c * 0.12 * np.cos(a),
                        -0.28 + 0.34 * np.sin(a) ** 0.6,
                    ],
                    1,
                ),
                0.009,
                CW,
                12,
            )
            for k in (-1, 1):
                for j in (-1, 1):
                    tube(
                        "room_l",
                        [
                            (cx + k * 0.13, cy + j * 0.13, -0.30),
                            (cx + k * 0.19, cy + j * 0.19, -0.74),
                        ],
                        0.012,
                        CW,
                        10,
                    )
    m, t, o = mat.new("room_lamp")
    e = t("Emission", {0: (1, 0.60, 0.27, 1), 1: 16.0})
    t.l.new(e.outputs[0], o.inputs[0])
    SH = lathe
    for x, y, z in (
        (-0.72, 1.62, 0.10),
        (0.88, 1.80, 0.10),
        (0.15, 3.0, 0.10),
        (1.75, 3.1, 0.10),
        (-0.62, 3.9, 0.16),
        (-0.05, 3.9, 0.24),
        (0.62, 3.9, 0.13),
        (1.28, 3.9, 0.22),
        (-1.35, 3.9, 0.20),
    ):
        lathe(
            "room_bulb",
            [
                (1e-5, -0.022),
                (0.018, -0.012, 0.006),
                (0.022, 0.004, 0.008),
                (1e-5, 0.026),
            ],
            m,
            seg=30,
        ).location = (x, y, z)
    # window on the left: its bars and a plant outside throw the shadows across the table
    FR = mat.plain("room_frame", (0.045, 0.040, 0.036), 0.5)
    X = -1.35
    for y in np.arange(-0.9, 4.2, 0.46):
        put(rbox("room_mull", (0.05, 0.034, 2.6), FR, 0.004, 2), (X, y + 0.10, 1.05))
    for z in (-0.12, 0.34, 0.80, 1.26, 1.72):
        put(rbox("room_rail", (0.05, 5.6, 0.030), FR, 0.004, 2), (X, 1.6, z))
    m, t, o = mat.new("room_leafshade")
    p = mat.fin(
        t,
        o,
        t.mix(t.rand(), (0.03, 0.07, 0.015), (0.07, 0.13, 0.03)),
        t.rng(t.rand(), 0, 1, 0.4, 0.6),
    )
    g = np.linspace(0, 1, 8)
    V = []
    F = []
    for i in range(8):
        w = 0.034 * math.sin(math.pi * min(0.98, g[i] + 0.02) ** 0.8)
        V += [(g[i] * 0.13, -w, -0.02 * g[i] ** 2), (g[i] * 0.13, w, -0.02 * g[i] ** 2)]
    LF = mesh("_shadeleaf", V, gridf(2, 8), m)
    n = 150
    q = rg.normal(0, 1, (n, 3)) * [0.10, 0.34, 0.30] + [-1.95, 0.95, 0.98]
    s = rg.uniform(0.6, 1.4, n)
    scatter("_shade", q, rg.uniform(0, 6.28, (n, 3)), np.stack([s, s, s], 1), [LF])


def light():
    def sky(t, x, y, z, d):
        out = t.mix(t.rng(z, -0.12, 0.5), (1.05, 0.88, 0.64), (0.70, 0.86, 1.12))
        out = t.mix(t.rng(t.noise(d, 5, 4), 0.45, 0.60), out, (0.32, 0.36, 0.22))
        ins = t.mix(
            t.rng(t.noise(d, 2.4, 4), 0.40, 0.62),
            (0.075, 0.055, 0.040),
            (0.26, 0.185, 0.125),
        )
        return t.mix(t.rng(x, -0.42, -0.55), ins, out), 1.0

    rig.world(sky)
    rig.sun(-122, 29, 12.5, angle=0.75, col=(1, 0.74, 0.46))
    for i in range(3):
        rig.area(
            (-1.30, -0.10 + 0.75 * i, 0.62),
            (0, 0.1, 0.05),
            (0.62, 1.1),
            6.5,
            (1, 0.95, 0.86),
        )
    rig.area((0.95, -0.75, 0.75), (0, 0.05, 0.04), (0.9, 0.7), 2.4, (1, 0.80, 0.60))
    rig.area((0.2, 2.3, 2.2), (0.1, 2.6, -0.4), (3.2, 2.2), 48.0, (1, 0.70, 0.42))
    rig.area((-1.2, 2.6, 0.8), (0.6, 2.8, -0.2), (1.6, 1.4), 30.0, (1, 0.93, 0.82))


def build():
    coffee()
    plate()
    croissant()
    iced()
    book()
    flowers()
    table()
    room()
    light()
