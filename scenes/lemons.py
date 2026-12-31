# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""food and cloth: lemons, one cut open, on an oak board with a linen napkin"""

import math, numpy as np, bpy
from mathutils import Matrix, Vector, Euler
from kit.geo import *
from kit import mat, rig

SIZES = {"lemon_a": (0.088, 0.064, 0.064), "oak_board": (0.34, 0.215, 0.018)}
CAMS = {
    "hero": dict(
        loc=(0.055, -0.52, 0.265),
        target=(0.018, -0.012, 0.024),
        lens=55,
        fstop=5.6,
        focus=(0.045, -0.050, 0.035),
    ),
    "macro": dict(
        loc=(0.030, -0.215, 0.120),
        target=(0.062, -0.040, 0.034),
        lens=62,
        fstop=9,
        focus=(0.060, -0.060, 0.040),
    ),
    "cloth": dict(
        loc=(-0.22, -0.33, 0.17), target=(-0.105, -0.055, 0.012), lens=70, fstop=8
    ),
}
DEVELOP = dict(ev=-0.38, bloom=0.25)
LINT_IGNORE = ("_",)
TOP = 0.018
CONTACT = {k: TOP for k in ("lemon_a", "lemon_b", "lemon_c", "half_a", "half_b")}
MUST_SEE = {
    "hero": ("cut_face", "napkin", "blade", "leaf_a"),
    "macro": ("cut_face",),
    "cloth": ("napkin",),
}


def skin():
    m, t, o = mat.new("lemon_skin")
    co = t.obj()
    tip = t.attr("tip")
    pit = t.attr("pit")
    c = t.mix(
        t.rng(t.noise(co, 28, 5, 0.6), 0.3, 0.7),
        (0.70, 0.45, 0.006),
        (0.84, 0.60, 0.016),
    )
    c = t.mix(
        t.mul(
            t.rng(
                t.m("ADD", tip, t.rng(t.noise(co, 60, 5), 0.3, 0.7, -0.25, 0.25)),
                0.45,
                1.1,
            ),
            0.75,
        ),
        c,
        (0.36, 0.38, 0.030),
    )
    c = t.mix(t.mul(pit, 0.75), c, (0.50, 0.27, 0.002))
    c = t.mix(
        t.rng(t.noise(co, 48, 8, 0.75, 0.6), 0.66, 0.72, 0, 0.55),
        c,
        (0.34, 0.17, 0.035),
    )  # small scars
    b = t.bump(pit, 0.5, -0.0004)
    b = t.bump(t.noise(co, 900, 4, 0.6), 0.25, 0.0001, b)
    p = mat.fin(
        t,
        o,
        c,
        t.m("ADD", t.rng(t.noise(co, 70, 5), 0.3, 0.7, 0.28, 0.44), t.mul(pit, -0.06)),
        b,
        **{
            "Subsurface Weight": 0.30,
            "Subsurface Scale": 0.0024,
            "Coat Weight": 0.22,
            "Coat Roughness": 0.22,
        },
    )
    p.inputs["Subsurface Radius"].default_value = (1.0, 0.55, 0.08)
    return m


