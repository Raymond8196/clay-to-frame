# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""headless: python castle.py out.png [cam] [w] [spp] [clay]"""

import sys, time, os, json
from build import *
import build as bd

T0 = time.time()
log = lambda *a: print(f"[{time.time() - T0:6.1f}s]", *a, flush=True)
arg = dict(x.split("=") for x in sys.argv[2:])
OUT = sys.argv[1]
CAM = arg.get("cam", "wide")
RW = int(arg.get("w", 960))
SPP = int(arg.get("spp", 48))
CLAY = "clay" in arg
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
M = init()
for k in ("hill", "needles", "water"):
    mats.haze(M[k], float(arg.get("haze", 1.0)), 0.62 if k != "water" else 0.35)
from build import ST, MO, SL, GL, DK, WD

G0 = 5.6  # plateau level


# ================= castle
def castle():
    # tower house
    k = Box((3, 7), 15.5, 10.5, G0 - 1, -9)
    H = 20.5
    W = [
        [
            (4.2, 5.2, 0.3, 1.1),
            (11.2, 5.6, 0.3, 1.1),
            (4.0, 10.2, 0.95, 1.5),
            (10.6, 10.4, 0.95, 1.5),
            (4.4, 15.2, 1.0, 1.55),
            (10.9, 15.1, 1.0, 1.55),
            (7.7, 12.9, 0.35, 0.9),
        ],
        [(5.2, 7.2, 0.3, 1.1), (5.6, 12.4, 0.9, 1.45), (3.2, 16.4, 0.7, 1.1)],
        [],
        [(5.2, 8.2, 0.3, 1.1), (3.6, 13.8, 0.8, 1.3), (7.3, 16.2, 0.35, 0.9)],
    ]
    for (f, U), w in zip(k.s, W):
        hs = [rect(a - c / 2, a + c / 2, b, b + d) for a, b, c, d in w]
        backing(MO, f, U, H, hs, 0.25)
        masonry(ST, MO, f, U, H, hs, vtop=H)
        for a, b, c, d in w:
            window(f, a, b, c, d, bars=c > 0.5)
        out = 0.36
        g = shift(f, out, H)
        corbels(f, U, H, out)

        def ge(u, v, g=g):
            return g(u - out, v)

        backing(MO, ge, U + 2 * out, 0.95)
        masonry(ST, MO, ge, U + 2 * out, 0.95)
        merlons(ge, U + 2 * out, 0.95, 0.5, skip=(0, 99))
        gi = lambda u, v, g=g: (g(u, v)[0] - g(u, v)[1] * 0.5, -g(u, v)[1])
        backing(MO, gi, U, 0.95)
    k.quoins(0, H)
    K = k.K
    quad(MO, *[p + UP * (H + 0.05) for p in K])
    inner = Box((3, 7), 12.2, 7.4, G0 - 1 + H, -9)
    for f, U in inner.s:
        backing(MO, f, U, 1.6)
        masonry(ST, MO, f, U, 1.6)
    inner.quoins(0, 1.6)
    top = gable(inner, 1.6, 52)
    for e in (-1, 1):  # chimney stacks on the gables
        c = inner.c + inner.ex * e * (inner.L / 2 - 0.55) + UP * (top - 1.0)
        b = Box(c[:2], 1.0, 2.1, c[2], -9)
        for f, U in b.s:
            backing(MO, f, U, 2.7)
            masonry(ST, MO, f, U, 2.7, cw=(0.25, 0.55))
        b.quoins(0, 2.7)
        block(
            ST,
            c + UP * 2.8,
            (1.3, 2.4, 0.22),
            np.stack([b.ex, b.ey, UP]),
            0.04,
            0.01,
            0.6,
        )
        for q in (-0.6, 0, 0.6):
            block(ST, c + b.ey * q + UP * 3.2, (0.32, 0.32, 0.62), None, 0.1, 0.0, 0.9)
    for i, p in enumerate(K):  # corner bartizans
        d = p - k.c
        d[2] = 0
        d /= np.linalg.norm(d)
        c = p + d * 0.15
        r = 1.45
        zb = G0 - 1 + H - 2.0
        for j in range(5):
            rr = r * (0.35 + 0.65 * ((j + 1) / 5) ** 0.7)
            n = max(6, int(2 * math.pi * rr / 0.55))
            for q in range(n):
                a = (q + 0.5 * (j % 2)) * 2 * math.pi / n
                e = np.array([math.cos(a), math.sin(a), 0])
                block(
                    ST,
                    [*(c[:2] + e[:2] * (rr - 0.2)), zb - 1.25 + j * 0.27],
                    (0.42, 2 * math.pi * rr / n - 0.015, 0.26),
                    np.stack([e, np.cross(UP, e), UP]),
                    0.03,
                    0.008,
                    0.6,
                    0.004,
                    0.3,
                )
        a0 = math.atan2(-105 - c[1], -18 - c[0])
        tower(
            c[:2],
            r,
            zb,
            3.9 if i < 2 else 3.3,
            0,
            [(((a0 + 0.35 * (1 if i else -1)) % (2 * math.pi)) * r, 1.9, 0.22, 0.75)]
            if i < 2
            else (),
            False,
            3.4,
        )
    # hall range
    h = Box((-12.2, 5.6), 16, 8, G0 - 1, -9)
    Hh = 8.6
    W = [
        [
            (2.6, 4.6, 1.0, 1.7),
            (6.2, 4.6, 1.0, 1.7),
            (9.8, 4.7, 1.0, 1.7),
            (13.3, 4.6, 1.0, 1.7),
        ],
        [],
        [],
        [(4, 4.6, 0.9, 1.4)],
    ]
    for (f, U), w in zip(h.s, W):
        hs = [rect(a - c / 2, a + c / 2, b, b + d) for a, b, c, d in w]
        backing(MO, f, U, Hh, hs, 0.25)
        masonry(ST, MO, f, U, Hh, hs)
        for a, b, c, d in w:
            window(f, a, b, c, d)
    h.quoins(0, Hh)
    tp = gable(h, Hh, 48)
    c = h.c - h.ex * (h.L / 2 - 0.5) + UP * (tp - 0.7)
    b = Box(c[:2], 0.95, 1.7, c[2], -9)
    for f, U in b.s:
        backing(MO, f, U, 2.2)
        masonry(ST, MO, f, U, 2.2, cw=(0.25, 0.5))
    b.quoins(0, 2.2)
    block(
        ST, c + UP * 2.3, (1.25, 2.0, 0.2), np.stack([b.ex, b.ey, UP]), 0.04, 0.01, 0.6
    )
    # towers
    a0 = lambda x, y: math.atan2(-105 - y, -18 - x) % (2 * math.pi)
    A = a0(-26, 1)
    tower(
        (-26, 1),
        4.1,
        G0 - 3,
        13.2,
        1.0,
        [
            ((A + 0.25) * 4.1, 8.9, 0.24, 1.2),
            ((A - 0.55) * 4.1, 5.6, 0.24, 1.2),
            ((A + 0.75) * 4.1, 4.9, 0.24, 1.1),
        ],
        skip=(5,),
    )
    A = a0(20, 1)
    tower(
        (20, 1),
        3.3,
        G0 - 3,
        11.2,
        0.8,
        [((A + 0.1) * 3.3, 8.0, 0.5, 1.0), ((A - 0.6) * 3.3, 5.0, 0.24, 1.1)],
        False,
        5.4,
    )
    # curtain walls (irregular, stepped to follow the rock)
    curtain((-25, -3), (-15.4, -9.4), G0 - 4, 11.0, wins=[(5, 7.8, 0.2, 1.1)])
    f, U = curtain(
        (-15.4, -9.4),
        (-1.5, -11.6),
        G0 - 4,
        10.3,
        wins=[(4, 7.2, 0.2, 1.1), (9.5, 7.2, 0.2, 1.1)],
        skip=(4,),
    )
    curtain(
        (-1.5, -11.6),
        (11.3, -10.3),
        G0 - 4,
        11.2,
        wins=[(3.4, 7.6, 0.2, 1.1), (8, 7.5, 0.2, 1.1)],
    )
    # gatehouse
    g = Box((13.6, -8.4), 6.6, 5.4, G0 - 3.4, 9)
    Hg = 11.6
    hs0 = [arch(3.3, 1.35, 2.9, 4.6), rect(2.9, 3.7, 8.1, 9.4)]
    for i, (f, U) in enumerate(g.s):
        hs = hs0 if i == 0 else []
        backing(MO, f, U, Hg, hs, 0.12)
        masonry(ST, MO, f, U, Hg, hs)
        g2 = shift(f, 0.25, Hg)
        corbels(f, U, Hg, 0.25)

        def ge(u, v, g2=g2):
            return g2(u - 0.25, v)

        backing(MO, ge, U + 0.5, 0.9)
        masonry(ST, MO, ge, U + 0.5, 0.9)
        merlons(ge, U + 0.5, 0.9, 0.5)
    g.quoins(0, Hg)
    f = g.s[0][0]
    arch_ring(f, 3.3, 4.6, 1.35, 13)
    window(f, 3.3, 8.1, 0.8, 1.3)
    quad(MO, *[p + UP * Hg for p in g.K])
    P, A = frame(f, 3.3, 2.9)
    at = lambda x, y, z: P + A.T @ np.array([x, y, z])
    for i in range(11):
        block(WD, at(-1.3 + 0.26 * i, -1.1, 1.5), (0.245, 0.09, 3.4), A, 0.01, 0)
    for s in (-1, 1):

        def jb(u, v, s=s):
            return at(s * 1.35, -0.1, 0) - A[1] * u[:, None] + np.outer(
                v, UP
            ), np.broadcast_to(-A[0] * s, (len(u), 3))

        backing(MO, jb, 1.0, 2.0)
        masonry(ST, MO, jb, 1.0, 2.0, ch=(0.3, 0.45), cw=(0.4, 0.8), tone=0.6)
    for i in range(6):
        block(
            ST,
            at(0, 0.35 + 0.42 * i, -0.12 - 0.2 * i),
            (3.4, 0.5, 0.24),
            A,
            0.04,
            0.015,
            0.4,
            0.01,
            0.8,
        )  # steps
    curtain((16.9, -7.6), (19.5, -1.6), G0 - 3, 10.6)
    curtain((-26, 4), (-19, 12), G0 - 3, 10)
    curtain((20, 4), (12, 13), G0 - 3, 10)
    # causeway bridge
    o = np.array([22.6, -5.2, -1.6])
    du = np.array([math.cos(-0.035), math.sin(-0.035), 0])
    N = np.cross(du, UP)
    f = plane(o, du, N)
    L = 72
    top = 6.3
    hw = 4.1
    cs = [7.2 + 11.4 * i for i in range(6)]
    spr = 2.3
    hs = [arch(c, hw, 0, spr) for c in cs]
    for ff, s in ((f, 1),):
        backing(MO, ff, L, top, hs, 0.14)
        masonry(ST, MO, ff, L, top, hs)
        for c in cs:
            arch_ring(ff, c, spr, hw, 25, 0.7, 0.6)
    for c in cs:  # soffits and pier faces

        def so(u, v, c=c):
            a = np.pi * u / (np.pi * hw)
            p = (
                o
                + np.outer(c + np.cos(a) * hw, du)
                + np.outer(spr + np.sin(a) * hw, UP)
                - np.outer(v + 0.02, N)
            )
            return p, -(np.outer(np.cos(a), du) + np.outer(np.sin(a), UP))

        backing(MO, so, np.pi * hw, 3.4, (), 0.3)
        masonry(ST, MO, so, np.pi * hw, 3.4)
        for s in (-1, 1):

            def pf(u, v, c=c, s=s):
                return o + du * (c + s * hw) + np.outer(v, UP) - np.outer(
                    u, N
                ), np.broadcast_to(-du * s, (len(u), 3))

            backing(MO, pf, 3.4, spr)
            masonry(ST, MO, pf, 3.4, spr)
    par = shift(f, 0.0, top)
    x = 0
    while x < L:
        w = rng.uniform(0.55, 1.0)
        P, A = frame(par, x + w / 2, 0.0)
        block(
            ST,
            P + A.T @ np.array([0, -0.1, -0.02]),
            (w - 0.012, 0.55, 0.16),
            A,
            0.03,
            0.01,
            0.5,
            0.004,
            0.3,
        )
        x += w
    g = shift(f, -0.06, top + 0.05)
    backing(MO, g, L, 0.85)
    masonry(ST, MO, g, L, 0.85)
    x = 0
    while x < L:
        w = rng.uniform(0.5, 0.95)
        P, A = frame(g, x + w / 2, 0.9)
        block(
            ST,
            P + A.T @ np.array([0, -0.22, 0.05]),
            (w - 0.015, 0.58, 0.2),
            A,
            0.07,
            0.014,
            0.2,
            0.008,
            0.0,
        )
        x += w
    quad(
        MO,
        o + UP * top,
        o + UP * top + du * L,
        o + UP * top + du * L - N * 3.4,
        o + UP * top - N * 3.4,
    )
    g2 = shift(f, -3.4, top)
    backing(MO, g2, L, 0.9)


