# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""boundary test: a human head from nothing but formulas"""

import math, numpy as np, bpy
from mathutils import Matrix, Vector
from kit.geo import *
from kit import mat, rig

CAMS = {
    "hero": dict(
        loc=(0.26, -0.92, 0.02),
        target=(0, -0.02, -0.012),
        lens=85,
        fstop=4.0,
        focus=(0.02, -0.085, 0.005),
    ),
    "eye": dict(
        loc=(0.10, -0.42, 0.02), target=(0.018, -0.08, -0.004), lens=100, fstop=8.0
    ),
}
ASPECT = 4 / 5
DEVELOP = dict(ev=0.1)
LINT_IGNORE = ("_",)


def field():
    ax = [np.arange(a, b, 0.115) for a, b in ((-9.5, 9.5), (-12.2, 12), (-20, 13))]
    X, Y, Z = [g.astype(np.float32) for g in np.meshgrid(*ax, indexing="ij")]
    AX = np.abs(X)

    def el(c, r, x=None):
        p = [(AX if x is None else x) - c[0], Y - c[1], Z - c[2]]
        k0 = np.sqrt(sum((a / b) ** 2 for a, b in zip(p, r)))
        k1 = np.sqrt(sum((a / b**2) ** 2 for a, b in zip(p, r))) + 1e-6
        return k0 * (k0 - 1) / k1

    def cap(a, b, r0, r1, x=None):
        a, b = np.array(a, float), np.array(b, float)
        d = b - a
        x = AX if x is None else x
        t = np.clip(
            ((x - a[0]) * d[0] + (Y - a[1]) * d[1] + (Z - a[2]) * d[2]) / (d @ d), 0, 1
        )
        return np.sqrt(
            (x - a[0] - t * d[0]) ** 2
            + (Y - a[1] - t * d[1]) ** 2
            + (Z - a[2] - t * d[2]) ** 2
        ) - (r0 + (r1 - r0) * t)

    U = lambda a, b, k: (lambda h: np.minimum(a, b) - h * h * h * k / 6)(
        np.maximum(k - np.abs(a - b), 0) / k
    )
    S = lambda a, b, k: -U(-a, b, k)
    f = el((0, 1.3, 3.4), (7.3, 9.2, 8.2), X)
    f = U(f, el((0, -2.7, -1.8), (6.0, 6.0, 8.2), X), 3.0)
    f = U(f, el((1.4, -2.8, -7.0), (4.0, 5.1, 3.4)), 2.5)
    f = U(f, el((0, -6.9, -9.3), (1.9, 1.5, 1.35), X), 2.2)
    f = U(f, el((3.9, -5.0, -1.9), (1.7, 1.6, 1.4)), 2.8)
    f = U(f, el((4.4, -3.6, 2.4), (2.2, 2.8, 3.4)), 2.6)
    f = U(f, el((3.3, -4.6, -5.2), (2.3, 2.2, 2.6)), 2.6)
    f = U(f, el((2.4, -6.7, 2.1), (2.4, 1.1, 0.8)), 2.2)
    f = U(f, el((0, -6.6, -5.4), (3.1, 2.1, 2.5), X), 2.2)
    f = S(f, el((3.2, -9.0, 0.35), (1.75, 1.6, 1.05)), 1.5)
    f = U(f, cap((0, -7.6, 1.3), (0, -9.7, -2.6), 0.55, 0.70, X), 1.3)
    f = U(f, el((0, -9.95, -2.85), (0.88, 0.85, 0.78), X), 0.9)
    f = U(f, el((1.12, -8.95, -3.15), (0.66, 0.95, 0.62)), 0.6)
    f = S(f, el((0.52, -9.5, -3.72), (0.30, 0.55, 0.36)), 0.35)
    f = S(f, cap((0, -9.0, -3.9), (0, -9.0, -4.8), 0.22, 0.30, X), 0.5)
    eb = np.sqrt((AX - 3.2) ** 2 + (Y + 6.55) ** 2 + (Z - 0.35) ** 2)
    lid = eb - 1.40
    xe = (AX - 3.2) / 1.55
    top = 0.46 * np.sqrt(np.clip(1 - xe**2, 0, 1)) ** 1.1 + 0.05 * xe
    bot = -0.33 * np.sqrt(np.clip(1 - xe**2, 0, 1))
    op = np.maximum(
        np.maximum(Z - 0.35 - top, bot - (Z - 0.35)), np.abs(AX - 3.2) - 1.5
    )
    op = np.maximum(op, Y + 6.2)
    f = U(f, lid, 0.55)
    f = S(f, op, 0.10)
    cr = np.abs(eb - 1.42)
    crease = np.sqrt((Z - 0.35 - top - 0.30) ** 2 + cr**2) - 0.05
    f = S(f, np.maximum(crease, np.abs(AX - 3.2) - 1.35), 0.16)
    up = U(
        el((0.62, -8.42, -5.28), (1.35, 0.80, 0.40)),
        el((0, -8.52, -5.36), (0.55, 0.80, 0.36), X),
        0.35,
    )
    lo = el((0.42, -8.42, -6.16), (1.35, 0.92, 0.56))
    f = U(f, up, 0.42)
    f = U(f, lo, 0.45)
    mo = (
        np.sqrt(
            (Y + 9.2) ** 2 * 0.02
            + (Z + 5.70 - 0.10 * np.cos(X * 1.7) + 0.012 * X**2) ** 2
        )
        - 0.045
    )
    f = S(f, np.maximum(np.maximum(mo, AX - 2.35), Y + 7.6), 0.16)
    f = S(f, el((0, -8.0, -7.25), (1.5, 0.55, 0.35), X), 0.9)
    f = U(f, cap((0, 1.2, -7), (0, 2.6, -22), 5.0, 5.6, X), 2.2)
    f = U(f, cap((1.4, -3.2, -17), (5.0, 1.6, -6), 0.75, 0.95), 1.6)
    c, s = math.cos(0.35), math.sin(0.35)
    ex, ey = (AX - 7.35) * c - (Y - 1.2) * s, (AX - 7.35) * s + (Y - 1.2) * c
    q = lambda r, z0, y0: (lambda k0, k1: k0 * (k0 - 1) / (k1 + 1e-6))(
        np.sqrt((ex / r[0]) ** 2 + ((ey - y0) / r[1]) ** 2 + ((Z - z0) / r[2]) ** 2),
        np.sqrt(
            (ex / r[0] ** 2) ** 2
            + ((ey - y0) / r[1] ** 2) ** 2
            + ((Z - z0) / r[2] ** 2) ** 2
        ),
    )
    ear = q((0.55, 1.75, 3.05), -0.6, 0)
    ear = S(
        ear,
        np.sqrt(
            (ex - 0.55) ** 2 + (np.sqrt((ey * 1.6) ** 2 + (Z + 0.2) ** 2) - 1.75) ** 2
        )
        - 0.26,
        0.25,
    )
    ear = S(
        ear, np.sqrt((ex - 0.6) ** 2 + (ey + 0.35) ** 2 + (Z + 0.9) ** 2) - 0.62, 0.3
    )
    f = U(f, ear, 0.45)
    return f, ax