def lemon(name, L=0.088, D=0.063, seed=1, cut=None, seg=(620, 420)):
    """axis = x. cut: keep only x<cut"""
    nu, nv = seg
    v = np.linspace(0, math.pi, nv)
    a = np.linspace(0, 2 * math.pi, nu, endpoint=False)
    if cut is not None:
        v = np.linspace(0, math.pi / 2, nv)
    # profile: a full body, softly joined to a small nipple at the blossom end and a shorter neck at the stem end
    xb = L * 0.445
    xs = np.linspace(-1, 1, 6001)
    xs = np.sign(xs) * (1 - (1 - np.abs(xs)) ** 2) * L / 2
    B = D / 2 * np.maximum(1 - np.abs(xs / xb) ** 2.15, 0) ** 0.53
    tl = np.where(xs < 0, 0.0055, 0.0075)
    Np = (
        tl
        * np.maximum(1 - np.maximum(np.abs(xs) - L * 0.40, 0) ** 2 / (L * 0.10) ** 2, 0)
        ** 0.5
    )
    sm = 0.0022
    Rp = np.where(
        np.abs(xs) > L * 0.33,
        sm * np.logaddexp(B / sm, Np / sm)
        - sm * np.log(2) * np.exp(-((np.abs(xs) - L / 2) ** 2) / 0.002**2),
        B,
    )
    Rp = np.maximum(
        Rp * np.minimum(1, ((L / 2 - np.abs(xs)) / 0.0016).clip(0) ** 0.5), 0
    )
    if cut is not None:
        k = xs <= 1e-9
        xs, Rp = xs[k], Rp[k]
    al = np.r_[0, np.cumsum(np.hypot(np.diff(xs), np.diff(Rp)))]
    u_ = np.linspace(0, al[-1], nv)
    X = np.interp(u_, al, xs)
    R = np.maximum(np.interp(u_, al, Rp), 1e-6)
    v = np.arccos(np.clip(-X / (L / 2), -1, 1))
    V = np.stack(
        [np.repeat(X[:, None], nu, 1), R[:, None] * np.cos(a), R[:, None] * np.sin(a)],
        -1,
    ).reshape(-1, 3)
    n = V * [1 / (L / 2) ** 2, 1 / (D / 2) ** 2, 1 / (D / 2) ** 2]
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    q = V + seed * 1.7
    low = fbm(q, 26, 3) * 0.0016 + fbm(q, 75, 3) * 0.00045
    d, _ = cells(V, 0.0021, seed, 3)
    w = 0.75 + 0.45 * vn(q * 320)
    pit = np.exp(-((d[:, 0] / (0.27 * w)) ** 2))
    hump = ss(0.0, 0.35, d[:, 1] - d[:, 0])
    tip = (
        np.exp(-((np.minimum(v, math.pi - v) / 0.30) ** 2))
        if cut is None
        else np.exp(-((v / 0.30) ** 2))
    )
    tp = np.repeat(tip, nu)
    groove = 0.0005 * tp * np.cos(np.tile(a, nv) * 9 + seed)
    fade = 1 if cut is None else np.repeat(ss(math.pi / 2, math.pi / 2 - 0.03, v), nu)
    V = (
        V
        + n
        * (low + (-0.00040 * pit + 0.00015 * hump) * (1 - 0.6 * tp) * fade + groove)[
            :, None
        ]
    )
    return mesh(
        name,
        V,
        gridf(nu, nv, wrap=True),
        bpy.data.materials["lemon_skin"],
        attrs={"tip": tp, "pit": pit * fade},
    )