castle()
log("stones", len(ST.V), ST.c)
for b in (ST, MO, DK, GL, WD):
    b.build()
SL.build(False)
log("castle meshes")


# ================= islet
def islet():
    s = 0.125
    x = np.arange(-62, 40, s)
    y = np.arange(-36, 34, s)
    X, Y = np.meshgrid(x, y)
    p = np.stack([X.ravel(), Y.ravel(), 0 * X.ravel()], 1)
    d = (
        np.sqrt(((X + 2.5) / 36) ** 2 + ((Y + 0.5) / 21.5) ** 2).ravel()
        + fbm(p, 0.045, 4) * 0.15
        + fbm(p, 0.16, 4) * 0.05
    )
    base = -3.2 + (G0 + 3.2) * ss(1.20, 0.80, d) ** 0.85
    from scipy.interpolate import LinearNDInterpolator

    def chisel(
        fn, sp, seed
    ):  # continuous planar facets: random points, joined by flat triangles
        r = np.random.default_rng(seed)
        n = int((x[-1] - x[0] + 8) * (y[-1] - y[0] + 8) / sp**2)
        c = np.stack(
            [r.uniform(x[0] - 4, x[-1] + 4, n), r.uniform(y[0] - 4, y[-1] + 4, n)], 1
        )
        return LinearNDInterpolator(c, fn(np.c_[c, 0 * c[:, 0]], r))(p[:, :2])

    def big(q, r):
        dd = (
            np.sqrt(((q[:, 0] + 2.5) / 36) ** 2 + ((q[:, 1] + 0.5) / 21.5) ** 2)
            + fbm(q, 0.045, 4) * 0.17
            + fbm(q, 0.13, 4) * 0.09
        )
        h = -3.2 + (G0 + 3.2) * ss(1.24, 0.82, dd) ** 0.8
        side = ss(1.3, 1.05, dd) * ss(0.70, 0.92, dd)
        return (
            h
            + r.normal(0, 0.62, len(q)) * side
            + fbm(q, 0.12, 4) * 1.5 * ss(0.62, 0.95, dd) * ss(1.4, 1.0, dd)
        )

    z = chisel(big, 2.1, 1)
    ter = 0
    for st, wt, ax_, ay_, sd in (
        (1.75, 0.50, 0.30, 0.10, 0),
        (0.72, 0.30, 0.36, 0.05, 40),
    ):  # tilted bedding: uneven thickness, broken up by joints
        blk = (
            facets(
                np.c_[
                    p[:, :2]
                    + np.stack([fbm(p + sd, 0.3, 3), fbm(p + sd + 5, 0.3, 3)], 1) * 0.8,
                    0 * z,
                ],
                3.2 * st**0.5,
                21 + sd,
                0.12,
            )
            * 0.9
        )
        q = z + ax_ * p[:, 0] + ay_ * p[:, 1] + fbm(p + sd, 0.09, 4) * 2.2 + blk * st
        q = q + 0.55 * st * np.sin(q * 1.9 / st + 3 * fbm(p + sd, 0.05, 2))
        k = np.floor(q / st)
        fr = q / st - k
        ter = ter + ((k + ss(0.22, 0.92, fr)) * st - q) * wt * ss(
            -0.35, 0.45, fbm(p + sd + 9, 0.13, 4) + 0.1
        )
    edge = ss(0.72, 0.90, d) * ss(1.45, 1.1, d)
    z = z + ter * edge
    z += (
        chisel(lambda q, r: r.normal(0, 1, len(q)), 0.95, 2) * 0.20 * (0.25 + edge)
        + chisel(lambda q, r: r.normal(0, 1, len(q)), 0.42, 3) * 0.075 * (0.3 + edge)
        + fbm(p, 1.3, 4) * 0.05
    )
    cc = np.random.default_rng(5).uniform([x[0], y[0]], [x[-1], y[-1]], (1500, 2))
    dd2, _ = cKDTree(cc).query(
        p[:, :2] * [1, 1] + np.stack([fbm(p, 0.4, 3), fbm(p + 9, 0.4, 3)], 1) * 0.7, k=2
    )
    z -= 0.42 * np.exp(-(((dd2[:, 1] - dd2[:, 0]) / 0.13) ** 2)) * edge  # joints
    # worn track from the gate to the bridge
    pl = np.array(
        [
            [14.0, -10.6, 5.02],
            [14.5, -13.2, 4.95],
            [17.4, -13.2, 4.85],
            [20.6, -10.4, 4.75],
            [23.4, -7.0, 4.70],
            [27, -7.1, 4.7],
        ]
    )
    bd_ = np.full(len(p), 1e9)
    tz = np.zeros(len(p))
    for a_, b_ in zip(pl[:-1], pl[1:]):
        e = b_ - a_
        k = np.clip(((p[:, :2] - a_[:2]) @ e[:2]) / (e[:2] @ e[:2]), 0, 1)
        q2 = np.hypot(*(p[:, :2] - a_[:2] - k[:, None] * e[:2]).T)
        w_ = q2 < bd_
        bd_ = np.where(w_, q2, bd_)
        tz = np.where(w_, a_[2] + k * e[2], tz)
    pw = ss(3.2, 1.2, bd_ + fbm(p, 0.5, 3) * 0.35)
    z = z * (1 - pw) + (tz + fbm(p, 2.2, 3) * 0.035) * pw
    pth = ss(1.75, 1.0, bd_ + fbm(p, 0.7, 3) * 0.35)
    lawn = ss(0.80, 0.66, d) * (1 - pw)
    z = z * (1 - lawn) + (np.minimum(z, G0 - 0.15) + 0) * lawn
    from scipy.ndimage import gaussian_filter as gf0

    Zg = z.reshape(X.shape)
    cav = np.clip(
        (gf0(Zg, 3.5) - Zg) / 0.6 + (gf0(Zg, 1.3) - Zg) / 0.22 * 0.5, 0, 1
    ).ravel() * (1 - pw)
    P = p.copy()
    P[:, 2] = z
    gy, gx = np.gradient(z.reshape(X.shape), s)
    from scipy.ndimage import gaussian_filter as gf

    sl = np.hypot(gf(gx, 2.2), gf(gy, 2.2)).ravel()
    ga = (
        ss(0.95, 0.45, sl)
        * ss(1.7, 2.7, P[:, 2] + fbm(p, 0.3, 4) * 1.1)
        * ss(-0.35, 0.15, fbm(p, 0.22, 5) + 0.3)
        * (1 - pth)
    ).astype(np.float32)
    F = gridf(len(x), len(y))
    mesh("islet", P, F, M["rock"], None, True, {"grass": ga, "cav": cav, "path": pth})
    return P, ga, sl, d


