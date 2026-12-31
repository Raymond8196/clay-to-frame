# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

import bpy, math, numpy as np, sys
from lib import *
import mats

UP = np.array([0, 0, 1.0])
S = B = R = MO = None


def init():
    global ST, MO, SL, GL, DK, WD
    M = {
        k: getattr(mats, k)()
        for k in (
            "stone",
            "mortar",
            "slate",
            "rock",
            "grass",
            "wood",
            "water",
            "hill",
            "needles",
            "leaf",
        )
    }
    M["glass"] = mats.simple("glass", (0.012, 0.014, 0.016), 0.08)
    M["dark"] = mats.simple("dark", (0.004, 0.004, 0.004), 1)
    M["lead"] = mats.simple("lead", (0.09, 0.09, 0.095), 0.5)
    ST = MB("masonry", M["stone"])
    MO = MB("mortar", M["mortar"])
    SL = MB("slates", M["slate"])
    GL = MB("glass", M["glass"])
    DK = MB("dark", M["dark"])
    WD = MB("wood", M["wood"])
    return M


def quad(mb, a, b, c, d, at=(0.5, 0.5, 0.5, 0)):
    mb.add([a, b, c, d], [[0, 1, 2, 3]], at)


def frame(f, u, v):
    P, N = f(np.array([u]), np.array([v]))
    n = N[0]
    du = np.cross(UP, n)
    return P[0], np.stack([du, n, UP])


def window(f, u, v, w, h, depth=0.5, bars=True, arched=False, surround=True):
    P, A = frame(f, u, v)
    t = 0.2
    at = lambda x, y, z: P + A.T @ np.array([x, y, z])
    if surround:
        z = 0
        while z < h - 0.05:
            k = min(rng.uniform(0.25, 0.42), h - z)
            k = h - z if h - z - k < 0.15 else k
            for s in (-1, 1):
                t = rng.uniform(0.18, 0.38)
                block(
                    ST,
                    at(s * (w / 2 + t / 2), -0.13, z + k / 2),
                    (t - 0.012, 0.42, k - 0.015),
                    A,
                    0.02,
                    0.006,
                    1.0,
                    0.004,
                    0.7,
                )
            z += k
        block(
            ST,
            at(0, -0.12, h + 0.17),
            (w + 0.62, 0.44, 0.33),
            A,
            0.025,
            0.006,
            1.0,
            0.004,
            0.7,
        )
        block(
            ST,
            at(0, -0.08, -0.1),
            (w + 0.5, 0.52, 0.18),
            A,
            0.025,
            0.006,
            1.0,
            0.004,
            0.7,
        )
    x, y = w / 2 + 0.01, -depth
    for a, b, c, d in (
        ((-x, 0, 0), (-x, y, 0), (-x, y, h), (-x, 0, h)),
        ((x, 0, 0), (x, y, 0), (x, y, h), (x, 0, h)),
        ((-x, 0, 0), (x, 0, 0), (x, y, 0), (-x, y, 0)),
        ((-x, 0, h), (x, 0, h), (x, y, h), (-x, y, h)),
    ):
        quad(MO, at(*a), at(*b), at(*c), at(*d))
    if bars:
        n = max(1, round(w / 0.24))
        m = max(1, round(h / 0.3))
        for i in range(n):
            for j in range(m):
                a, b = -w / 2 + w * i / n, -w / 2 + w * (i + 1) / n
                c, d = h * j / m, h * (j + 1) / m
                q = rng.normal(0, 0.012, 4)
                quad(
                    GL,
                    at(a, y + 0.03 + q[0], c),
                    at(b, y + 0.03 + q[1], c),
                    at(b, y + 0.03 + q[2], d),
                    at(a, y + 0.03 + q[3], d),
                )
        for i in range(n + 1):
            block(
                WD,
                at(-w / 2 + w * i / n, y + 0.04, h / 2),
                (0.035, 0.05, h),
                A,
                0.005,
                0,
            )
        for j in range(m + 1):
            block(WD, at(0, y + 0.04, h * j / m), (w, 0.05, 0.035), A, 0.005, 0)
    else:
        quad(DK, at(-x, y, 0), at(x, y, 0), at(x, y, h), at(-x, y, h))