def cutface(D, seed=5, nr=230, na=1100):
    """the cross-section: rind, pith, ten segments of juice sacs"""
    r = np.linspace(0, 1, nr)
    a = np.linspace(0, 2 * math.pi, na, endpoint=False)
    Rr, A = np.meshgrid(r, a, indexing="ij")
    rr, aa = Rr.ravel(), A.ravel()
    rg = np.random.default_rng(seed)
    N = 10
    b = np.sort((np.arange(N) + rg.normal(0, 0.10, N)) / N * 2 * math.pi)
    w = np.stack([rr * np.cos(aa), rr * np.sin(aa), 0 * rr], 1)
    wa = aa + fbm(w + 3, 3, 3) * 0.05
    dl = (
        np.min(
            np.abs((wa[:, None] - b[None] + math.pi) % (2 * math.pi) - math.pi), axis=1
        )
        * rr
    )
    sg = ((wa[:, None] - b[None]) % (2 * math.pi)).argmin(1)
    rin = 0.862 + 0.012 * fbm(w + 9, 4, 2)
    core = 0.075 + 0.02 * fbm(w + 5, 6, 2)
    corner = 0.10
    ed = np.minimum(np.minimum(dl - 0.008 - 0.009 * rr, rin - rr), rr - core)
    seg = ss(0, 0.014, ed) * 1.0  # 1 inside a segment
    # sacs: teardrops running from the rim to the core
    cx = b[sg] + math.pi / N
    da = (wa - cx + math.pi) % (2 * math.pi) - math.pi
    S = np.stack(
        [
            da * (0.35 + rr * 0.75) * 23.0,
            rr * 7.5 + 0.5 * fbm(w + sg[:, None] * 7.0, 7, 2),
            sg * 9.0,
        ],
        1,
    )
    d, i = cells(S, 1.0, seed + 3, 2)
    e = d[:, 1] - d[:, 0]
    sac = ss(0, 0.38, e)
    tone = np.random.default_rng(1).random(i.max() + 1)[i[:, 0]]
    rind = ss(0.945, 0.965, rr)
    R = D / 2
    h = (
        0.0002 * fbm(w, 14, 4)
        + seg * (0.00036 * sac - 0.00042 + 0.0005 * fbm(w + 2, 5, 3))
        - 0.0006 * (1 - ss(0.0, 0.06, rr))
        + 0.0002 * (1 - seg) * (1 - rind)
    )
    V = np.stack([0 * rr + h, R * rr * np.cos(aa), R * rr * np.sin(aa)], 1)
    o = mesh(
        "cut_face",
        V,
        gridf(na, nr, wrap=True),
        None,
        attrs={"seg": seg, "sac": sac, "tone": tone, "rind": rind, "rad": rr},
    )
    m, t, O = mat.new("lemon_flesh")
    co = t.obj()
    sg_, sc, tn, rd = [t.attr(k) for k in ("seg", "sac", "tone", "rind")]
    pu = t.mix(tn, (0.72, 0.47, 0.035), (0.86, 0.65, 0.11))
    pu = t.mix(t.rng(sc, 0, 0.7, 0.62, 0), pu, (0.92, 0.76, 0.30))
    pi = t.mix(t.noise(co, 420, 4), (0.74, 0.65, 0.40), (0.84, 0.78, 0.58))
    c = t.mix(sg_, pi, pu)
    c = t.mix(rd, c, (0.80, 0.50, 0.015))
    p = mat.fin(
        t,
        O,
        c,
        t.mix(sg_, (0.55,) * 3, (0.09,) * 3),
        t.bump(t.noise(co, 1500, 4), 0.12, 0.0001),
        **{"Subsurface Weight": 0.8, "Subsurface Scale": 0.006},
    )
    t.l.new(t.mul(sg_, 0.22), p.inputs["Transmission Weight"])
    t.l.new(t.mul(sg_, 0.5), p.inputs["Coat Weight"])
    p.inputs["Coat Roughness"].default_value = 0.05
    p.inputs["Subsurface Radius"].default_value = (1.0, 0.62, 0.16)
    o.data.materials.append(m)
    return o


def rest(objs, loc, rot, z=TOP):
    """turn, then lower until the lowest vertex touches the support"""
    M = Euler([math.radians(a) for a in rot]).to_matrix()
    mn = min((coords(o) @ np.array(M).T)[:, 2].min() for o in objs)
    for o in objs:
        o.matrix_world = (
            Matrix.Translation((loc[0], loc[1], z - mn - 0.0004)) @ M.to_4x4()
        )


def leaf(name, L=0.085, W=0.034, curl=0.018, fold=0.35, seed=0):
    nu, nv = 150, 90
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(-1, 1, nv))
    u, v = u.ravel(), v.ravel()
    w = (
        W / 2 * np.sin(np.pi * np.clip(u, 0, 1) ** 0.82) ** 0.85 * (1 - 0.12 * u)
        + 0.0006
    )
    w = w * (1 + 0.03 * np.sin(u * 95 + seed) * (np.abs(v) > 0.8))
    x = u * L
    y = v * w
    ph = np.abs(v) * w / W * 2
    side = np.abs(((u * L - np.abs(y) * 0.75) * 105) % 1 - 0.5) * 2
    vein = np.exp(-((np.abs(v) * w / 0.0007) ** 2))
    sv = (
        np.exp(-(((1 - side) / 0.10) ** 2))
        * ss(0.02, 0.15, np.abs(v))
        * ss(1, 0.7, np.abs(v))
    )
    z = (
        np.abs(y) * fold
        - curl * (u**1.8)
        + 0.0015 * np.sin(u * 14 + seed) * np.abs(v) ** 1.5
        + 0.0005 * sv * 0
        - 0.0005 * vein
        - 0.00025 * sv
        + 0.00035 * (1 - sv) * np.sin(side * 3.1) * 0.5
    )
    return mesh(
        name,
        np.stack([x, y, z], 1),
        gridf(nu, nv),
        bpy.data.materials["leaf"],
        attrs={"vein": np.clip(vein + sv * 0.7, 0, 1)},
    )