P, GA, SLP, Dd = islet()
log("islet")


def proto(name, V, F, mat, A=None):
    o = mesh(name, V, F, mat, A, False)
    sc.collection.objects.unlink(o)
    return o


def scatter(name, pts, rot, scl, protos, seed=0):
    col = bpy.data.collections.new(name + "_src")
    for o in protos:
        col.objects.link(o)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(pts))
    me.vertices.foreach_set("co", np.asarray(pts, np.float32).ravel())
    a = me.attributes.new("rot", "FLOAT_VECTOR", "POINT")
    a.data.foreach_set("vector", np.asarray(rot, np.float32).ravel())
    a = me.attributes.new("scl", "FLOAT_VECTOR", "POINT")
    a.data.foreach_set("vector", np.asarray(scl, np.float32).ravel())
    a = me.attributes.new("pick", "INT", "POINT")
    a.data.foreach_set(
        "value",
        np.random.default_rng(seed).integers(0, len(protos), len(pts)).astype(np.int32),
    )
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
    ng.interface.new_socket(
        "Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"
    )
    ng.interface.new_socket(
        "Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry"
    )
    N = ng.nodes
    I = N.new("NodeGroupInput")
    O = N.new("NodeGroupOutput")
    mp = N.new("GeometryNodeMeshToPoints")
    ip = N.new("GeometryNodeInstanceOnPoints")
    ci = N.new("GeometryNodeCollectionInfo")
    ci.inputs[0].default_value = col
    ci.inputs["Separate Children"].default_value = True
    ci.inputs["Reset Children"].default_value = True

    def at(n, t):
        q = N.new("GeometryNodeInputNamedAttribute")
        q.data_type = t
        q.inputs[0].default_value = n
        return [s for s in q.outputs if s.enabled][0]

    L = ng.links
    L.new(I.outputs[0], mp.inputs[0])
    L.new(mp.outputs[0], ip.inputs["Points"])
    L.new(ci.outputs[0], ip.inputs["Instance"])
    ip.inputs["Pick Instance"].default_value = True
    L.new(at("pick", "INT"), ip.inputs["Instance Index"])
    e = N.new("FunctionNodeEulerToRotation")
    L.new(at("rot", "FLOAT_VECTOR"), e.inputs[0])
    L.new(e.outputs[0], ip.inputs["Rotation"])
    L.new(at("scl", "FLOAT_VECTOR"), ip.inputs["Scale"])
    L.new(ip.outputs[0], O.inputs[0])
    o.modifiers.new("gn", "NODES").node_group = ng


