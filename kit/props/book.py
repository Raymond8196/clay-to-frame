# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

import math
from pathlib import Path

import bpy
import numpy as np

from kit import mat
from kit.geo import gridf, link, mesh, put, rbox, ss, text, tube

D2R = math.radians


# ------------------------------------------------------------------ book and glasses
def book():
    E = bpy.data.objects.new("_book", None)
    link(E)
    E.location = (0.170, 0.205, 0)
    E.rotation_euler = (0, 0, D2R(-13))
    W, H, T = 0.128, 0.188, 0.021
    m, t, o = mat.new("bookcloth")
    co = t.obj()
    q = t.xyz(co)
    k = 2 * math.pi / 0.00062
    wv = t.m("ADD", t.m("SINE", t.mul(q[0], k)), t.m("SINE", t.mul(q[1], k)))
    e = t.edge(0.0016, 0.02, 0.30, co, 120)
    c = t.mix(
        t.rng(t.noise(co, 55, 6), 0.3, 0.7),
        (0.040, 0.082, 0.078),
        (0.066, 0.120, 0.112),
    )
    c = t.mix(t.rng(wv, -1.6, 1.6, 0.35, 0), c, (0.012, 0.026, 0.026))
    c = t.mix(t.mul(e, 0.7), c, (0.20, 0.25, 0.22))
    mat.fin(
        t,
        o,
        c,
        t.rng(wv, -2, 2, 0.92, 0.74),
        t.bump(wv, 0.5, 0.00012),
        **{"Sheen Weight": 0.15},
    )
    CL = m
    m, t, o = mat.new("pages")
    co = t.obj()
    l = t.noise(t.scale(co, (6, 6, 9000)), 1.0, 3, 0.7)
    c = t.mix(t.rng(l, 0.3, 0.7), (0.47, 0.38, 0.26), (0.78, 0.70, 0.56))
    mat.fin(t, o, c, t.rng(l, 0.3, 0.7, 0.8, 0.95), t.bump(l, 0.6, 0.0002))
    PG = m
    put(rbox("cover_bottom", (W, H, 0.0026), CL, 0.0008, 3), (0, 0, 0.0013), parent=E)
    put(rbox("cover_top", (W, H, 0.0026), CL, 0.0008, 3), (0, 0, T - 0.0013), parent=E)
    put(
        rbox("page_block", (W - 0.0045, H - 0.008, T - 0.0054), PG, 0.0006, 2),
        (-0.0013, 0, T / 2),
        parent=E,
    )
    a = np.linspace(-math.pi / 2, math.pi / 2, 24)
    sp = np.stack(
        [-W / 2 + 0.0012 - 0.0030 * np.cos(a), T / 2 + (T / 2 - 0.0013) * np.sin(a)], 1
    )
    V = []
    for y in (-H / 2 + 0.0006, H / 2 - 0.0006):
        V += [(x, y, z) for x, z in sp]
    s = mesh("spine", V, gridf(24, 2), CL)
    s.parent = E
    so = s.modifiers.new("s", "SOLIDIFY")
    so.thickness = 0.0024
    so.offset = 0
    b = s.modifiers.new("b", "BEVEL")
    b.width = 0.0006
    b.segments = 2
    GF = mat.metal("foil", (0.95, 0.72, 0.36), 0.34, dirt=0.15)
    f = None
    path = Path("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc")
    if path.is_file():
        try:
            f = bpy.data.fonts.load(str(path))
        except RuntimeError as e:
            print("FONT", e)
    for s_, sz, y in (("午后", 0.031, 0.040), ("AFTERNOON", 0.0080, 0.013)):
        o = text(s_, sz, GF, 0.00006)
        o.parent = E
        o.location = (0, y, T + 0.00020)
        if f:
            o.data.font = f
    u = np.linspace(0, 1, 30)
    RB = mat.plain("ribbon", (0.42, 0.10, 0.06), 0.6)
    y = -H / 2 + 0.004 - u * 0.034
    V = []
    for i in range(30):
        V += [
            (
                0.018 + 0.004 * math.sin(u[i] * 4),
                y[i],
                max(0.0006, (T / 2) * (1 - ss(0.10, 0.75, u[i]))),
            ),
            (
                0.0235 + 0.004 * math.sin(u[i] * 4 + 0.2),
                y[i],
                max(0.0006, (T / 2) * (1 - ss(0.12, 0.80, u[i]))),
            ),
        ]
    r = mesh("ribbon", V, gridf(2, 30), RB)
    r.parent = E
    q = r.modifiers.new("s", "SOLIDIFY")
    q.thickness = 0.0004
    # reading glasses lying on it
    F = bpy.data.objects.new("_specs", None)
    link(F)
    F.parent = E
    F.location = (0.006, -0.046, T)
    F.rotation_euler = (0, 0, D2R(-24))
    FR = mat.metal("gold_wire", (0.80, 0.58, 0.32), 0.18, dirt=0.12)
    LN = mat.clear("lens", (0.98, 0.99, 0.985), 1.52, 0.35, 0.95)
    th = np.linspace(0, 2 * math.pi, 90)
    for sg in (-1, 1):
        cx = sg * 0.0325
        loop = np.stack(
            [
                cx + 0.0228 * np.cos(th),
                0.0025 * (np.abs(cx + 0.0228 * np.cos(th)) / 0.055) ** 2 * 0 + 0 * th,
                0.0222 + 0.0212 * np.sin(th),
            ],
            1,
        )
        tube(
            "rim", loop[:-1].tolist() + [loop[0].tolist()], 0.00085, FR, 12, cap=False
        ).parent = F
        rr_, tt = np.meshgrid(np.linspace(0, 1, 10), th[:-1], indexing="ij")
        V = np.stack(
            [
                cx + 0.0226 * rr_ * np.cos(tt),
                -0.0018 * (1 - rr_**2),
                0.0222 + 0.0210 * rr_ * np.sin(tt),
            ],
            -1,
        ).reshape(-1, 3)
        l = mesh("lens", V, gridf(89, 10, wrap=True), LN)
        l.parent = F
        wd = l.modifiers.new("w", "WELD")
        wd.merge_threshold = 1e-6
        q = l.modifiers.new("s", "SOLIDIFY")
        q.thickness = 0.0013
        P = np.array(
            [
                (sg * 0.0553, 0, 0.0300),
                (sg * 0.0615, -0.001, 0.0305),
                (sg * 0.0635, 0.004, 0.0302),
                (sg * 0.0630, 0.045, 0.0215),
                (sg * 0.0620, 0.085, 0.0125),
                (sg * 0.0600, 0.112, 0.0040),
                (sg * 0.0575, 0.128, 0.0014),
            ]
        )
        from scipy.interpolate import CubicSpline

        C = CubicSpline(np.arange(7), P)(np.linspace(0, 6, 90))
        tube(
            "temple",
            C,
            np.r_[
                np.full(58, 0.0008),
                np.linspace(0.0008, 0.0019, 14),
                np.full(18, 0.0019),
            ],
            FR,
            12,
        ).parent = F
        tube(
            "pad_arm",
            [
                (sg * 0.0105, 0, 0.0250),
                (sg * 0.0085, 0.004, 0.0235),
                (sg * 0.0080, 0.0065, 0.0200),
            ],
            0.0004,
            FR,
            8,
        ).parent = F
    b = np.linspace(0, math.pi, 24)
    tube(
        "bridge",
        np.stack([-0.0102 * np.cos(b), 0 * b, 0.0265 + 0.0045 * np.sin(b)], 1),
        0.0009,
        FR,
        12,
    ).parent = F