def build():
    rng = np.random.default_rng(5)
    skin()
    m, t, o = mat.new("leaf")
    co = t.obj()
    vn_ = t.attr("vein")
    c = t.mix(
        t.rng(t.noise(co, 60, 6), 0.3, 0.7),
        (0.012, 0.040, 0.006),
        (0.035, 0.085, 0.012),
    )
    c = t.mix(t.mul(vn_, 0.75), c, (0.12, 0.19, 0.045))
    c = t.mix(
        t.rng(t.noise(co, 110, 7, 0.75), 0.67, 0.72, 0, 0.8), c, (0.16, 0.10, 0.03)
    )
    p = mat.fin(
        t,
        o,
        c,
        t.rng(t.noise(co, 90, 5), 0.3, 0.7, 0.22, 0.40),
        t.bump(t.noise(co, 700, 4), 0.15, 0.0001),
        **{"Specular IOR Level": 0.4},
    )
    mat.add_translucent(t, o, p, t.mix(0.5, c, (0.10, 0.20, 0.02)), 0.22)
    # ----- board
    WD = mat.wood(
        "oak",
        (0.155, 0.080, 0.036),
        (0.42, 0.262, 0.140),
        0.48,
        axis=0,
        s=0.8,
        wear=0.35,
    )
    put(
        extrude(
            "oak_board",
            outline(
                [
                    (-0.17, -0.1075, 0.026),
                    (0.17, -0.1075, 0.026),
                    (0.17, 0.1075, 0.026),
                    (-0.17, 0.1075, 0.026),
                ],
                12,
            ),
            TOP,
            WD,
            0.0032,
            4,
        ),
        (0.03, 0.02, 0),
        (0, 0, -7),
    )
    # ----- lemons
    A = lemon("lemon_a", 0.090, 0.064, 1)
    rest([A], (-0.030, 0.045, 0), (38, 8, 152))
    B = lemon("lemon_b", 0.083, 0.061, 7)
    rest([B], (0.050, 0.066, 0), (-70, -5, 18))
    C = lemon("lemon_c", 0.086, 0.063, 13)
    rest([C], (0.010, 0.098, 0), (10, 4, 70), TOP)

    def half(n, sd, loc, rot):
        h = lemon(n, 0.088, 0.064, sd, cut=0, seg=(620, 260))
        f = cutface(0.064, sd + 4)
        x = coords(h)[-620:, 0].mean()
        V = coords(f)
        rr = np.hypot(V[:, 1], V[:, 2]) / 0.032
        rim = coords(h)[-620:]
        ang = np.arctan2(V[:, 2], V[:, 1])
        ra = np.arctan2(rim[:, 2], rim[:, 1])
        od = np.argsort(ra)
        Rm = np.interp(
            ang, ra[od], np.hypot(rim[od, 1], rim[od, 2]), period=2 * math.pi
        )
        V[:, 0] += x
        k = Rm * rr * 1.0
        V[:, 1] = np.cos(ang) * k
        V[:, 2] = np.sin(ang) * k
        set_coords(f, V)
        rest([h, f], loc, rot)
        return h, f

    half("half_a", 21, (0.062, -0.046, 0), (15, -67, -62))
    half("half_b", 33, (0.135, 0.030, 0), (25, -38, -128))
    # ----- stem and leaves on lemon a
    M = A.matrix_world
    tipw = np.array(M @ Vector((0.0455, 0, 0)))
    d = np.array((M.to_3x3() @ Vector((1, 0, 0))))
    d /= np.linalg.norm(d)
    ST = mat.plain("stem", (0.10, 0.12, 0.035), 0.6)
    P = [
        tipw - d * 0.004 + d * 0.022 * u + np.array([0, 0, 0.006 * u * u])
        for u in np.linspace(0, 1, 14)
    ]
    tube("stem", P, np.linspace(0.0024, 0.0015, 14), ST, 12)
    e = P[-1]
    l1 = leaf("leaf_a", 0.082, 0.036, 0.020, 0.30, 1)
    put(l1, e - d * 0.004, (8, -22, 196))
    l2 = leaf("leaf_b", 0.068, 0.030, 0.012, 0.42, 4)
    put(l2, e - d * 0.010, (-18, -30, 128))
    l3 = leaf("leaf_c", 0.074, 0.033, 0.006, 0.22, 9)
    rest([l3], (0.150, -0.075, 0), (4, 2, 35), TOP)
    # ----- seeds and drops of juice on the board
    SD = mat.plain("seed", (0.72, 0.58, 0.34), 0.35)
    for x, y, r in ((0.108, -0.074, 20), (0.122, -0.058, 140), (0.082, -0.083, 75)):
        s = lathe(
            "seed",
            [
                (1e-5, -0.0045),
                (0.0016, -0.0032, 0.001),
                (0.0024, 0, 0.002),
                (0.0019, 0.0028, 0.001),
                (1e-5, 0.0048),
            ],
            SD,
            seg=40,
        )
        put(s, (x, y, TOP + 0.0019), (90, 0, r))
    WA = mat.glass("water", ior=1.33, smudge=0)
    DR = []
    for k in range(5):
        S = sphere_points(1)
        n = 36
        u, v = np.meshgrid(
            np.linspace(0, 2 * math.pi, n, endpoint=False), np.linspace(0, 1, 14)
        )
        r = np.sin(v * math.pi / 2) ** 0.8
        h = np.cos(v * math.pi / 2) * 0.40
        w = 1 + 0.10 * np.sin(u * 2 + k) + 0.06 * np.sin(u * 3 + 2 * k)
        DR.append(
            mesh(
                "_drop",
                np.stack([r * np.cos(u) * w, r * np.sin(u) * w, h], -1).reshape(-1, 3),
                gridf(n, 14, wrap=True),
                WA,
            )
        )
    p = np.concatenate(
        [
            np.stack(
                [
                    rng.normal(0.085, 0.030, 46),
                    rng.normal(-0.066, 0.012, 46),
                    np.full(46, TOP + 0.00005),
                ],
                1,
            )
        ]
    )
    n = len(p)
    s = np.exp(rng.normal(-7.0, 0.55, n)).clip(0.0003, 0.0028)
    scatter(
        "_juice",
        p,
        np.stack([0 * s, 0 * s, rng.uniform(0, 6, n)], 1),
        np.stack([s, s, s * 0.7], 1),
        DR,
    )
    for o, num, sd in ((A, 70, 3), (B, 55, 4)):
        V = coords(o)
        N_ = normals(o)
        R = np.array(o.matrix_world.to_3x3())
        V = V @ R.T + np.array(o.matrix_world.translation)
        N_ = N_ @ R.T
        q = np.nonzero((N_[:, 2] > 0.1) & (N_[:, 1] < 0.5))[0]
        i = np.random.default_rng(sd).choice(q, num)
        s = np.exp(np.random.default_rng(sd).normal(-7.35, 0.55, num)).clip(
            0.0002, 0.0017
        )
        scatter(
            "_drops",
            V[i],
            align(N_[i], rng.uniform(0, 6, num)),
            np.stack([s, s, s], 1),
            DR,
            sd,
        )
    knife()
    napkin()
    table()
    light()


