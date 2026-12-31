# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""back of an opened hand-wound watch: striped bridges, jewels, blued screws, running balance. A generic calibre, no brand"""

import math, numpy as np, bpy
from kit.geo import *
from kit import mat, rig
from kit.mat import NT

mm = 0.001
SIZES = {
    "mainplate": (0.0290, 0.0290, 0.0012),
    "ratchet": (0.0094, 0.0094, 0.0004),
    "balance_rim": (0.0092, 0.0092, 0.0005),
}
MUST_SEE = ("ratchet", "balance_rim", "hairspring", "fourth_wheel", "crown_wheel")
CAMS = {
    "hero": dict(
        loc=(0.012, -0.054, 0.066),
        target=(0.0004, -0.0008, 0.001),
        lens=100,
        fstop=30.0,
        focus=(0.0030, -0.0030, 0.003),
    ),
    "balance": dict(
        loc=(0.0165, -0.034, 0.026),
        target=(0.0050, -0.0052, 0.0022),
        lens=100,
        fstop=26.0,
        focus=(0.0052, -0.0058, 0.0034),
    ),
    "ratchet": dict(
        loc=(-0.016, -0.024, 0.026),
        target=(-0.0040, 0.0045, 0.0024),
        lens=100,
        fstop=26.0,
        focus=(-0.0045, 0.0030, 0.0028),
    ),
}
DEVELOP = dict(ev=-0.15, bloom=0.18)
LINT_IGNORE = ("_", "t_")
BOUNCES = 10
O = (5.6, -5.4)
B = (-5.2, 4.8)
CW = (
    B[0] + 7.05 * math.cos(math.radians(56)),
    B[1] + 7.05 * math.sin(math.radians(56)),
)
W4 = (-2.3, -6.4)
ESC = (1.55, -8.0)
W3 = (7.4, 3.3)


def rhodium(name, ang=28, w=2.1):
    """Geneva stripes on the flats, mirror polish on the chamfers"""
    m, t, o = mat.new(name)
    co = t.obj()
    q = t.xyz(t.scale(co, (1, 1, 1), (0, 0, math.radians(ang))))
    u = t.m("MULTIPLY", q[0], 1 / (w * mm))
    x = t.m("SUBTRACT", t.m("MULTIPLY", t.m("FRACT", u), 2.0), 1.0)
    h = t.m("MULTIPLY", x, x)
    v = t.m("ADD", t.m("MULTIPLY", q[1], 1 / (w * mm)), t.m("MULTIPLY", h, 0.55))
    br = t.noise(
        t(
            "CombineXYZ",
            {
                0: t.m("MULTIPLY", u, 1.2),
                1: t.m("MULTIPLY", v, 55.0),
                2: t.m("FLOOR", u),
            },
        ).outputs[0],
        1.0,
        4,
        0.75,
    )
    nz = t("SeparateXYZ", {0: t("NewGeometry").outputs["True Normal"]}).outputs[2]
    flat = t.rng(nz, 0.985, 0.997)
    b = t.bump(h, t.mul(flat, 1.0), 0.00011)
    b = t.bump(br, t.mul(flat, 0.30), 0.000008, b)
    d = t.rng(t.noise(co, 900, 6, 0.7), 0.55, 0.72, 0, 0.35)
    c = t.mix(d, (0.74, 0.735, 0.72), (0.46, 0.45, 0.43))
    sm = t.rng(t.noise(co, 260, 6, 0.7, 1.0), 0.5, 0.7, 0, 0.10)
    r = t.m("ADD", t.mix(flat, (0.09,) * 3, (0.21,) * 3), sm)
    mat.fin(t, o, c, r, b, Metallic=1.0)
    return m