def build():
    from skimage.measure import marching_cubes

    def run():
        f, ax = field()
        v, F, _, _ = marching_cubes(f, 0, spacing=(0.115,) * 3)
        v += np.array([a[0] for a in ax])
        k = np.zeros(len(v), bool)
        k[F] = True
        return np.concatenate([v, F.astype(float)])

    import inspect

    R = cached("head", run, np.frombuffer(inspect.getsource(field).encode(), np.uint8))
    n = np.argmax(np.all(R == np.round(R), 1) & (np.arange(len(R)) > 1000))
    V, F = R[:n], R[n:].astype(int)
    m = skin()
    o = mesh("head", V * 0.01, F, m)
    s = o.modifiers.new("s", "SMOOTH")
    s.iterations = 4
    s.factor = 0.5
    dg = bpy.context.evaluated_depsgraph_get()
    e = o.evaluated_get(dg)
    V = coords(e)
    o.modifiers.clear()
    set_coords(o, V)
    N_ = normals(o)
    X, Y, Z = (V * 100).T
    A = np.abs(X)
    g = lambda c, r: np.exp(
        -(
            ((A - c[0]) / r[0]) ** 2
            + ((Y - c[1]) / r[1]) ** 2
            + ((Z - c[2]) / r[2]) ** 2
        )
    )
    zl = -5.70
    lip = ss(
        1.15,
        0.75,
        np.sqrt((A / 2.45) ** 2 + ((Z - zl) / np.where(Z > zl, 0.62, 0.80)) ** 2),
    ) * (Y < -7.2)
    red = np.clip(
        0.9 * g((4.3, -6, -2.4), (2.2, 3, 1.7))
        + 0.8 * g((0, -10, -2.9), (1.2, 1.5, 1.2))
        + 0.5 * g((0, -7.5, -9.2), (1.6, 2, 1.2))
        + 0.8 * (A > 7) * (np.abs(Z) < 4),
        0,
        1,
    )
    dark = np.clip(
        g((3.2, -7.6, -0.9), (1.6, 1.2, 0.45)) * 0.7
        + g((3.2, -7.8, 1.0), (1.6, 1.2, 0.6)) * 0.35,
        0,
        1,
    )
    d, _ = cells(V, 0.0011, 3, 2)
    pore = np.exp(-((d[:, 0] / 0.33) ** 2)) * (1 - lip)
    V2 = (
        V
        + N_
        * (
            -0.00007 * pore
            + fbm(V, 420, 3) * 0.00006
            + fbm(V, 60, 3) * 0.0003
            - lip * 0.00016 * np.abs(np.sin(X * 9 + 2 * fbm(V, 150, 2)))
        )[:, None]
    )
    set_coords(o, V2)
    for k, x in (("lip", lip), ("red", red), ("dark", dark), ("pore", pore)):
        o.data.attributes.new(k, "FLOAT", "POINT").data.foreach_set(
            "value", x.astype(np.float32)
        )
    eyes()
    hair(V, N_)
    clothes()
    light()


