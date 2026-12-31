# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""living nature: a cluster of small mushrooms in moss, lit from behind"""

import math, numpy as np, bpy
from mathutils import Matrix, Vector
from kit.geo import *
from kit import mat, rig

CAMS = {
    "hero": dict(
        loc=(-0.045, -0.330, 0.036),
        target=(0.006, 0.0, 0.0425),
        lens=80,
        fstop=5.6,
        focus=(0.004, -0.014, 0.050),
    ),
    "macro": dict(
        loc=(-0.035, -0.170, 0.040),
        target=(0.006, -0.004, 0.045),
        lens=85,
        fstop=6.3,
        focus=(0.004, -0.012, 0.048),
    ),
    "wide": dict(loc=(0.05, -0.50, 0.12), target=(0, 0.02, 0.035), lens=60, fstop=4.0),
}
DEVELOP = dict(ev=0.0, bloom=0.55, thr=0.9)
SIZES = {"cap_0": (0.041, 0.041, 0.018)}
LINT_IGNORE = ("_", "moss", "needle", "fern", "grass", "leaf", "gills")
BOUNCES = 8
MUST_SEE = {
    "hero": ("cap_0", "gills_0", "stem_0"),
    "macro": ("cap_0", "gills_0"),
    "wide": ("cap_0", "stem_0"),
}


def ground(x, y):
    p = np.stack([x, y, 0 * x], 1)
    return (
        0.012 * np.exp(-((x / 0.10) ** 2 + ((y - 0.01) / 0.07) ** 2))
        + fbm(p, 9, 3) * 0.010
        + fbm(p, 30, 3) * 0.0032
        - 0.02 * ss(-0.02, -0.25, y) * 0
        + 0.03 * ss(0.10, 0.60, y)
    )


def cap_mat(name, dark, pale):
    m, t, o = mat.new(name)
    co = t.obj()
    r = t.attr("rad")
    c = t.mix(
        t.rng(
            t.m("ADD", r, t.rng(t.noise(co, 130, 5), 0.3, 0.7, -0.12, 0.12)), 0.05, 0.95
        ),
        dark,
        pale,
    )
    c = t.tone(c, 0.55, co, 260, 0.72, 1.25)
    st = t.attr("stri")
    c = t.mix(t.mul(st, t.rng(r, 0.35, 0.9), 0.55), c, tuple(v * 0.55 for v in dark))
    c = t.mix(
        t.rng(t.noise(co, 330, 6, 0.75), 0.65, 0.70, 0, 0.7), c, (0.10, 0.045, 0.018)
    )
    p = mat.fin(
        t,
        o,
        c,
        t.rng(t.noise(co, 170, 5), 0.3, 0.7, 0.38, 0.62),
        t.bump(t.noise(co, 900, 5, 0.65), 0.22, 0.00018),
        **{
            "Subsurface Weight": 0.55,
            "Subsurface Scale": 0.0035,
            "Coat Weight": 0.06,
            "Coat Roughness": 0.2,
        },
    )
    p.inputs["Subsurface Radius"].default_value = (1.0, 0.42, 0.16)
    mat.add_translucent(t, o, p, t.mix(0.5, c, (0.95, 0.55, 0.22)), 0.20)
    return m


