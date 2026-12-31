# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""a rainy afternoon by the cafe window: drops on the glass, wet street outside, one candle inside"""

import math, numpy as np, bpy
from mathutils import Matrix, Vector
from scipy.spatial import cKDTree
from kit.geo import *
from kit import mat, rig
from kit.props.book import book
from kit.props.coffee import coffee

ASPECT = 3 / 2
BOUNCES = 12
WY = 0.235  # the pane
CAMS = {
    "hero": dict(
        loc=(0.020, -0.640, 0.235),
        target=(0.012, 0.05, 0.112),
        lens=45,
        fstop=6.3,
        focus=(-0.03, 0.060, 0.06),
    ),
    "drops": dict(
        loc=(-0.02, -0.20, 0.20),
        target=(0.02, WY, 0.185),
        lens=60,
        fstop=5.6,
        focus=(0.02, WY, 0.185),
    ),
    "cup": dict(
        loc=(-0.13, -0.37, 0.190),
        target=(-0.068, -0.03, 0.062),
        lens=58,
        fstop=6.3,
        focus=(-0.07, -0.055, 0.058),
    ),
}
CAMS["book"] = dict(
    loc=(0.10, -0.27, 0.23), target=(0.158, 0.01, 0.02), lens=60, fstop=8.0
)
CONTACT = {"saucer": 0.0, "cover_bottom": 0.0, "candle_cup": 0.0}
MUST_SEE = {
    "hero": ("cup", "latte", "cover_top", "candle_cup", "spoon"),
    "cup": ("cup", "latte", "spoon"),
    "book": ("cover_top",),
    "drops": (),
}
CLAY_HIDE = ("window_pane", "_rain", "_steam", "_film")
LINT_IGNORE = ("_", "out_", "window_pane")
DEVELOP = dict(ev=0.12, bloom=0.55, thr=0.85)
D2R = math.radians


