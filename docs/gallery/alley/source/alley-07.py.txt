# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""a narrow back street just after the rain, blue dusk above, signs below. All names on the signs are invented"""

import math, numpy as np, bpy
from kit.geo import *
from kit import mat, rig

CAMS = {
    "hero": dict(
        loc=(0.35, -4.6, 1.05),
        target=(-0.12, 4.0, 1.55),
        lens=30,
        fstop=2.8,
        focus=(-0.5, 1.6, 1.0),
    ),
    "ground": dict(
        loc=(-0.30, -2.6, 0.34),
        target=(0.25, 2.5, 0.50),
        lens=40,
        fstop=2.8,
        focus=(0.3, 0.6, 0.1),
    ),
    "shop": dict(
        loc=(1.35, -0.9, 1.45),
        target=(-2.0, 3.3, 1.55),
        lens=38,
        fstop=4.0,
        focus=(-1.9, 3.0, 1.6),
    ),
}
DEVELOP = dict(ev=0.62, bloom=0.42, vig=0.3, thr=1.2)
LINT_IGNORE = ("_", "far_", "t_", "cable", "can", "bike_spoke", "crate")
BOUNCES = 8
SIZES = {"vend_body": (1.0, 0.72, 1.83)}
MUST_SEE = ("vend_body", "noren", "lantern")
XW = 2.05


def em(n, c, s, band=0.0, grime=0.3):
    """a lit panel: brighter over its tubes, dirty at the edges"""
    m, t, o = mat.new(n)
    p = t.pos()
    k = s
    if band:
        k = t.mul(t.rng(t.m("SINE", t.mul(t.xyz(p)[2], band)), -1, 1, 0.72, 1.15), s)
    k = t.mul(t.rng(t.noise(p, 5.0, 6, 0.7), 0.35, 0.6, 1 - grime, 1.0), k)
    if band:  # light falls off towards the frame
        g = t.xyz(t("TexCoord").outputs["Generated"])
        for a in (g[0], g[2]):
            e = t.m("ABSOLUTE", t.m("SUBTRACT", a, 0.5))
            k = t.mul(k, t.rng(e, 0.32, 0.5, 1.0, 0.62))
    t.l.new(t("Emission", {0: (*c, 1), 1: k}).outputs[0], o.inputs[0])
    return m


def room(n, c, s, ax):
    """a lit room behind curtains: folds, a dark gap, lamp near the top, every window its own brightness"""
    m, t, o = mat.new(n)
    p = t.pos()
    u, z = t.xyz(p)[ax], t.xyz(p)[2]
    g = t.xyz(t("TexCoord").outputs["Generated"])
    f = t.m("SINE", t.m("ADD", t.mul(u, 95.0), t.mul(t.noise(p, 3.0, 3), 14.0)))
    k = t.mul(t.rng(f, -1, 1, 0.45, 1.0), t.rng(g[2], 0.0, 1.0, 0.35, 1.15))
    k = t.mul(k, t.rng(t.rand(), 0, 1, 0.18, 1.1), s)
    t.l.new(t("Emission", {0: (*c, 1), 1: k}).outputs[0], o.inputs[0])
    return m


def concrete(n, col, rough=0.75, tile=0.0):
    """rain-streaked wall, dark and shiny where it is still wet near the ground"""
    m, t, o = mat.new(n)
    p = t.pos()
    x = t.xyz(p)
    st = t.noise(t.scale(p, (9, 9, 0.45)), 1.0, 6, 0.7)
    c = t.mix(t.rng(st, 0.36, 0.66), col, tuple(v * 0.38 for v in col))
    c = t.tone(c, 0.6, p, 1.6, 0.6, 1.35)
    wet = t.m(
        "MAXIMUM",
        t.rng(t.m("ADD", x[2], t.mul(t.noise(p, 3.0, 5), 0.9)), 0.95, 0.45),
        t.rng(st, 0.60, 0.72, 0, 0.7),
    )
    b = t.bump(t.noise(p, 38, 7, 0.7), 0.35, 0.006)
    if tile:
        q = t("CombineXYZ", {0: t.m("ADD", x[0], x[1]), 1: x[2], 2: 0.0}).outputs[0]
        br = t(
            "TexBrick",
            {
                "Vector": q,
                "Scale": 1.0,
                "Brick Width": tile * 2.1,
                "Row Height": tile,
                "Mortar Size": 0.0045,
                "Mortar Smooth": 0.3,
                "Color1": (0.55, 0.55, 0.55, 1),
                "Color2": (1.2, 1.2, 1.2, 1),
                "Mortar": (0.35, 0.33, 0.31, 1),
            },
        )
        c = t.mix(1.0, c, br.outputs[0], "MULTIPLY")
        b = t.bump(br.outputs["Fac"], 0.8, -0.0035, b)
    c = t.mix(t.mul(wet, 0.55), c, tuple(v * 0.25 for v in col))
    mat.fin(t, o, c, t.mix(wet, (rough if not tile else 0.34,) * 3, (0.13,) * 3), b)
    return m


def build():
    G = globals()
    G["R"] = np.random.default_rng(21)
    G["M"] = dict(
        iron=mat.metal("iron", (0.10, 0.10, 0.105), 0.42, s=6.0, dirt=0.8),
        alu=mat.metal("alu", (0.52, 0.53, 0.54), 0.36, s=5.0, dirt=0.7),
        frame=mat.painted(
            "sign_frame", (0.05, 0.052, 0.055), (0.30, 0.24, 0.18), 0.4, 1.0, 0.004, 8.0
        ),
        pvc=mat.plain("pvc", (0.36, 0.35, 0.31), 0.5, 12.0),
        cable=mat.plain("cable", (0.012, 0.012, 0.013), 0.45, 10.0),
        dark=mat.plain("hole", (0.008, 0.008, 0.009), 0.8, 10.0),
        wood=mat.wood(
            "door_wood",
            (0.055, 0.028, 0.014),
            (0.17, 0.092, 0.045),
            0.45,
            axis=2,
            s=5.0,
        ),
        rub=mat.plain("rubber", (0.014, 0.014, 0.015), 0.55, 6.0),
        glass=mat.clear("pane", (0.93, 0.97, 0.96), smudge=0.6, s=6.0),
        dim=mat.plain("dark_pane", (0.018, 0.022, 0.028), 0.07, 8.0),
    )
    road()
    walls()
    ramen()
    vending()
    signs()
    cables()
    bike(-1.33, 0.55, 8)
    props()
    details()
    far()
    light()


def road():
    X = np.linspace(-XW - 0.1, XW + 0.1, 220)
    Y = np.concatenate([np.linspace(-5.5, 8, 760), np.geomspace(8.05, 46, 120)])
    x, y = np.meshgrid(X, Y)
    P = np.stack([x.ravel(), y.ravel(), 0 * x.ravel()], 1)
    z = (
        0.010 * fbm(P, 0.8, 3)
        + 0.0035 * fbm(P, 5, 3)
        - 0.010 * (np.abs(P[:, 0]) / XW) ** 2
    )
    P[:, 2] = z
    lv = -0.0026
    m, t, o = mat.new("asphalt")
    p = t.pos()
    h = t.attr("h")
    w = t.rng(
        t.m("ADD", h, t.mul(t.rng(t.noise(p, 16, 4), 0.3, 0.7, -1, 1), 0.0014)),
        lv + 0.0009,
        lv - 0.0009,
    )
    st = t.voro(p, 105, "F1")
    ag = t.rng(st, 0, 0.55, 1, 0)
    g2 = t.noise(p, 260, 4, 0.7)
    c = t.mix(
        t.rng(t.voro(p, 105, "F1", 1), 0, 1),
        (0.018, 0.018, 0.019),
        (0.050, 0.049, 0.047),
    )
    c = t.tone(c, 0.7, p, 1.3, 0.55, 1.4)
    line = t.mul(
        t.rng(t.m("ABSOLUTE", t.m("SUBTRACT", t.xyz(p)[0], 1.34)), 0.058, 0.052),
        t.rng(t.noise(p, 22, 7, 0.75), 0.44, 0.56),
    )
    c = t.mix(t.mul(line, 0.75), c, (0.42, 0.41, 0.37))
    c = t.mix(w, c, (0.010, 0.011, 0.012))
    r = t.mix(
        w,
        t.mix(t.rng(t.noise(p, 2.2, 5), 0.35, 0.65), (0.11,) * 3, (0.30,) * 3),
        (0.012,) * 3,
    )
    k = t.m("SUBTRACT", 1.0, w)
    rip = t.noise(p, 14, 2)
    b = t.bump(ag, t.mul(k, 0.85), 0.0032)
    b = t.bump(g2, t.mul(k, 0.4), 0.0012, b)
    b = t.bump(rip, t.mul(w, 0.05), 0.004, b)
    mat.fin(t, o, c, r, b, **{"Specular IOR Level": 0.5})
    mesh("road", P, gridf(len(X), len(Y)), m, attrs=dict(h=z))
    k = concrete("kerb_stone", (0.20, 0.195, 0.185), 0.6)
    R_ = np.random.default_rng(2)
    for s in (-1, 1):
        for i in range(36):
            yy = -5.2 + i * 0.62
            put(
                rbox("drain", (0.30, 0.605, 0.06), k, 0.006),
                (s * (XW - 0.17), yy, -0.012 + R_.normal(0, 0.0016)),
                (R_.normal(0, 0.25), 0, R_.normal(0, 0.2)),
            )
            [
                put(
                    rbox("drain_slot", (0.13, 0.020, 0.01), M["dark"], 0.002),
                    (s * (XW - 0.17), yy - 0.12 + 0.08 * j, 0.0145),
                )
                for j in range(4)
            ]
    lathe(
        "manhole",
        [
            (1e-6, 0.004),
            (0.27, 0.004, 0.001),
            (0.275, -0.001, 0.001),
            (0.29, -0.001),
            (0.292, 0.005, 0.001),
            (0.335, 0.004, 0.002),
            (0.34, -0.02),
        ],
        M["iron"],
        seg=120,
    ).location = (0.45, 0.55, -0.002)
    for i in range(-7, 8):
        for j in range(-7, 8):
            if (i * i + j * j) * 0.034**2 < 0.245**2:
                put(
                    rbox("manhole_stud", (0.022, 0.012, 0.005), M["iron"], 0.0015, 2),
                    (0.45 + i * 0.034, 0.55 + j * 0.034, 0.0035),
                    (0, 0, 45 + 90 * ((i + j) % 2)),
                )