def mushroom(i, base, H, Rc, lean, open_, mats, seed):
    """stem as a swept curve, cap and gills built on its tip"""
    rg = np.random.default_rng(seed)
    CM, GM, SM = mats
    z0 = ground(np.array([base[0]]), np.array([base[1]]))[0] - 0.006
    u = np.linspace(0, 1, 46)
    b = np.array([*base, z0])
    L = np.array([math.cos(lean[0]), math.sin(lean[0]), 0]) * lean[1] * H
    w = rg.normal(0, 0.03, 2) * H
    P = (
        b
        + np.outer(u, UP) * H
        + np.outer(u**2.0, L)
        + np.outer(np.sin(u * math.pi) * 1.0, [w[0], w[1], 0])
    )
    rs = (
        Rc
        * 0.125
        * (
            1.35
            - 0.55 * ss(0, 0.35, u)
            + 0.12 * np.exp(-(((u - 0.04) / 0.07) ** 2))
            + 0.10 * u
        )
    )
    tube(f"stem_{i}", P, rs * (1 + 0.05 * np.sin(u * 30 + seed)), SM, 28)
    T = P[-1] - P[-3]
    T /= np.linalg.norm(T)
    T = T * 0.8 + UP * 0.2
    T /= np.linalg.norm(T)
    E = bpy.data.objects.new(f"_h{i}", None)
    link(E)
    E.location = P[-1]
    E.rotation_euler = align([T], rg.uniform(0, 6))[0]
    na, nr = 300, 70
    a = np.linspace(0, 2 * math.pi, na, endpoint=False)
    tmax = math.radians(open_)
    tt = np.linspace(0, 1, nr)
    ph = tt * tmax
    px = np.sin(ph) / math.sin(min(tmax, math.pi / 2))
    pz = (np.cos(ph) - math.cos(tmax)) / (1 - math.cos(tmax))
    hc = Rc * (1.15 - 0.0062 * open_)
    umb = 0.10 * np.exp(-((tt / 0.16) ** 2))
    lip = np.linspace(0, 1, 9)[1:]
    th = Rc * 0.035
    ox, oz = px * Rc, (pz + umb) * hc
    nx = np.gradient(oz)
    nz = -np.gradient(ox)
    n = np.stack([-nx, -nz], 1)
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    ix, iz = ox - n[:, 0] * th * (1 - 0.4 * tt), oz - n[:, 1] * th * (1 - 0.4 * tt)
    ix = np.maximum(ix, 1e-5)
    p0, p1 = np.array([ox[-1], oz[-1]]), np.array([ix[-1], iz[-1]])
    tg = np.array([ox[-1] - ox[-2], oz[-1] - oz[-2]])
    tg /= np.linalg.norm(tg)
    w_ = np.linspace(0, math.pi, 8)[1:-1, None]
    e1 = (
        (p0 + p1) / 2
        + (p0 - p1) / 2 * np.cos(w_)
        + tg * np.linalg.norm(p0 - p1) / 2 * np.sin(w_)
    )
    prof = np.concatenate([np.stack([ox, oz], 1), e1, np.stack([ix, iz], 1)[::-1]])
    rad = np.r_[tt, np.ones(6), tt[::-1]]
    NP = len(prof)
    A = np.tile(a, NP)
    RR = np.repeat(prof[:, 0], na)
    ZZ = np.repeat(prof[:, 1], na)
    rd = np.repeat(rad, na)
    ng = int(22 + Rc * 480)
    stri = (0.5 + 0.5 * np.cos(A * ng + 0.6 * np.sin(A * 3 + seed))) ** 3
    q = np.stack([np.cos(A) * rd, np.sin(A) * rd, 0 * A + seed], 1)
    RR = RR * (1 + 0.035 * fbm(q, 1.6, 2) * rd + 0.012 * np.sin(A * ng) * rd**6)
    ZZ = ZZ + Rc * (
        0.05 * fbm(q + 4, 1.2, 3) * rd
        - 0.012 * stri * ss(0.45, 1, rd)
        + 0.05 * np.sin(A * 2 + seed) * rd**3
    )
    o = mesh(
        f"cap_{i}",
        np.stack([RR * np.cos(A), RR * np.sin(A), ZZ], 1),
        gridf(na, NP, wrap=True)[:, ::-1],
        CM,
        attrs={"rad": rd, "stri": stri},
    )
    o.parent = E
    E.location = Vector(P[-1]) - Vector(T) * float(iz[4])
    V = []
    F = []
    ga = []  # gills: full ones and short ones in between
    for k in range(ng * 2):
        an = k * math.pi / ng + rg.normal(0, 0.006)
        s0 = 0.14 if k % 2 == 0 else rg.uniform(0.45, 0.70)
        x = np.linspace(s0, 0.965, 14)
        zt = np.interp(x * Rc, ix, iz)
        d = (
            (zt - iz[-1])
            * (0.56 + 0.42 * x)
            * ss(s0, s0 + (0.05 if k % 2 == 0 else 0.16), x)
            * (1 if k % 2 == 0 else 0.92)
        )
        wv = rg.normal(0, 0.004) + 0.010 * np.sin(x * 9 + k)
        c0 = len(V)
        for j in range(14):
            for z in (zt[j] + th * 0.4, zt[j] - d[j]):
                V.append(
                    (
                        x[j] * Rc * math.cos(an + wv[j] * (1 if z < zt[j] else 0)),
                        x[j] * Rc * math.sin(an + wv[j] * (1 if z < zt[j] else 0)),
                        z,
                    )
                )
        F += [
            [c0 + 2 * j, c0 + 2 * j + 1, c0 + 2 * j + 3, c0 + 2 * j + 2]
            for j in range(13)
        ]
    o = mesh(f"gills_{i}", V, F, GM)
    o.parent = E
    return E, ox, oz