def rain():
    rg = np.random.default_rng(21)
    X0, X1, Z0, Z1 = -0.62, 0.66, 0.020, 0.62
    W = mat.clear("rain_water", (1, 1, 1), 1.333, 0.0, 0.98)

    def drop(k, kind):
        """closed water lens; local +x points down the pane, +z away from it"""
        r_ = np.random.default_rng(100 * kind + k)
        n, m = 44, 14
        u, v = np.meshgrid(
            np.linspace(0, 2 * math.pi, n, endpoint=False), np.linspace(0, 1, m)
        )
        rad = np.sin(v * math.pi / 2) ** 0.82
        h = np.cos(v * math.pi / 2) * (0.62, 0.50, 0.40)[kind]
        w = (
            1
            + (0.03, 0.10, 0.13)[kind] * np.sin(2 * u + r_.uniform(0, 6))
            + (0.02, 0.06, 0.08)[kind] * np.sin(3 * u + r_.uniform(0, 6))
        )
        x, y = rad * np.cos(u) * w, rad * np.sin(u) * w
        if kind == 2:
            x = x * 1.32
            y = y * (1 + 0.20 * x)
            h = h * (1 + 0.28 * x)  # heavy drops sag
        V = np.stack([x, y, h], -1).reshape(-1, 3)
        b = V[-n:].copy()
        q = np.concatenate([b * [0.5, 0.5, 1], b * [0.001, 0.001, 1]])
        F = np.concatenate(
            [gridf(n, m, wrap=True), gridf(n, 3, n * (m - 1), wrap=True)]
        )
        return mesh("_rainp", np.concatenate([V, q]), F, W)

    P = [[drop(k, j) for k in range(5)] for j in range(3)]
    # runs: a heavy drop slides, sweeps the small ones away and leaves beads behind
    runs = []
    beads = []
    heads = []
    for i in range(46):
        x = rg.uniform(X0, X1)
        zt = rg.uniform(0.30, Z1)
        ze = rg.uniform(0.05, zt - 0.10)
        z = np.arange(zt, ze, -0.0025)
        x = (
            x
            + np.cumsum(rg.normal(0, 0.00038, len(z)))
            + 0.0022 * np.sin(z * rg.uniform(18, 46) + i)
        )
        runs.append(np.stack([x, z], 1))
        heads.append((x[-1], z[-1], rg.uniform(0.0030, 0.0046)))
        s = 0
        while s < len(z) - 10:
            beads.append(
                (x[s] + rg.normal(0, 0.0005), z[s], rg.uniform(0.0005, 0.0014))
            )
            s += int(rg.uniform(2, 8))
    n = 16000
    c = np.concatenate(
        [
            np.array(heads),
            np.array(beads),
            np.stack(
                [
                    rg.uniform(X0, X1, 230),
                    rg.uniform(Z0, Z1, 230),
                    rg.uniform(0.0026, 0.0044, 230),
                ],
                1,
            ),
            np.stack(
                [
                    rg.uniform(X0, X1, 2600),
                    rg.uniform(Z0, Z1, 2600),
                    rg.uniform(0.0011, 0.0025, 2600),
                ],
                1,
            ),
            np.stack(
                [
                    rg.uniform(X0, X1, n),
                    rg.uniform(Z0, Z1, n),
                    np.exp(rg.normal(-7.55, 0.38, n)).clip(0.0002, 0.0012),
                ],
                1,
            ),
        ]
    )
    nf = len(heads) + len(beads)
    R = cKDTree(np.concatenate(runs))
    d, _ = R.query(c[:, :2])
    keep = (np.arange(len(c)) < nf) | (d > 0.0034 + c[:, 2] * 0.6)
    c = c[keep]
    T = cKDTree(c[:, :2])
    ok = np.ones(len(c), bool)
    for i in range(
        len(c)
    ):  # bigger ones were listed first: they swallow what they touch
        if ok[i]:
            for j in T.query_ball_point(c[i, :2], c[i, 2] * 1.25 + 0.0012):
                if (
                    j > i
                    and np.hypot(*(c[j, :2] - c[i, :2])) < (c[i, 2] + c[j, 2]) * 1.06
                ):
                    ok[j] = False
    c = c[ok]
    kind = np.where(c[:, 2] > 0.0025, 2, np.where(c[:, 2] > 0.0011, 1, 0))
    e0 = align([[0, 1, 0]])[0]
    for k in range(3):
        q = c[kind == k]
        m = len(q)
        s = q[:, 2]
        scatter(
            f"_rain{k}",
            np.stack([q[:, 0], np.full(m, WY + 0.0002), q[:, 1]], 1),
            np.tile(e0, (m, 1)),
            np.stack([s * (rg.uniform(1, 1.25, m) if k else 1), s, s], 1),
            P[k],
            k,
        )
    for i, q in enumerate(runs):  # the wet film just above each running drop
        q = q[-int(rg.uniform(10, 34)) :]
        L = len(q)
        u = np.linspace(0, 1, L)
        a = np.linspace(0, math.pi, 9)
        w = heads[i][2] * (0.10 + 0.62 * u**1.5)
        V = np.stack(
            [
                q[:, 0][:, None] + w[:, None] * np.cos(a),
                WY + 0.0002 + w[:, None] * 0.34 * np.sin(a),
                np.repeat(q[:, 1][:, None], 9, 1),
            ],
            -1,
        ).reshape(-1, 3)
        o = mesh("_film", V, gridf(9, L), W)
    print("DROPS", len(c), "runs", len(runs))