def skin():
    m, t, o = mat.new("skin")
    co = t.obj()
    c = t.mix(
        t.rng(t.noise(co, 45, 6, 0.6), 0.3, 0.7),
        (0.52, 0.285, 0.185),
        (0.66, 0.405, 0.285),
    )
    c = t.mix(t.mul(t.attr("red"), 0.55), c, (0.58, 0.19, 0.12))
    c = t.mix(t.mul(t.attr("dark"), 0.5), c, (0.34, 0.17, 0.13))
    c = t.mix(
        t.mul(t.attr("lip"), 0.85),
        c,
        t.mix(t.noise(co, 300, 4), (0.36, 0.095, 0.075), (0.52, 0.17, 0.13)),
    )
    c = t.mix(
        t.rng(t.noise(co, 330, 3, 0.5), 0.70, 0.74, 0, 0.35), c, (0.26, 0.12, 0.06)
    )
    c = t.mix(t.mul(t.attr("pore"), 0.25), c, (0.36, 0.17, 0.10))
    r = t.m(
        "ADD",
        t.rng(t.noise(co, 70, 6), 0.3, 0.7, 0.36, 0.52),
        t.mul(t.attr("lip"), -0.12),
    )
    p = mat.fin(
        t,
        o,
        c,
        r,
        t.bump(t.noise(co, 2600, 4, 0.6), 0.25, 0.00008),
        **{
            "Subsurface Weight": 1.0,
            "Subsurface Scale": 0.0034,
            "Specular IOR Level": 0.42,
            "Coat Weight": 0.05,
        },
    )
    p.inputs["Subsurface Radius"].default_value = (1.0, 0.37, 0.19)
    return m