def shoot(k, mm):
    """one moss stem with overlapping pointed leaves"""
    r = np.random.default_rng(k)
    H = r.uniform(0.0055, 0.0105)
    n = int(H * 7500)
    V = []
    F = []
    A = []
    bx, by = r.normal(0, 0.0025, 2)
    for i in range(n):
        u = (i + 1) / n
        c = np.array([bx * u * u, by * u * u, H * u])
        a = i * 2.4
        d = np.array([math.cos(a), math.sin(a), 0])
        s = np.array([-d[1], d[0], 0])
        l = 0.0019 * (1.15 - 0.55 * u) * r.uniform(0.8, 1.15)
        w = l * 0.20
        up = 0.35 + 1.2 * u**3
        p1 = c + d * l * 0.45 + UP * l * 0.30 * up
        p2 = c + d * l * (1 - 0.35 * u**3) + UP * l * (0.35 + 0.75 * u**2) * up * 0.8
        q = len(V)
        V += [c - s * w * 0.5, c + s * w * 0.5, p1 + s * w, p1 - s * w, p2, p2]
        F += [[q, q + 1, q + 2, q + 3], [q + 3, q + 2, q + 4, q + 5]]
        A += [u] * 6
    q = len(V)
    V += [
        (-0.00012, 0, -0.004),
        (0.00012, 0, -0.004),
        (bx + 0.00005, by, H),
        (bx - 0.00005, by, H),
    ]
    F.append([q, q + 1, q + 2, q + 3])
    A += [0.1] * 4
    return mesh("mossp", V, F, mm, False, {"hgt": A}, linked=False)


def dead_leaf(k, m, L=0.055):
    r = np.random.default_rng(k)
    nu, nv = 90, 60
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(-1, 1, nv))
    u, v = u.ravel(), v.ravel()
    w = (
        L * 0.32 * np.sin(np.pi * u**0.85) ** 0.75 * (1 + 0.06 * np.abs(np.sin(u * 26)))
        + 0.0004
    )
    x = u * L
    y = v * w
    side = np.abs(((u * L - np.abs(y) * 0.8) * 170) % 1 - 0.5) * 2
    vein = np.clip(
        np.exp(-((np.abs(y) / 0.0005) ** 2))
        + 0.6 * np.exp(-(((1 - side) / 0.12) ** 2)),
        0,
        1,
    )
    q = np.stack([u, v, 0 * u + k], 1)
    z = (
        np.abs(y) * r.uniform(-0.2, 0.5)
        + r.uniform(0.2, 0.7) * (u - 0.5) ** 2 * L
        + fbm(q, 2.2, 3) * 0.007
        + r.uniform(-1, 1) * u * v * 0.012
        - 0.0003 * vein
    )
    return mesh(
        "leafp",
        np.stack([x - L / 2, y, z], 1),
        gridf(nu, nv),
        m,
        attrs={"vein": vein},
        linked=False,
    )