def merlons(f, U, v0, thick, period=1.95, mw=1.15, mh=0.95, phase=0.0, skip=()):
    n = max(1, int(round((U + 0.8) / period)))
    per = (U + period - mw) / n
    for i in range(n):
        if i in skip:
            continue
        a = i * per
        hh = (
            mh * rng.uniform(0.93, 1.04)
            if rng.random() > 0.08
            else mh * rng.uniform(0.45, 0.7)
        )
        g = lambda u, v, a=a: f(u + a, v + v0)
        backing(MO, g, mw, hh)
        masonry(ST, MO, g, mw, hh, vtop=hh)

        def bk(u, v, a=a):
            P, N = f(u + a, v + v0)
            return P - N * thick, -N

        backing(MO, bk, mw, hh)
        masonry(ST, MO, bk, mw, hh, vtop=hh)
        for e, sg in ((a, -1), (a + mw, 1)):

            def sd(u, v, e=e, sg=sg):
                P, N = f(np.full(len(u), e), v + v0)
                return P - N * u[:, None], np.cross(UP, N) * sg

            backing(MO, sd, thick, hh)
            masonry(ST, MO, sd, thick, hh, vtop=hh, cw=(0.2, 0.5))
        P, A = frame(f, a + mw / 2, v0 + hh)
        for s in (-1, 1):
            block(
                ST,
                P + A.T @ np.array([s * mw / 4, -thick / 2, 0.07]),
                (mw / 2 + 0.05, thick + 0.16, 0.16),
                A,
                0.04,
                0.012,
                0.45,
                0.012,
                0.0,
            )
    # sill course in the gaps
    u = 0
    while u < U:
        w = min(rng.uniform(0.5, 0.9), U - u)
        P, A = frame(f, u + w / 2, v0)
        block(
            ST,
            P + A.T @ np.array([0, -thick / 2, -0.03]),
            (w - 0.015, thick + 0.12, 0.14),
            A,
            0.03,
            0.01,
            0.3,
            0.006,
            0.05,
        )
        u += w + 1e-6


def corbels(f, U, v, out, per=0.62):
    nn = max(2, int(U / 0.4))
    uu = np.linspace(-(out if per else 0), U + out, nn)
    q0, n0 = f(uu, np.full(nn, v + 0.02))
    q1 = q0 + n0 * (out + 0.0)
    q0 = q0 - n0 * 0.45
    MO.add(np.concatenate([q0, q1]), gridf(nn, 2), (0.5, 0.5, 0.5, 0))
    n = int(U / per)
    for i in range(n):
        P, A = frame(f, (i + 0.5) * U / n, v)
        block(
            ST,
            P + A.T @ np.array([0, out * 0.28, -0.32]),
            (0.26, out * 0.6 + 0.1, 0.26),
            A,
            0.05,
            0.008,
            0.6,
            0.006,
            0.3,
        )
        block(
            ST,
            P + A.T @ np.array([0, out * 0.5, -0.09]),
            (0.28, out + 0.1, 0.22),
            A,
            0.05,
            0.008,
            0.6,
            0.006,
            0.2,
        )


def shift(f, o, dv=0):
    def g(u, v):
        P, N = f(u, v + dv)
        return P + N * o, N

    return g