def win(x, y, z, w, h, s, lit=None):
    """window in a side wall: frame, sill, two sashes, curtain light"""
    put(
        rbox("win_frame", (0.07, w + 0.10, h + 0.10), M["alu"], 0.006),
        (x - s * 0.012, y, z),
    )
    put(
        rbox("win_sill", (0.14, w + 0.2, 0.05), bpy.data.materials["kerb_stone"], 0.01),
        (x - s * 0.05, y, z - h / 2 - 0.07),
    )
    pm = lit or M["dim"]
    for k in (-1, 1):
        put(
            rbox("win_pane", (0.02, w / 2 - 0.05, h - 0.05), pm, 0.001),
            (x - s * (0.045 + 0.010 * k), y + k * w / 4, z),
        )
        put(
            rbox("win_bar", (0.035, 0.035, h), M["alu"], 0.004),
            (x - s * 0.05, y + k * 0.02, z),
        )


def ac(x, y, z, s):
    put(
        rbox("ac_body", (0.30, 0.80, 0.56), bpy.data.materials["ac_paint"], 0.018),
        (x - s * 0.21, y, z),
    )
    put(
        lathe(
            "ac_ring",
            [(0.19, 0), (0.20, 0.010, 0.004), (0.225, 0.010, 0.004), (0.235, 0)],
            bpy.data.materials["ac_paint"],
            seg=60,
        ),
        (x - s * 0.36, y + 0.12, z),
        (0, -90 * s, 0),
    )
    put(
        lathe("ac_fan", [(1e-6, 0), (0.195, 0)], M["dark"], seg=40),
        (x - s * 0.363, y + 0.12, z),
        (0, -90 * s, 0),
    )
    for r in (0.05, 0.085, 0.12, 0.155, 0.19):
        a = np.linspace(0, 6.283, 40)
        tube(
            "ac_grille",
            np.stack(
                [0 * a + x - s * 0.372, y + 0.12 + r * np.cos(a), z + r * np.sin(a)], 1
            ),
            0.0028,
            M["alu"],
            5,
        )
    for k in (-1, 1):
        tube(
            "ac_bracket",
            [(x, y + k * 0.3, z - 0.30), (x - s * 0.36, y + k * 0.3, z - 0.30)],
            0.014,
            M["iron"],
            8,
        )
        tube(
            "ac_strut",
            [(x, y + k * 0.3, z - 0.55), (x - s * 0.32, y + k * 0.3, z - 0.31)],
            0.010,
            M["iron"],
            8,
        )
    u = np.linspace(0, 1, 24)
    tube(
        "ac_pipe",
        np.stack(
            [
                x - s * (0.10 + 0.05 * np.sin(u * 3)),
                y - 0.44 - 0.05 * np.sin(u * 3.1),
                z - 0.1 - 1.7 * u,
            ],
            1,
        ),
        0.017,
        M["pvc"],
        8,
    )


def walls():
    W = [
        concrete("wall_grey", (0.23, 0.225, 0.21)),
        concrete("wall_tile", (0.42, 0.40, 0.35), tile=0.045),
        concrete("wall_brown", (0.20, 0.135, 0.10), tile=0.06),
        concrete("wall_green", (0.13, 0.18, 0.165)),
        concrete("wall_pale", (0.34, 0.32, 0.28)),
    ]
    mat.plain("ac_paint", (0.50, 0.49, 0.45), 0.45, 8.0)
    shp = [
        concrete("plinth", (0.12, 0.12, 0.12), 0.5),
        mat.painted(
            "shutter_paint",
            (0.20, 0.25, 0.27),
            (0.28, 0.17, 0.10),
            0.42,
            0.9,
            0.004,
            9.0,
        ),
        mat.painted(
            "shutter_green",
            (0.09, 0.17, 0.14),
            (0.28, 0.17, 0.10),
            0.42,
            0.9,
            0.004,
            9.0,
        ),
    ]
    warm = room("room_warm", (1, 0.56, 0.24), 2.4, 1)
    cool = room("room_cool", (0.72, 0.86, 1.0), 1.1, 1)
    for s in (-1, 1):
        y = -6.0
        i = 0
        while y < 34:
            L = float(R.uniform(3.6, 5.2))
            h = float(R.uniform(7.5, 12.5))
            w = W[(i * 2 + (s > 0)) % 5]
            if s < 0 and i == 0:
                L = 7.2
                w = W[4]  # the noodle shop needs its own bay
            if s < 0 and i == 1:
                L = 5.0
                w = W[2]
            x = s * XW
            put(
                rbox("wall", (4, L - 0.03, h), w, 0.03),
                (x + s * 2.0, y + L / 2, h / 2 + 3.0 if (s < 0 and i == 1) else h / 2),
            )
            put(
                rbox("wall_band", (0.10, L - 0.03, 0.16), W[0], 0.015),
                (x - s * 0.03, y + L / 2, 2.92),
            )
            put(
                rbox("parapet", (0.24, L, 0.22), W[0], 0.02),
                (x + s * 0.06, y + L / 2, h + (3.1 if (s < 0 and i == 1) else 0.1)),
            )
            if not (s < 0 and i in (1,)):
                yy = y + 0.35
                while yy < y + L - 1.2:
                    if s > 0 and 1.5 < yy + 0.9 < 3.9:
                        yy += 1.0
                        continue
                    ww = min(float(R.uniform(1.7, 2.5)), y + L - 0.3 - yy)
                    typ = R.random()
                    if typ < 0.62:
                        n = 30
                        zz = np.linspace(0, 2.45, n * 8)
                        xx = 0.012 * np.sin(zz / 2.45 * n * 2 * math.pi)
                        V = np.concatenate(
                            [
                                np.stack(
                                    [x - s * (0.035 + xx), 0 * zz + q, zz + 0.04], 1
                                )
                                for q in (yy, yy + ww)
                            ]
                        )
                        F = gridf(len(zz), 2)
                        mesh(
                            "shutter",
                            V,
                            F if s < 0 else F[:, ::-1],
                            shp[1 + int(R.integers(0, 2))],
                        )
                        put(
                            rbox("shutter_box", (0.26, ww + 0.12, 0.26), shp[1], 0.02),
                            (x - s * 0.10, yy + ww / 2, 2.60),
                        )
                        [
                            put(
                                rbox(
                                    "shutter_rail", (0.06, 0.05, 2.5), M["alu"], 0.006
                                ),
                                (x - s * 0.045, q, 1.25),
                            )
                            for q in (yy - 0.02, yy + ww + 0.02)
                        ]
                    else:
                        put(
                            rbox(
                                "door",
                                (0.05, 0.92, 2.05),
                                M["wood"] if typ < 0.8 else shp[2],
                                0.008,
                            ),
                            (x - s * 0.03, yy + 0.6, 1.06),
                        )
                        put(
                            rbox("door_frame", (0.09, 1.06, 2.16), M["iron"], 0.008),
                            (x - s * 0.005, yy + 0.6, 1.08),
                        )
                        put(
                            lathe(
                                "knob",
                                [
                                    (1e-6, 0.05),
                                    (0.028, 0.045, 0.012),
                                    (0.026, 0.02, 0.008),
                                    (0.01, 0.015),
                                    (0.01, 0),
                                ],
                                M["alu"],
                                seg=24,
                            ),
                            (x - s * 0.055, yy + 0.24, 1.0),
                            (0, -90 * s, 0),
                        )
                        win(
                            x,
                            yy + 1.65,
                            1.55,
                            0.75,
                            0.9,
                            s,
                            warm if R.random() < 0.3 else None,
                        ) if ww > 2.1 else None
                    yy += ww + 0.32
            for f in range(int((h - 3) / 2.75) + (1 if s < 0 and i == 1 else 0)):
                n = max(1, int(L / 2.1))
                for j in range(n):
                    yy = y + (j + 0.5) * L / n + float(R.normal(0, 0.08))
                    z = 4.3 + f * 2.75
                    r = R.random()
                    win(
                        x,
                        yy,
                        z,
                        float(R.choice([0.9, 1.2, 1.5])),
                        1.15,
                        s,
                        warm if r < 0.22 else cool if r < 0.30 else None,
                    )
                    if R.random() < 0.55:
                        ac(x, yy + float(R.choice([-0.2, 0.3])), z - 1.05, s)
            for q in (y + 0.12, y + L - 0.2):
                if R.random() < 0.75:
                    a = float(R.uniform(0.035, 0.055))
                    tube(
                        "downpipe",
                        [
                            (x - s * 0.08, q, h - 0.2),
                            (x - s * 0.08, q, 2.0),
                            (x - s * 0.08, q, 0.12),
                        ],
                        a,
                        M["pvc"],
                        14,
                    )
                    [
                        put(
                            lathe(
                                "pipe_clip",
                                [
                                    (a + 0.002, -0.02),
                                    (a + 0.009, -0.018, 0.003),
                                    (a + 0.009, 0.018, 0.003),
                                    (a + 0.002, 0.02),
                                ],
                                M["alu"],
                                seg=24,
                            ),
                            (x - s * 0.08, q, zz),
                        )
                        for zz in (1.1, 2.6, 4.1, 5.6)
                    ]
            for q in range(int(R.integers(1, 4))):
                z0 = float(R.uniform(2.75, 3.4))
                u = np.linspace(0, 1, 20)
                tube(
                    "cable_wall",
                    np.stack(
                        [
                            0 * u + x - s * 0.03,
                            y + L * u,
                            z0 + 0.03 * np.sin(u * 9 + q) - 0.05 * np.sin(u * math.pi),
                        ],
                        1,
                    ),
                    0.008,
                    M["cable"],
                    6,
                )
            put(
                rbox(
                    "meter", (0.13, 0.24, 0.34), bpy.data.materials["ac_paint"], 0.012
                ),
                (x - s * 0.06, y + L - 0.5, 1.75),
            )
            y += L
            i += 1


