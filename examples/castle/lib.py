# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

import bpy, numpy as np, math
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree

rng = np.random.default_rng(11)
# ---------- noise
_L = np.random.default_rng(77).random((64, 64, 64)).astype(np.float32)


def vn(p):
    return (
        map_coordinates(
            _L, (np.asarray(p).reshape(-1, 3).T % 64), order=1, mode="grid-wrap"
        )
        * 2
        - 1
    )


def fbm(p, sc=1.0, oct=5, gain=0.5, lac=2.03):
    p = np.asarray(p, float).reshape(-1, 3) * sc
    o = np.zeros(len(p))
    a = 1
    t = 0
    for i in range(oct):
        o += a * vn(p + i * 17.3)
        t += a
        a *= gain
        p = p * lac
    return o / t * 1.6


def ridged(p, sc=1.0, oct=6, gain=0.5):
    p = np.asarray(p, float).reshape(-1, 3) * sc
    o = np.zeros(len(p))
    a = 1
    t = 0
    w = 1
    for i in range(oct):
        n = 1 - np.abs(vn(p + i * 31.7)) * 1.6
        n = np.clip(n, 0, 1) ** 2 * w
        w = np.clip(n * 1.6, 0, 1)
        o += a * n
        t += a
        a *= gain
        p = p * 2.07
    return o / t


def facets(p, size, seed, tilt=0.5):
    """fractured rock: every voronoi cell is its own tilted plane"""
    r = np.random.default_rng(seed)
    lo, hi = p.min(0) - size * 2, p.max(0) + size * 2
    n = int(min(400000, np.prod((hi - lo) / size)))
    c = r.uniform(lo, hi, (n, 3))
    d, i = cKDTree(c).query(p, k=1, workers=2)
    g = r.normal(size=(n, 3)) * tilt
    return r.normal(size=n)[i] * 0.5 + ((p - c[i]) / size * g[i]).sum(1)


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ---------- mesh collector
class MB:
    def __init__(s, name, mat):
        s.n = name
        s.m = mat
        s.V = []
        s.F = []
        s.A = []
        s.c = 0

    def add(s, v, f, a):
        v = np.asarray(v, np.float32).reshape(-1, 3)
        f = np.asarray(f, np.int64).reshape(-1, 4)
        a = np.broadcast_to(np.asarray(a, np.float32), (len(v), 4))
        s.V.append(v)
        s.F.append(f + s.c)
        s.A.append(a)
        s.c += len(v)

    def build(s, smooth=True):
        if not s.V:
            return None
        return mesh(
            s.n,
            np.concatenate(s.V),
            np.concatenate(s.F),
            s.m,
            np.concatenate(s.A),
            smooth,
        )


def mesh(name, V, F, mat=None, A=None, smooth=True, extra=None):
    me = bpy.data.meshes.new(name)
    k = F.shape[1]
    me.vertices.add(len(V))
    me.loops.add(F.size)
    me.polygons.add(len(F))
    me.vertices.foreach_set("co", np.asarray(V, np.float32).ravel())
    me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel())
    me.polygons.foreach_set("loop_start", np.arange(0, F.size, k, dtype=np.int32))
    me.update(calc_edges=True)
    me.polygons.foreach_set("use_smooth", np.full(len(F), smooth))
    if A is not None:
        me.attributes.new("st", "FLOAT_COLOR", "POINT").data.foreach_set(
            "color", np.asarray(A, np.float32).ravel()
        )
    for n, x in (extra or {}).items():
        me.attributes.new(n, "FLOAT", "POINT").data.foreach_set(
            "value", np.asarray(x, np.float32)
        )
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    if mat:
        me.materials.append(mat)
    return o


def gridf(nu, nv, off=0):
    i = np.arange((nu - 1) * (nv - 1))
    r, c = i // (nu - 1), i % (nu - 1)
    a = r * nu + c
    return np.stack([a, a + 1, a + nu + 1, a + nu], 1) + off