def window():
    m, t, o = mat.new("pane")
    co = t.pos()
    x = t.xyz(co)
    fr = t("Fresnel", {"IOR": 1.5}).outputs[0]
    tr = t("BsdfTransparent", {0: (0.97, 0.985, 0.98, 1)})
    gl = t("BsdfGlossy", {0: (1, 1, 1, 1), 1: 0.0})
    a = t("MixShader", {0: fr, 1: tr.outputs[0], 2: gl.outputs[0]})
    # breath of condensation low down and in the corners
    f = t.m("ADD", t.rng(x[2], 0.02, 0.17, 0.75, 0), t.rng(x[0], 0.24, 0.55, 0, 0.35))
    f = t.mul(
        t.rng(
            t.m("ADD", f, t.rng(t.noise(co, 7, 6, 0.6), 0.3, 0.7, -0.35, 0.25)),
            0.0,
            0.9,
        ),
        0.42,
    )
    d = t("BsdfTranslucent", {0: (0.80, 0.84, 0.86, 1)})
    b = t("MixShader", {0: f, 1: a.outputs[0], 2: d.outputs[0]})
    lp = t("LightPath").outputs["Is Shadow Ray"]
    t.l.new(
        t("MixShader", {0: lp, 1: b.outputs[0], 2: tr.outputs[0]}).outputs[0],
        o.inputs[0],
    )
    mesh(
        "window_pane",
        [[-0.8, WY, 0.0], [0.8, WY, 0.0], [0.8, WY, 0.8], [-0.8, WY, 0.8]],
        [[0, 1, 2, 3]],
        m,
    )
    FR = mat.painted(
        "window_paint",
        (0.030, 0.038, 0.036),
        under=(0.24, 0.15, 0.08),
        rough=0.42,
        wear=1.1,
        r=0.002,
        s=2.2,
    )
    SL = mat.painted(
        "sill_paint",
        (0.030, 0.038, 0.036),
        under=(0.24, 0.15, 0.08),
        rough=0.45,
        wear=1.2,
        r=0.003,
        s=2.2,
    )
    put(rbox("window_mull", (0.030, 0.040, 0.9), FR, 0.004, 4), (-0.262, WY, 0.42))
    put(rbox("window_rail", (1.7, 0.046, 0.030), FR, 0.005, 4), (0, WY, 0.010))
    put(rbox("window_bead", (1.7, 0.012, 0.010), FR, 0.004, 3), (0, WY - 0.026, 0.027))
    put(rbox("window_right", (0.05, 0.05, 0.9), FR, 0.004, 4), (0.70, WY, 0.42))
    put(rbox("window_left", (0.05, 0.05, 0.9), FR, 0.004, 4), (-0.78, WY, 0.42))
    put(rbox("window_sill", (1.7, 0.030, 0.016), SL, 0.005, 4), (0, WY - 0.043, 0.004))


def counter():
    W = mat.wood(
        "walnut",
        (0.028, 0.013, 0.007),
        (0.150, 0.075, 0.036),
        0.30,
        axis=0,
        s=1.0,
        wear=0.6,
        plank="board",
    )
    for i, (y, w) in enumerate(
        ((-0.40, 0.17), (-0.225, 0.17), (-0.055, 0.16), (0.105, 0.15))
    ):
        o = rbox("counter", (1.9, w - 0.0008, 0.034), W, 0.0022, 4)
        put(o, (0.05 * i, y, -0.0171))
        o.data.attributes.new("board", "FLOAT", "POINT").data.foreach_set(
            "value", np.full(len(o.data.vertices), (0.31 + i * 0.618) % 1, np.float32)
        )