def ramen():
    """open shop front, y 1.2..6.2 on the left: lit counter, lattice doors, split curtain, paper lanterns"""
    x = -XW
    y0, y1 = 1.25, 6.15
    Y = (y0 + y1) / 2
    pl = concrete("plaster_warm", (0.45, 0.34, 0.22), 0.8)
    W = M["wood"]
    put(
        rbox(
            "shop_floor",
            (2.4, y1 - y0, 0.08),
            concrete("shop_tile", (0.16, 0.13, 0.11), tile=0.12),
            0.01,
        ),
        (x - 1.2, Y, 0.04),
    )
    put(rbox("shop_back", (0.1, y1 - y0, 3.0), pl, 0.01), (x - 2.3, Y, 1.5))
    put(rbox("shop_ceiling", (2.4, y1 - y0, 0.1), W, 0.01), (x - 1.2, Y, 2.95))
    [
        put(rbox("shop_side", (2.4, 0.1, 3.0), pl, 0.01), (x - 1.2, q, 1.5))
        for q in (y0 - 0.02, y1 + 0.02)
    ]
    put(
        rbox(
            "counter",
            (0.5, y1 - y0 - 0.8, 0.06),
            mat.wood(
                "counter_top",
                (0.10, 0.050, 0.022),
                (0.30, 0.17, 0.085),
                0.3,
                axis=1,
                s=4.0,
            ),
            0.012,
        ),
        (x - 1.0, Y - 0.2, 1.05),
    )
    put(
        rbox("counter_front", (0.06, y1 - y0 - 0.8, 1.0), W, 0.01),
        (x - 0.86, Y - 0.2, 0.53),
    )
    CR = mat.plain("bowl_glaze", (0.55, 0.50, 0.42), 0.2, 2.0)
    RD = mat.plain("bowl_red", (0.40, 0.035, 0.022), 0.25, 2.0)
    for i in range(6):
        put(
            lathe(
                "bowl",
                [
                    (1e-6, 0.012),
                    (0.035, 0.012, 0.004),
                    (0.036, 0, 0.003),
                    (0.044, 0, 0.003),
                    (0.085, 0.055, 0.02),
                    (0.098, 0.082, 0.003),
                    (0.092, 0.082, 0.003),
                    (0.075, 0.045, 0.02),
                    (1e-6, 0.022),
                ],
                CR if i % 2 else RD,
                seg=48,
            ),
            (x - 1.02 + R.normal(0, 0.04), y0 + 0.6 + i * 0.66, 1.08),
        )
    for k in range(3):  # shelves of bottles and stacked bowls
        put(
            rbox("shelf", (0.24, y1 - y0 - 0.4, 0.03), W, 0.004),
            (x - 2.12, Y, 1.45 + 0.42 * k),
        )
        for i in range(24):
            q = y0 + 0.35 + i * 0.185 + R.normal(0, 0.02)
            H_ = R.uniform(0.16, 0.29)
            bm = ["bottle_a", "bottle_b", "bottle_c", "bowl_glaze"][
                int(R.integers(0, 4))
            ]
            put(
                lathe(
                    "bottle",
                    [
                        (1e-6, 0),
                        (0.034, 0, 0.006),
                        (0.034, H_ * 0.6, 0.02),
                        (0.013, H_ * 0.78, 0.01),
                        (0.013, H_, 0.003),
                        (1e-6, H_),
                    ],
                    bpy.data.materials.get(bm)
                    or mat.plain(
                        bm,
                        dict(
                            bottle_a=(0.05, 0.12, 0.05),
                            bottle_b=(0.18, 0.07, 0.02),
                            bottle_c=(0.32, 0.30, 0.24),
                        ).get(bm, (0.4, 0.4, 0.4)),
                        0.15,
                        2.0,
                    ),
                    seg=20,
                ),
                (x - 2.12, q, 1.465 + 0.42 * k),
            )
    LB = em("bulb", (1, 0.66, 0.34), 42.0, 0, 0)
    for i in range(4):
        q = y0 + 0.8 + i * 1.1
        tube(
            "cable_lamp", [(x - 1.0, q, 2.9), (x - 1.0, q, 2.12)], 0.005, M["cable"], 6
        )
        lathe(
            "lampshade",
            [
                (0.02, 0.10),
                (0.05, 0.095, 0.01),
                (0.15, 0, 0.004),
                (0.146, -0.002),
                (0.045, 0.088, 0.01),
            ],
            M["iron"],
            seg=48,
        ).location = (x - 1.0, q, 2.02)
        lathe(
            "_bulb",
            [(1e-6, -0.045), (0.036, -0.010, 0.03), (0.018, 0.05, 0.01), (1e-6, 0.055)],
            LB,
            seg=24,
        ).location = (x - 1.0, q, 2.05)
        l = rig.area(
            (x - 1.0, q, 1.99), (x - 1.0, q, 0), (0.2, 0.2), 16, (1, 0.66, 0.36)
        )
    rig.area((x - 1.2, Y, 2.8), (x - 0.2, Y, 0.4), (1.2, 3.6), 45, (1, 0.68, 0.38))
    for q in (y0 + 0.05, y1 - 0.05, y0 + 2.0, y0 + 3.55):
        put(rbox("post", (0.12, 0.12, 2.75), W, 0.008), (x + 0.0, q, 1.38))
    put(rbox("lintel", (0.16, y1 - y0, 0.20), W, 0.01), (x, Y, 2.72))
    put(rbox("transom", (0.09, y1 - y0, 0.07), W, 0.006), (x, Y, 2.16))
    for a, b in (
        (y0 + 3.6, y1 - 0.1),
        (y0 + 0.1, y0 + 0.62),
    ):  # lattice panels with frosted panes behind
        n = max(3, int((b - a) / 0.13))
        put(
            rbox(
                "_frost",
                (0.008, b - a, 2.05),
                mat.clear("frost", (1, 0.93, 0.82), smudge=8.0, shadow=0.7, s=9.0),
                0,
            ),
            (x - 0.02, (a + b) / 2, 1.12),
        )
        [
            put(
                rbox("lattice", (0.028, 0.020, 2.05), W, 0.003),
                (x + 0.01, a + (b - a) * k / n, 1.12),
            )
            for k in range(n + 1)
        ]
        [
            put(
                rbox("lattice_h", (0.030, b - a, 0.024), W, 0.003),
                (x + 0.012, (a + b) / 2, z),
            )
            for z in (0.12, 0.62, 1.30, 2.12)
        ]
    ind = mat.new("noren_cloth")
    m, t, o = ind
    p = t.obj()
    wv = t.m(
        "MULTIPLY",
        t.m("SINE", t.mul(t.xyz(p)[1], 3800.0)),
        t.m("SINE", t.mul(t.xyz(p)[2], 3800.0)),
    )
    c = t.tone(
        t.mix(
            t.rng(t.noise(p, 3, 6), 0.3, 0.7),
            (0.022, 0.034, 0.090),
            (0.040, 0.060, 0.145),
        ),
        0.4,
        p,
        40,
    )
    b = t.bump(wv, 0.3, 0.0006)
    pr = mat.fin(t, o, c, 0.88, b, **{"Sheen Weight": 0.2})
    t.l.new(t.rng(wv, -1, 1, 0.82, 0.95), pr.inputs["Roughness"])
    mat.add_translucent(t, o, pr, (0.05, 0.075, 0.20), 0.30)
    wh = mat.plain("noren_ink", (0.62, 0.60, 0.54), 0.85, 2.0)
    tube(
        "noren_rod",
        [(x + 0.10, y0 + 0.66, 2.20), (x + 0.10, y0 + 3.5, 2.20)],
        0.014,
        W,
        12,
    )
    for i, ch in enumerate("夜雨面馆"):
        a = y0 + 0.72 + i * 0.695
        w = 0.68
        u, v = np.meshgrid(np.linspace(0, 1, 40), np.linspace(0, 1, 50))
        f = (
            0.030 * np.sin(u * 9 + i * 1.7) * v
            + 0.018 * np.sin(u * 17 + i) * v**2
            + 0.06 * v**2 * math.sin(i * 2.1 + 0.6)
        )
        P = np.stack(
            [x + 0.105 + f, a + u * w + 0.012 * v * np.sin(i * 3.0), 2.19 - v * 0.62],
            -1,
        )
        o = mesh("noren", P.reshape(-1, 3), gridf(40, 50), m)
        q = sign(ch, 0.66, wh, 0.0004)
        q.rotation_euler = (math.pi / 2, 0, math.pi / 2)
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(q.evaluated_get(dg))
        V = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", V)
        V = V.reshape(-1, 3)
        uu = 0.5 + V[:, 0] / w
        vv = 0.5 - V[:, 1] / 0.62
        g = (
            0.030 * np.sin(uu * 9 + i * 1.7) * vv
            + 0.018 * np.sin(uu * 17 + i) * vv**2
            + 0.06 * vv**2 * math.sin(i * 2.1 + 0.6)
        )
        bpy.data.objects.remove(q)
        S = np.stack(
            [
                x + 0.1068 + g + V[:, 2] * 0.5,
                a + uu * w + 0.012 * vv * np.sin(i * 3.0),
                2.19 - vv * 0.62,
            ],
            1,
        )
        me.vertices.foreach_set("co", S.astype(np.float32).ravel())
        link(bpy.data.objects.new("t_noren", me))
    m, t, o = mat.new("paper_red")
    p = t.obj()
    z = t.xyz(p)[2]
    rib = t.m("SINE", t.mul(z, 240.0))
    hot = t.rng(t.m("ABSOLUTE", z), 0.0, 0.20, 1.0, 0.32)
    c = t.mix(
        t.rng(t.noise(p, 30, 5), 0.3, 0.7), (0.62, 0.030, 0.015), (0.80, 0.055, 0.022)
    )
    pr = mat.fin(t, o, c, t.rng(rib, -1, 1, 0.55, 0.7), t.bump(rib, 0.7, 0.004))
    e = t(
        "Emission",
        {0: (1.0, 0.070, 0.016, 1), 1: t.mul(hot, t.rng(rib, -1, 1, 0.75, 1.25))},
    )
    ad = t("AddShader", {0: pr.outputs[0], 1: e.outputs[0]})
    t.l.new(ad.outputs[0], o.inputs[0])
    bk = mat.plain("lacquer", (0.012, 0.011, 0.011), 0.25, 2.0)
    for i in range(5):
        q = y0 + 0.45 + i * 1.0
        h = 0.21
        u = np.linspace(-1, 1, 46)
        P = (
            [(1e-6, -h - 0.004)]
            + [
                (
                    0.055
                    + 0.115 * math.sqrt(max(0, 1 - a * a * 0.93))
                    + 0.0028 * math.cos(k * math.pi),
                    a * h,
                )
                for k, a in enumerate(u)
            ]
            + [(1e-6, h + 0.004)]
        )
        zc = 2.44 + 0.012 * math.sin(i * 2.0)
        put(
            lathe("lantern", P, m, seg=64, seg_f=1),
            (x + 0.33, q, zc),
            (R.normal(0, 2), R.normal(0, 2), 0),
        )
        g_ = sign("面", 0.27, bk, 0.0006)
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(g_.evaluated_get(dg))
        bpy.data.objects.remove(g_)
        V = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", V)
        V = V.reshape(-1, 3)
        rr = (
            0.055
            + 0.115 * np.sqrt(np.clip(1 - (V[:, 1] / h) ** 2 * 0.93, 0, 1))
            + 0.0040
        )
        th = V[:, 0] / 0.17 - math.pi / 2 + 0.35
        S = np.stack([rr * np.cos(th), rr * np.sin(th), V[:, 1]], 1)
        me.vertices.foreach_set("co", S.astype(np.float32).ravel())
        link(bpy.data.objects.new("t_lantern", me)).location = (x + 0.33, q, zc)
        [
            lathe(
                "lantern_cap",
                [
                    (1e-6, -0.014),
                    (0.078, -0.014, 0.004),
                    (0.078, 0.014, 0.004),
                    (1e-6, 0.014),
                ],
                bk,
                seg=40,
            ).__setattr__("location", (x + 0.33, q, zc + k * (h + 0.012)))
            for k in (-1, 1)
        ]
        tube(
            "cable_l",
            [(x + 0.33, q, zc + h), (x + 0.33, q, 2.80)],
            0.004,
            M["cable"],
            6,
        )
        l = rig.area(
            (x + 0.55, q, zc - 0.05),
            (x + 1.5, q - 0.2, 0.6),
            (0.2, 0.3),
            2.6,
            (1, 0.16, 0.06),
        )
    tube(
        "lantern_beam",
        [(x + 0.33, y0 + 0.1, 2.81), (x + 0.33, y1 - 0.2, 2.81)],
        0.018,
        W,
        10,
    )
    AW = mat.painted(
        "awning_metal", (0.12, 0.045, 0.035), (0.3, 0.2, 0.12), 0.45, 0.8, 0.004, 8.0
    )
    put(
        rbox("eave", (0.95, y1 - y0 + 0.2, 0.05), AW, 0.01),
        (x + 0.36, Y, 2.98),
        (0, 9, 0),
    )
    [
        put(
            rbox("eave_rib", (0.95, 0.03, 0.035), AW, 0.006),
            (x + 0.36, y0 + k * 0.41, 3.02),
            (0, 9, 0),
        )
        for k in range(13)
    ]