def build():
    rng = np.random.default_rng(12)
    CM = cap_mat("cap", (0.130, 0.034, 0.007), (0.46, 0.185, 0.050))
    m, t, o = mat.new("gill")
    co = t.obj()
    c = t.mix(t.noise(co, 300, 4), (0.52, 0.37, 0.22), (0.78, 0.62, 0.43))
    p = mat.fin(t, o, c, t.rng(t.noise(co, 200), 0.3, 0.7, 0.5, 0.7))
    mat.add_translucent(t, o, p, (0.95, 0.66, 0.38), 0.45)
    GM = m
    m, t, o = mat.new("stipe")
    co = t.pos()
    c = t.mix(
        t.noise(t.scale(co, (900, 900, 40)), 1.0, 5, 0.65),
        (0.20, 0.115, 0.06),
        (0.60, 0.47, 0.33),
    )
    c = t.tone(c, 0.5, co, 120, 0.7, 1.25)
    p = mat.fin(
        t,
        o,
        c,
        t.rng(t.noise(co, 300), 0.3, 0.7, 0.38, 0.6),
        t.bump(t.noise(t.scale(co, (1200, 1200, 50)), 1.0, 4), 0.35, 0.0002),
        **{"Subsurface Weight": 0.35, "Subsurface Scale": 0.0012},
    )
    p.inputs["Subsurface Radius"].default_value = (1.0, 0.5, 0.25)
    SM = m
    spec = [
        ((0.004, -0.010), 0.052, 0.0205, (1.35, 0.17), 84),
        ((-0.026, 0.004), 0.036, 0.0150, (2.9, 0.30), 66),
        ((0.030, 0.004), 0.035, 0.0135, (0.9, 0.30), 70),
        ((-0.008, -0.022), 0.020, 0.0088, (4.4, 0.25), 52),
        ((0.017, -0.024), 0.0145, 0.0062, (5.2, 0.35), 46),
        ((-0.046, 0.018), 0.026, 0.0120, (2.6, 0.35), 72),
        ((0.052, 0.030), 0.044, 0.0165, (0.6, 0.18), 82),
    ]
    caps = [mushroom(i, *s, (CM, GM, SM), 20 + i) for i, s in enumerate(spec)]
    # ----- soil under the moss
    m, t, o = mat.new("soil")
    co = t.pos()
    c = t.mix(t.noise(co, 60, 8, 0.7), (0.010, 0.007, 0.004), (0.065, 0.042, 0.024))
    c = t.mix(t.rng(t.noise(co, 14, 5), 0.40, 0.55), c, (0.030, 0.045, 0.010))
    mat.fin(
        t,
        o,
        c,
        t.rng(t.noise(co, 90), 0.3, 0.7, 0.7, 0.95),
        t.bump(t.noise(co, 160, 8, 0.72), 0.8, 0.002),
    )
    n = 420
    gx, gy = np.meshgrid(np.linspace(-0.6, 0.6, n), np.linspace(-0.35, 1.1, n))
    gx, gy = gx.ravel(), gy.ravel()
    mesh("forest_floor", np.stack([gx, gy, ground(gx, gy)], 1), gridf(n, n), m)

    def on(x, y, dz=0):
        return np.stack([x, y, ground(x, y) + dz], 1)

    def nrm(x, y, e=0.002):
        g = np.stack(
            [
                -(ground(x + e, y) - ground(x - e, y)) / (2 * e),
                -(ground(x, y + e) - ground(x, y - e)) / (2 * e),
                np.ones(len(x)),
            ],
            1,
        )
        return g / np.linalg.norm(g, axis=1, keepdims=True)

    # ----- moss carpet
    m, t, o = mat.new("moss")
    h = t.attr("hgt")
    r = t.rand()
    co = t.pos()
    c = t.mix(t.rng(h, 0.15, 0.95), (0.012, 0.022, 0.003), (0.105, 0.175, 0.018))
    c = t.mix(t.mul(r, 0.5), c, (0.19, 0.20, 0.030))
    c = t.mix(t.rng(t.noise(co, 22, 4), 0.45, 0.62, 0, 0.45), c, (0.13, 0.12, 0.022))
    p = mat.fin(t, o, c, t.rng(r, 0, 1, 0.42, 0.62))
    mat.add_translucent(t, o, p, t.mix(0.4, c, (0.36, 0.50, 0.05)), 0.42)
    N = 88000
    x = rng.uniform(-0.24, 0.24, N)
    y = -0.20 + 0.62 * rng.random(N) ** 1.25
    pt = np.stack([x, y, 0 * x], 1)
    k = fbm(pt, 12, 3) + 0.42 > rng.uniform(-0.25, 0.55, N) * 0.9
    k &= (
        np.min(
            np.stack([np.hypot(x - s[0][0], y - s[0][1]) - s[2] * 0.14 for s in spec]),
            0,
        )
        > 0
    )
    x, y = x[k], y[k]
    n_ = len(x)
    nn = nrm(x, y) + rng.normal(0, 0.20, (n_, 3)) * [1, 1, 0.2]
    s = rng.uniform(0.65, 1.45, n_) * (
        1 + 0.35 * fbm(np.stack([x, y, 0 * x], 1), 18, 2)
    )
    scatter(
        "moss",
        on(x, y, -0.0012),
        align(nn, rng.uniform(0, 6, n_)),
        np.stack([s, s, s * rng.uniform(0.8, 1.25, n_)], 1),
        [shoot(k, m) for k in range(9)],
    )
    # ----- litter
    m, t, o = mat.new("litter")
    co = t.obj()
    r = t.rand()
    v = t.attr("vein")
    c = t.mix(r, (0.105, 0.042, 0.014), (0.34, 0.165, 0.045))
    c = t.tone(c, 0.7, co, 150, 0.55, 1.35)
    c = t.mix(t.mul(v, 0.55), c, (0.40, 0.25, 0.11))
    c = t.mix(
        t.rng(t.noise(co, 210, 6, 0.75), 0.60, 0.67, 0, 0.8), c, (0.022, 0.013, 0.008)
    )
    p = mat.fin(
        t,
        o,
        c,
        t.rng(t.noise(co, 120), 0.3, 0.7, 0.40, 0.72),
        t.bump(t.noise(co, 600, 5), 0.3, 0.0003),
    )
    mat.add_translucent(t, o, p, t.mix(0.4, c, (0.70, 0.30, 0.05)), 0.25)
    n = 70
    x = rng.uniform(-0.22, 0.24, n)
    y = rng.uniform(-0.17, 0.42, n)
    k = np.hypot(x * 0.8, y) > 0.055
    x, y = x[k], y[k]
    n = len(x)
    s = rng.uniform(0.55, 1.25, n)
    scatter(
        "leaf_litter",
        on(x, y, 0.0085),
        align(nrm(x, y) + rng.normal(0, 0.28, (n, 3)), rng.uniform(0, 6, n)),
        np.stack([s, s, s], 1),
        [dead_leaf(k, m) for k in range(6)],
    )
    nd = tube(
        "needle",
        [
            (-0.022, 0, 0),
            (-0.01, 0.0006, 0.0008),
            (0.005, 0, 0.0010),
            (0.022, -0.0012, 0.0),
        ],
        [0.0002, 0.00045, 0.00045, 0.00012],
        mat.plain("needle_mat", (0.17, 0.075, 0.028), 0.5),
        6,
    )
    n = 360
    x = rng.uniform(-0.2, 0.2, n)
    y = rng.uniform(-0.18, 0.35, n)
    scatter(
        "needles",
        on(x, y, 0.0085),
        align(nrm(x, y) + rng.normal(0, 0.30, (n, 3)), rng.uniform(0, 6, n)),
        np.ones((n, 3)) * rng.uniform(0.6, 1.2, (n, 1)),
        [nd],
    )
    BK = mat.wood(
        "twig", (0.045, 0.030, 0.020), (0.16, 0.115, 0.080), 0.75, axis=0, s=0.3
    )
    for a_, b_, q in (
        ((-0.13, -0.045), (0.015, -0.090), 0.0030),
        ((0.07, -0.05), (0.19, 0.05), 0.0024),
        ((-0.20, 0.10), (-0.05, 0.16), 0.0045),
    ):
        u = np.linspace(0, 1, 40)
        X = a_[0] + (b_[0] - a_[0]) * u
        Y = a_[1] + (b_[1] - a_[1]) * u
        pp = on(X, Y, 0.0095)
        pp[:, 2] = pp[:, 2].mean() + (pp[:, 2] - pp[:, 2].mean()) * 0.25 + 0.0025
        pp += np.stack(
            [
                0 * u,
                fbm(np.stack([u * 3, 0 * u + q * 900, 0 * u], 1), 1, 3) * 0.004,
                0 * u,
            ],
            1,
        )
        tube("twig", pp, q * (1 - 0.4 * u) * (1 + 0.12 * np.sin(u * 37)), BK, 14)
    # ----- grass and ferns behind
    m, t, o = mat.new("green")
    r = t.rand()
    c = t.mix(r, (0.020, 0.050, 0.008), (0.085, 0.135, 0.022))
    p = mat.fin(t, o, c, t.rng(t.noise(t.obj(), 40), 0.3, 0.7, 0.35, 0.55))
    mat.add_translucent(t, o, p, (0.28, 0.42, 0.05), 0.45)

    def blade(k):
        r_ = np.random.default_rng(k)
        h = r_.uniform(0.09, 0.20)
        l = r_.uniform(0.02, 0.10)
        V = []
        n = 16
        for i in range(n):
            u = i / (n - 1)
            w = 0.0016 * (1 - u**2.2) + 0.00005
            V += [
                (-w, l * u * u, h * u * (1 - 0.22 * u)),
                (w, l * u * u, h * u * (1 - 0.22 * u)),
            ]
        return mesh(
            "grassp",
            V,
            [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(n - 1)],
            m,
            linked=False,
        )

    n = 260
    x = rng.uniform(-0.40, 0.40, n)
    y = rng.uniform(0.10, 0.70, n)
    scatter(
        "grass",
        on(x, y),
        np.stack(
            [rng.normal(0, 0.15, n), rng.normal(0, 0.15, n), rng.uniform(0, 6, n)], 1
        ),
        np.ones((n, 3)) * rng.uniform(0.5, 1.1, (n, 1)),
        [blade(k) for k in range(6)],
    )

    def fern(k):
        r_ = np.random.default_rng(k)
        V = []
        F = []
        n = 34
        L = 0.26
        for i in range(n):
            u = i / n
            c = np.array([0, L * u * 0.8, L * (0.75 * u - 0.55 * u * u)])
            pl = (
                0.075 * math.sin(math.pi * (0.12 + 0.88 * u) ** 0.8) * (1 - u * 0.35)
                + 0.004
            )
            for sd in (-1, 1):
                for j in range(9):
                    q = j / 9
                    b = c + np.array([sd * pl * q, 0.25 * pl * q, -0.18 * pl * q * q])
                    l = 0.0085 * (1 - q) + 0.0015
                    w = 0.0026 * (1 - q * 0.6)
                    for e in (-1, 1):
                        z = len(V)
                        V += [
                            b,
                            b + np.array([sd * w, e * l * 0.4, 0.0]),
                            b + np.array([sd * w * 1.3, e * l, -0.001]),
                            b + np.array([sd * w * 2.0, e * l * 0.35, 0.0]),
                        ]
                        F.append([z, z + 1, z + 2, z + 3])
        return mesh("fernp", V, F, m, linked=False)

    n = 14
    x = np.r_[rng.uniform(-0.42, -0.14, 7), rng.uniform(0.34, 0.55, 7)]
    y = rng.uniform(0.26, 0.60, n)
    scatter(
        "fern",
        on(x, y),
        np.stack(
            [
                rng.normal(0, 0.15, n),
                rng.normal(0, 0.2, n),
                rng.uniform(-1.6, 1.6, n) + math.pi * (rng.random(n) < 0.5),
            ],
            1,
        ),
        np.ones((n, 3)) * rng.uniform(0.7, 1.25, (n, 1)),
        [fern(k) for k in range(3)],
    )
    # ----- trunks far behind, out of focus
    m, t, o = mat.new("bark")
    co = t.obj()
    c = t.mix(
        t.noise(t.scale(co, (1, 1, 0.2)), 16, 8, 0.7),
        (0.012, 0.010, 0.007),
        (0.085, 0.065, 0.045),
    )
    mat.fin(
        t,
        o,
        c,
        t.rng(t.noise(co, 8), 0.3, 0.7, 0.8, 0.95),
        t.bump(t.noise(t.scale(co, (1, 1, 0.2)), 22, 7), 0.8, 0.02),
    )
    for x, y, r in (
        (-0.62, 1.5, 0.13),
        (0.35, 1.9, 0.16),
        (1.05, 1.6, 0.10),
        (-1.5, 2.4, 0.2),
        (-0.12, 2.9, 0.14),
    ):
        tube(
            "trunk",
            [(x, y, -0.1), (x + 0.02, y, 0.6), (x + 0.05, y + 0.02, 1.6)],
            [r * 1.25, r, r * 0.9],
            m,
            24,
        )
    # ----- dew
    WA = mat.glass("dew", ior=1.33, smudge=0)
    S = sphere_points(1)
    nu = 24
    u, v = np.meshgrid(
        np.linspace(0, 2 * math.pi, nu, endpoint=False), np.linspace(0.001, math.pi, 14)
    )
    D = mesh(
        "_dew",
        np.stack(
            [np.sin(v) * np.cos(u), np.sin(v) * np.sin(u), np.cos(v) * 0.92], -1
        ).reshape(-1, 3),
        gridf(nu, 14, wrap=True),
        WA,
    )
    n = 900
    x = rng.uniform(-0.11, 0.11, n)
    y = rng.uniform(-0.13, 0.09, n)
    s = np.exp(rng.normal(-7.75, 0.40, n)).clip(0.00015, 0.0011)
    scatter(
        "_dewdrops",
        on(x, y, 0) + np.stack([0 * x, 0 * x, rng.uniform(0.006, 0.0125, n)], 1),
        np.zeros((n, 3)),
        np.stack([s, s, s], 1),
        [D],
    )
    bpy.context.view_layer.update()
    pts = []
    sz = []
    for i in range(4):
        o = bpy.data.objects[f"cap_{i}"]
        V = coords(o)
        Nn = normals(o)
        M = np.array(o.matrix_world)
        W = V @ M[:3, :3].T + M[:3, 3]
        k = np.nonzero((Nn[:, 2] > 0.15) & (np.arange(len(V)) < 300 * 66))[0]
        j = np.random.default_rng(i).choice(k, 20)
        pts.append(W[j])
        sz.append(
            np.exp(np.random.default_rng(i).normal(-7.7, 0.45, 20)).clip(
                0.00015, 0.0011
            )
        )
    pts, sz = np.concatenate(pts), np.concatenate(sz)
    scatter(
        "_capdew", pts, np.zeros((len(pts), 3)), np.stack([sz, sz, sz * 0.8], 1), [D]
    )
    light()


def light():
    def sky(t, x, y, z, d):
        g = t.mix(t.rng(z, -0.05, 0.75), (0.050, 0.075, 0.022), (0.42, 0.55, 0.36))
        sp = t.rng(t.noise(t.scale(d, (1, 1, 1.2)), 7.5, 3, 0.55), 0.56, 0.66)
        sp = t.mul(sp, t.rng(y, 0.0, 0.6), t.rng(z, -0.02, 0.18))
        g = t.mix(
            t.rng(t.noise(d, 3.0, 4), 0.4, 0.6),
            t.mix(0.75, g, (0.010, 0.017, 0.006)),
            g,
        )
        return t.mix(sp, g, (3.6, 3.3, 1.7)), 0.62

    rig.world(sky)
    rig.sun(140, 37, 15.0, angle=1.0, col=(1, 0.86, 0.62))
    rig.area((-0.24, -0.36, 0.10), (0, 0, 0.04), (0.35, 0.25), 1.1, (0.85, 0.95, 1.0))