def candle():
    E = (-0.205, 0.100)
    G = mat.clear("candle_glass", (0.80, 0.42, 0.14), 1.5, 0.3, 0.8)
    o = lathe(
        "candle_cup",
        [
            (1e-5, 0.001),
            (0.026, 0, 0.002),
            (0.031, 0, 0.004),
            (0.0335, 0.010, 0.01),
            (0.0345, 0.062, 0.0008),
            (0.0335, 0.0628, 0.0006),
            (0.0322, 0.061, 0.001),
            (0.0310, 0.010, 0.006),
            (1e-5, 0.0075),
        ],
        G,
        seg=140,
    )
    o.location = (*E, 0)
    m, t, O = mat.new("wax")
    co = t.obj()
    r = t("VectorMath", {0: t.scale(co, (1, 1, 0))}, operation="LENGTH").outputs[
        "Value"
    ]
    p = mat.fin(
        t,
        O,
        t.mix(t.rng(r, 0, 0.022), (0.95, 0.74, 0.46), (0.80, 0.62, 0.42)),
        t.rng(t.noise(co, 90), 0.3, 0.7, 0.25, 0.5),
        t.bump(t.noise(co, 60, 4), 0.15, 0.0008),
        **{"Subsurface Weight": 1.0, "Subsurface Scale": 0.012},
    )
    p.inputs["Emission Color"].default_value = (1, 0.42, 0.10, 1)
    t.l.new(t.rng(r, 0.002, 0.026, 1.3, 0), p.inputs["Emission Strength"])
    lathe(
        "wax",
        [
            (1e-5, 0.008),
            (0.0312, 0.008),
            (0.0322, 0.040),
            (0.0300, 0.0388, 0.002),
            (0.0120, 0.0372, 0.004),
            (1e-5, 0.0370),
        ],
        m,
        seg=100,
    ).location = (*E, 0)
    tube(
        "wick",
        [
            (E[0], E[1], 0.036),
            (E[0] + 0.0004, E[1], 0.043),
            (E[0] + 0.0016, E[1], 0.0475),
        ],
        0.0007,
        mat.plain("wick_black", (0.02, 0.014, 0.01), 0.9),
        8,
    )
    m, t, O = mat.new("flame")
    z = t.xyz(t.obj())[2]
    fa = t("LayerWeight", {0: 0.35}).outputs["Facing"]
    c = t.mix(t.rng(z, 0.0, 0.007), (0.10, 0.22, 1.0), (1, 0.50, 0.13))
    c = t.mix(t.rng(z, 0.006, 0.016), c, (1, 0.70, 0.30))
    e = t(
        "Emission",
        {
            0: c,
            1: t.mul(t.rng(z, 0.0, 0.009, 1.5, 26.0), t.rng(fa, 0.0, 0.85, 1.0, 0.1)),
        },
    )
    tr = t("BsdfTransparent")
    t.l.new(
        t(
            "MixShader",
            {
                0: t.m(
                    "MAXIMUM", t.rng(fa, 0.2, 1.0, 0, 0.9), t.rng(z, 0.004, 0.0, 0, 0.6)
                ),
                1: e.outputs[0],
                2: tr.outputs[0],
            },
        ).outputs[0],
        O.inputs[0],
    )
    f = lathe(
        "_flame",
        [
            (1e-5, 0),
            (0.0022, 0.0015, 0.001),
            (0.0040, 0.0065, 0.004),
            (0.0030, 0.0135, 0.006),
            (0.0010, 0.0205, 0.004),
            (1e-5, 0.0240),
        ],
        m,
        seg=40,
        seg_f=8,
    )
    f.location = (E[0] + 0.0012, E[1], 0.0445)
    f.visible_shadow = False
    l = bpy.data.lights.new("candle", "POINT")
    l.energy = 0.55
    l.color = (1, 0.50, 0.18)
    l.shadow_soft_size = 0.006
    q = bpy.data.objects.new("candle", l)
    link(q)
    q.location = (E[0], E[1], 0.060)


def steam():
    m, t, o = mat.new("steam")
    co = t.obj()
    x = t.xyz(co)
    q = t.scale(co, (1, 1, 0.34))
    w = t(
        "VectorMath",
        {
            0: q,
            1: t(
                "VectorMath",
                {
                    0: t(
                        "TexNoise", {"Vector": q, "Scale": 20.0, "Detail": 2.0}
                    ).outputs[1],
                    "Scale": 0.055,
                },
                operation="SCALE",
            ).outputs[0],
        },
        operation="ADD",
    ).outputs[0]
    n = t.rng(t.noise(w, 34, 4, 0.55, 0.5), 0.50, 0.70)
    cx = t.m("SUBTRACT", x[0], t.mul(t.m("SINE", t.mul(x[2], 31.0)), 0.013))
    r = t.m("SQRT", t.m("ADD", t.mul(cx, cx), t.mul(x[1], x[1])))
    wd = t.rng(x[2], 0, 0.20, 0.040, 0.034)
    d = t.mul(
        n,
        t.rng(t.m("DIVIDE", r, wd), 0.25, 1.0, 1, 0),
        t.rng(x[2], 0.0, 0.012),
        t.rng(x[2], 0.05, 0.185, 1, 0),
        34.0,
    )
    v = t("VolumeScatter", {0: (1, 1, 1, 1), 1: d, 2: 0.35})
    t.l.new(v.outputs[0], o.inputs[1])
    put(rbox("_steam", (0.13, 0.13, 0.20), m, 0), (0, 0, 0))
    b = bpy.data.objects["_steam"]
    V = coords(b)
    V[:, 2] += 0.10
    set_coords(b, V)
    b.location = (-0.072, -0.055, 0.0585)