def rocks():
    pr = []
    for k in range(6):
        g = np.linspace(-1, 1, 17)
        V = []
        F = []
        c = 0
        for ax in range(3):
            for sd in (-1, 1):
                a, b = np.meshgrid(g, g)
                q = np.zeros((289, 3))
                q[:, ax] = sd
                q[:, (ax + 1) % 3] = a.ravel()
                q[:, (ax + 2) % 3] = b.ravel()
                V.append(q)
                F.append(gridf(17, 17, c))
                c += 289
        V = np.concatenate(V)
        n = V / np.linalg.norm(V, axis=1, keepdims=True)
        v = n * 0.75 + V * 0.25
        v = (
            v
            * (
                1
                + (
                    facets(n * 1.0, 0.75, 50 + k, 0.45) * 0.22
                    + fbm(n + k * 7, 1.5, 4) * 0.10
                )[:, None]
            )
            * [1, 0.8, 0.62]
        )
        o = mesh("boulder", v, np.concatenate(F), M["rock"])
        sc.collection.objects.unlink(o)
        pr.append(o)
    i = np.nonzero((Dd > 0.93) & (Dd < 1.32) & (P[:, 2] > -1.1) & (P[:, 2] < 1.6))[0]
    i = rng.choice(i, 2600)
    n = len(i)
    s = np.exp(rng.normal(-1.35, 0.62, n)).clip(0.08, 1.5)
    scatter(
        "boulders",
        P[i] + [0, 0, 0.02],
        np.stack(
            [rng.normal(0, 0.35, n), rng.normal(0, 0.35, n), rng.uniform(0, 6.28, n)], 1
        ),
        np.stack([s, s * rng.uniform(0.7, 1.2, n), s * rng.uniform(0.7, 1.1, n)], 1),
        pr,
    )