class Box:
    def __init__(s, c, L, W, z0, ang):
        a = math.radians(ang)
        ex = np.array([math.cos(a), math.sin(a), 0])
        ey = np.array([-ex[1], ex[0], 0])
        c = np.array([*c, z0], float)
        K = [
            c - ex * L / 2 - ey * W / 2,
            c + ex * L / 2 - ey * W / 2,
            c + ex * L / 2 + ey * W / 2,
            c - ex * L / 2 + ey * W / 2,
        ]
        s.c, s.ex, s.ey, s.L, s.W = c, ex, ey, L, W
        s.K = K
        s.s = [
            (plane(K[0], ex, -ey), L),
            (plane(K[1], ey, ex), W),
            (plane(K[2], -ex, ey), L),
            (plane(K[3], -ey, -ex), W),
        ]

    def quoins(s, z0, z1, only=None):
        for i, k in enumerate(s.K):
            A = np.stack([s.ex, s.ey, UP])
            z = z0
            j = 0
            sx = [-1, 1, 1, -1][i]
            sy = [-1, -1, 1, 1][i]
            while z < z1 - 0.05:
                h = min(rng.uniform(0.28, 0.42), z1 - z)
                a, b = (
                    (rng.uniform(0.62, 0.85), 0.38)
                    if j % 2
                    else (0.38, rng.uniform(0.62, 0.85))
                )
                block(
                    ST,
                    k
                    + UP * (z + h / 2)
                    - s.ex * sx * (a / 2 - 0.05)
                    - s.ey * sy * (b / 2 - 0.05),
                    (a, b, h - 0.016),
                    A,
                    0.035,
                    0.012,
                    0.8,
                    0.006,
                    np.clip((z1 - z) / 6, 0, 1),
                )
                z += h
                j += 1


def slates(o, du, ds, U, V, row=0.2, holes=0.0, keep=None):
    n = np.cross(du, ds)
    n = n * np.sign(n[2])
    v = 0
    Q = []
    while v < V:
        u = -rng.uniform(0, 0.3)
        while u < U:
            w = rng.uniform(0.2, 0.38)
            a, b = max(u, -0.03), min(u + w, U + 0.03)
            u += w + 0.006
            if (
                b - a < 0.05
                or rng.random() < holes
                or (keep and not keep((a + b) / 2, v))
            ):
                continue
            l = row * rng.uniform(1.5, 1.75)
            t = rng.uniform(0.012, 0.024)
            sk = rng.normal(0, 0.010)
            dy = rng.normal(0, 0.010) - (0.12 if rng.random() < 0.004 else 0)
            Q.append((a, b, v + dy, min(v + dy + l, V + 0.05), t, sk))
        v += row
    Q = np.array(Q)
    a, b, c, d, t, sk = Q.T
    lift = np.full(len(Q), 0.034)

    def pt(x, y, z):
        return o + x[:, None] * du + y[:, None] * ds + z[:, None] * n

    top = [
        pt(a, c - sk, lift + t),
        pt(b, c + sk, lift + t),
        pt(b, d, t * 0 + 0.012),
        pt(a, d, t * 0 + 0.012),
    ]
    bot = [pt(a, c - sk, lift), pt(b, c + sk, lift)]
    V8 = np.stack(
        [
            top[0],
            top[1],
            top[2],
            top[3],
            bot[0],
            bot[1],
            pt(a, d, t * 0),
            pt(b, d, t * 0),
        ],
        1,
    )
    F = np.array([[0, 1, 2, 3], [4, 5, 1, 0], [4, 0, 3, 6], [5, 7, 2, 1]])
    N = len(Q)
    A = np.zeros((N, 8, 4))
    A[..., 0] = rng.random((N, 1))
    A[..., 1] = rng.random((N, 1))
    SL.add(
        V8, (F[None] + np.arange(N)[:, None, None] * 8).reshape(-1, 4), A.reshape(-1, 4)
    )