def perlage(name, s=0.95):
    """overlapping circular graining"""
    m, t, o = mat.new(name)
    co = t.obj()
    q = t.scale(co, (1 / (s * mm), 1 / (s * mm * 0.86), 0))
    v = t(
        "TexVoronoi",
        {"Vector": q, "Scale": 1.0, "Randomness": 0.06},
        feature="F1",
        voronoi_dimensions="2D",
    )
    dv = v.outputs[0]
    ring = t.noise(
        t(
            "CombineXYZ",
            {0: t.m("MULTIPLY", dv, 26.0), 1: t.mul(v.outputs[1], 9.0), 2: 0.0},
        ).outputs[0],
        1.0,
        3,
        0.7,
    )
    cone = t.m("MULTIPLY", dv, dv)
    b = t.bump(cone, 1.0, 0.000022)
    b = t.bump(ring, 0.5, 0.000014, b)
    c = t.mix(
        t.rng(t.noise(co, 500, 6, 0.7), 0.45, 0.7),
        (0.70, 0.69, 0.67),
        (0.42, 0.41, 0.39),
    )
    mat.fin(t, o, c, t.rng(ring, 0.3, 0.7, 0.20, 0.34), b, Metallic=1.0)
    return m


def sunray(name, col, n=70.0, spiral=0.0, rough=0.20):
    """radial or spiral brushing: gives the turning highlight of a snailed wheel"""
    m, t, o = mat.new(name)
    q = t.xyz(t.obj())
    r = t.m("SQRT", t.m("ADD", t.mul(q[0], q[0]), t.mul(q[1], q[1])))
    a = t.m("ADD", t.m("ARCTAN2", q[1], q[0]), t.m("MULTIPLY", r, spiral / mm))
    f = t.noise(
        t(
            "CombineXYZ",
            {
                0: t.m("MULTIPLY", t.m("COSINE", a), n),
                1: t.m("MULTIPLY", t.m("SINE", a), n),
                2: t.m("MULTIPLY", r, 300.0),
            },
        ).outputs[0],
        1.0,
        3,
        0.7,
    )
    nz = t("SeparateXYZ", {0: t("NewGeometry").outputs["True Normal"]}).outputs[2]
    flat = t.rng(nz, 0.98, 0.997)
    c = t.mix(
        t.rng(t.noise(t.obj(), 800, 6, 0.7), 0.5, 0.72, 0, 0.4),
        col,
        tuple(x * 0.55 for x in col),
    )
    mat.fin(
        t,
        o,
        c,
        t.m(
            "ADD",
            t.mix(flat, (0.10,) * 3, (rough,) * 3),
            t.rng(f, 0.3, 0.7, -0.04, 0.05),
        ),
        t.bump(f, t.mul(flat, 0.55 if spiral else 0.30), 0.000008),
        Metallic=1.0,
    )
    return m


def screw(M, x, y, z, r=0.62, ang=0, h=0.28):
    """blued, domed, slotted, sitting in its polished sink"""
    p = lathe(
        "screw",
        [
            (1e-6, h * mm + 0.00005, 0),
            (r * 0.6 * mm, h * mm + 0.00004, 0.0002),
            (r * mm, h * mm, 0.00006),
            (r * mm, -0.0002, 0),
        ],
        M["blue"],
        seg=64,
    )
    c = rbox("cut", (r * 2.4 * mm, r * 0.24 * mm, 0.00034), M["blue"], 0.00001, 1)
    c.location = (0, 0, h * mm + 0.00006)
    m = p.modifiers.new("b", "BOOLEAN")
    m.object = c
    m.solver = "EXACT"
    m.operation = "DIFFERENCE"
    c.hide_render = True
    c.name = "_cut"
    c.parent = p
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(p.evaluated_get(dg))
    p.modifiers.clear()
    p.data = me
    bpy.data.objects.remove(c)
    b = p.modifiers.new("bv", "BEVEL")
    b.width = 0.000012
    b.segments = 2
    b.limit_method = "ANGLE"
    b.angle_limit = 0.6
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    p.modifiers.new("wn", "WEIGHTED_NORMAL")
    put(p, (x * mm, y * mm, z * mm), (0, 0, ang))
    put(
        lathe(
            "sink",
            [
                ((r + 0.02) * mm, -0.0001, 0),
                ((r + 0.03) * mm, 0.00001, 0.00001),
                ((r + 0.17) * mm, 0.000020, 0.00001),
                ((r + 0.19) * mm, -0.00002, 0),
            ],
            M["polish"],
            seg=72,
        ),
        (x * mm, y * mm, z * mm),
    )
    return p