# ---------- masonry
def intervals(U, holes, v0, v1):
    iv = [(0.0, U)]
    for h in holes:
        r = h(v0, v1)
        if r is None:
            continue
        a, b = r
        n = []
        for x, y in iv:
            if b <= x or a >= y:
                n.append((x, y))
                continue
            if a - x > 0.12:
                n.append((x, a))
            if y - b > 0.12:
                n.append((b, y))
        iv = n
    return iv


def rect(u0, u1, v0, v1):
    return lambda a, b: (u0, u1) if min(b, v1) - max(a, v0) > 0.35 * (b - a) else None


def arch(uc, hw, v0, vs):
    def f(a, b):
        m = (a + b) / 2
        if b < v0:
            return None
        if m <= vs:
            return (uc - hw, uc + hw)
        d = hw**2 - (m - vs) ** 2
        return None if d <= 0 else (uc - d**0.5, uc + d**0.5)

    return f


NU, NV = 7, 6


def masonry(
    S,
    M,
    f,
    U,
    V,
    holes=(),
    ch=(0.17, 0.46),
    cw=(0.28, 0.92),
    prot=(0.004, 0.040),
    gap=0.010,
    topfn=None,
    tone=0.0,
    vtop=None,
):
    """lay irregular courses over the surface f(u,v)->P,N"""
    R = []
    v = 0
    while v < V - 0.05:
        h = rng.uniform(*ch)
        h = min(h, V - v) if V - v - h > 0.12 else V - v
        for a, b in intervals(U, holes, v, v + h):
            u = a - rng.uniform(0, 0.25) if a == 0 else a
            while u < b - 1e-3:
                w = (
                    rng.uniform(*cw)
                    * (0.6 + 0.7 * h / ch[1])
                    * (1.45 if rng.random() < 0.10 else 1)
                    * (0.55 if rng.random() < 0.14 else 1)
                )
                w = w if b - u - w > 0.18 else b - u
                x0, x1 = max(u, a), min(u + w, b)
                if x1 - x0 > 0.06:
                    if (
                        h > 0.33 and w < 0.6 and rng.random() < 0.35
                    ):  # split into two pinning stones
                        k = rng.uniform(0.4, 0.6) * h
                        R += [(x0, x1, v, v + k), (x0, x1, v + k, v + h)]
                    else:
                        R.append((x0, x1, v, v + h))
                u += w
        v += h
    if not R:
        return
    R = np.array(R)
    n = len(R)
    s, t = np.meshgrid(
        np.array([-1, -0.93, -0.5, 0, 0.5, 0.93, 1]),
        np.array([-1, -0.9, -0.35, 0.35, 0.9, 1]),
    )
    s, t = s.ravel(), t.ravel()
    cu, cv = (R[:, 0] + R[:, 1]) / 2, (R[:, 2] + R[:, 3]) / 2
    hu, hv = (
        (R[:, 1] - R[:, 0]) / 2 - gap * rng.uniform(0.5, 1.6, n),
        (R[:, 3] - R[:, 2]) / 2 - gap * rng.uniform(0.5, 1.6, n),
    )
    rc = rng.uniform(0.0, 0.11, (n, 1)) ** 1.2
    S1 = s * (1 - rc * np.abs(t) ** 7)
    T1 = t * (1 - rc * np.abs(s) ** 7)
    sk = rng.normal(0, 0.085, (n, 2))
    u = cu[:, None] + hu[:, None] * (S1 + np.clip(sk[:, :1], -0.12, 0.12) * T1 * 0.8)
    vv = cv[:, None] + hv[:, None] * (T1 + sk[:, 1:] * S1)
    e = (1 - np.abs(s) ** 11) * (1 - np.abs(t) ** 11)
    pr = rng.uniform(*prot, (n, 1))
    tl = rng.normal(0, 0.013, (n, 2))
    P, N = f(u.ravel(), vv.ravel())
    h = (
        -0.034
        + (pr + 0.034) * e**0.5
        + tl[:, :1] * s * e
        + tl[:, 1:] * t * e
        + rng.normal(0, 0.0055, (n, len(s))) * e
    )
    h = h.ravel() + fbm(P, 2.6, 3) * 0.012 * np.tile(e, n)
    if topfn is not None:  # ruined / weathered top edge
        pass
    P = P + N * h[:, None]
    A = np.zeros((n, len(s), 4))
    A[:, :, 0] = rng.random((n, 1))
    A[:, :, 1] = rng.random((n, 1))
    A[:, :, 2] = np.clip((((vtop or V) - vv) / 6), 0, 1)
    A[:, :, 3] = tone
    F = (gridf(NU, NV)[None] + np.arange(n)[:, None, None] * NU * NV).reshape(-1, 4)
    S.add(P, F, A.reshape(-1, 4))