def gable(bx, H, pitch=50, axis="L", steps=True, over=0.0):
    """gable roof on Box from wall height H, returns ridge height"""
    ex, ey, L, W = (bx.ex, bx.ey, bx.L, bx.W)
    hh = W / 2 * math.tan(math.radians(pitch))
    sl = math.hypot(W / 2, hh)
    t = 0.55 if steps else 0
    for sy in (-1, 1):
        o = (
            bx.c
            - ex * (L / 2 - t)
            + ey * sy * (W / 2 + over * 0.7)
            + UP * (H - over * 0.8)
        )
        ds = (-ey * sy * W / 2 + UP * hh) / sl
        slates(o, ex, ds, L - 2 * t, sl + over)
        quad(
            DK,
            o - ds * 0.0 - UP * 0.02,
            o + ex * (L - 2 * t) - UP * 0.02,
            o + ex * (L - 2 * t) + ds * (sl + over) - UP * 0.02,
            o + ds * (sl + over) - UP * 0.02,
        )
    x = t
    while x < L - t:
        block(
            ST,
            bx.c - ex * (L / 2 - x - 0.25) + UP * (H + hh + 0.05),
            (0.49, 0.3, 0.2),
            np.stack([ex, ey, UP]),
            0.07,
            0.008,
            0.3,
            0.01,
            0.2,
        )
        x += 0.5
    for si in (1, 3):
        f, U = bx.s[si]
        g = shift(f, 0, H)

        def lft(a, b):
            q = (a + b) / 2 / hh * U / 2
            return (-1, min(q, U / 2))

        def rgt(a, b):
            q = (a + b) / 2 / hh * U / 2
            return (U - min(q, U / 2), U + 1)

        w = hh > 4
        hs = [lft, rgt] + ([rect(U / 2 - 0.4, U / 2 + 0.4, 1.4, 2.6)] if w else [])
        backing(MO, g, U, hh, hs, 0.12)
        masonry(ST, MO, g, U, hh, hs, vtop=hh)
        if w:
            window(g, U / 2, 1.4, 0.8, 1.2)
        n = int(hh / 0.42)
        A = np.stack([bx.ex, bx.ey, UP])
        for k in range(n + 1):
            z = k * hh / n
            q = min(z / hh * U / 2, U / 2)
            P1, _ = g(np.array([q, U - q]), np.array([z, z]))
            Nn = f(np.array([0.0]), np.array([0.0]))[1][0]
            for p in P1:
                block(
                    ST,
                    p - Nn * 0.27 + UP * 0.16,
                    (0.66, 0.62, hh / n + 0.06),
                    A,
                    0.04,
                    0.012,
                    0.65,
                    0.01,
                    0.05,
                )
    return H + hh


def cone(c, r, h, over=0.18, row=0.19):
    c = np.asarray(c, float)
    R = r + over
    sl = math.hypot(R, h)
    v = 0
    Q = []
    while v < sl - 0.12:
        rr = R * (1 - v / sl)
        n = max(6, int(2 * math.pi * rr / 0.27))
        a0 = rng.random() * 6.28
        for k in range(n):
            Q.append(
                (
                    a0 + (k + 0.5) * 2 * math.pi / n + rng.normal(0, 0.01),
                    v + rng.normal(0, 0.009),
                    math.pi / n * rng.uniform(0.9, 1.0),
                    rng.uniform(0.012, 0.022),
                )
            )
        v += row
    a, v, da, t = np.array(Q).T
    l = row * 1.6

    def pt(an, vv, off):
        rr = np.maximum(R * (1 - vv / sl), 0) / np.cos(da)
        q = np.stack([np.cos(an) * rr, np.sin(an) * rr, h * vv / sl], 1)
        nn = np.stack([np.cos(a) * h / sl, np.sin(a) * h / sl, 0 * a + R / sl], 1)
        return c + q + nn * off[:, None]

    e = np.minimum(v + l, sl)
    z = t * 0
    V8 = np.stack(
        [
            pt(a - da, v, z + 0.034 + t),
            pt(a + da, v, z + 0.034 + t),
            pt(a + da, e, z + 0.012),
            pt(a - da, e, z + 0.012),
            pt(a - da, v, z + 0.03),
            pt(a + da, v, z + 0.03),
            pt(a - da, e, z),
            pt(a + da, e, z),
        ],
        1,
    )
    F = np.array([[0, 1, 2, 3], [4, 5, 1, 0], [4, 0, 3, 6], [5, 7, 2, 1]])
    N = len(a)
    A = np.zeros((N, 8, 4))
    A[..., 0] = rng.random((N, 1))
    A[..., 1] = rng.random((N, 1))
    SL.add(
        V8, (F[None] + np.arange(N)[:, None, None] * 8).reshape(-1, 4), A.reshape(-1, 4)
    )
    for k in range(3):
        block(
            ST,
            c + UP * (h + 0.02 + k * 0.16),
            (0.3 - 0.07 * k, 0.3 - 0.07 * k, 0.2),
            None,
            0.08,
            0.0,
            0.2,
        )
    # dark core
    an = np.linspace(0, 2 * np.pi, 33)
    V = (
        np.concatenate(
            [
                np.stack([np.cos(an) * R * 0.97, np.sin(an) * R * 0.97, 0 * an], 1),
                np.stack([0 * an, 0 * an, 0 * an + h * 0.98], 1),
            ]
        )
        + c
    )
    DK.add(V, gridf(33, 2), (0, 0, 0, 0))