def jewel(M, x, y, z, r=0.62):
    """ruby hole-stone in a gold chaton, pivot in the middle"""
    put(
        lathe(
            "chaton",
            [
                (r * mm, -0.0002, 0),
                (r * mm, 0.00003, 0.00001),
                ((r + 0.22) * mm, 0.00005, 0.00002),
                ((r + 0.25) * mm, -0.00004, 0),
            ],
            M["gold"],
            seg=72,
        ),
        (x * mm, y * mm, z * mm),
    )
    put(
        lathe(
            "ruby",
            [
                (0.10 * mm, -0.0001, 0),
                (0.10 * mm, -0.00002, 0.00001),
                (0.36 * mm * r / 0.62, 0.000005, 0.0001),
                (r * mm * 0.99, 0.00003, 0.00002),
                (r * mm * 0.995, -0.0002, 0),
            ],
            M["ruby"],
            seg=72,
        ),
        (x * mm, y * mm, z * mm),
    )
    put(
        lathe(
            "pivot",
            [
                (1e-6, 0.00002, 0),
                (0.055 * mm, 0.000015, 0.00001),
                (0.075 * mm, -0.0002, 0),
            ],
            M["polish"],
            seg=24,
        ),
        (x * mm, y * mm, z * mm),
    )
    put(
        lathe(
            "ruby_bed", [(1e-6, -0.00021), (r * mm * 0.99, -0.00021)], M["bed"], seg=24
        ),
        (x * mm, y * mm, z * mm),
    )


def materials():
    M = dict(
        stripe=rhodium("rhodium"),
        stripe2=rhodium("rhodium_cock", 28),
        perl=perlage("perlage", 0.62),
        gold=mat.metal("gold_polished", (0.86, 0.60, 0.28), 0.10, s=0.05, dirt=0.3),
        polish=mat.metal("steel_polished", (0.66, 0.65, 0.63), 0.07, s=0.05, dirt=0.3),
        blue=mat.metal("steel_blued", (0.012, 0.040, 0.26), 0.10, s=0.05, dirt=0.25),
        wheel=sunray("brass_gilt", (0.80, 0.55, 0.24), 150.0, rough=0.22),
        snail=sunray("steel_snailed", (0.62, 0.61, 0.59), 120.0, 0.45, 0.19),
        steel=mat.metal(
            "steel_brushed", (0.58, 0.57, 0.55), 0.24, (9000, 300, 300), s=0.1
        ),
        bal=sunray("glucydur", (0.82, 0.60, 0.34), 170.0, rough=0.14),
        dark=mat.plain("shadow_gap", (0.012, 0.011, 0.010), 0.6),
    )
    m, t, o = mat.new("ruby")
    co = t.obj()
    mat.fin(
        t,
        o,
        t.mix(
            t.rng(t.noise(co, 1800, 4), 0.3, 0.7),
            (0.80, 0.018, 0.055),
            (0.92, 0.045, 0.10),
        ),
        t.rng(t.noise(co, 1500, 4), 0.4, 0.7, 0.0, 0.05),
        **{"Transmission Weight": 0.70, "IOR": 1.76},
    )
    M["ruby"] = m
    M["bed"] = mat.plain("ruby_bed", (0.85, 0.05, 0.09), 0.4)
    g, t, o = mat.new("engrave_gold")
    mat.fin(
        t,
        o,
        t.tone(t.mix(0.0, (0.30, 0.17, 0.045), (0, 0, 0)), 0.6, t.obj(), 3000),
        t.rng(t.noise(t.obj(), 3000), 0.3, 0.7, 0.3, 0.45),
        Metallic=1.0,
    )
    M["ink"] = g
    return M