def street():
    """seen only through wet glass and out of focus: silhouettes, lights and reflections are enough"""
    rg = np.random.default_rng(5)
    G = -1.05
    m, t, o = mat.new("out_asphalt")
    co = t.pos()
    pud = t.rng(t.noise(t.scale(co, (0.5, 1.2, 1)), 0.9, 5, 0.6), 0.42, 0.58)
    mat.fin(
        t,
        o,
        t.mix(pud, (0.045, 0.048, 0.052), (0.016, 0.018, 0.021)),
        t.mix(pud, (0.30,) * 3, (0.05,) * 3),
        t.bump(t.noise(co, 24, 6, 0.7), 0.35, 0.02),
    )
    mesh(
        "out_road",
        [[-60, 0.6, G], [60, 0.6, G], [60, 90, G], [-60, 90, G]],
        [[0, 1, 2, 3]],
        m,
    )
    PV = mat.plain("out_paving", (0.13, 0.135, 0.14), 0.28)
    put(rbox("out_kerb", (120, 3.2, 0.15), PV, 0.02), (0, 12.8, G + 0.07))
    put(rbox("out_kerb2", (120, 2.2, 0.15), PV, 0.02), (0, 1.7, G + 0.03))

    def emit(n, c, s, shop=False):
        m, t, o = mat.new(n)
        q = (*c, 1)
        k = s
        if shop:  # a lit interior: shelves, goods, darker corners, lamps up high
            p = t.pos()
            x = t.xyz(p)
            g = t.voro(t.scale(p, (2.6, 0.1, 3.4)), 1.0, "F1", 1)
            b = t("SeparateColor", {0: g}).outputs[0]
            sh = t.rng(t.m("PINGPONG", x[2], 0.31), 0.0, 0.05, 0.15, 1.0)
            q = t.mix(
                t.rng(b, 0.15, 0.9),
                tuple(v * 0.10 for v in c),
                t.mix(t.noise(p, 1.7, 3), c, (c[0], c[1] * 0.72, c[2] * 0.55)),
            )
            q = t.mix(
                t.rng(t.noise(p, 0.55, 3), 0.35, 0.62), tuple(v * 0.07 for v in c), q
            )
            k = t.mul(sh, t.rng(x[2], G + 0.3, G + 2.4, 0.45, 1.5), s)
        t.l.new(t("Emission", {0: q, 1: k}).outputs[0], o.inputs[0])
        return m

    WM = [
        emit("out_warm", (1, 0.58, 0.25), 4.6, True),
        emit("out_warm2", (1, 0.72, 0.42), 3.4, True),
        emit("out_cool", (0.60, 0.80, 1.0), 1.7, True),
        emit("out_dim", (1, 0.50, 0.20), 0.9),
    ]
    x = -26
    while x < 28:  # facades with shops below and scattered lit rooms above
        w = rg.uniform(4.5, 8)
        h = rg.uniform(9, 17)
        k = rg.uniform(0.05, 0.13)
        F = mat.plain(
            f"out_wall{x:.0f}",
            tuple(
                k * np.array([1.05, 0.98, 0.92])
                if rg.random() < 0.6
                else k * np.array([1.2, 0.75, 0.6])
            ),
            0.7,
            s=20.0,
        )
        put(rbox("out_house", (w - 0.05, 6, h), F, 0.03), (x + w / 2, 17.4, G + h / 2))
        n = int(w / 1.6)
        for f in range(int((h - 4) / 2.9)):
            for j in range(n):
                lit = rg.random()
                mt = (
                    WM[int(rg.integers(0, 4))]
                    if lit < 0.27
                    else mat.plain("out_pane", (0.03, 0.035, 0.04), 0.08)
                    if "out_pane" not in bpy.data.materials
                    else bpy.data.materials["out_pane"]
                )
                put(
                    rbox("out_win", (0.85, 0.06, 1.5), mt, 0),
                    (x + (j + 0.5) * w / n, 14.38, G + 4.7 + f * 2.9),
                )
        s = WM[int(rg.integers(0, 2))] if rg.random() < 0.72 else WM[2]
        put(rbox("out_shop", (w * 0.78, 0.08, 2.1), s, 0), (x + w / 2, 14.36, G + 1.45))
        AW = mat.plain(
            f"out_awn{x:.0f}",
            [(0.20, 0.035, 0.03), (0.03, 0.09, 0.07), (0.05, 0.06, 0.10)][
                int(rg.integers(0, 3))
            ],
            0.6,
        )
        put(
            rbox("out_awning", (w * 0.86, 1.1, 0.08), AW, 0.02),
            (x + w / 2, 13.9, G + 2.85),
            (18, 0, 0),
        )
        for j in range(3):
            put(
                rbox("out_post", (0.09, 0.12, 2.2), F, 0),
                (x + w * (0.11 + 0.39 * j), 14.30, G + 1.45),
            )
        x += w
    PO = mat.plain("out_iron", (0.02, 0.022, 0.024), 0.4)
    LB = emit("out_bulb", (1, 0.62, 0.28), 38.0)
    BL = mesh("out_ball", (sphere_points(1),)[0], [[0, 0, 0, 0]], None) if 0 else None
    for x in (-9.5, -2.9, 4.6, 12.4):
        tube("out_lamp", [(x, 11.6, G), (x, 11.6, G + 4.1)], 0.05, PO, 10)
        lathe(
            "out_globe",
            [
                (1e-5, -0.17),
                (0.12, -0.12, 0.05),
                (0.17, 0, 0.1),
                (0.12, 0.12, 0.05),
                (1e-5, 0.17),
            ],
            LB,
            seg=24,
        ).location = (x, 11.6, G + 4.25)
    HL, TL = (
        emit("out_head", (1, 0.93, 0.80), 70.0),
        emit("out_tail", (1, 0.05, 0.02), 22.0),
    )
    CB = [
        mat.plain(f"out_car{i}", c, 0.18)
        for i, c in enumerate(
            ((0.05, 0.055, 0.065), (0.16, 0.03, 0.025), (0.22, 0.23, 0.24))
        )
    ]
    GLS = mat.plain("out_carglass", (0.015, 0.018, 0.02), 0.06)
    for i, (x, y, dr) in enumerate(
        ((-5.2, 6.9, 1), (4.3, 8.4, -1), (9.3, 8.8, 1), (-11.5, 6.3, -1))
    ):
        c = CB[i % 3]
        put(rbox("out_body", (4.1, 1.7, 0.62), c, 0.16, 5), (x, y, G + 0.62))
        put(
            rbox("out_cabin", (2.2, 1.5, 0.56), GLS, 0.22, 5),
            (x - 0.2 * dr, y, G + 1.16),
        )
        put(rbox("out_roof", (1.7, 1.4, 0.07), c, 0.03, 3), (x - 0.2 * dr, y, G + 1.45))
        for s in (-1, 1):
            for f, mt in ((1, HL), (-1, TL)):
                put(
                    lathe(
                        "out_light",
                        [
                            (1e-5, -0.03),
                            (0.085, -0.03, 0.02),
                            (0.085, 0.03, 0.02),
                            (1e-5, 0.04),
                        ],
                        mt,
                        seg=24,
                    ),
                    (x + dr * f * 2.05, y + s * 0.62, G + 0.72),
                    (0, 90, 0),
                )
            put(
                lathe(
                    "out_side",
                    [
                        (1e-5, -0.02),
                        (0.055, -0.02, 0.01),
                        (0.055, 0.02, 0.01),
                        (1e-5, 0.03),
                    ],
                    HL if s * dr > 0 else TL,
                    seg=20,
                ),
                (x + s * 1.93, y - 0.86, G + 0.72),
                (90, 0, 0),
            )
        for s in (-1.25, 1.25):
            put(
                lathe(
                    "out_wheel",
                    [(1e-5, -0.1), (0.32, -0.1, 0.04), (0.32, 0.1, 0.04), (1e-5, 0.1)],
                    PO,
                    seg=30,
                ),
                (x + s, y - 0.78, G + 0.32),
                (90, 0, 0),
            )
    CT = [
        mat.plain(f"out_coat{i}", c, 0.8)
        for i, c in enumerate(
            ((0.05, 0.045, 0.04), (0.14, 0.10, 0.06), (0.03, 0.045, 0.07))
        )
    ]
    UM = [
        mat.plain(f"out_umb{i}", c, 0.35)
        for i, c in enumerate(
            ((0.36, 0.035, 0.025), (0.02, 0.022, 0.025), (0.42, 0.27, 0.05))
        )
    ]
    for i, (x, y, ln) in enumerate(
        ((2.05, 12.5, 1), (-6.4, 12.6, -1), (-1.55, 12.9, 1), (-1.05, 12.95, 1))
    ):  # people hurrying past: coat, legs mid-stride, a tilted umbrella
        H = (1.0, 0.96, 1.03, 0.92)[i]
        o = lathe(
            "out_coat",
            [
                (1e-5, 0.52),
                (0.19, 0.52, 0.02),
                (0.165, 0.95, 0.1),
                (0.20, 1.34, 0.07),
                (0.075, 1.46, 0.03),
                (1e-5, 1.47),
            ],
            CT[i % 3],
            seg=30,
        )
        put(o, (x, y, G + 0.12), (0, 3 * ln, 0), (1.0 * H, 0.68 * H, H))
        lathe(
            "out_headp",
            [
                (1e-5, -0.12),
                (0.075, -0.07, 0.05),
                (0.088, 0.02, 0.06),
                (0.05, 0.11, 0.05),
                (1e-5, 0.125),
            ],
            CT[(i + 1) % 3],
            seg=20,
        ).location = (x + 0.05 * ln, y, G + 0.12 + 1.58 * H)
        for sg in (-1, 1):
            tube(
                "out_leg",
                [
                    (x + 0.02 * sg, y, G + 0.70 * H),
                    (x + 0.13 * sg * ln, y, G + 0.42),
                    (
                        x + (0.24 if sg * ln > 0 else -0.27),
                        y,
                        G + (0.13 if sg * ln > 0 else 0.20),
                    ),
                ],
                [0.085, 0.062, 0.045],
                CT[i % 3],
                10,
            )
        u = np.linspace(0, 1, 14)
        P = [(max(1e-5, 0.54 * a), 0.23 * (1 - a**2.1)) for a in u]
        put(
            lathe("out_umbrella", P, UM[i % 3], seg=40, seg_f=1),
            (x + 0.12 * ln, y, G + 1.90 * H),
            (8, 14 * ln, 20 * i),
        )
        tube(
            "out_stick",
            [(x + 0.09 * ln, y, G + 1.15), (x + 0.14 * ln, y, G + 2.05)],
            0.011,
            PO,
            6,
        )
    SB = [
        emit(f"out_dot{i}", c, q)
        for i, (c, q) in enumerate(
            (
                ((1, 0.62, 0.26), 26.0),
                ((1, 0.10, 0.05), 20.0),
                ((0.25, 1.0, 0.55), 14.0),
                ((0.75, 0.88, 1.0), 20.0),
            )
        )
    ]  # small lights near and far: signs, bikes, a string of bulbs
    for i in range(34):
        u = i / 33
        lathe(
            "out_bulbs",
            [(1e-5, -0.035), (0.035, 0, 0.02), (1e-5, 0.035)],
            SB[0],
            seg=12,
        ).location = (
            -7 + 13.5 * u,
            13.3,
            G + 3.45 - 0.42 * math.sin(math.pi * ((u * 4) % 1)),
        )
    for i in range(26):
        lathe(
            "out_dots",
            [(1e-5, -0.05), (0.05, 0, 0.03), (1e-5, 0.05)],
            SB[int(rg.choice([0, 0, 1, 2, 3]))],
            seg=12,
        ).location = (
            rg.uniform(-9, 9),
            rg.uniform(9.5, 13.5),
            G + rg.uniform(0.6, 3.2),
        )
    # rain in the air
    m, t, o = mat.new("out_streak")
    tr = t("BsdfTransparent")
    tl = t("BsdfTranslucent", {0: (0.9, 0.95, 1, 1)})
    t.l.new(
        t("MixShader", {0: 0.15, 1: tr.outputs[0], 2: tl.outputs[0]}).outputs[0],
        o.inputs[0],
    )
    s = mesh(
        "_streakp",
        [[-0.0009, 0, 0], [0.0009, 0, 0], [0.0188, 0, 0.36], [0.0170, 0, 0.36]],
        [[0, 1, 2, 3]],
        m,
    )
    n = 3600
    y = rg.uniform(1.0, 11, n)
    p = np.stack([rg.uniform(-1, 1, n) * (0.8 + y * 0.62), y, rg.uniform(G, 3.2, n)], 1)
    scatter(
        "_streaks",
        p,
        np.zeros((n, 3)),
        np.ones((n, 3)) * rg.uniform(0.5, 1.2, (n, 1)),
        [s],
    )