def knife():
    ST = mat.metal(
        "steel", (0.56, 0.56, 0.57), 0.20, brushed=(60, 1400, 1400), dirt=0.35
    )
    HD = mat.wood(
        "handle",
        (0.020, 0.010, 0.006),
        (0.085, 0.040, 0.020),
        0.38,
        axis=0,
        s=0.45,
        wear=0.4,
    )
    BR = mat.metal("rivet", (0.66, 0.52, 0.28), 0.25)
    E = bpy.data.objects.new("knife", None)
    link(E)
    E.location = (0.075, -0.130, 0.0100)
    E.rotation_euler = (math.radians(-1.0), math.radians(-2.2), math.radians(168))
    n = 140
    x = np.linspace(0, 0.098, n)
    u = x / 0.098
    sp = 0.0095 - 0.0095 * np.clip((u - 0.45) / 0.55, 0, 1) ** 2.4
    ed = -0.0095 + 0.0095 * np.clip((u - 0.30) / 0.70, 0, 1) ** 3.2
    th = 0.0009 * (1 - u * 0.6)
    prof = np.array(
        [
            (1, -0.6),
            (1, 0.0),
            (0.98, 0.6),
            (0.22, 0.78),
            (0, 0.0),
            (0.22, -0.78),
            (0.98, -0.62),
        ]
    )
    prof = np.array(
        [
            (1.0, -0.75),
            (1.0, 0.75),
            (0.25, 0.70),
            (0.10, 0.25),
            (0, 0.02),
            (0, -0.02),
            (0.10, -0.25),
            (0.25, -0.70),
        ]
    )
    V = np.stack(
        [
            np.repeat(x[:, None], 8, 1),
            ed[:, None] + (sp - ed)[:, None] * prof[:, 0],
            th[:, None] * prof[:, 1],
        ],
        -1,
    ).reshape(-1, 3)
    o = mesh("blade", V, gridf(8, n, wrap=True), ST)
    o.parent = E
    b = o.modifiers.new("b", "BEVEL")
    b.width = 0.00018
    b.segments = 2
    b.limit_method = "ANGLE"
    b.angle_limit = math.radians(28)
    o = rbox("bolster", (0.007, 0.0200, 0.0110), ST, 0.0022, 4)
    put(o, (-0.0025, 0, 0), parent=E)
    pts = outline(
        [
            (-0.105, -0.0105, 0.008),
            (-0.004, -0.0092, 0.002),
            (-0.004, 0.0098, 0.002),
            (-0.060, 0.0078, 0.03),
            (-0.105, 0.0112, 0.008),
        ],
        10,
    )
    o = extrude("grip", pts, 0.0145, HD, 0.0030, 4)
    put(o, (0, 0, -0.00725), parent=E)
    for k in (-0.024, -0.052, -0.084):
        o = lathe(
            "rivet",
            [
                (1e-5, -0.0074),
                (0.0030, -0.0074, 0.0003),
                (0.0030, 0.0074, 0.0003),
                (1e-5, 0.0076),
            ],
            BR,
            seg=40,
        )
        put(o, (k, 0, 0), parent=E)