def build():
    M = materials()
    R = 14.0
    f = lambda P: np.asarray(P) * mm
    # --- base plate and what is seen through the gaps
    lathe(
        "mainplate",
        [
            (1e-6, -0.0012),
            (14.45 * mm, -0.0012, 0.0001),
            (14.45 * mm, 0, 0.00006),
            (1e-6, 0),
        ],
        M["perl"],
        seg=256,
    )

    def wheel(n, x, y, z, teeth, r, k=5, rot=0.0, m="wheel", h=0.16, w=0.42, hub=0.7):
        o = plate(
            n,
            [
                f(gear(teeth, r, r * 2.9 / teeth)),
                *[f(q) for q in windows(k, hub + 0.35, r * 0.80, w, 0.28, rot)],
            ],
            h * mm,
            M[m],
            0.000012,
        )
        put(o, (x * mm, y * mm, z * mm), (0, 0, rot * 57))
        put(
            lathe(
                "arbor",
                [
                    (1e-6, 0.0011),
                    (0.16 * mm, 0.00108, 0.00003),
                    (0.17 * mm, 0.0007),
                    (0.36 * mm, 0.0007, 0.00003),
                    (0.36 * mm, -0.0004, 0),
                ],
                M["polish"],
                seg=40,
            ),
            (x * mm, y * mm, z * mm),
        )
        return o

    wheel("center_wheel", 0, 0, 0.62, 80, 5.1, 5, 0.3)
    wheel("third_wheel", *W3, 0.95, 75, 4.0, 5, 0.1)
    wheel("fourth_wheel", *W4, 0.62, 70, 3.55, 5, 0.55)
    wheel("escape_wheel", *ESC, 0.98, 15, 1.95, 4, 0.2, "polish", 0.11, 0.26, 0.42)

    # --- bridges
    def screwholes(L):
        return [f(circle(0.66, 48, c)) for c in L]

    def ch(L, r=0.86):
        return [f(circle(r, 64, c)) for c in L]

    P = [(*p, 0) for p in arc(13.55, 58, 206, 70)]
    P[0] = (*P[0][:2], 0.5)
    P[-1] = (*P[-1][:2], 0.5)
    barrel = outline_open(
        P
        + [
            (-7.4, -3.7, 0.9),
            (-3.9, -3.2, 0.9),
            (-1.7, -1.75, 0.8),
            (1.35, -1.35, 1.1),
            (1.75, 1.2, 1.1),
            (3.3, 5.2, 1.6),
        ],
        10,
    )
    s1 = [(-11.6, -3.6), (-2.6, 1.0 + 9.3 - 1.2) if 0 else (4.55, 10.6), (-12.0, 5.0)]
    plate(
        "barrel_bridge",
        [f(barrel), *ch([(0, 0)]), *ch([(-11.3, -4.1), (4.7, 10.4)], 0.80)],
        1.5 * mm,
        M["stripe"],
        0.00016,
        0.9 * mm,
        4,
    )
    P = [(*p, 0) for p in arc(13.55, 54, 3, 40)]
    P[0] = (*P[0][:2], 0.5)
    P[-1] = (*P[-1][:2], 0.5)
    train = outline_open(
        P
        + [
            (10.6, -0.25, 0.7),
            (8.0, 0.75, 0.9),
            (4.6, 0.55, 1.0),
            (2.55, 1.75, 0.9),
            (4.15, 5.0, 1.6),
        ],
        10,
    )
    plate(
        "train_bridge",
        [
            f(train),
            *ch([W3]),
            *ch([(12.0, 3.3), (8.6, 9.2)], 0.80),
            *ch([(5.0, 2.6)], 0.80),
        ],
        1.5 * mm,
        M["stripe2"],
        0.00016,
        0.9 * mm,
        4,
    )
    P = [(*p, 0) for p in arc(13.55, 252, 236, 14)]
    P[0] = (*P[0][:2], 0.4)
    P[-1] = (*P[-1][:2], 0.4)
    fin = outline_open(
        P
        + [
            (-5.2, -8.6, 1.2),
            (-3.15, -5.7, 0.8),
            (-1.55, -5.6, 0.7),
            (-1.45, -7.3, 0.8),
            (-3.4, -9.4, 1.2),
        ],
        10,
    )
    plate(
        "fourth_cock",
        [f(fin), *ch([W4]), *ch([(-5.35, -11.2)], 0.80)],
        1.1 * mm,
        M["stripe2"],
        0.00014,
        1.3 * mm,
        4,
    )
    for o_, (x, y) in (
        (1, (-10.9, 1.5)),
        (2, (3.0, 9.5)),
        (3, (11.2, 5.0)),
        (4, (-5.4, -11.5)),
    ):
        put(
            lathe(
                "pillar",
                [(1e-6, 0.0014), (1.3 * mm, 0.0014, 0.0001), (1.3 * mm, 0)],
                M["polish"],
                seg=40,
            ),
            (x * mm * 0.98, y * mm * 0.98, 0),
        )
    for x, y, z, a in (
        (-11.3, -4.1, 2.4, 20),
        (4.7, 10.4, 2.4, 75),
        (12.0, 3.3, 2.4, 140),
        (8.6, 9.2, 2.4, 33),
        (-5.35, -11.2, 2.4, 105),
    ):
        put(
            lathe(
                "sinkwall",
                [
                    (0.80 * mm, 0, 0),
                    (0.66 * mm, -0.00016, 0.00004),
                    (0.62 * mm, -0.0006, 0),
                ],
                M["polish"],
                seg=64,
            ),
            (x * mm, y * mm, z * mm),
        )
        screw(M, x, y, z - 0.22, 0.60, a)
    for x, y, z in ((0, 0, 2.4), (*W3, 2.4), (*W4, 2.4), (5.0, 2.6, 2.4)):
        put(
            lathe(
                "sinkwall",
                [
                    (0.87 * mm, 0, 0),
                    (0.84 * mm, -0.00008, 0.00002),
                    (0.80 * mm, -0.0005, 0),
                ],
                M["polish"],
                seg=64,
            ),
            (x * mm, y * mm, z * mm),
        )
        jewel(M, x, y, z - 0.07, 0.50)
    # --- winding wheels
    put(
        plate(
            "ratchet",
            [f(gear(58, 4.70, 0.42, "wolf")), f(circle(1.05))],
            0.38 * mm,
            M["snail"],
            0.00004,
        ),
        (B[0] * mm, B[1] * mm, 2.46 * mm),
        (0, 0, 4),
    )
    screw(M, *B, 2.62, 1.32, 62, 0.34)
    put(
        plate(
            "crown_wheel",
            [f(gear(30, 2.52, 0.40, "wolf")), f(circle(0.92))],
            0.38 * mm,
            M["snail"],
            0.00004,
        ),
        (CW[0] * mm, CW[1] * mm, 2.46 * mm),
        (0, 0, -3),
    )
    screw(M, *CW, 2.58, 0.98, -28, 0.32)
    ck = outline_open(
        [
            (-0.6, -0.5, 0.25),
            (1.15, -0.62, 0.4),
            (2.35, 0.02, 0.10),
            (1.9, 0.32, 0.1),
            (1.0, 0.55, 0.4),
            (-0.6, 0.55, 0.35),
        ],
        8,
    )
    cx, cy = B[0] - 3.9, B[1] - 5.2
    put(
        plate("click", [f(ck)], 0.34 * mm, M["polish"], 0.00005),
        (cx * mm, cy * mm, 2.46 * mm),
        (0, 0, 62),
    )
    screw(M, cx, cy, 2.72, 0.46, 15, 0.22)
    a = np.linspace(0, 1, 50)
    tube(
        "click_spring",
        f(
            np.stack(
                [cx - 0.75 + 3.6 * a, cy - 0.75 - 0.55 * np.sin(a * 2.6), 0 * a + 2.62],
                1,
            )
        ),
        0.075 * mm,
        M["polish"],
        10,
    )
    # --- balance, spring, cock
    bx, by = O
    ring = [
        f(circle(4.6, 200)),
        *[f(q) for q in windows(3, 1.0, 3.98, 0.50, 0.35, 0.75)],
    ]
    put(
        plate("balance_rim", ring, 0.42 * mm, M["bal"], 0.00005),
        (bx * mm, by * mm, 1.75 * mm),
        (0, 0, 17),
    )
    for i in range(12):
        a = math.radians(17 + 15 + i * 30)
        p = lathe(
            "timing_screw",
            [
                (1e-6, 0.00042),
                (0.22 * mm, 0.00040, 0.00005),
                (0.24 * mm, 0.00012, 0.00003),
                (0.13 * mm, 0.00010),
                (0.13 * mm, -0.0002),
            ],
            M["gold"],
            seg=32,
        )
        put(
            p,
            ((bx + 4.62 * math.cos(a)) * mm, (by + 4.62 * math.sin(a)) * mm, 1.96 * mm),
            (90, 0, math.degrees(a) + 90),
        )
    put(
        lathe(
            "staff",
            [
                (1e-6, 0.0018),
                (0.09 * mm, 0.0018),
                (0.10 * mm, 0.0010),
                (0.42 * mm, 0.0010, 0.00004),
                (0.42 * mm, 0.0002, 0),
            ],
            M["polish"],
            seg=48,
        ),
        (bx * mm, by * mm, 1.7 * mm),
    )
    n = 2600
    th = np.linspace(0, 2 * math.pi * 11.5, n)
    r = 0.62 + 2.05 * (th / th[-1])
    r[-160:] += 0.38 * ss(0, 1, np.linspace(0, 1, 160))
    C = np.stack([r * np.cos(th), r * np.sin(th)], 1)
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    N_ = np.stack([-T[:, 1], T[:, 0]], 1)
    hw, hh = 0.019, 0.085
    V = np.stack(
        [
            np.concatenate([C + N_ * a_, np.full((n, 1), b_)], 1)
            for a_, b_ in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh))
        ],
        1,
    ).reshape(-1, 3)
    put(
        mesh("hairspring", V * mm, gridf(4, n, wrap=True), M["blue"], smooth=False),
        (bx * mm, by * mm, 2.62 * mm),
    )
    P = [(*p, 0) for p in arc(13.55, -61, -43, 20)]
    P[0] = (*P[0][:2], 0.4)
    P[-1] = (*P[-1][:2], 0.4)
    ca = [
        (bx + 1.75 * math.cos(a), by + 1.75 * math.sin(a), 0)
        for a in np.radians(np.linspace(20, 250, 40))
    ]
    cock = outline_open(
        P
        + [(10.3, -6.9, 1.4), (8.0, -4.75, 0.9)]
        + ca[::1]
        + [(5.6, -7.6, 0.9), (7.0, -10.0, 1.4)],
        10,
    )
    plate(
        "balance_cock",
        [f(cock), f(circle(0.98, 64, O)), *ch([(9.3, -9.0)], 0.92)],
        0.95 * mm,
        M["stripe2"],
        0.00016,
        3.0 * mm,
        4,
    )
    plate(
        "cock_foot",
        [f(np.concatenate([arc(13.5, -63, -43, 20), arc(10.9, -46, -60, 12)]))],
        3.0 * mm,
        M["polish"],
        0.00005,
    )
    put(
        lathe(
            "sinkwall",
            [(0.92 * mm, 0, 0), (0.74 * mm, -0.0002, 0.00004), (0.70 * mm, -0.0008, 0)],
            M["polish"],
            seg=64,
        ),
        (9.3 * mm, -9.0 * mm, 3.95 * mm),
    )
    screw(M, 9.3, -9.0, 3.68, 0.68, -20, 0.30)
    put(
        lathe(
            "shock_ring",
            [
                (0.60 * mm, -0.0002, 0),
                (0.60 * mm, 0.00010, 0.00003),
                (0.98 * mm, 0.00013, 0.00004),
                (0.98 * mm, -0.0003, 0),
            ],
            M["gold"],
            seg=80,
        ),
        (bx * mm, by * mm, 3.95 * mm),
    )
    put(
        lathe(
            "ruby_cap",
            [
                (1e-6, 0.00011),
                (0.30 * mm, 0.00008, 0.0002),
                (0.58 * mm, -0.00002, 0.00003),
                (0.58 * mm, -0.0002),
            ],
            M["ruby"],
            seg=72,
        ),
        (bx * mm, by * mm, 3.95 * mm),
    )
    put(
        lathe("ruby_bed", [(1e-6, -0.0002), (0.58 * mm, -0.0002)], M["bed"], seg=24),
        (bx * mm, by * mm, 3.95 * mm),
    )
    a = np.linspace(0.5, 2 * math.pi - 0.5, 60)
    tube(
        "shock_spring",
        f(
            np.stack(
                [
                    bx + 0.47 * np.cos(a) * (1 - 0.35 * np.cos(a * 1.5) ** 2),
                    by + 0.47 * np.sin(a) * (1 - 0.35 * np.cos(a * 1.5) ** 2),
                    0 * a + 4.07,
                ],
                1,
            )
        ),
        0.030 * mm,
        M["gold"],
        8,
    )
    reg = np.radians(118)
    d = np.array([math.cos(reg), math.sin(reg)])
    q = np.array([-d[1], d[0]])
    idx = np.array([bx, by]) + np.array(
        [
            d * 1.0 + q * 0.26,
            d * 3.5 + q * 0.07,
            d * 3.75,
            d * 3.5 - q * 0.07,
            d * 1.0 - q * 0.26,
        ]
    )
    plate(
        "index_arm",
        [
            f(
                np.concatenate(
                    [
                        idx,
                        arc(
                            1.42, math.degrees(reg) - 12, math.degrees(reg) - 348, 50, O
                        ),
                    ]
                )
            ),
            f(circle(1.02, 64, O)),
        ],
        0.16 * mm,
        M["polish"],
        0.00004,
        3.97 * mm,
    )
    put(
        lathe(
            "stud",
            [(1e-6, 0.0003), (0.26 * mm, 0.0003, 0.00004), (0.26 * mm, -0.0013)],
            M["polish"],
            seg=32,
        ),
        (
            (bx + 2.95 * math.cos(th[-1])) * mm,
            (by + 2.95 * math.sin(th[-1])) * mm,
            3.0 * mm,
        ),
    )

    # --- engraving
    def eng(s, x, y, z, size, a=0):
        put(
            text(s, size * mm, M["ink"], 0.000012),
            (x * mm, y * mm, z * mm + 0.000002),
            (0, 0, a),
        )

    eng("SEVENTEEN  JEWELS", -6.0, -2.42, 2.4, 0.58, 3)
    eng("17", 10.2, 6.6, 2.4, 0.8, 28)
    eng("No. 0412", 7.6, 6.6, 2.4, 0.70, 28)
    # --- case, bench
    c = mat.metal("case_steel", (0.60, 0.59, 0.57), 0.16, s=0.08, dirt=0.12)
    lathe(
        "case",
        [
            (14.6 * mm, -0.0010, 0),
            (14.6 * mm, 0.0030, 0.0001),
            (14.95 * mm, 0.0032, 0.0001),
            (15.0 * mm, 0.0044, 0.0001),
            (16.4 * mm, 0.0044, 0.0002),
            (16.9 * mm, 0.0040, 0.0003),
            (18.6 * mm, 0.0008, 0.0010),
            (18.9 * mm, -0.0022, 0.0008),
            (17.6 * mm, -0.0050, 0.0006),
            (1e-6, -0.0050),
        ],
        c,
        seg=320,
        knurl=None,
    )
    lathe("gap", [(14.4 * mm, -0.0008), (14.7 * mm, -0.0008)], M["dark"], seg=64)
    for i in range(6):
        a = math.radians(20 + 60 * i)
        p = rbox("case_notch", (1.5 * mm, 0.9 * mm, 0.0006), M["dark"], 0.0001)
        put(
            p,
            (16.75 * mm * math.cos(a), 16.75 * mm * math.sin(a), 0.00395),
            (0, 0, math.degrees(a)),
        )
    L = mat.leather("strap", (0.10, 0.042, 0.018), 0.55)
    for s in (1, -1):
        put(
            rbox("strap", (0.0185, 0.052, 0.0030), L, 0.0009),
            (0, s * 0.0445, -0.0032),
            (s * -7, 0, 0),
        )
        put(
            tube(
                "spring_bar",
                [(-0.0105, s * 0.0197, -0.0018), (0.0105, s * 0.0197, -0.0018)],
                0.0008,
                c,
                20,
            )
        )
        [
            put(
                rbox("lug", (0.0024, 0.0085, 0.0042), c, 0.0008),
                (x * 0.0108, s * 0.0187, -0.0014),
                (s * -14, 0, 0),
            )
            for x in (-1, 1)
        ]
    put(
        rbox(
            "bench",
            (0.7, 0.5, 0.02),
            mat.wood(
                "walnut", (0.045, 0.022, 0.011), (0.15, 0.080, 0.040), 0.40, s=0.6
            ),
            0.002,
        ),
        (0, 0.08, -0.0172),
    )
    tw = mat.metal("tweezer", (0.55, 0.54, 0.52), 0.22, (400, 4000, 4000), s=0.4)
    for s in (1, -1):
        u = np.linspace(0, 1, 30)
        w = 0.0004 + 0.0042 * u**0.7
        V = []
        Q = np.stack(
            [
                -0.030 - 0.075 * u,
                -0.004 + 0.050 * u + s * (0.0006 + 0.0055 * np.sin(u * 2.8)),
                -0.0045 + 0 * u + 0.006 * np.sin(u * 2.6),
            ],
            1,
        )
        tube("tweezer", Q, w * 0.45, tw, 4)
    put(
        lathe(
            "loose_screw",
            [
                (1e-6, 0.0006),
                (0.0009, 0.00058, 0.0001),
                (0.0009, 0.0002, 0.00005),
                (0.00045, 0.0002),
                (0.00045, -0.0016),
                (1e-6, -0.0018),
            ],
            M["blue"],
            seg=48,
        ),
        (0.0245, -0.0105, -0.0063),
        (90, 0, 35),
    )
    dust()
    light()