def vending():
    x = XW - 0.37
    y = 2.85
    bd = mat.painted(
        "vend_paint", (0.40, 0.42, 0.43), (0.4, 0.3, 0.2), 0.3, 0.6, 0.004, 8.0
    )
    put(rbox("vend_body", (0.72, 1.0, 1.83), bd, 0.025, 4), (x, y, 0.95))
    f = x - 0.362
    bk = em("vend_light", (0.80, 0.93, 1.0), 4.6, 18.0, 0.12)
    put(rbox("vend_panel", (0.012, 0.86, 1.02), bk, 0.002), (f + 0.05, y, 1.29))
    put(rbox("vend_well", (0.02, 0.90, 1.06), M["frame"], 0.006), (f + 0.062, y, 1.29))
    C = [
        mat.plain(f"can{i}", c, 0.22, 2.0, Metallic=0.3)
        for i, c in enumerate(
            (
                (0.55, 0.05, 0.03),
                (0.04, 0.13, 0.38),
                (0.62, 0.48, 0.06),
                (0.05, 0.28, 0.13),
                (0.50, 0.50, 0.48),
                (0.20, 0.07, 0.03),
                (0.60, 0.24, 0.04),
            )
        )
    ]
    for k in range(3):
        put(
            rbox(
                "vend_shelf", (0.10, 0.86, 0.016), bpy.data.materials["ac_paint"], 0.003
            ),
            (f + 0.01, y, 0.86 + 0.335 * k),
        )
        put(
            rbox(
                "vend_strip",
                (0.012, 0.86, 0.045),
                em("price", (1, 0.97, 0.90), 2.2, 0, 0.1)
                if "price" not in bpy.data.materials
                else bpy.data.materials["price"],
                0.002,
            ),
            (f - 0.030, y, 0.835 + 0.335 * k),
        )
        for i in range(10):
            q = y - 0.385 + i * 0.0855
            h = 0.122 if (i + k) % 3 else 0.20
            put(
                lathe(
                    "can",
                    [
                        (1e-6, 0),
                        (0.024, 0, 0.003),
                        (0.032, 0.010, 0.004),
                        (0.032, h - 0.012, 0.004),
                        (0.027, h, 0.002),
                        (1e-6, h - 0.003),
                    ]
                    if h < 0.15
                    else [
                        (1e-6, 0),
                        (0.031, 0, 0.006),
                        (0.031, h * 0.62, 0.02),
                        (0.013, h * 0.86, 0.01),
                        (0.015, h, 0.003),
                        (1e-6, h),
                    ],
                    C[int(R.integers(0, 7))],
                    seg=28,
                ),
                (f + 0.005, q, 0.869 + 0.335 * k),
            )
            put(
                rbox(
                    "vend_button",
                    (0.012, 0.036, 0.014),
                    bpy.data.materials["bulb"] if (i * k) % 7 == 3 else C[1],
                    0.003,
                ),
                (f - 0.038, q, 0.835 + 0.335 * k),
            )
    put(rbox("_vend_glass", (0.006, 0.90, 1.06), M["glass"], 0), (f - 0.045, y, 1.29))
    [
        put(
            rbox("vend_bezel", (0.10, 0.035, 1.12), bd, 0.008),
            (f + 0.0, y + s * 0.465, 1.29),
        )
        for s in (-1, 1)
    ]
    put(rbox("vend_bezel", (0.10, 0.965, 0.05), bd, 0.008), (f, y, 1.84))
    put(
        rbox("vend_flap", (0.03, 0.62, 0.17), M["frame"], 0.012),
        (f - 0.01, y - 0.05, 0.33),
    )
    put(
        rbox("vend_slot", (0.02, 0.12, 0.20), M["alu"], 0.006),
        (f - 0.01, y + 0.36, 0.62),
    )
    rig.area(
        (f - 0.10, y, 1.29), (f - 2, y - 0.3, 0.7), (0.85, 1.0), 26, (0.80, 0.92, 1.0)
    )
    put(
        sign("热咖啡  冷饮", 0.085, C[0], 0.001), (f - 0.052, y, 0.70), None
    ) if 0 else None


def blade(txt, x, y, z, w, h, s, face, ink, frame, size, light=None, line=0.70):
    put(rbox("sign_box", (w + 0.05, 0.20, h + 0.05), frame, 0.012), (x, y, z))
    put(rbox("sign_face", (w, 0.012, h), face, 0.004), (x, y - 0.103, z))
    q = sign("\n".join(txt), size, ink, 0.004, line=line)
    q.location = (x, y - 0.114, z)
    [
        put(
            rbox("sign_arm", (0.45, 0.035, 0.035), M["iron"], 0.004),
            (x + s * (w / 2 + 0.12), y, z + k * h * 0.36),
        )
        for k in (-1, 1)
    ]
    if light:
        rig.area(
            (x, y - 0.16, z),
            (x - s * 0.3, y - 2.5, z - 2.4),
            (w, h),
            light[1],
            light[0],
        )