def backing(M, f, U, V, holes=(), step=0.3):
    nu, nv = max(2, int(U / step) + 1), max(2, int(V / step) + 1)
    u, v = np.meshgrid(np.linspace(0, U, nu), np.linspace(0, V, nv))
    P, N = f(u.ravel(), v.ravel())
    P = P - N * (0.013 + 0.012 * fbm(P, 1.1, 3))[:, None]
    F = gridf(nu, nv)
    cu = u.ravel()[F].mean(1)
    cv = v.ravel()[F].mean(1)
    k = np.ones(len(F), bool)
    for h in holes:
        for i in np.unique(cv):
            r = h(i - 0.05, i + 0.05)
            if r:
                k &= ~((cv == i) & (cu > r[0] - 0.02) & (cu < r[1] + 0.02))
    M.add(P, F[k], (0.5, 0.5, 0.5, 0))


# ---------- rounded, slightly battered blocks
def _tmpl():
    idx = np.arange(7)
    V = []
    F = []
    c = 0
    for ax in range(3):
        for sd in (0, 6):
            a, b = np.meshgrid(idx, idx)
            q = np.zeros((49, 3), int)
            q[:, ax] = sd
            q[:, (ax + 1) % 3] = a.ravel()
            q[:, (ax + 2) % 3] = b.ravel()
            f = gridf(7, 7, c)
            V.append(q)
            F.append(f if sd else f[:, ::-1])
            c += 49
    return np.concatenate(V), np.concatenate(F)


TV, TF = _tmpl()


def block(B, c, size, ax=None, r=0.03, nz=0.012, tone=0.0, jit=0.0, ht=0.5):
    e = np.asarray(size, float) / 2
    r = min(r, e.min() * 0.6)
    L = np.stack(
        [np.array([-x, -x + 0.45 * r, -x + r, 0, x - r, x - 0.45 * r, x]) for x in e]
    )
    p = np.stack([L[i][TV[:, i]] for i in range(3)], 1)
    q = np.clip(p, -(e - r), e - r)
    d = p - q
    l = np.linalg.norm(d, axis=1, keepdims=True)
    p = q + d / np.maximum(l, 1e-9) * r
    ax = np.eye(3) if ax is None else np.asarray(ax, float)
    if jit:
        a = rng.normal(0, jit, 3)
        K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
        p = p + p @ K.T
    P = p @ ax + np.asarray(c, float)
    if nz:
        P = P + np.stack([fbm(P + k * 9.1, 2.8, 3) for k in range(3)], 1) * nz
    B.add(P, TF, (rng.random(), rng.random(), ht, tone))


def plane(o, du, N):
    o, du, N = (np.asarray(x, float) for x in (o, du, N))
    up = np.array([0, 0, 1.0])
    return lambda u, v: (
        o + np.outer(u, du) + np.outer(v, up),
        np.broadcast_to(N, (len(u), 3)),
    )


def cyl(c, r, batter=0, bh=1, a0=0):
    c = np.asarray(c, float)

    def f(u, v):
        a = a0 + u / r
        R = r + batter * np.clip(1 - v / bh, 0, 1) ** 1.6
        N = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
        return c + N * R[:, None] + np.outer(v, [0, 0, 1.0]), N

    return f