def napkin(n=126, mm=101, *, frames=48, mass=0.20):
    W, H = 0.50, 0.40
    u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, mm))
    u, v = u.ravel(), v.ravel()
    p = np.stack([u, v, 0 * u], 1)
    x = (u - 0.5) * W * 0.90
    y = (v - 0.5) * H * 0.94
    z = (
        0.034
        + 0.022 * fbm(p, 2.2, 2)
        + 0.011 * np.sin(u * 13 + 3 * v + 1.5 * np.sin(v * 5))
        + 0.004 * np.sin(v * 9 + 2 * u)
    )
    a = math.radians(24)
    V = np.stack(
        [
            x * math.cos(a) - y * math.sin(a) - 0.215,
            x * math.sin(a) + y * math.cos(a) - 0.010,
            z,
        ],
        1,
    )
    m, t, o = mat.new("linen")
    U = t.attr("cu")
    Q = t.attr("cv")
    co = t("CombineXYZ", {0: U, 1: Q, 2: 0.0}).outputs[0]
    wob = t.m(
        "ADD",
        t.mul(t.m("SUBTRACT", t.noise(t.scale(co, (900, 14, 1)), 1.0, 3), 0.5), 0.0011),
        0.0,
    )
    wob2 = t.mul(
        t.m("SUBTRACT", t.noise(t.scale(co, (14, 900, 1)), 1.0, 3), 0.5), 0.0011
    )
    k = 2 * math.pi / 0.00072
    a_ = t.m("SINE", t.mul(t.m("ADD", U, wob2), k))
    b_ = t.m("SINE", t.mul(t.m("ADD", Q, wob), k))
    chk = t.m("SINE", t.mul(U, k / 2))
    ov = t.m("MULTIPLY", t.m("SIGN", t.m("SINE", t.mul(U, k / 1.0))), 1.0)
    h = t.m(
        "MAXIMUM",
        t.mul(t.m("ADD", a_, 1.0), t.m("ADD", t.mul(b_, 0.35), 1.0)),
        t.mul(t.m("ADD", b_, 1.0), t.m("SUBTRACT", 1.0, t.mul(a_, 0.35))),
    )
    slub = t.rng(t.noise(t.scale(co, (10, 1300, 1)), 1.0, 3, 0.6), 0.55, 0.70)
    slub2 = t.rng(t.noise(t.scale(co, (1300, 10, 1)), 1.0, 3, 0.6), 0.55, 0.70)
    hh = t.m("ADD", h, t.m("ADD", t.mul(slub, 0.8), t.mul(slub2, 0.8)))
    c = t.mix(t.rng(hh, 0.2, 2.6), (0.36, 0.325, 0.265), (0.70, 0.665, 0.585))
    c = t.tone(c, 0.5, co, 8, 0.82, 1.12)
    st = t.m(
        "MAXIMUM",
        t.mul(t.rng(Q, 0.030, 0.0304), t.rng(Q, 0.0374, 0.037)),
        t.mul(t.rng(Q, 0.041, 0.0414), t.rng(Q, 0.0432, 0.0428)),
    )
    st = t.m(
        "MAXIMUM",
        st,
        t.m(
            "MAXIMUM",
            t.mul(t.rng(Q, 0.3626, 0.363), t.rng(Q, 0.3704, 0.370)),
            t.mul(t.rng(Q, 0.3568, 0.3572), t.rng(Q, 0.359, 0.3586)),
        ),
    )
    c = t.mix(
        t.mul(st, 0.85),
        c,
        t.mix(t.rng(hh, 0.2, 2.6), (0.030, 0.055, 0.105), (0.085, 0.135, 0.215)),
    )
    p_ = mat.fin(
        t,
        o,
        c,
        t.rng(hh, 0.2, 2.6, 0.95, 0.80),
        t.bump(hh, 0.55, 0.00022),
        **{"Sheen Weight": 0.25, "Sheen Roughness": 0.5, "Specular IOR Level": 0.25},
    )
    mat.add_translucent(t, o, p_, c, 0.12)
    ob = mesh("napkin", V, gridf(n, mm), m, attrs={"cu": u * W, "cv": v * H})

    # Keep the entire solver setup in the cached function. Its source, including
    # collision and cloth settings, and the external inputs below form the key.
    def sim():
        sc = bpy.context.scene
        previous = sc.frame_start, sc.frame_end, sc.frame_current
        sc.frame_start = 1
        sc.frame_end = frames
        col = []
        pl = mesh(
            "_floor", [[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0]], [[0, 1, 2, 3]]
        )
        col.append(pl)
        b = rbox("_boardcol", (0.34, 0.215, TOP), None, 0.004, 2)
        put(b, (0.03, 0.02, TOP / 2), (0, 0, -7))
        col.append(b)
        for c_ in col:
            c_.modifiers.new("c", "COLLISION")
            c_.collision.thickness_outer = 0.0012
            c_.collision.cloth_friction = 18
            c_.collision.damping = 0.8
        cl = ob.modifiers.new("cl", "CLOTH")
        s = cl.settings
        s.quality = 5
        s.mass = mass
        s.tension_stiffness = 30
        s.compression_stiffness = 30
        s.shear_stiffness = 12
        s.bending_stiffness = 1.1
        s.air_damping = 3.0
        cs = cl.collision_settings
        cs.collision_quality = 2
        cs.distance_min = 0.0012
        cs.use_self_collision = True
        cs.self_distance_min = 0.0014
        cl.point_cache.frame_end = sc.frame_end

        try:
            for frame in range(1, sc.frame_end + 1):
                sc.frame_set(frame)
            return coords(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:
            ob.modifiers.clear()
            for collider in col:
                data = collider.data
                bpy.data.objects.remove(collider, do_unlink=True)
                bpy.data.meshes.remove(data)
            sc.frame_start, sc.frame_end, frame = previous
            sc.frame_set(frame)

    R = cached("napkin", sim, V, n, mm, TOP, frames, mass)
    R = R.astype(float)
    R[:, 2] = np.maximum(R[:, 2], 0.0004)
    # hem: the border is folded double
    e_ = np.minimum(np.minimum(u * W, (1 - u) * W), np.minimum(v * H, (1 - v) * H))
    set_coords(ob, R)
    N_ = normals(ob)
    set_coords(
        ob,
        R
        + N_
        * (
            0.0005 * ss(0.0095, 0.0085, e_)
            - 0.0006 * np.exp(-(((e_ - 0.0095) / 0.0009) ** 2))
        )[:, None],
    )
    q = ob.modifiers.new("ss", "SUBSURF")
    q.levels = q.render_levels = 3
    q = ob.modifiers.new("so", "SOLIDIFY")
    q.thickness = 0.0007
    q.offset = 0


def table():
    m, t, o = mat.new("stone_top")
    co = t.obj()
    c = t.mix(
        t.rng(t.noise(co, 3.2, 9, 0.68, 0.5), 0.3, 0.7),
        (0.075, 0.088, 0.098),
        (0.185, 0.198, 0.205),
    )
    c = t.tone(c, 0.6, co, 38, 0.7, 1.25)
    c = t.mix(
        t.rng(t.noise(co, 16, 10, 0.8, 1.2), 0.60, 0.66, 0, 0.5), c, (0.30, 0.30, 0.285)
    )
    p = t.rng(t.voro(co, 170, "F1"), 0.0, 0.16, 1, 0)
    p = t.mul(p, t.rng(t.noise(co, 40, 4), 0.5, 0.62))
    c = t.mix(p, c, (0.03, 0.033, 0.035))
    b = t.bump(p, 0.6, -0.0006)
    b = t.bump(t.noise(co, 260, 6, 0.7), 0.3, 0.0003, b)
    mat.fin(t, o, c, t.rng(t.noise(co, 22, 7, 0.7), 0.3, 0.7, 0.34, 0.62), b)
    put(rbox("worktop", (2.6, 1.5, 0.04), m, 0.003, 3), (0, 0.25, -0.02))
    m, t, o = mat.new("plaster")
    co = t.obj()
    c = t.mix(
        t.rng(t.noise(co, 2.2, 8, 0.65), 0.3, 0.7),
        (0.11, 0.105, 0.095),
        (0.215, 0.205, 0.185),
    )
    mat.fin(
        t,
        o,
        c,
        t.rng(t.noise(co, 9, 5), 0.3, 0.7, 0.82, 0.95),
        t.bump(t.noise(co, 14, 8, 0.7), 0.4, 0.004),
    )
    put(rbox("wall", (4, 0.05, 2.4), m, 0.002, 2), (0, 1.05, 0.9))


def light():
    rig.room(warm=(0.16, 0.13, 0.10), cool=(0.30, 0.36, 0.44), s=0.30)
    for i in range(2):
        for j in range(3):
            rig.area(
                (-0.92 + 0.16 * i, 0.42 - 0.50 * i, 0.34 + 0.36 * j),
                (0.02, 0, 0.03),
                (0.45, 0.31),
                10.0,
                (0.88, 0.94, 1.0),
            )
    rig.area((0.75, -0.5, 0.5), (0.03, 0, 0.04), (0.6, 0.6), 0.9, (1, 0.86, 0.70))