def eyes():
    m, t, o = mat.new("eyeball")
    q = t.xyz(t.obj())
    r = t.m("SQRT", t.m("ADD", t.mul(q[0], q[0]), t.mul(q[1], q[1])))
    a = t.m("ARCTAN2", q[1], q[0])
    pol = t("CombineXYZ", {0: t.mul(a, 3.0), 1: t.mul(r, 60.0), 2: 0.0}).outputs[0]
    f = t.noise(t.scale(pol, (7, 1, 1)), 1.0, 5, 0.7)
    iris = t.mix(t.rng(f, 0.3, 0.7), (0.035, 0.020, 0.010), (0.21, 0.115, 0.045))
    iris = t.mix(t.rng(r, 0.0050, 0.0060), iris, (0.012, 0.008, 0.006))
    iris = t.mix(t.rng(r, 0.0021, 0.0019), iris, (0.001, 0.001, 0.001))
    w = t.mix(t.rng(r, 0.006, 0.0118), (0.72, 0.69, 0.65), (0.62, 0.36, 0.31))
    w = t.mix(
        t.rng(
            t.noise(t.scale(pol, (3, 0.6, 1)), 2.0, 6, 0.75, 1.0), 0.60, 0.66, 0, 0.5
        ),
        w,
        (0.50, 0.12, 0.09),
    )
    c = t.mix(t.rng(r, 0.0057, 0.0063), iris, w)
    mat.fin(
        t,
        o,
        c,
        t.rng(t.noise(t.obj(), 300), 0.3, 0.7, 0.25, 0.35),
        **{"Subsurface Weight": 0.25, "Subsurface Scale": 0.002},
    )
    CO = mat.glass("cornea", ior=1.376, smudge=0)
    for s in (-1, 1):
        th = np.linspace(0, math.pi, 90)
        R = 0.0121
        P = [
            (
                max(1e-6, R * math.sin(a)),
                R * math.cos(a)
                - (
                    0.0011 * max(0, 1 - (R * math.sin(a) / 0.0060) ** 2) if a < 1 else 0
                ),
            )
            for a in th
        ]
        e = lathe("eye", P, m, seg=96, seg_f=1)
        Q = [
            (
                max(1e-6, (R + 0.0002) * math.sin(a)),
                (R + 0.0002) * math.cos(a)
                + (
                    0.0013 * max(0, 1 - (R * math.sin(a) / 0.0066) ** 2) ** 1.5
                    if a < 1
                    else 0
                ),
            )
            for a in th[:45]
        ]
        k = lathe("_cornea", Q, CO, seg=96, seg_f=1)
        for ob in (e, k):
            put(ob, (s * 0.032, -0.0655, 0.0035), (90, 0, s * 1.5 - 1.0))
    WT = mat.glass("tear", ior=1.34, smudge=0)
    for s in (-1, 1):
        u = np.linspace(-1, 1, 40)
        tube(
            "_tearline",
            np.stack(
                [
                    s * 0.032 + u * 0.0137,
                    -0.0655
                    - np.sqrt(
                        np.maximum(
                            0.0124**2
                            - (u * 0.0137 * 0.86) ** 2
                            - (0.0033 * np.sqrt(1 - u**2)) ** 2,
                            1e-6,
                        )
                    ),
                    0.0035 - 0.0033 * np.sqrt(1 - u**2),
                ],
                1,
            ),
            0.00035,
            WT,
            8,
        )


def strands(name, C, rad, m):
    """C: (n,k,3)"""
    n, k, _ = C.shape
    h = bpy.data.hair_curves.new(name)
    h.add_curves([k] * n)
    h.attributes["position"].data.foreach_set("vector", C.astype(np.float32).ravel())
    r = h.attributes.new("radius", "FLOAT", "POINT")
    r.data.foreach_set(
        "value", np.tile(rad * np.linspace(1, 0.35, k), n).astype(np.float32)
    )
    h.materials.append(m)
    return link(bpy.data.objects.new(name, h))