def tower(c, r, z0, H, batter=0.9, wins=(), crenel=True, roof=None, out=0.32, skip=()):
    f = cyl([*c, z0], r, batter, 3.5)
    U = 2 * math.pi * r
    hs = [rect(u - w / 2, u + w / 2, v, v + h) for u, v, w, h in wins]
    backing(MO, f, U, H, hs, 0.22)
    masonry(ST, MO, f, U, H, hs)
    for u, v, w, h in wins:
        window(f, u, v, w, h, bars=w > 0.4)
    if crenel:
        R = r + out
        g = cyl([*c, z0 + H], R)
        U2 = 2 * math.pi * R
        corbels(cyl([*c, z0 + H], r), U, 0, out)
        backing(MO, g, U2, 0.95, (), 0.22)
        masonry(ST, MO, g, U2, 0.95)
        gi = lambda u, v: (g(u, v)[0] - g(u, v)[1] * 0.5, -g(u, v)[1])
        backing(MO, gi, U2, 0.95, (), 0.22)
        merlons(g, U2 - 0.8, 0.95, 0.5, skip=skip)
        an = np.linspace(0, 2 * np.pi, 49)
        V = np.concatenate(
            [
                np.stack([np.cos(an) * r, np.sin(an) * r, 0 * an + 0.1], 1),
                np.stack([0 * an, 0 * an, 0 * an + 0.1], 1),
            ]
        ) + [*c, z0 + H]
        MO.add(V, gridf(49, 2), (0.5, 0.5, 0.5, 0))
    if roof:
        cone(
            [*c, z0 + H + (0 if not crenel else 0.4)],
            r - (0 if not crenel else 0.45),
            roof,
            0.2,
        )


def curtain(a, b, zb, zt, thick=1.7, holes=(), wins=(), crenel=True, skip=()):
    a, b = np.array([*a, zb], float), np.array([*b, zb], float)
    d = b - a
    U = np.linalg.norm(d)
    du = d / U
    N = np.cross(du, UP)
    f = plane(a, du, N)
    H = zt - zb
    hs = list(holes) + [
        rect(u - w / 2, u + w / 2, v - zb, v - zb + h) for u, v, w, h in wins
    ]
    backing(MO, f, U, H + 0.9, hs, 0.22)
    masonry(ST, MO, f, U, H + 0.9, hs)
    for u, v, w, h in wins:
        window(f, u, v - zb, w, h, bars=False)
    fb = plane(b - N * 0.55, -du, -N)
    backing(MO, shift(fb, 0, H), U, 0.9)
    masonry(ST, MO, shift(fb, 0, H), U, 0.9)
    quad(MO, a + UP * H, b + UP * H, b + UP * H - N * thick, a + UP * H - N * thick)
    fi = plane(b - N * thick, -du, -N)
    backing(MO, fi, U, H)
    if crenel:
        merlons(f, U, H + 0.9, 0.55, skip=skip)
    return f, U


def arch_ring(f, uc, vs, hw, n, depth=0.6, t=0.55):
    for i in range(n):
        a = math.pi * (i + 0.5) / n
        P, A = frame(
            f, uc + math.cos(a) * (hw + t / 2), vs + math.sin(a) * (hw + t / 2)
        )
        rad = A.T @ np.array([math.cos(a), 0, math.sin(a)])
        tan = np.cross(rad, A[1])
        block(
            ST,
            P - A[1] * (depth / 2 - 0.05),
            (math.pi * (hw + t / 2) / n - 0.018, depth, t * rng.uniform(0.95, 1.08)),
            np.stack([tan, A[1], rad]),
            0.025,
            0.01,
            0.75,
            0.006,
            0.6,
        )