def light():
    def sky(t, x, y, z, d):
        c = t.mix(t.rng(z, -0.02, 0.75), (0.40, 0.47, 0.54), (0.20, 0.25, 0.32))
        c = t.tone(c, 0.5, t.scale(d, (1, 1, 2.6)), 2.2, 0.72, 1.28)
        ins = t.mix(
            t.rng(t.noise(d, 2.4, 4), 0.40, 0.62),
            (0.018, 0.013, 0.010),
            (0.095, 0.062, 0.038),
        )
        return t.mix(t.rng(y, -0.10, 0.12), ins, c), 1.0

    rig.world(sky)
    a = rig.area(
        (0.05, 1.05, 1.05),
        (0, -0.05, 0.0),
        (1.7, 1.0),
        15.0,
        (0.72, 0.85, 1.0),
        visible=False,
    )
    rig.area(
        (-1.05, -0.75, 0.70), (-0.02, -0.02, 0.03), (0.45, 0.45), 6.4, (1, 0.68, 0.40)
    )
    rig.area((0.9, -0.9, 0.6), (0.1, 0, 0.05), (0.8, 0.6), 1.0, (1, 0.78, 0.56))
    m, t, o = mat.new("_lampglow")
    t.l.new(
        t("Emission", {0: (1, 0.60, 0.27, 1), 1: 12.0}).outputs[0], o.inputs[0]
    )  # lamps behind the viewer, seen only as reflections in the pane
    for x, y, z in ((-0.62, -1.25, 0.62), (0.36, -1.75, 0.78), (1.05, -1.5, 0.60)):
        lathe(
            "_lampback",
            [(1e-5, -0.05), (0.045, -0.03, 0.02), (0.05, 0.01, 0.02), (1e-5, 0.055)],
            m,
            seg=30,
        ).location = (x, y, z)


def build():
    counter()
    coffee()
    bpy.data.objects["_cupset"].location = (-0.072, -0.055, 0)
    bpy.data.objects["_cupset"].rotation_euler = (0, 0, D2R(8))
    book()
    b = bpy.data.objects["_book"]
    b.location = (0.158, 0.000, 0)
    b.rotation_euler = (0, 0, D2R(-15))
    candle()
    window()
    rain()
    steam()
    street()
    light()