def hair(V, N_):
    rng = np.random.default_rng(4)
    m, t, o = mat.new("hair")
    p = t("BsdfHairPrincipled")
    p.parametrization = "MELANIN"
    for k, v in (
        ("Melanin", 0.80),
        ("Melanin Redness", 0.55),
        ("Roughness", 0.28),
        ("Radial Roughness", 0.4),
        ("Random Color", 0.25),
        ("Random Roughness", 0.2),
    ):
        p.inputs[k].default_value = v
    t.l.new(p.outputs[0], o.inputs[0])
    X, Y, Z = (V * 100).T
    A = np.abs(X)
    line = 5.9 + 0.25 * np.cos(X) * 0 - 0.055 * A**2 + 0.35 * fbm(V, 40, 2)
    scalp = ((Y < 0) & (Z > line + (-Y - 7).clip(-4, 0) * 1.55)) | (
        (Y >= 0) & (Z > -5.2) & ~((A > 6.6) & (Y < 3) & (Z < 2.6))
    )
    i = np.nonzero(scalp & (N_[:, 2] > -0.75))[0]
    n = 70000
    i = rng.choice(i, n)
    P = V[i]
    nn = N_[i]
    K = 20
    C = np.zeros((n, K, 3))
    C[:, 0] = P - nn * 0.0008
    c0 = np.array([0, 0.013, 0.030])
    cl, _ = cKDTree(P[:900]).query(P, k=1), 0
    cid = cl[1]
    d = nn * 0.75 + np.array([0, 0.55, 0.25])
    L = 0.17 * rng.uniform(0.75, 1.1, n) * (1 + 0.1 * fbm(P, 60, 2))
    st = L / (K - 1)
    side = np.sign(P[:, 0] + 0.012)
    for k in range(1, K):
        u = k / (K - 1)
        tgt = np.stack(
            [
                side * 0.35 * (1 - u),
                0.85 * (1 - u) + 0.10 * u + 0 * u * side,
                -0.15 - 1.25 * u**0.8 + 0 * side,
            ],
            1,
        )
        d = d * 0.72 + tgt * 0.28 * 1.4
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        q = C[:, k - 1] + d * st[:, None]
        r = (q - c0) / np.array([0.0795, 0.0985, 0.0885])
        l = np.linalg.norm(r, axis=1)
        ins = (l < 1.02) & (q[:, 2] > -0.055)
        q[ins] = c0 + (r[ins] / l[ins, None] * 1.02) * np.array(
            [0.0795, 0.0985, 0.0885]
        )
        C[:, k] = q
    cp = C[cid]
    w = np.linspace(0, 1, K)[None, :, None] ** 1.3 * 0.62
    C = (
        C * (1 - w)
        + (cp + (P - P[cid])[:, None] * 0.35) * w
        + fbm(C.reshape(-1, 3) + np.repeat(cid, K)[:, None] * 0.37, 28, 2).reshape(
            n, K, 1
        )
        * np.array([0.0035, 0.0035, 0.001])
        * np.linspace(0, 1, K)[None, :, None]
    )
    strands("hair", C, 0.000042, m)
    f = rng.choice(n, 1500)
    D = C[f] + np.cumsum(rng.normal(0, 0.0011, (1500, K, 3)), 1)
    strands("flyaway", D, 0.000028, m)
    # brows and lashes
    T = cKDTree(V)
    n = 1500
    s = rng.choice([-1, 1], n)
    u = rng.random(n) ** 0.9
    x = 1.55 + 3.9 * u
    z = (
        1.75
        + 0.75 * np.sin(u * 2.3)
        - 0.35 * u**3
        + rng.normal(0, 0.22, n) * (1 - 0.6 * u)
    )
    _, j = T.query(np.stack([s * x, -9.5 + 0.06 * x**2, z], 1) * 0.01)
    b = V[j]
    nb = N_[j]
    dr = np.stack(
        [s * (0.55 + 0.5 * u), 0 * u + 0.15, 0.75 * (1 - u) ** 1.4 - 0.25 * u], 1
    )
    dr -= nb * (dr * nb).sum(1, keepdims=True)
    dr /= np.linalg.norm(dr, axis=1, keepdims=True)
    k = np.linspace(0, 1, 7)[None, :, None]
    strands(
        "brows",
        b[:, None]
        + dr[:, None] * k * rng.uniform(0.004, 0.0085, (n, 1, 1))
        + nb[:, None] * (0.0016 * k * (1 - k) * 2 + 0.0001),
        0.00004,
        m,
    )
    for up, cnt, ln in ((1, 190, 0.0085), (-1, 110, 0.0050)):
        s = rng.choice([-1, 1], cnt)
        u = rng.uniform(-0.93, 0.93, cnt)
        x = u * 1.42
        zl = (
            (0.46 * np.sqrt(1 - u**2) ** 1.1 + 0.05 * u)
            if up > 0
            else -0.33 * np.sqrt(1 - u**2)
        )
        y = -6.55 - np.sqrt(np.maximum(1.45**2 - x**2 - zl**2, 0.1))
        b = np.stack([s * (3.2 + x), y, 0.35 + zl + 0.02 * up], 1) * 0.01
        k = np.linspace(0, 1, 9)[None, :, None]
        o_ = np.stack([s * u * 0.55, -1 + 0 * u, up * 0.10 + 0 * u], 1)
        strands(
            "lashes",
            b[:, None]
            + o_[:, None] * k * ln * rng.uniform(0.8, 1.15, (cnt, 1, 1))
            + UP * up * ln * 0.65 * k**2,
            0.000045,
            m,
        )
    n = 26000
    i = rng.choice(np.nonzero((Y < -1) & (Z < 6) & (Z > -11) & (np.abs(X) > 0.0))[0], n)
    b = V[i]
    nb = N_[i]
    k = np.linspace(0, 1, 5)[None, :, None]
    m2, t, o = mat.new("vellus")
    p = t("BsdfHairPrincipled")
    p.parametrization = "MELANIN"
    p.inputs["Melanin"].default_value = 0.12
    t.l.new(p.outputs[0], o.inputs[0])
    dr = np.array([0, 0.35, -0.8]) + rng.normal(0, 0.25, (n, 3))
    strands(
        "peach_fuzz",
        b[:, None] + (dr[:, None] * 0.55 + nb[:, None] * 0.55) * k * 0.0016,
        0.000008,
        m2,
    )