def grassy():
    pr = []
    for k in range(5):
        V = []
        F = []
        A = []
        c = 0
        n = 30
        for b in range(n):
            a = rng.uniform(0, 6.28)
            r = rng.uniform(0, 0.13)
            h = rng.uniform(0.14, 0.42)
            l = rng.uniform(0.05, 0.28) * h / 0.3
            w = rng.uniform(0.006, 0.012)
            o = np.array([math.cos(a) * r, math.sin(a) * r, 0])
            d = np.array(
                [math.cos(a + rng.normal(0, 0.6)), math.sin(a + rng.normal(0, 0.6)), 0]
            )
            sd = np.array([-d[1], d[0], 0]) * w
            col = rng.random() ** 2
            for t in (0, 0.35, 0.7, 1):
                q = o + d * l * t**2 + UP * h * t * (1 - 0.25 * t)
                V += [q - sd * (1 - t * 0.9), q + sd * (1 - t * 0.9)]
                A += [(col, t, 0, 0)] * 2
            F += [
                [c + 2 * j, c + 2 * j + 1, c + 2 * j + 3, c + 2 * j + 2]
                for j in range(3)
            ]
            c += 8
        pr.append(proto("tuft", np.array(V), np.array(F), M["grass"], np.array(A)))
    w = GA * (P[:, 1] < 4)
    i = rng.choice(len(P), 75000, p=w / w.sum())
    i = i[GA[i] > 0.35]
    n = len(i)
    s = rng.uniform(0.45, 1.15, n)
    scatter(
        "grass",
        P[i] + rng.normal(0, 0.06, (n, 3)) * [1, 1, 0] - [0, 0, 0.03],
        np.stack(
            [rng.normal(0, 0.12, n), rng.normal(0, 0.12, n), rng.uniform(0, 6.28, n)], 1
        ),
        np.stack([s, s, s * rng.uniform(0.6, 1.2, n)], 1),
        pr,
    )