def signs():
    F = M["frame"]
    red = mat.plain("ink_red", (0.45, 0.018, 0.012), 0.4, 4.0)
    blk = mat.plain("ink_black", (0.012, 0.012, 0.014), 0.4, 4.0)
    wht = em("ink_white", (1, 0.97, 0.92), 6.5, 0, 0.05)
    blade(
        "修表",
        XW - 0.42,
        4.9,
        3.62,
        0.50,
        1.10,
        1,
        em("face_yellow", (1, 0.70, 0.20), 1.75, 28.0, 0.22),
        red,
        F,
        0.62,
        ((1, 0.70, 0.25), 26),
    )
    blade(
        "咖啡",
        -XW + 0.50,
        7.6,
        4.45,
        0.56,
        1.15,
        -1,
        em("face_white", (0.92, 0.96, 1.0), 1.25, 28.0, 0.22),
        blk,
        F,
        0.66,
        ((0.9, 0.95, 1.0), 22),
    )
    blade(
        "旧书",
        XW - 0.40,
        14.0,
        5.6,
        0.50,
        1.05,
        1,
        em("face_green", (0.10, 0.62, 0.34), 1.3, 28.0, 0.4),
        wht,
        F,
        0.62,
        ((0.2, 1, 0.5), 12),
    )
    blade(
        "旅社",
        -XW + 0.42,
        12.5,
        3.9,
        0.60,
        1.25,
        -1,
        em("face_blue", (0.08, 0.24, 0.85), 1.6, 28.0, 0.4),
        wht,
        F,
        0.74,
        ((0.2, 0.4, 1), 22),
    )
    blade(
        "茶",
        XW - 0.45,
        14.5,
        4.2,
        0.75,
        0.80,
        1,
        em("face_red", (0.85, 0.05, 0.03), 1.5, 28.0, 0.4),
        wht,
        F,
        0.88,
        ((1, 0.12, 0.06), 20),
    )
    n1 = em("neon_pink", (1, 0.06, 0.34), 11.0, 0, 0)
    n2 = em("neon_cyan", (0.10, 0.75, 1.0), 24.0, 0, 0)
    q = sign("深夜营业", 0.50, n1, neon=0.0055)
    q.location = (XW - 0.74, 1.93, 2.26)
    for z in (2.13, 2.39):  # letters clipped to two rails, nothing behind them
        tube(
            "neon_rail",
            [(XW - 1.52, 1.97, z), (XW - 0.08, 1.97, z)],
            0.009,
            M["iron"],
            8,
        )
    put(rbox("neon_box", (0.20, 0.09, 0.11), M["frame"], 0.008), (XW - 0.20, 2.0, 2.52))
    [
        put(
            rbox("sign_arm", (0.03, 0.03, 0.5), M["iron"], 0.004),
            (XW - 0.80 + k * 0.55, 2.0, 2.75),
        )
        for k in (-1, 1)
    ]
    rig.area((XW - 0.80, 1.88, 2.28), (0.6, -0.6, 0.2), (1.4, 0.4), 9, (1, 0.14, 0.40))
    a = np.linspace(-0.35, 2 * math.pi - 0.75, 60)
    o = np.array([-XW + 0.30, 9.7, 3.1])
    tube(
        "_neon_cup",
        np.stack(
            [o[0] + 0.24 * np.cos(a), 0 * a + o[1] - 0.02, o[2] + 0.24 * np.sin(a)], 1
        ),
        0.011,
        n2,
        8,
    )
    [
        tube(
            "_neon_wave",
            np.stack(
                [
                    o[0] - 0.12 + 0.24 * np.linspace(0, 1, 24),
                    0 * np.linspace(0, 1, 24) + o[1] - 0.02,
                    o[2] - 0.07 + 0.07 * k + 0.022 * np.sin(np.linspace(0, 12, 24)),
                ],
                1,
            ),
            0.008,
            n2,
            8,
        )
        for k in range(3)
    ]
    rig.area(
        tuple(o + np.array([0, -0.1, 0])), (0, 7, 0), (0.4, 0.4), 8, (0.15, 0.75, 1)
    )
    # standing sign on the ground
    put(
        rbox("standee", (0.46, 0.20, 0.95), F, 0.02),
        (-1.32, 3.30 - 0.55, 0.56),
        (0, 0, 14),
    )
    q = put(
        rbox(
            "standee_face",
            (0.40, 0.01, 0.84),
            em("face_cream", (1, 0.80, 0.52), 1.15, 30.0, 0.25),
            0.003,
        ),
        (-1.32 + 0.025, 3.30 - 0.655, 0.57),
        (0, 0, 14),
    )
    t_ = sign("热汤面\n营业中", 0.185, red, 0.002, line=0.8)
    t_.location = (-1.32 + 0.027, 3.30 - 0.664, 0.58)
    t_.rotation_euler = (math.pi / 2, 0, math.radians(14))
    rig.area((-1.29, 2.57, 0.55), (-0.9, -0.5, 0), (0.38, 0.8), 5, (1, 0.85, 0.6))


def cables():
    rng = np.random.default_rng(8)
    for i in range(34):
        y0 = rng.uniform(-1, 22)
        d = rng.normal(0, 2.4)
        z0, z1 = rng.uniform(3.6, 7.5, 2)
        u = np.linspace(0, 1, 36)
        sg = rng.uniform(0.12, 0.55)
        tube(
            "cable",
            np.stack(
                [
                    -XW + 0.05 + (2 * XW - 0.1) * u,
                    y0 + d * u,
                    z0 + (z1 - z0) * u - sg * 4 * u * (1 - u),
                ],
                1,
            ),
            rng.uniform(0.005, 0.013),
            M["cable"],
            6,
        )
    for i in range(7):
        x = (
            rng.uniform(-XW + 0.12, -XW + 0.5)
            if i % 2
            else rng.uniform(XW - 0.5, XW - 0.12)
        )
        u = np.linspace(0, 1, 120)
        z = rng.uniform(5, 7.4)
        tube(
            "cable",
            np.stack(
                [
                    0 * u + x,
                    -4 + 34 * u,
                    z - 0.38 * 4 * ((u * 5) % 1) * (1 - (u * 5) % 1),
                ],
                1,
            ),
            rng.uniform(0.007, 0.016),
            M["cable"],
            6,
        )
    for y, s in ((6.6, 1), (17.0, -1)):
        x = s * (XW - 0.16)
        tube(
            "pole",
            [(x, y, 0), (x, y, 4), (x, y, 8.6)],
            [0.11, 0.10, 0.085],
            concrete("pole_concrete", (0.30, 0.29, 0.27), 0.7)
            if y < 9
            else bpy.data.materials["pole_concrete"],
            24,
        )
        [
            put(
                rbox("crossarm", (1.1, 0.07, 0.07), M["iron"], 0.006),
                (x - s * 0.3, y - 0.1, z),
            )
            for z in (6.3, 7.0)
        ]
        put(
            lathe(
                "transformer",
                [
                    (1e-6, 0),
                    (0.22, 0, 0.03),
                    (0.23, 0.55, 0.03),
                    (0.20, 0.60, 0.02),
                    (1e-6, 0.62),
                ],
                M["alu"],
                seg=40,
            ),
            (x - s * 0.38, y - 0.1, 5.4),
        )