def clothes():
    m, t, o = mat.new("knit")
    co = t.pos()
    k = t.m("SINE", t.mul(t.xyz(co)[0], 1500.0))
    c = t.mix(
        t.rng(t.noise(co, 60, 5), 0.3, 0.7),
        (0.045, 0.060, 0.075),
        (0.085, 0.105, 0.125),
    )
    mat.fin(
        t,
        o,
        c,
        t.rng(k, -1, 1, 0.8, 0.95),
        t.bump(k, 0.8, 0.0012),
        **{"Sheen Weight": 0.3},
    )
    a = np.linspace(0, 2 * math.pi, 160, endpoint=False)
    R = []
    for u in np.linspace(0, 1, 60):
        r = (
            0.066
            + 0.012 * math.sin(min(u * 8, math.pi))
            + 0.17 * max(0, u - 0.25) ** 0.8
        )
        R.append(
            np.stack(
                [
                    np.cos(a) * r * 1.35
                    if u > 0.4
                    else np.cos(a) * r * (1 + 0.35 * u / 0.4),
                    np.sin(a) * r * 0.80 + 0.022,
                    np.full(
                        160, -0.135 - 0.03 * 0 - u * 0.13 + 0.012 * np.cos(2 * a) * u
                    ),
                ],
                1,
            )
        )
    mesh("jumper", np.concatenate(R), gridf(160, 60, wrap=True), m)


def light():
    def bg(t, x, y, z, d):
        return t.mix(
            t.rng(t.noise(d, 1.5, 4), 0.35, 0.65),
            (0.030, 0.034, 0.038),
            (0.085, 0.090, 0.092),
        ), 1.0

    rig.world(bg)
    rig.area((-0.9, -1.0, 0.65), (0, -0.05, 0), (0.8, 0.8), 15.0, (1, 0.95, 0.89))
    rig.area((1.2, -0.6, 0.1), (0, 0, 0), (0.9, 1.2), 2.2, (0.82, 0.91, 1.0))
    rig.area((0.7, 0.9, 0.6), (0, 0, 0.03), (0.3, 0.9), 9.0, (1, 0.96, 0.92))