def leaves(name, n, size, spread, k0):
    pr = []
    for k in range(4):
        r = np.random.default_rng(k0 + k)
        V = []
        F = []
        for j in range(n):
            c = r.normal(0, 1, 3)
            c = c / np.linalg.norm(c) * r.uniform(0.45, 1) ** 0.6 * np.array(spread)
            d = r.normal(0, 1, 3)
            d /= np.linalg.norm(d)
            e = np.cross(d, r.normal(0, 1, 3))
            e /= np.linalg.norm(e)
            w = size * r.uniform(0.6, 1.3)
            V += [c - d * w, c + e * w * 0.55, c + d * w, c - e * w * 0.55]
            F.append([4 * j, 4 * j + 1, 4 * j + 2, 4 * j + 3])
        pr.append(proto(name, np.array(V), np.array(F), M["leaf"]))
    return pr


def ivy():
    a0 = math.atan2(-109, 8)
    PT = []
    AZ = []

    def grow(f, U, V, u0, wd, ht, seed, dens):
        r = np.random.default_rng(seed)
        n = int(U * V * dens)
        u = r.uniform(0, U, n)
        v = r.uniform(0, V, n)
        P_, N_ = f(u, v)
        q = fbm(np.stack([u, v * 0.55, 0 * u + seed], 1), 0.55, 6) * 0.62
        k = (
            np.exp(
                -(
                    (
                        (u - u0 - v * 0.12 * np.sin(seed))
                        / (wd * (1.25 - 0.6 * v / ht).clip(0.3))
                    )
                    ** 2
                )
            )
            * ss(ht, 0.05 * ht, v)
            + q * 1.35
            + r.normal(0, 0.05, n)
            - 0.42
            > 0
        )
        PT.append(P_[k] + N_[k] * r.uniform(0.03, 0.13, k.sum())[:, None])
        AZ.append(np.arctan2(N_[k][:, 1], N_[k][:, 0]))

    c = (-26, 1)
    A = math.atan2(-105 - 1, -18 + 26) % (2 * math.pi)
    grow(
        cyl([*c, G0 - 1.2], 4.15),
        2 * math.pi * 4.15,
        12,
        (A + 0.62) * 4.15,
        2.9,
        11.5,
        3,
        150,
    )
    a = np.array([-25, -3, G0 - 1.0])
    b = np.array([-15.4, -9.4, G0 - 1.0])
    d = b - a
    U = np.linalg.norm(d)
    grow(plane(a, d / U, np.cross(d / U, UP)), U, 7, 1.0, 4.6, 7.4, 4, 150)
    a = np.array([-1.5, -11.6, G0 - 1.0])
    b = np.array([11.3, -10.3, G0 - 1.0])
    d = b - a
    U = np.linalg.norm(d)
    grow(plane(a, d / U, np.cross(d / U, UP)), U, 7, U - 0.5, 2.2, 5.2, 9, 150)
    pt = np.concatenate(PT)
    az = np.concatenate(AZ)
    n = len(pt)
    s = rng.uniform(0.7, 1.3, n)
    log("ivy", n)
    scatter(
        "ivy",
        pt,
        np.stack([rng.normal(0, 0.3, n), rng.normal(0, 0.3, n), az], 1),
        np.stack([s, s, s], 1),
        leaves("ivyleaf", 9, 0.055, (0.05, 0.13, 0.13), 100),
    )


def shrubs():
    w = GA * (P[:, 1] < -3) * ss(0.78, 0.66, Dd)
    i = rng.choice(len(P), 130, p=w / w.sum())
    c = P[i]
    o = np.repeat(c, 14, 0)
    n = len(o)
    R = np.repeat(rng.uniform(0.35, 0.95, len(i)), 14)
    o = o + np.stack(
        [
            rng.normal(0, 0.55, n) * R,
            rng.normal(0, 0.55, n) * R,
            np.abs(rng.normal(0.35, 0.35, n)) * R,
        ],
        1,
    )
    s = rng.uniform(0.5, 1.2, n) * R
    scatter(
        "shrub",
        o,
        rng.uniform(0, 6.28, (n, 3)),
        np.stack([s, s, s], 1),
        leaves("shrubleaf", 110, 0.05, (0.5, 0.5, 0.45), 200),
    )


rocks()
grassy()
ivy()
shrubs()
log("scatter")