def dust():
    rng = np.random.default_rng(2)
    m = mat.plain("dust", (0.6, 0.57, 0.52), 0.9)
    p = mesh(
        "_speck",
        sphere_points(12) * 0.000011,
        np.array([[i, (i + 3) % 12, (i + 5) % 12] for i in range(12)]),
        m,
        linked=True,
    )
    n = 260
    a = rng.uniform(0, 6.28, n)
    r = 13 * np.sqrt(rng.random(n))
    P = np.stack([r * np.cos(a) * mm, r * np.sin(a) * mm, np.full(n, 0.00242)], 1)
    P = P[(P[:, 1] > -0.001)]
    scatter(
        "_dust",
        P,
        rng.uniform(0, 6, (len(P), 3)),
        rng.uniform(0.4, 1.6, (len(P), 1)) * np.ones((1, 3)),
        [p],
    )


def light():
    def bg(t, x, y, z, d):
        c = t.mix(t.rng(z, 0.0, 0.9), (0.020, 0.018, 0.016), (0.055, 0.060, 0.070))
        return t.mix(
            t.rng(t.noise(d, 3.5, 4, 0.6), 0.42, 0.62), (0.006, 0.0055, 0.005), c
        ), 1.0  # polished steel shows the room: keep the room mostly dark

    rig.world(bg)
    rig.area((-0.10, 0.16, 0.17), (0, 0, 0), (0.10, 0.045), 0.20, (1, 0.97, 0.93))
    rig.area((0.17, 0.03, 0.10), (0, 0, 0), (0.03, 0.14), 0.09, (0.86, 0.93, 1))
    rig.area((-0.13, -0.12, 0.13), (0, 0, 0), (0.05, 0.05), 0.06, (1, 0.90, 0.78))
    rig.area((0.02, 0.10, 0.26), (0, 0, 0), (0.05, 0.02), 0.05, (1, 1, 1))