def bike(x, y, rz):
    E = bpy.data.objects.new("_bike", None)
    link(E)
    fr = mat.painted(
        "bike_paint", (0.035, 0.10, 0.085), (0.45, 0.42, 0.38), 0.28, 0.9, 0.0015, 1.6
    )
    ch = mat.metal("chrome", (0.62, 0.62, 0.61), 0.14, s=1.5, dirt=0.6)
    k = []
    A = lambda o: (k.append(o), o)[1]
    rr = 0.325
    w0, w1 = np.array([-0.53, 0, 0.34]), np.array([0.54, 0, 0.34])
    a = np.linspace(0, 2 * math.pi, 97)[:-1]
    ring = lambda c, r, rad, m, n: A(
        mesh(
            n,
            (
                lambda C: np.concatenate(
                    [
                        np.stack(
                            [
                                c[0] + (r + rad * np.cos(b)) * np.cos(a),
                                0 * a + rad * np.sin(b),
                                c[2] + (r + rad * np.cos(b)) * np.sin(a),
                            ],
                            1,
                        )
                        for b in np.linspace(0, 2 * math.pi, 14)
                    ]
                )
            )(0),
            gridf(96, 14, wrap=True),
            m,
        )
    )
    for c in (w0, w1):
        ring(c, rr, 0.0165, M["rub"], "bike_tyre")
        ring(c, rr - 0.022, 0.009, ch, "bike_rim")
        A(
            put(
                lathe(
                    "bike_hub",
                    [
                        (1e-6, -0.045),
                        (0.018, -0.045, 0.004),
                        (0.018, -0.035, 0.002),
                        (0.010, -0.03),
                        (0.010, 0.03),
                        (0.018, 0.035, 0.002),
                        (0.018, 0.045, 0.004),
                        (1e-6, 0.045),
                    ],
                    ch,
                    seg=24,
                ),
                tuple(c),
                (90, 0, 0),
            )
        )
        for i in range(32):
            b = i * 2 * math.pi / 32
            s = (-1) ** i
            A(
                tube(
                    "bike_spoke",
                    [
                        (
                            c[0] + 0.017 * math.cos(b + 0.5 * (-1) ** (i // 2)),
                            s * 0.035,
                            c[2] + 0.017 * math.sin(b + 0.5 * (-1) ** (i // 2)),
                        ),
                        (
                            c[0] + (rr - 0.028) * math.cos(b),
                            0,
                            c[2] + (rr - 0.028) * math.sin(b),
                        ),
                    ],
                    0.0010,
                    ch,
                    5,
                )
            )
        g = np.linspace(0.35, 2.75, 40) if c is w1 else np.linspace(0.2, 3.3, 46)
        G_ = np.stack(
            [c[0] + (rr + 0.034) * np.cos(g), 0 * g, c[2] + (rr + 0.034) * np.sin(g)], 1
        )
        V = np.concatenate(
            [
                G_
                + np.array([0, 0.026 * q, 0])
                - np.stack([np.cos(g), 0 * g, np.sin(g)], 1) * 0.008 * q * q
                for q in np.linspace(-1, 1, 7)
            ]
        )
        mg = A(mesh("mudguard", V, gridf(len(g), 7), fr))
        mg.modifiers.new("s", "SOLIDIFY").thickness = 0.0016
    st = np.array([-0.13, 0, 0.30])
    sc = np.array([-0.24, 0, 0.80])
    hd = np.array([0.36, 0, 0.86])
    hb = np.array([0.40, 0, 0.70])
    T = lambda P, r, m, n=16: A(tube("bike_tube", P, r, m, n))
    T([st, sc], 0.0145, fr)
    T([st, (0.12, 0, 0.36), (0.30, 0, 0.55), hb], 0.017, fr)
    T([(-0.205, 0, 0.62), (0.10, 0, 0.60), (0.385, 0, 0.76)], 0.012, fr)
    T([hd, hb], 0.020, fr)
    for s in (-1, 1):
        T([st + [0, s * 0.03, 0], w0 + [0, s * 0.055, 0]], 0.009, fr, 10)
        T(
            [sc - [0, 0, 0.04] + [0, s * 0.012, 0], w0 + [0, s * 0.055, 0]],
            0.0075,
            fr,
            10,
        )
        T(
            [
                hb + [0.005, s * 0.02, -0.02],
                (0.44, s * 0.048, 0.60),
                (0.50, s * 0.05, 0.42),
                w1 + [0, s * 0.05, 0],
            ],
            0.010,
            fr,
            12,
        )
    T([sc, sc + [-0.022, 0, 0.10]], 0.012, ch)
    T([hd, hd + [-0.02, 0, 0.10]], 0.011, ch)
    v = np.linspace(-1, 1, 40)
    T(
        np.stack(
            [
                0.335 - 0.24 * np.abs(v) ** 2.2 + 0.03 * (1 - v * v),
                0.29 * np.sign(v) * np.abs(v) ** 0.85,
                0.965 + 0.05 * np.sin(np.abs(v) * 2.6),
            ],
            1,
        ),
        0.011,
        ch,
        12,
    )
    [
        T([(0.095, s * 0.29, 0.985), (-0.005, s * 0.295, 0.980)], 0.0165, M["rub"])
        for s in (-1, 1)
    ]
    u, vv = np.meshgrid(
        np.linspace(0, 1, 30), np.linspace(0, 2 * math.pi, 28, endpoint=True)
    )
    ww = 0.020 + 0.105 * ss(0.45, 1.0, u) * (1 - 0.35 * ss(0.88, 1.0, u) ** 2)
    hh = 0.022 + 0.016 * ss(0.5, 1, u)
    tp = np.sin(vv)
    SA = np.stack(
        [
            -0.10 - 0.27 * u,
            ww * np.cos(vv) * np.sqrt(np.clip(1 - ((u - 0.5) * 2) ** 12, 0, 1)),
            0.945
            + hh
            * np.where(tp > 0, tp * 0.8, tp * 1.2)
            * np.sqrt(np.clip(1 - ((u - 0.5) * 2) ** 10, 0.0, 1))
            + 0.020 * ss(0.55, 1, u),
        ],
        -1,
    )
    A(
        mesh(
            "saddle",
            SA.reshape(-1, 3),
            gridf(30, 28),
            mat.leather("saddle_l", (0.030, 0.018, 0.012), 3.0),
        )
    )
    A(
        put(
            lathe(
                "chainring",
                [
                    (0.055, -0.002),
                    (0.092, -0.002, 0.001),
                    (0.092, 0.002, 0.001),
                    (0.055, 0.002),
                ],
                ch,
                seg=80,
            ),
            tuple(st + [0, -0.052, 0]),
            (90, 0, 0),
        )
    )
    [
        T(
            [st + [0, -0.06 * s, 0], st + [0.16 * s, -0.075 * s, -0.05 * s]],
            0.008,
            ch,
            10,
        )
        for s in (1, -1)
    ]
    [
        A(
            put(
                rbox("pedal", (0.085, 0.08, 0.022), M["rub"], 0.005),
                tuple(st + [0.16 * s, -0.125 * s, -0.05 * s]),
            )
        )
        for s in (1, -1)
    ]
    T(
        [st + [0, -0.055, 0.090], (-0.33, -0.055, 0.39), w0 + [0, -0.05, 0.034]],
        0.0045,
        M["iron"],
        6,
    )
    T([st + [0, -0.055, -0.090], w0 + [0, -0.05, -0.034]], 0.0045, M["iron"], 6)
    A(
        put(
            rbox("chaincase", (0.40, 0.012, 0.055), fr, 0.005),
            (-0.33, -0.068, 0.40),
            (0, -6, 0),
        )
    )
    b0 = np.array([0.62, 0, 0.90])  # wire basket
    for z, f in ((-0.13, 0.78), (-0.065, 0.86), (0, 0.94), (0.065, 1.0), (0.125, 1.05)):
        q = np.array([(1, 1), (1, -1), (-1, -1), (-1, 1), (1, 1)])
        T(
            np.repeat(
                b0
                + np.stack(
                    [0.115 * f * q[:, 0], 0.155 * f * q[:, 1], 0 * q[:, 0] + z], 1
                ),
                1,
                0,
            ),
            0.0028 if z < 0.12 else 0.005,
            ch,
            6,
        )
    for i in range(30):
        a_ = i / 30 * 4
        s = int(a_)
        f = a_ - s
        c0 = np.array([(1, 1), (1, -1), (-1, -1), (-1, 1), (1, 1)], float)
        q = c0[s] * (1 - f) + c0[s + 1] * f
        T(
            [
                b0 + [0.115 * 0.78 * q[0], 0.155 * 0.78 * q[1], -0.13],
                b0 + [0.115 * 1.05 * q[0], 0.155 * 1.05 * q[1], 0.125],
            ],
            0.0018,
            ch,
            5,
        )
    for i in range(7):
        T(
            [
                b0 + [-0.09, -0.12 + 0.04 * i, -0.13],
                b0 + [0.09, -0.12 + 0.04 * i, -0.13],
            ],
            0.0018,
            ch,
            5,
        )
    A(
        put(
            lathe(
                "headlamp",
                [
                    (1e-6, 0.0),
                    (0.028, 0.004, 0.01),
                    (0.036, 0.045, 0.004),
                    (0.034, 0.05, 0.002),
                    (1e-6, 0.052),
                ],
                ch,
                seg=30,
            ),
            (0.47, 0, 0.76),
            (0, 90, 0),
        )
    )
    T([st + [-0.02, 0.02, -0.02], (-0.18, 0.10, 0.015)], 0.007, ch, 8)
    A(
        put(
            rbox(
                "reflector",
                (0.012, 0.05, 0.034),
                mat.plain("reflect", (0.5, 0.02, 0.012), 0.15, 1.0),
                0.004,
            ),
            (-0.905, 0, 0.50),
        )
    )
    for o in k:
        o.parent = E
    E.location = (x, y, 0)
    E.rotation_euler = (math.radians(-7), 0, math.radians(90 + rz))


def props():
    rg = np.random.default_rng(31)

    def crate(x, y, z, c, rz):
        k = bpy.data.materials.get("crate_" + c) or mat.plain(
            "crate_" + c,
            dict(y=(0.55, 0.33, 0.03), b=(0.04, 0.12, 0.33), r=(0.42, 0.05, 0.03))[c],
            0.45,
            5.0,
        )
        E = bpy.data.objects.new("_c", None)
        link(E)
        E.location = (x, y, z)
        E.rotation_euler = (0, 0, math.radians(rz))
        for sx, sy, w, d in (
            (0, 1, 0.44, 0.018),
            (0, -1, 0.44, 0.018),
            (1, 0, 0.018, 0.33),
            (-1, 0, 0.018, 0.33),
        ):
            for zz, h in ((0.03, 0.06), (0.145, 0.045), (0.265, 0.07)):
                put(
                    rbox("crate", (w, d, h), k, 0.005),
                    (sx * 0.211, sy * 0.156, zz),
                    parent=E,
                )
            for q in (-1, -0.33, 0.33, 1):
                put(
                    rbox(
                        "crate",
                        (0.03 if sy else 0.017, 0.017 if sy else 0.03, 0.29),
                        k,
                        0.004,
                    ),
                    (
                        sx * 0.211 + (q * 0.200 if sy else 0),
                        sy * 0.156 + (q * 0.145 if sx else 0),
                        0.15,
                    ),
                    parent=E,
                )
        put(rbox("crate", (0.42, 0.30, 0.012), k, 0.003), (0, 0, 0.015), parent=E)

    crate(1.62, -0.55, 0, "y", 6)
    crate(1.60, -0.53, 0.30, "b", -3)
    crate(1.64, -0.56, 0.60, "y", 9)
    crate(1.66, -1.05, 0, "r", -8)
    crate(-1.66, 7.1, 0, "b", 4)
    crate(-1.65, 7.1, 0.3, "y", -5)
    BG = mat.plain("bin_bag", (0.012, 0.012, 0.014), 0.24, 3.0)
    for x, y, s in ((1.62, 1.0, 0.24), (1.42, 1.32, 0.19), (-1.72, -1.7, 0.23)):
        q = sphere_points(9000)
        r = 1 + 0.16 * fbm(q + x, 1.3, 3) + 0.10 * ridged(q + y, 2.2, 4)
        z = q[:, 2] * 0.82
        P = q * r[:, None] * s * np.array([1, 1, 0.82])
        P[:, 2] = np.maximum(P[:, 2], -s * 0.62) + s * 0.62
        up = ss(0.72, 1.0, q[:, 2])
        P[:, 2] += up * s * 0.38
        P[:, :2] *= (1 - 0.62 * up)[:, None]
        from scipy.spatial import ConvexHull

        F = ConvexHull(q).simplices
        fl = (
            np.cross(q[F[:, 1]] - q[F[:, 0]], q[F[:, 2]] - q[F[:, 0]]) * q[F[:, 0]]
        ).sum(1) < 0
        F[fl] = F[fl][:, ::-1]
        mesh("bin_bag", P + np.array([x, y, -0.005]), F, BG)
    TC = mat.plain("terracotta", (0.32, 0.13, 0.065), 0.75, 4.0)
    LF = mat.new("pot_leaf")
    m, t, o = LF
    c = t.mix(t.rand(), (0.020, 0.065, 0.022), (0.055, 0.14, 0.040))
    p = mat.fin(
        t,
        o,
        c,
        t.rng(t.noise(t.obj(), 20), 0.3, 0.7, 0.22, 0.36),
        t.bump(t.noise(t.obj(), 60), 0.2, 0.002),
    )
    mat.add_translucent(t, o, p, (0.08, 0.20, 0.04), 0.22)
    L = []
    for k in range(3):
        u, v = np.meshgrid(np.linspace(0, 1, 14), np.linspace(-1, 1, 7))
        w = 0.018 * np.sin(np.clip(u, 0, 1) * math.pi) ** 0.7 * (1 + 0.2 * k)
        L.append(
            mesh(
                "leaf",
                np.stack(
                    [
                        u * 0.10,
                        v * w,
                        0.012 * u - 0.035 * (1 + 0.4 * k) * u**2 + 0.006 * np.abs(v),
                    ],
                    -1,
                ).reshape(-1, 3),
                gridf(14, 7),
                m,
            )
        )
    P = []
    E_ = []
    for i, (x, y, s) in enumerate(
        (
            (-1.70, -0.75, 1.0),
            (-1.74, -1.12, 0.8),
            (1.72, 4.15, 1.1),
            (1.74, 4.55, 0.85),
            (-1.72, 6.45, 1.0),
        )
    ):
        put(
            lathe(
                "pot",
                [
                    (1e-6, 0.02),
                    (0.075, 0.02),
                    (0.080, 0, 0.006),
                    (0.115, 0.17, 0.004),
                    (0.125, 0.17, 0.004),
                    (0.127, 0.205, 0.006),
                    (0.112, 0.205, 0.004),
                    (0.105, 0.165),
                    (1e-6, 0.165),
                ],
                TC,
                seg=48,
            ),
            (x, y, 0.012),
            (0, 0, 0),
            s,
        )
        n = int(170 * s)
        a = rg.uniform(0, 6.28, n)
        h = rg.uniform(0.05, 0.42, n) * s
        r = rg.uniform(0.0, 0.15, n) * s * (0.4 + h * 1.8)
        P.append(np.stack([x + r * np.cos(a), y + r * np.sin(a), 0.19 * s + h], 1))
        E_.append(np.stack([rg.normal(0, 0.5, n), rg.uniform(-0.9, 0.3, n), a], 1))
        [
            tube(
                "stem",
                [
                    (x, y, 0.17 * s),
                    (x + q[0] * 0.4, y + q[1] * 0.4, 0.3 * s),
                    (x + q[0], y + q[1], 0.55 * s),
                ],
                [0.005, 0.004, 0.0015],
                TC if 0 else M["wood"],
                6,
            )
            for q in rg.normal(0, 0.09 * s, (5, 2))
        ]
    P = np.concatenate(P)
    scatter(
        "leaves",
        P,
        np.concatenate(E_),
        rg.uniform(0.6, 1.25, (len(P), 1)) * np.ones((1, 3)),
        L,
    )
    ST = mat.plain("stool", (0.38, 0.045, 0.03), 0.38, 4.0)
    for x, y, z in (
        (-1.18, 4.7, 0),
        (-1.18, 4.7, 0.045),
        (-1.30, 5.5, 0),
        (-2.52, 2.35, 0.08),
        (-2.50, 3.1, 0.08),
        (-2.55, 4.0, 0.08),
    ):
        lathe(
            "stool_top",
            [
                (1e-6, 0.44),
                (0.13, 0.44, 0.006),
                (0.145, 0.43, 0.008),
                (0.150, 0.395, 0.004),
                (0.142, 0.395),
                (0.135, 0.425, 0.006),
                (1e-6, 0.432),
            ],
            ST,
            seg=60,
        ).location = (x, y, z)
        for q in range(4):
            a = math.radians(45 + 90 * q)
            tube(
                "stool_leg",
                [
                    (x + 0.12 * math.cos(a), y + 0.12 * math.sin(a), z + 0.42),
                    (x + 0.165 * math.cos(a), y + 0.165 * math.sin(a), z + 0.005),
                ],
                [0.016, 0.013],
                ST,
                10,
            )
    UM = mat.plain("umbrella_clear", (0.10, 0.15, 0.30), 0.2, 2.0)
    u = np.linspace(0, 1, 30)
    tube(
        "umbrella",
        np.stack([1.93 - 0.16 * (1 - u), 3.72 + 0.02 * u, 0.03 + 0.62 * u], 1),
        0.006
        + 0.030 * np.sin(np.clip(u * 1.05, 0, 1) * math.pi) ** 0.6 * (1 - 0.3 * u),
        UM,
        18,
    )
    tube(
        "umbrella_grip",
        [
            (1.93, 3.74, 0.65),
            (1.95, 3.74, 0.76),
            (1.96, 3.72, 0.80),
            (1.955, 3.68, 0.80),
            (1.95, 3.67, 0.76),
        ],
        0.009,
        M["wood"],
        10,
    )


def paper(n, c):
    m, t, o = mat.new(n)
    p = t.obj()
    c = t.mix(t.rng(t.noise(p, 9, 6, 0.7), 0.42, 0.68), c, tuple(v * 0.42 for v in c))
    mat.fin(
        t,
        o,
        c,
        t.rng(t.noise(p, 30), 0.3, 0.7, 0.45, 0.75),
        t.bump(t.noise(p, 26, 5), 0.5, 0.004),
    )
    return m


def poster(txt, x, y, z, w, h, face, m, ink, size, rz=0.0, seed=0, line=1.0):
    """a pasted sheet: buckled, one corner lifting. face: -1 looks at the viewer (-y), 'l'/'r' sits on that wall"""
    r = np.random.default_rng(seed)
    u, v = np.meshgrid(np.linspace(-0.5, 0.5, 24), np.linspace(-0.5, 0.5, 30))
    c = np.array([r.choice([-0.5, 0.5]), r.choice([-0.5, 0.5])])
    lift = 0.030 * np.clip(1 - np.hypot(u - c[0], v - c[1]) / 0.45, 0, 1) ** 2
    b = 0.0025 * fbm(
        np.stack([u.ravel() * 3 + seed, v.ravel() * 3, 0 * u.ravel()], 1), 1.0, 3
    ).reshape(u.shape)
    o = mesh(
        "poster",
        np.stack([u * w, -0.004 - lift - np.abs(b), v * h], -1).reshape(-1, 3),
        gridf(24, 30),
        m,
    )
    q = sign(txt, size, ink, 0.0006, line=line)
    q.location = (0, -0.0085, 0)
    q.parent = o
    o.location = (x, y, z)
    o.rotation_euler = (
        0,
        math.radians(rz),
        dict(l=math.pi / 2, r=-math.pi / 2).get(face, 0),
    )
    return o


def details():
    """what people leave on a street: bills, stickers, menus, litter"""
    W = [
        paper("bill_white", (0.52, 0.50, 0.45)),
        paper("bill_yellow", (0.55, 0.40, 0.08)),
        paper("bill_pink", (0.50, 0.20, 0.20)),
        paper("bill_blue", (0.10, 0.20, 0.38)),
    ]
    K = mat.plain("bill_ink", (0.03, 0.03, 0.035), 0.6, 4.0)
    RD = mat.plain("bill_red", (0.42, 0.03, 0.02), 0.6, 4.0)
    x = XW - 0.062
    for i, (tx, y, z, w, h, c, k, sz) in enumerate(
        (
            ("招租", 0.35, 1.52, 0.34, 0.24, 1, RD, 0.15),
            ("急修水电", 0.92, 1.36, 0.30, 0.21, 0, K, 0.080),
            ("疏通\n管道", 0.60, 1.18, 0.21, 0.27, 2, K, 0.10),
            ("旧书\n回收", -0.45, 1.44, 0.24, 0.32, 0, K, 0.12),
            ("寻猫", -0.05, 1.30, 0.21, 0.29, 0, RD, 0.11),
            ("开锁", 1.18, 1.62, 0.13, 0.08, 3, W[0], 0.062),
        )
    ):
        poster(tx, x, y, z, w, h, "r", W[c], k, sz, [3, -4, 6, -2, 2, 8][i], i)
    for i, (tx, y, z, w, h, c, k, sz) in enumerate(
        (
            ("招租", -0.75, 1.62, 0.30, 0.21, 0, RD, 0.13),
            ("搬家", -0.42, 1.40, 0.20, 0.27, 1, K, 0.10),
            ("夜市\n今晚", 7.9, 1.55, 0.42, 0.58, 2, K, 0.19),
        )
    ):
        poster(tx, -x, y, z, w, h, "l", W[c], k, sz, [-3, 5, 1][i], 20 + i)
    # the near side of the drinks machine: printed panel, vents, a bill
    vx, vy = XW - 0.37, 2.345
    put(
        rbox(
            "vend_print",
            (0.58, 0.006, 1.02),
            paper("vend_blue", (0.06, 0.17, 0.34)),
            0.002,
        ),
        (vx, vy, 1.20),
    )
    q = sign("冷热\n饮品", 0.24, W[0], 0.001, line=0.95)
    q.location = (vx, vy - 0.005, 1.32)
    for i in range(9):
        put(
            rbox("vend_vent", (0.46, 0.012, 0.012), M["dark"], 0.002),
            (vx, vy, 0.28 + 0.028 * i),
        )
    poster(
        "故障\n已报修",
        vx + 0.12,
        vy - 0.004,
        0.86,
        0.20,
        0.15,
        -1,
        W[0],
        K,
        0.052,
        5,
        31,
        0.9,
    )
    # inside the noodle shop, on the wall you can see from the street
    y1 = 6.06
    for i, tx in enumerate(
        ("牛肉面", "阳春面", "葱油面", "小馄饨", "卤蛋", "热豆浆", "酸梅汤")
    ):
        for wall in (0, 1):
            if wall:
                poster(
                    "\n".join(tx),
                    -XW - 2.235,
                    2.0 + 0.42 * i,
                    1.12,
                    0.15,
                    0.50,
                    "l",
                    W[0],
                    K,
                    0.115,
                    0,
                    60 + i,
                    0.80,
                ).location.z = 1.27
            else:
                poster(
                    "\n".join(tx),
                    -XW - 0.35 - 0.24 * i,
                    y1,
                    1.62,
                    0.15,
                    0.50,
                    -1,
                    W[0] if i % 3 else W[1],
                    K,
                    0.115,
                    0,
                    40 + i,
                    0.80,
                )
    st = mat.metal("pot_steel", (0.55, 0.54, 0.52), 0.24, s=2.0, dirt=0.5)
    for y, r_, h in ((5.25, 0.19, 0.30), (4.75, 0.14, 0.20)):
        put(
            lathe(
                "stock_pot",
                [
                    (1e-6, 0),
                    (r_, 0, 0.02),
                    (r_, h, 0.004),
                    (r_ + 0.012, h + 0.006, 0.004),
                    (r_ - 0.004, h, 0.002),
                    (r_ - 0.006, 0.03, 0.02),
                    (1e-6, 0.03),
                ],
                st,
                seg=72,
            ),
            (-XW - 1.02, y, 1.085),
        )
    m, t, o = mat.new("shop_steam")
    p = t.obj()
    q = t.xyz(p)
    n = t.rng(t.noise(t.scale(p, (1, 1, 0.45)), 6.5, 4, 0.6), 0.47, 0.70)
    r_ = t.m("SQRT", t.m("ADD", t.mul(q[0], q[0]), t.mul(q[1], q[1])))
    d = t.mul(
        n,
        t.rng(r_, 0.05, 0.30, 1, 0),
        t.rng(q[2], -0.55, -0.35),
        t.rng(q[2], 0.0, 0.55, 1, 0),
        5.0,
    )
    v = t("VolumeScatter", {0: (1, 0.98, 0.95, 1), 1: d, 2: 0.35})
    t.l.new(v.outputs[0], o.inputs[1])
    put(rbox("_steam", (0.66, 0.66, 1.15), m, 0), (-XW - 0.98, 5.22, 1.95))
    # litter pressed onto wet asphalt: leaves, a receipt, cigarette ends
    r = np.random.default_rng(77)
    LF = [
        mat.plain(f"dead_leaf{i}", c, 0.28, 8.0)
        for i, c in enumerate(
            ((0.16, 0.075, 0.018), (0.24, 0.13, 0.022), (0.09, 0.055, 0.020))
        )
    ]
    for i in range(46):
        s = r.choice([-1, 1])
        x_ = s * (XW - 0.12 - abs(r.normal(0, 0.55)))
        y_ = r.uniform(-3.4, 6)
        u, v_ = np.meshgrid(np.linspace(0, 1, 9), np.linspace(-1, 1, 5))
        w = 0.024 * np.sin(np.clip(u, 0.02, 1) * math.pi) ** 0.7
        V = np.stack(
            [
                u * 0.062,
                v_ * w,
                0.003 + 0.005 * np.abs(v_) * u + 0.004 * np.sin(u * 5 + i),
            ],
            -1,
        ).reshape(-1, 3)
        put(
            mesh("litter_leaf", V, gridf(9, 5), LF[i % 3]),
            (x_, y_, 0.004),
            (0, 0, r.uniform(0, 360)),
            r.uniform(0.7, 1.3),
        )
    for i in range(14):
        put(
            lathe(
                "litter_butt",
                [(1e-6, -0.012), (0.0036, -0.012), (0.0038, 0.012), (1e-6, 0.012)],
                W[1] if i % 2 else W[0],
                seg=12,
            ),
            (r.uniform(-1.2, 1.5), r.uniform(-3, 3), 0.004),
            (90, 0, r.uniform(0, 180)),
        )
    poster(
        "", -0.55, -1.75, 0.004, 0.075, 0.17, -1, W[0], K, 0.01, 0, 90
    ).rotation_euler = (math.radians(-90), 0, 0.7)


def far():
    """the crossing at the end: only light and silhouettes"""
    D = mat.plain("far_wall", (0.05, 0.055, 0.065), 0.7, 30.0)
    put(rbox("far_block", (30, 6, 17), D, 0.05), (3, 43, 8.5))
    put(
        rbox(
            "far_road",
            (40, 10, 0.02),
            mat.plain("far_asphalt", (0.02, 0.021, 0.023), 0.12, 30.0),
            0,
        ),
        (0, 40, 0.0),
    )
    rg = np.random.default_rng(4)
    C = [
        em("far_warm", (1, 0.62, 0.3), 5.0, 0, 0.6),
        em("far_white", (0.9, 0.95, 1), 6.0, 0, 0.5),
        em("far_red", (1, 0.07, 0.04), 9.0, 0, 0.1),
        em("far_teal", (0.1, 0.8, 0.7), 5.0, 0, 0.3),
    ]
    for i in range(
        9
    ):  # shop fronts: panes, posts, goods as dark shapes, a fascia sign on top
        x = -7.6 + i * 1.9
        c = C[int([0, 1, 0, 3, 0, 0, 1, 0, 3][i])]
        k = 0.35 if c is not C[0] else 0.8
        put(
            rbox(
                "far_shop",
                (1.55, 0.1, 2.0),
                em(
                    f"far_shop{i}",
                    [
                        (1, 0.62, 0.3),
                        (0.85, 0.93, 1),
                        (1, 0.62, 0.3),
                        (0.12, 0.62, 0.55),
                        (1, 0.70, 0.38),
                        (1, 0.50, 0.22),
                        (0.85, 0.93, 1),
                        (1, 0.62, 0.3),
                        (0.12, 0.62, 0.55),
                    ][i],
                    2.6 * k,
                    0,
                    0.8,
                ),
                0.01,
            ),
            (x, 39.9, 1.25),
        )
        put(
            rbox(
                "far_fascia",
                (1.7, 0.2, 0.42),
                C[int(rg.choice([0, 2, 3]))] if i % 3 else D,
                0.02,
            ),
            (x, 39.7, 2.65),
        )
        [
            put(
                rbox("far_post", (0.06, 0.12, 2.1), D, 0),
                (x - 0.78 + 0.39 * j, 39.8, 1.2),
            )
            for j in range(5)
        ]
        [
            put(
                rbox(
                    "far_goods",
                    (rg.uniform(0.15, 0.4), 0.1, rg.uniform(0.3, 1.1)),
                    D,
                    0.03,
                ),
                (x + rg.uniform(-0.6, 0.6), 39.75, rg.uniform(0.3, 0.7)),
            )
            for j in range(4)
        ]
    for x, k in ((-1.0, 1.7), (1.15, 1.62), (0.55, 1.55)):
        put(
            lathe(
                "far_person",
                [
                    (1e-6, 0),
                    (0.10, 0, 0.03),
                    (0.15, 0.8, 0.1),
                    (0.21, 1.25, 0.08),
                    (0.08, 1.42, 0.03),
                    (0.10, 1.55, 0.05),
                    (0.07, 1.68, 0.05),
                    (1e-6, 1.72),
                ],
                D,
                seg=20,
            ),
            (x, 33.5 + x, 0),
            (0, 0, 0),
            (k / 1.72, 0.7, k / 1.72),
        )
    RW = room("far_room", (1, 0.58, 0.27), 2.2, 0)
    RC = room("far_room_cool", (0.75, 0.88, 1.0), 1.2, 0)
    for i in range(60):
        if rg.random() < 0.45:
            continue
        put(
            rbox("far_win", (0.8, 0.1, 1.1), RW if rg.random() < 0.72 else RC, 0),
            (-9 + 1.5 * (i % 12) + rg.normal(0, 0.06), 39.95, 4.2 + 2.6 * (i // 12)),
        )
        for w_, h_ in ((0.05, 1.16), (0.86, 0.05)):
            put(
                rbox("far_bar", (w_, 0.05, h_), D, 0),
                (-9 + 1.5 * (i % 12), 39.86, 4.2 + 2.6 * (i // 12)),
            )
    for x, m in ((-0.55, C[1]), (0.75, C[1]), (1.4, C[2]), (-1.35, C[2]), (0.1, C[2])):
        lathe(
            "far_lamp",
            [(1e-6, -0.05), (0.09, -0.04, 0.02), (0.09, 0.04, 0.02), (1e-6, 0.05)],
            bpy.data.materials["bulb"] if m is C[1] else m,
            seg=20,
        ).location = (x, 36.8, 0.75)
    lathe(
        "far_signal", [(1e-6, -0.1), (0.11, 0, 0.08), (1e-6, 0.1)], C[2], seg=20
    ).location = (1.15, 35.5, 4.6)
    m, t, o = mat.new("_haze")
    tr = t("BsdfTransparent")
    e = t("Emission", {0: (0.20, 0.26, 0.40, 1), 1: 0.22})
    z = t.xyz(t.pos())[2]
    t.l.new(
        t(
            "MixShader",
            {0: t.rng(z, 0, 9, 0.17, 0.03), 1: tr.outputs[0], 2: e.outputs[0]},
        ).outputs[0],
        o.inputs[0],
    )
    for y in (10, 15, 20, 26, 32):
        mesh(
            "_haze",
            [[-2, y, -0.1], [2, y, -0.1], [2, y, 12], [-2, y, 12]],
            [[0, 1, 2, 3]],
            m,
        )


def light():
    def sky(t, x, y, z, d):
        return t.mix(
            t.rng(z, 0.0, 0.8), (0.115, 0.150, 0.250), (0.022, 0.036, 0.085)
        ), 1.0

    rig.world(sky)
    rig.area((0, -7, 4.5), (0, 0, 1), (3, 2), 14, (0.55, 0.68, 1.0))