# ================= loch, hills, forest
def far():
    g = np.concatenate([[-9000], np.linspace(-400, 400, 3), [9000]])
    X, Y = np.meshgrid(g, g)
    mesh(
        "water",
        np.stack([X.ravel(), Y.ravel(), 0 * X.ravel()], 1),
        gridf(5, 5),
        M["water"],
    )
    x = np.linspace(-3600, 3600, 900)
    y = np.linspace(420, 6200, 640)
    X, Y = np.meshgrid(x, y)
    X = X * (0.35 + 0.65 * Y / 6200 * 1.5)
    p = np.stack([X.ravel(), Y.ravel(), 0 * X.ravel()], 1)
    sh = Y.ravel() - (760 + fbm(p, 0.0011, 3) * 330 - X.ravel() * 0.10)
    w = fbm(p, 0.0009, 3)[:, None] * 260
    h = (
        np.minimum(ridged(p + w, 0.00062, 7, 0.50), 0.80) * 800
        + fbm(p, 0.0021, 6) * 110
    )
    gap = np.exp(
        -(((X.ravel() - Y.ravel() * 0.10 + 120) / (260 + 0.16 * Y.ravel())) ** 2)
    )
    h = (
        h
        + ridged(p + w * 0.5, 0.0026, 6, 0.5) * 105 * ss(150, 900, sh)
        + (ridged(p, 0.012, 5, 0.55) - 0.4) * 58 * ss(150, 700, sh)
    )
    z = (
        h * ss(0, 1700, sh) ** 0.8 * (1 - 0.80 * gap)
        + ss(0, 260, sh) * 34
        - 6 * (sh < 0)
        + np.clip(sh, -60, 0) * 0.05
    )
    q = p.copy()
    q[:, 2] = z
    mesh("hills", q, gridf(900, 640), M["hill"])
    pr = []
    for k in range(5):  # conifers
        V = []
        F = []
        c = 0
        H = rng.uniform(11, 17)
        z0 = 1.2
        t = 0
        while z0 < H:
            R = (1 - z0 / H) ** 0.8 * H * 0.20 + 0.12
            n = 11
            for j in range(n):
                a = j * 2 * math.pi / n + t + rng.normal(0, 0.12)
                r = R * rng.uniform(0.65, 1.12)
                d = np.array([math.cos(a), math.sin(a), 0])
                s = np.array([-d[1], d[0], 0]) * r * 0.30
                o = UP * z0
                V += [
                    o,
                    o + d * r * 0.55 + s - UP * r * 0.18,
                    o + d * r - UP * r * 0.5,
                    o + d * r * 0.55 - s - UP * r * 0.18,
                ]
                F.append([c, c + 1, c + 2, c + 3])
                c += 4
            z0 += 0.55 + 0.02 * H
            t += 0.7
        V += [[-0.15, 0, 0], [0.15, 0, 0], [0.05, 0, H * 0.95], [-0.05, 0, H * 0.95]]
        F.append([c, c + 1, c + 2, c + 3])
        pr.append(proto("pine", np.array(V), np.array(F), M["needles"]))
    f = (
        (sh > 4)
        & (sh < 520)
        & (z > 0.6)
        & (z < 190)
        & (fbm(p, 0.0035, 4) + 0.35 * ss(300, 0, sh) > 0.12)
    )
    i = np.nonzero(f)[0]
    i = rng.choice(i, min(26000, len(i) * 4))
    n = len(i)
    s = rng.uniform(0.55, 1.35, n)
    scatter(
        "forest",
        q[i] + np.stack([rng.uniform(-5, 5, n), rng.uniform(-5, 5, n), 0 * s - 1.2], 1),
        np.stack([0 * s, 0 * s, rng.uniform(0, 6.28, n)], 1),
        np.stack([s, s, s * rng.uniform(0.85, 1.2, n)], 1),
        pr,
    )


far()


def birds():
    r = np.random.default_rng(8)
    V = []
    F = []
    c = 0
    for k in range(9):
        o = np.array([r.uniform(-34, -8), r.uniform(-14, 30), r.uniform(24, 35)])
        h = r.uniform(-0.9, 0.9)
        d = np.array([math.cos(h), math.sin(h), 0])
        s = np.array([-d[1], d[0], 0])
        w = r.uniform(-0.15, 0.5)
        for sg in (-1, 1):
            V += [
                o + d * 0.13,
                o - d * 0.12,
                o + s * sg * 0.34 - d * 0.07 + UP * w * 0.34,
                o + s * sg * 0.34 + d * 0.11 + UP * w * 0.34,
            ]
            F.append([c, c + 1, c + 2, c + 3])
            V += [
                o + s * sg * 0.34 + d * 0.11 + UP * w * 0.34,
                o + s * sg * 0.34 - d * 0.07 + UP * w * 0.34,
                o + s * sg * 0.72 - d * 0.16 + UP * w * 0.22,
                o + s * sg * 0.70 - d * 0.10 + UP * w * 0.22,
            ]
            F.append([c + 4, c + 5, c + 6, c + 7])
            c += 8
        V += [o + d * 0.3, o + UP * 0.06, o - d * 0.32, o - UP * 0.06]
        F.append([c, c + 1, c + 2, c + 3])
        c += 4
    mesh(
        "gulls",
        np.array(V),
        np.array(F),
        mats.simple("gull", (0.42, 0.42, 0.41), 0.7),
        None,
        False,
    )


birds()
log("far")
# ================= light, sky, camera
SUN_AZ, SUN_EL = float(arg.get("az", -68)), float(arg.get("el", 17))


def world():
    w = bpy.data.worlds.new("w")
    sc.world = w
    if w.node_tree is None:
        w.use_nodes = True
    w.node_tree.nodes.clear()
    t = mats.NT(w.node_tree)
    o = t("OutputWorld")
    co = t("TexCoord").outputs["Generated"]
    x = t("SeparateXYZ", {0: co}).outputs
    sk = t("TexSky")
    sk.sky_type = "MULTIPLE_SCATTERING"
    sk.sun_disc = False
    sk.sun_elevation = math.radians(SUN_EL)
    sk.sun_rotation = math.radians(180 + SUN_AZ)
    sk.altitude = 50
    dz = t.m("ADD", t.m("MAXIMUM", x[2], 0.0), 0.09)
    p = t(
        "CombineXYZ", {0: t.m("DIVIDE", x[0], dz), 1: t.m("DIVIDE", x[1], dz), 2: 0.0}
    ).outputs[0]
    n = t.noise(t.scale(p, (0.55, 0.95, 1)), 1.15, 9, 0.60, 0.35)
    n2 = t.noise(t.scale(p, (0.55, 0.95, 1)), 0.42, 3, 0.5)
    d = t.m("ADD", n, t.rng(n2, 0.3, 0.7, -0.16, 0.16))
    f = t.rng(d, 0.44, 0.63)
    sh = t.rng(d, 0.52, 0.80)
    cl = t.mix(sh, (1.0, 0.93, 0.86), (0.36, 0.39, 0.45))
    cl = t.mix(1.0, cl, (float(arg.get("cb", 0.62)),) * 3, "MULTIPLY")
    b1 = t("Background", {0: sk.outputs[0], 1: float(arg.get("sky", 0.095))})
    b2 = t("Background", {0: cl, 1: 1.0})
    m = t(
        "MixShader", {0: t.m("MULTIPLY", f, 0.93), 1: b1.outputs[0], 2: b2.outputs[0]}
    )
    t.l.new(m.outputs[0], o.inputs[0])
    l = bpy.data.lights.new("sun", "SUN")
    l.energy = float(arg.get("sun", 9.0))
    l.angle = math.radians(0.8)
    l.color = (1, 0.77, 0.52)
    s = bpy.data.objects.new("sun", l)
    sc.collection.objects.link(s)
    from mathutils import Vector

    a = math.radians(SUN_AZ)
    e = math.radians(SUN_EL)
    v = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    s.rotation_euler = v.to_track_quat("Z", "Y").to_euler()


world()
from mathutils import Vector

CAMS = {
    "wide": ((-19, -108, 3.4), (4.5, 0, 14.2), 43, 8),
    "close": ((5, -37, 5.2), (9.5, -6, 11.6), 40, 5.6),
    "keep": ((-6, -46, 12), (3, 4, 21), 75, 8),
}
c = bpy.data.cameras.new("c")
co = bpy.data.objects.new("c", c)
sc.collection.objects.link(co)
sc.camera = co
p, tg, fl, fs = CAMS[CAM]
co.location = p
co.rotation_euler = (Vector(tg) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
c.lens = fl
c.clip_end = 20000
c.dof.use_dof = True
c.dof.focus_distance = (Vector(tg) - Vector(p)).length
c.dof.aperture_fstop = fs
if CLAY:
    m, t, o = mats.new("clay")
    mats.fin(t, o, (0.5, 0.5, 0.5), 0.9)
    for me in bpy.data.meshes:
        if me.name != "water" and len(me.materials):
            me.materials[0] = m
r = sc.render
r.engine = "CYCLES"
cy = sc.cycles
cy.device = "CPU"
cy.samples = SPP
cy.use_adaptive_sampling = True
cy.adaptive_threshold = 0.02
cy.use_denoising = True
cy.denoiser = "OPENIMAGEDENOISE"
cy.max_bounces = 5
cy.diffuse_bounces = 3
cy.glossy_bounces = 3
cy.caustics_reflective = False
cy.caustics_refractive = False
cy.sample_clamp_indirect = 4
r.resolution_x = RW
r.resolution_y = int(RW * 9 / 16)
r.use_persistent_data = False
vl = sc.view_layers[0]
vl.use_pass_z = True
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
r.image_settings.media_type = (
    "MULTI_LAYER_IMAGE"
    if hasattr(r.image_settings, "media_type")
    else r.image_settings.media_type
)
r.image_settings.file_format = "OPEN_EXR_MULTILAYER"
r.image_settings.color_depth = "32"
r.filepath = os.path.abspath("tmp_" + os.path.basename(OUT)[:-4] + ".exr")
if "blend" in arg:
    bpy.ops.wm.save_as_mainfile(filepath=arg["blend"], compress=True)
log("render")
bpy.ops.render.render(write_still=True)
log("done")
