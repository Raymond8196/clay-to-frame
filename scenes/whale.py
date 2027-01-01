# SPDX-License-Identifier: GPL-3.0-or-later

"""The Lantern Archipelago. One scene unit represents a hundred metres."""

import itertools
import math
import random
import sys
from collections import defaultdict
from math import cos, pi, sin

import bpy
import numpy as np
from mathutils import Vector
from scipy.interpolate import PchipInterpolator

from kit import geo as g
from kit import mat, rig

CAMS = {
    "hero": {"loc": (-9, -30, 1.96), "target": (0, 0, 1.02), "lens": 57, "fstop": 9}
}
CAMS["observatory"] = {
    "loc": (-4.58, -13.6, 3.72),
    "target": (-1.79, -0.33, 3.166),
    "lens": 48,
    "fstop": 11,
}
CAMS["eye"] = {
    "loc": (-6.1, -10.8, 1.15),
    "target": (-3.68, -1.7, 0.23),
    "lens": 66,
    "fstop": 11,
}
CAMS["dawn"] = CAMS["hero"].copy()
CAMS["detail"] = {
    "loc": (-2.12, -4.52, 1.958),
    "target": (-1.743, -1.40, 1.564),
    "lens": 61,
    "fstop": 7,
    "focus": (-1.72, -1.38, 1.58),
}
NIGHT = "cam=dawn" not in sys.argv
SIZES = {"Pressure hull": (12.65, 3.38, 3.70)}
MUST_SEE = {
    "hero": ("Spark", "Dial hub"),
    "dawn": ("Spark", "Dial hub"),
    "detail": ("Mailbox", "Familiar"),
    "observatory": ("Dial hub",),
}
REVIEW_REGIONS = {
    "*": {
        "鲸首及前引气球": (0.087, 0.133, 0.355, 0.72),
        "胸鳍和腹板": (0.237, 0.55, 0.668, 0.963),
        "塔楼与邮局": (0.188, 0.014, 0.612, 0.534),
        "尾缘与云海": (0.57, 0.059, 0.946, 0.672),
    },
    "detail": {
        "左窗及信件": (0.015, 0.171, 0.413, 0.933),
        "招牌、门廊及挂灯": (0.236, 0.044, 0.835, 0.644),
        "猫和邮筒": (0.413, 0.411, 0.959, 0.951),
    },
    "observatory": {
        "左侧屋檐与缆绳": (0.026, 0.13, 0.42, 0.979),
        "主塔、表盘与吊灯": (0.32, 0.0, 0.70, 0.954),
        "右侧屋顶和月亮": (0.626, 0.09, 0.99, 0.987),
    },
}
CLAY_HIDE = ("Sky", "Star")
HOUR, MINUTE = (2, 20) if NIGHT else (10, 8)
ASPECT = 16 / 9
DEVELOP = {"bloom": 0.335, "thr": 0.7, "vig": 0.27, "grain": 0.012, "ev": -0.10}
LESSON_TAGS = ("whale", "fog", "day-night")
LINT_IGNORE = (
    "Spire",
    "Porthole",
    "Gilt",
    "Fenestration",
    "Rain",
    "Gantry",
    "Pipe",
    "Pennant",
    "Line",
    "Roof",
    "Stone",
    "Sky",
)
BOUNCES = 4


def enamel(name, c, metal=0.5, rough=0.31):
    m, t, o = mat.new(name)
    p = t.pos()
    br = t.noise(p, 3, 8, 0.64)
    fine = t.noise(p, 120, 2)
    mat.fin(
        t,
        o,
        t.mix(
            t.rng(br, 0.32, 0.64),
            tuple(0.55 * i for i in c),
            tuple(1.48 * i for i in c),
        ),
        t.rng(br, 0.3, 0.7, rough - 0.07, rough + 0.11),
        t.bump(fine, 0.27, 0.002, t.bump(br, 0.14, 0.016)),
        Metallic=metal,
    )
    return m


def glow(name, c, s):
    m, t, o = mat.new(name)
    t.l.new(t("Emission", {0: (*c, 1), 1: s}).outputs[0], o.inputs[0])
    m.cycles.emission_sampling = "NONE"
    return m


def ball(n, p, r, m, s=14):
    a, b = np.meshgrid(
        np.linspace(0, 2 * pi, s, endpoint=False),
        np.linspace(-pi / 2, pi / 2, s // 2 + 1),
    )
    v = np.stack([np.cos(a) * np.cos(b), np.sin(a) * np.cos(b), np.sin(b)], -1)
    return g.mesh(n, p + r * v, g.gridf(s, len(a), wrap=True), m)


def line(p, r, m, n="Pipe", seg=8):
    return g.tube(n, np.asarray(p), r, m, seg=seg, cap=False)


def hoop(p, r, rr, m):
    return line(
        [np.array(p) + [r * cos(a), r * sin(a), 0] for a in np.linspace(0, 2 * pi, 48)],
        rr,
        m,
    )


def gear(name, p, r, h, m, d=(0, 0, 1), s=32):
    o = g.lathe(
        name,
        [(0.0001, 0), (r, 0, r * 0.065), (r, h, r * 0.065), (0.0001, h)],
        m,
        s,
        seg_f=3,
    )
    o.location = p
    o.rotation_euler = Vector(d).to_track_quat("Z", "Y").to_euler()
    return o


def cube(p, d, m, n="Stone", az=0):
    return g.put(g.rbox(n, d, m, 0.007, 2), p, (0, 0, az))


def strip(name, P, m):
    return g.mesh(name, P, g.gridf(P.shape[1], P.shape[0]), m)


def skin():
    # Stations follow the great arc of the hull. The last vertebra carries two flukes.
    X = [
        -7,
        -6.975,
        -6.82,
        -6.5,
        -5.84,
        -5.0,
        -3.8,
        -2,
        -0.25,
        1.3,
        2.6,
        3.55,
        4.45,
        5.2,
        5.65,
    ]
    R = [
        0.001,
        0.28,
        0.68,
        1.03,
        1.40,
        1.58,
        1.69,
        1.64,
        1.4,
        1.04,
        0.63,
        0.406,
        0.31,
        0.25,
        0.20,
    ]
    top = [
        0.05,
        0.33,
        0.73,
        1.0,
        1.26,
        1.46,
        1.57,
        1.53,
        1.38,
        1.08,
        0.79,
        0.73,
        0.97,
        1.5,
        1.92,
    ]
    bottom = [
        0.05,
        -0.17,
        -0.49,
        -0.84,
        -1.23,
        -1.55,
        -1.78,
        -1.77,
        -1.47,
        -1.0,
        -0.49,
        -0.08,
        0.37,
        1.02,
        1.55,
    ]
    radius = PchipInterpolator(X, R)
    upper = PchipInterpolator(X, top)
    lower = PchipInterpolator(X, bottom)

    def P(x, a, off=0):
        u = upper(x)
        b = lower(x)
        return np.stack(
            [
                np.broadcast_to(x, np.broadcast(x, a).shape),
                -(radius(x) + off) * np.cos(a),
                (u + b) / 2 + ((u - b) / 2 + off) * np.sin(a),
            ],
            -1,
        )

    def jaw(x):
        return -0.38 * np.exp(-(((x + 5.7) / 1.47) ** 2)) + 0.04 * np.tanh(
            (x + 4) * 1.6
        )

    def grid(x1, x2, a1, a2, num=22):
        x, a = np.meshgrid(np.linspace(x1, x2, num), np.linspace(a1, a2, num))
        a = a + jaw(x) * np.cos(a) ** 2
        return x, a

    x, a = grid(-7, 5.65, -pi, pi, 190)
    strip("Pressure hull", P(x, a), iron)
    bands = [
        -7,
        -6.85,
        -6.36,
        -5.6,
        -4.55,
        -3.2,
        -2,
        -0.85,
        0.26,
        1.3,
        2.2,
        3,
        3.7,
        4.32,
        4.88,
        5.32,
        5.65,
    ]
    for i, (x1, x2) in enumerate(itertools.pairwise(bands)):
        angles = [-pi / 2, -1.07, -0.70, -0.36, 0, 0.44, 0.86, 1.23, pi / 2]
        for j, (a1, a2) in enumerate(itertools.pairwise(angles)):
            x, a = grid(x1 + 0.004, x2 - 0.004, a1 + 0.004, a2 - 0.004, 14)
            A = P(x, a, 0.028)
            # No separate material per copy. Each panel is nested into the underbody.
            hue = (
                belly if j < 4 and i < 10 else [teal, deep, teal, blue][(i + j * 3) % 4]
            )
            for sign in (1, -1):
                V = A.copy()
                if sign == -1:
                    V[:, :, 1] *= -1
                    V = V[::-1]
                strip("Enamel plate", V, hue)
            if i > 0 and j >= 2:
                line(
                    A[:, 0],
                    0.018 if i in (4, 6, 9, 12, 14) else 0.012,
                    brass if i in (4, 6, 9, 12, 14) else iron,
                )
                line(A[0], 0.01, iron)
                if j >= 4 and j <= 6 and i < 12:
                    for p in A[::3, 1]:
                        ball("Stud", p, 0.021, brass, 8)
    xx = np.linspace(-6.996, 5.61, 192)
    for j in [0, 0.44, 0.86]:
        curve = P(xx, j + jaw(xx) * np.cos(j) ** 2, 0.033)
        line(curve, 0.034 if j == 0 else 0.016, gold)
        if j == 0:
            x = np.linspace(-6.994, -3.20, 97)
            line(
                P(x, jaw(x) + 0.018, 0.034),
                np.interp(x, [-7, -4.28, -3.88, -3.20], [0.026, 0.079, 0.066, 0.018]),
                iron,
            )
            line(P(x, jaw(x) - 0.037, 0.036), 0.025, gold)
    for ang in np.linspace(-0.15, -1.51, 12):
        x = np.linspace(-6.925, 2.20, 121)
        line(P(x, ang + jaw(x) * np.cos(ang) ** 2, 0.032), 0.016, brass)
    for x in (-4.54, -3.2, -2, -0.85, 0.26, 1.3, 2.2, 3, 3.7, 4.32, 4.88, 5.32):
        ang = np.linspace(-pi / 2, pi / 2, 75)
        line(
            P(x, ang + jaw(x) * np.cos(ang) ** 2, 0.046),
            0.033 if x > -2 else 0.023,
            gold,
        )
    # Centre every port in its own bay, clear of transverse straps.
    centres = []
    for left, right in itertools.pairwise(bands[1:13]):
        count = max(1, round((right - left) / 0.316))
        stations = left + (right - left) * (np.arange(count) + 0.5) / count
        assert min(stations[0] - left, right - stations[-1]) > 0.117
        centres.extend(stations)
    for i, x in enumerate(centres):
        angle = 0.59 + jaw(x) * 0.72
        p = P(x, angle, 0.023)
        d = np.array([-radius.derivative()(x) * cos(angle), -cos(angle), sin(angle)])
        d = d / np.linalg.norm(d)
        r = 0.081 if x < 1.8 else 0.058
        gear("Porthole bezel", p, r, 0.05, brass, d, 16)
        gear(
            "Porthole",
            p + 0.044 * d,
            r * 0.69,
            0.013,
            lamp if i % 7 != 0 else dark,
            d,
            16,
        )
        if i < 23:
            u = np.cross(d, [0, 0, 1])
            u = u / np.linalg.norm(u)
            w = np.cross(d, u)
            for v in [u, w]:
                line([p + 0.058 * d + v * r * q for q in [-0.77, 0.77]], 0.006, brass)
    # A glass eye with onion-layer rings of antique brass.
    p = P(-4.03, 0.081, 0.007)
    d = np.array([-0.045, -0.998, 0.05])
    for r, h, m in [
        (0.389, 0.10, iron),
        (0.33, 0.16, brass),
        (0.285, 0.18, deep),
        (0.229, 0.20, gold),
        (0.19, 0.214, dark),
        (0.139, 0.23, aqua),
        (0.098, 0.25, dark),
    ]:
        gear("Oculus", p, r, h, m, d, 64)
    ball("Spark", p + d * 0.244 + [-0.054, 0, 0.057], 0.043, ice, 18)
    for angle in np.linspace(0, pi * 2, 15, endpoint=False):
        ball(
            "Stud",
            p + d * 0.151 + [0.306 * cos(angle), 0, 0.306 * sin(angle)],
            0.024,
            gold,
            9,
        )
    # A curved scimitar wing and a butterfly-shaped twisted tail.
    panelwork(P, jaw, bands)
    for sign in (-1, 1):
        flipper(sign, True)
        flipper(sign, False)


def flipper(s, tail):
    def point(t, a, off=0):
        if tail:
            x = 5.18 + 1.17 * t + 1.36 * t**4
            y = s * (0.05 + 1.6 * t + 0.35 * sin(pi * t))
            z = 1.56 + 0.69 * t - 1.52 * s * t + 0.63 * sin(pi * t) - 0.5 * t * t
            if s > 0:
                z = 1.58 - 1.69 * t + 0.49 * sin(pi * t) - 0.19 * t * t
            w = (0.35 + 0.59 * np.sin(pi * t) ** 0.71) * (1 - t**5) ** 0.7 * 0.84
            return np.array(
                [
                    x + w * cos(a),
                    y + 0.11 * sin(a) * w,
                    z + s * 0.42 * w * cos(a) + 0.195 * w * sin(a),
                ]
            )
        x = -2.71 + 2.49 * t + 1.74 * t**2
        y = s * (1.32 + 1.47 * t + 0.23 * sin(pi * t))
        z = -0.35 - 2.76 * t - 0.51 * sin(pi * t)
        w = (0.4 + 0.45 * np.sin(pi * t) ** 0.8) * (1 - t**3) ** 0.72
        return np.array(
            [x + w * 0.84 * cos(a), y + s * w * 0.23 * sin(a), z + 0.81 * w * cos(a)]
        )

    def P(a, b):
        ang = np.linspace(0, 2 * pi, 43)
        return np.asarray([[point(t, u) for u in ang] for t in np.linspace(a, b, 15)])

    T = np.linspace(0.0, 0.9999, 10)
    for i, (a, b) in enumerate(itertools.pairwise(T)):
        A = P(a, b)
        if (tail and s == -1) or (not tail and s == -1):
            A = A[::-1]
        strip("Tail" if tail else "Flipper", A, [teal, deep, blue][i % 3])
        line(A[0], 0.016, brass)
    for a in [0, 0.7, 1.65, 2.48, pi, 3.7, 4.55, 5.45]:
        line(
            [point(t, a) for t in np.linspace(0, 0.999, 48)],
            0.029 if a in (0, pi) else 0.013,
            gold,
        )
    wing_detail(point, tail, s)
    if not tail:
        for r, h, m in [
            (0.48, 0.32, iron),
            (0.4, 0.36, brass),
            (0.325, 0.4, teal),
            (0.2, 0.45, gold),
            (0.17, 0.475, iron),
            (0.1, 0.49, lamp),
        ]:
            gear("Axle", (-2.42, s * 1.48, -0.63), r, h, m, (0, s, 0))


def build():
    global \
        teal, \
        deep, \
        blue, \
        iron, \
        brass, \
        gold, \
        belly, \
        lamp, \
        aqua, \
        ice, \
        dark, \
        hot, \
        roof, \
        wall
    random.seed(819)
    teal = enamel("North Sea", (0.026, 0.18, 0.216), 0.68)
    deep = enamel("Verdigris", (0.024, 0.11, 0.145), 0.59)
    blue = enamel("Cobalt", (0.021, 0.071, 0.092), 0.60)
    iron = enamel("Riveted Iron", (0.011, 0.014, 0.018), 0.74)
    brass = enamel("Copper", (0.65, 0.237, 0.069), 0.72)
    gold = enamel("Gold", (0.88, 0.469, 0.146), 0.72, 0.24)
    belly = enamel("Bone", (0.55, 0.395, 0.235), 0.42)
    lamp = glow("Lantern", (1, 0.31, 0.044), 4.6)
    hot = glow("Oil lamp", (1, 0.52, 0.12), 7)
    aqua = glow("Eye", (0.014, 0.79, 1), 3.9)
    ice = glow("Reflection", (0.57, 0.91, 1), 6)
    dark = enamel("Obsidian", (0.002, 0.003, 0.004), 0.24, 0.15)
    roof = enamel("Vermilion", (0.49, 0.093, 0.024), 0.51)
    wall = enamel("Stucco", (0.61, 0.42, 0.25), 0.18, 0.49)
    for collection_name, fn in [
        ("01 • Leviathan", skin),
        ("02 • Lantern City", town),
        ("03 • Quays", cradle),
        ("04 • Pilots", flotilla),
        ("05 • Painted sky", cloudscape),
        ("06 • Night Post", post_office),
    ]:
        root = bpy.context.scene.collection
        group = bpy.data.collections.new(collection_name)
        root.children.link(group)
        fn()
        trim.flush()
        for obj in list(root.objects):
            group.objects.link(obj)
            root.objects.unlink(obj)
    for key in ["hero", "observatory", "detail", "eye"]:
        cam = rig.camera(**CAMS[key])
        cam.name = "Shot • " + key
    if NIGHT:
        rig.room(s=0.35)
        rig.area((-9, -8, 2.7), (-3, 0, 0.5), (7, 4), 265, (0.31, 0.59, 1))
        rig.area((5, -6, 4.7), (4, 0, 1), (5, 3), 108, (0.32, 0.52, 0.91))
        rig.area((-6, -8, 11), (-1, 0, 0), (7, 11), 550, (0.43, 0.64, 1))
        rig.area((4, -5, -2), (0, 0, 0), (5, 1), 88, (1, 0.36, 0.09))
        rig.area((4, 6, 7), (0, 0, 0), (7, 4), 2170, (0.52, 0.69, 1))
        rig.area((-2, -2, 2.1), (-1.74, 0, 3.3), (3, 0.15), 21, (1, 0.34, 0.08))
        rig.area((-3, -4, -3), (-2, 0, 0), (8, 2), 125, (0.29, 0.56, 1))
        return
    rig.room(s=1.36)
    rig.area((-10, -6, -3), (-4, 0, 0), (7, 8), 455, (0.41, 0.65, 1))
    rig.area((-5, -8, 11), (-1, 0, 0), (7, 11), 1020, (0.76, 0.88, 1))
    rig.area((4, -5, -2), (0, 0, 0), (6, 1), 110, (1, 0.41, 0.11))
    rig.area((4, 6, 5), (0, 0, 0), (9, 4), 2600, (1, 0.51, 0.14))
    rig.sun(133, 15, 3.7, 6, (1, 0.48, 0.14))


def cloudscape():
    cam = np.array(CAMS["hero"]["loc"])
    target = np.array(CAMS["hero"]["target"])
    f = target - cam
    f = f / np.linalg.norm(f)
    u = np.cross(f, (0, 0, 1))
    u = u / np.linalg.norm(u)
    v = np.cross(u, f)
    cen = cam + (target - cam) * 2.5
    P = np.array(
        [
            cen + 2.5 * (dx * u + dz * v)
            for dx, dz in [(-20, -12), (20, -12), (20, 12), (-20, 12)]
        ]
    )
    m, t, o = mat.new("Midnight" if NIGHT else "Apricot sky")
    co = t.pos()

    def ax(k):
        return t.mul(
            0.4,
            t.m(
                "SUBTRACT",
                t("VectorMath", {0: co, 1: k}, operation="DOT_PRODUCT").outputs[
                    "Value"
                ],
                float(cen @ k),
            ),
        )

    x = ax(u)
    z = ax(v)

    def add(a, b):
        return t.m("ADD", a, b)

    def sub(a, b):
        return t.m("SUBTRACT", a, b)

    def dist(a, b):
        dx = sub(x, a)
        dz = sub(z, b)
        return t.m("SQRT", add(t.mul(dx, dx), t.mul(dz, dz)))

    d = dist(3.38, 2.22)
    pos = t("CombineXYZ", {0: x, 1: z, 2: 0.13}).outputs[0]
    streak = t.noise(t.scale(pos, (0.46, 2.22, 1)), 0.63, 8, 0.62, 0.28)
    gradient = add(z, t.mul(sub(streak, 0.47), 0.89))
    hi = t.mix(t.rng(gradient, -1.5, 5.4), (0.36, 0.60, 0.73), (0.018, 0.071, 0.183))
    low = t.mix(t.rng(gradient, -4.5, -1.4), (0.17, 0.26, 0.42), (0.36, 0.60, 0.73))
    sky = t.mix(t.rng(gradient, -2.4, -0.7), low, hi)
    sky = t.mix(t.rng(d, 8.8, 0.24), sky, (1.26, 0.43, 0.237))
    sky = t.mix(t.rng(d, 4.6, 0.1), sky, (2.3, 1.13, 0.39))
    sky = t.mix(t.rng(d, 2.5, 1.12), sky, (3.1, 1.87, 0.66))
    # Hazy disk behind the upper fluke.
    sky = t.mix(t.rng(d, 1.105, 1.085), sky, (7.7, 5.75, 3.26))
    p1 = t.rng(t.noise(t.scale(pos, (0.41, 2.1, 1)), 1.17, 7, 0.52, 0.24), 0.54, 0.74)
    sky = t.mix(
        t.mul(0.36, p1),
        sky,
        t.mix(t.rng(d, 8, 1), (0.82, 0.55, 0.54), (2.9, 1.2, 0.53)),
    )
    # Layered painterly clouds. Each layer has its own shadow and silver edge.
    for i in range(4):
        nc = t("CombineXYZ", {0: x, 1: z, 2: 7.6 * i}).outputs[0]
        a = t.noise(t.scale(nc, (0.67, 1.23, 1)), 0.33 + 0.018 * i, 8, 0.57, 0.26)
        b = t.noise(t.scale(nc, (0.91, 1.09, 1)), 0.75, 8, 0.61, 0.12)
        threshold = add(
            add(z, 1.55 + 0.94 * i),
            add(t.mul(sub(a, 0.46), 4.73), t.mul(sub(b, 0.48), 1.86)),
        )
        threshold = sub(threshold, t.mul(0.025, t.mul(x, x)))
        shade = t.mix(t.rng(d, 10, 4), (0.041, 0.119, 0.238), (0.42, 0.23, 0.229))
        col = t.mix(t.rng(b, 0.36, 0.68), shade, (0.07, 0.135, 0.284))
        col = t.mix(
            t.rng(threshold, -1.6, 0),
            col,
            t.mix(t.rng(d, 10, 4), (0.29, 0.49, 0.69), (1.82, 0.86, 0.55)),
        )
        col = t.mix(
            t.rng(threshold, -0.25, 0.06),
            col,
            t.mix(t.rng(d, 10, 4), (0.55, 0.73, 0.89), (2.74, 1.35, 0.79)),
        )
        sky = t.mix(t.rng(threshold, 0.125, -0.21), sky, col)
    if NIGHT:
        sky = t.mix(
            t.rng(d, 5.7, 0.13),
            t.mix(1, sky, (0.038, 0.115, 0.29), "MULTIPLY"),
            (0.12, 0.32, 0.68),
        )
        sky = t.mix(t.rng(d, 2.4, 0.69), sky, (0.35, 0.79, 0.98))
        moon = t.mix(
            t.rng(t.noise(pos, 2.65, 5), 0.34, 0.66),
            (2.8, 4.97, 6.87),
            (0.96, 2.13, 2.66),
        )
        sky = t.mix(t.rng(d, 1.105, 1.085), sky, moon)
        # A single narrow comet with a soft, fading tail on the sky cyclorama.
        u0 = add(x, 7.28)
        v0 = sub(z, 3.54)
        fall = t.m("ABSOLUTE", sub(v0, t.mul(0.361, u0)))
        trail = t.mul(
            t.rng(u0, 0, 1.74, 1, 0),
            t.rng(u0, -0.015, 0.003),
            t.rng(fall, 0, 0.013, 1, 0),
        )
        haze = t.mul(
            t.rng(u0, -0.08, 1.59, 1, 0),
            t.rng(u0, -0.12, 0.02),
            t.rng(fall, 0, 0.063, 1, 0),
        )
        sky = t.mix(t.mul(0.45, haze), sky, (0.31, 0.66, 1.23))
        sky = t.mix(t.mul(0.72, trail), sky, (1.63, 2.61, 3.87))
        sky = t.mix(t.rng(dist(-7.28, 3.54), 0.026, 0.003), sky, (3, 5, 7))
    t.l.new(t("Emission", {0: sky, 1: 1}).outputs[0], o.inputs[0])
    m.cycles.emission_sampling = "NONE"
    a = g.mesh("Sky | dawn", P, [(0, 1, 2, 3)], m, False)
    a.visible_diffuse = False
    a.visible_shadow = False
    a.visible_glossy = False
    for i in range(420 if NIGHT else 105):
        x = random.uniform(-10, 10)
        z = random.uniform(-0.25, 6)
        if (x - 3.38) ** 2 + (z - 2.22) ** 2 > 9.2:
            ball(
                "Star",
                cen + 2.49 * (x * u + z * v) - 0.2 * f,
                random.uniform(0.004, 0.023),
                ice,
                8,
            )


def town():
    R = random.uniform

    def building(x, y, z, r, h, style=0):
        choose = random.choice
        levels_orig = max(1, int(h / 0.24))
        if y < -0.68 and abs(x + 1.86) < 0.32 and style == 0:
            h -= 0.21
        c = choose([wall, wall, belly, brass, teal, deep])
        c2 = choose([roof, teal, teal, blue, brass])
        levels = levels_orig
        if style == 0:
            cube((x, y, z + h / 2), (r * 1.94, r * 1.93, h), c)
            cube((x, y, z + h), (2.16 * r, 2.11 * r, 0.044), brass)
            roof_h = r * R(0.64, 1.9)
            P = np.array(
                [
                    [-r * 1.11, -r * 1.11, 0],
                    [r * 1.11, -r * 1.11, 0],
                    [r * 1.11, r * 1.11, 0],
                    [-r * 1.11, r * 1.11, 0],
                    [0, -r, 0.99 * roof_h],
                    [0, r, 0.99 * roof_h],
                ]
            )
            g.mesh(
                "Roof",
                P + [x, y, z + h],
                [(0, 1, 4), (1, 2, 5), (1, 5, 4), (2, 3, 5), (3, 0, 4), (3, 4, 5)],
                c2,
                False,
            )
            if random.random() < 0.71:
                cube(
                    (x + r * 0.56, y + r * 0.35, z + h + 0.54 * roof_h),
                    (0.062, 0.069, roof_h + 0.09),
                    iron,
                )
            for level in range(levels):
                for ix in [-0.51, 0.51]:
                    if random.random() < 0.74:
                        cube(
                            (x + r * ix, y - r * 0.97, z + h * (level + 0.54) / levels),
                            (r * 0.31, 0.026, min(0.118, 0.43 * h / levels)),
                            choose([lamp, hot, lamp, iron, iron]),
                            "Fenestration",
                        )
                    if random.random() < 0.62:
                        cube(
                            (x - r * 0.97, y + r * ix, z + h * (level + 0.54) / levels),
                            (0.026, r * 0.38, min(0.118, 0.5 * h / levels)),
                            choose([lamp, hot, lamp, iron, iron]),
                            "Fenestration",
                        )
        else:
            gear("Spire", (x, y, z), r, h, c, s=24)
            n = max(7, int(r * 34))
            for lvl in range(levels):
                zz = z + h * lvl / levels
                gear(
                    "Gilt",
                    (x, y, zz),
                    r * 1.083,
                    0.035,
                    gold if lvl == levels - 1 else brass,
                    s=24,
                )
                for a in np.linspace(0, 2 * pi, n, endpoint=False):
                    if random.random() < 0.17:
                        continue
                    cube(
                        (x + r * cos(a), y + r * sin(a), zz + 0.56 * h / levels),
                        (0.022, r * 0.27, 0.6 * h / levels),
                        choose([lamp, lamp, hot, iron, iron]),
                        "Fenestration",
                        math.degrees(a),
                    )
            gear("Gilt", (x, y, z + h), r * 1.16, 0.062, gold)
            if style == 1:
                roof_profile = [
                    (0.001, 0),
                    (1.33, 0, 0.06),
                    (1.36, 0.10, 0.04),
                    (0.87, 0.36, 0.19),
                    (0.41, 1.39, 0.1),
                    (0.06, 2.88),
                ]
            else:
                roof_profile = [
                    (0.001, 0),
                    (1.15, 0, 0.07),
                    (1.11, 0.18, 0.04),
                    (1.02, 0.41, 0.13),
                    (0.84, 0.79, 0.13),
                    (0.58, 1.1, 0.12),
                    (0.30, 1.3, 0.13),
                    (0.04, 1.52),
                ]
            g.put(
                g.lathe(
                    "Roof", [tuple(r * i for i in p) for p in roof_profile], c2, 32
                ),
                (x, y, z + h + 0.06),
            )
            if style != 1:
                for a in np.arange(0, pi * 2, pi / 6):
                    line(
                        [
                            (
                                x + r * ra * cos(a),
                                y + r * ra * sin(a),
                                z + h + 0.061 + r * zz,
                            )
                            for ra, zz, *_ in roof_profile[1:]
                        ],
                        0.011,
                        gold,
                    )
            top = z + h + 0.06 + r * roof_profile[-1][1]
            line([(x, y, top - 0.17), (x, y, top + 0.26)], 0.014, gold)
            ball("Sunstone", (x, y, top + 0.19), 0.045, hot, 10)
            if random.random() < 0.28 and r < 0.25 and x < -2.81:
                flag(x, y, top + 0.17, 0.33)

    def flag(x, y, z, size):
        P = []
        for k in (0, 0.45, 1):
            P.append(
                [
                    [
                        x + t * size * 1.7,
                        y + 0.13 * size * sin(8 * t),
                        z + size * (-0.48 * k * (1 - t) - 0.12 * t + 0.14 * sin(6 * t)),
                    ]
                    for t in np.linspace(0, 0.99, 18)
                ]
            )
        strip("Pennant", np.array(P), roof)

    # The inhabited decks follow the keel instead of floating over it.
    for i in range(3):
        z = 1.02 + 0.19 * i
        r = 3.74 - 0.51 * i
        ry = 1.25 - 0.21 * i
        for offset, m in [(0, iron), (0.075, brass), (0.108, blue), (0.185, gold)]:
            o = gear(
                "Gantry",
                (-1.95, 0, z + offset),
                1,
                0.084 if offset in (0, 0.108) else 0.026,
                m,
                s=80,
            )
            o.scale = (r, ry, 1)
        for a in np.arange(0, 2 * pi, 0.058):
            cube(
                (-1.95 + r * cos(a), ry * sin(a), z + 0.136),
                (0.060, 0.042, 0.047),
                lamp,
                "Fenestration",
                math.degrees(a),
            )
    for j in [0, 1, -1, 2, -2]:
        x = -5.08 + 0.37 * abs(j)
        while x < 1.50 - 0.48 * abs(j):
            r = R(0.132, 0.237)
            y = j * 0.396 + R(-0.046, 0.046)
            z = 1.49 - abs(j) * 0.16
            h = (
                R(0.38, 0.92)
                + (2 - abs(j)) * 0.23
                + R(0.16, 0.55) * (1 - abs(x + 2) / 3.5)
                + 0.31 * (1 - abs(x + 1.78) / 2.18)
            )
            if abs(j) < 2 and abs(x + 1.73) < 0.62:
                x += 2 * r
                continue
            # Reserve sites for the eight civic buildings without disturbing the seed stream.
            clear_plot = any(
                math.hypot(x - xx, y - yy) < rad + 0.6 * r
                for xx, yy, rad in [
                    (-0.99, -0.76, 0.19),
                    (-2.56, -0.76, 0.19),
                    (-4.63, -0.02, 0.2),
                    (-3.15, -0.21, 0.253),
                    (-0.59, 0.18, 0.248),
                    (0.56, 0.12, 0.205),
                ]
            )
            start = len(bpy.context.scene.collection.objects)
            building(x, y, z, r, h, random.choices([0, 1, 2], [0.79, 0.14, 0.07])[0])
            if clear_plot:
                for part in list(bpy.context.scene.collection.objects)[start:]:
                    bpy.data.objects.remove(part, do_unlink=True)
            x += 2 * r + 0.045
    for x, y, base, r, h, style in [
        (-1.75, -0.05, 1.5, 0.58, 1.76, 2),
        (-1.75, -0.05, 3.94, 0.253, 0.78, 1),
        (-3.15, -0.21, 1.52, 0.294, 1.88, 1),
        (-0.59, 0.18, 1.52, 0.307, 1.91, 2),
        (0.56, 0.12, 1.53, 0.207, 1.13, 1),
        (-4.63, -0.02, 1.34, 0.213, 1.01, 2),
        (-2.56, -0.76, 1.21, 0.191, 1.55, 2),
        (-0.99, -0.76, 1.21, 0.192, 1.40, 1),
    ]:
        building(x, y, base, r, h, style)
    # Edge arcade along the eaves of the lowest deck.
    awnings = [
        o
        for o in bpy.context.scene.objects
        if o.name.startswith("Stone")
        and o.dimensions.x > 0.21
        and o.dimensions.z > 0.22
        and o.location.y < -0.65
    ]
    for i, b in enumerate(awnings):
        x, y, z = b.location
        dx, dy, dz = b.dimensions
        y -= dy / 2
        cube((x, y, z + dz / 2 - 0.027), (dx * 1.07, 0.085, 0.034), brass)
        if i % 3 == 0:
            cube((x, y - 0.04, z - dz * 0.28), (dx * 1.11, 0.164, 0.031), brass)
            cube((x, y - 0.11, z - dz * 0.28 + 0.092), (dx * 1.11, 0.02, 0.017), gold)
            for xx in np.linspace(-dx / 2, dx / 2, 6):
                line(
                    [
                        (x + xx, y - 0.11, z - dz * 0.28),
                        (x + xx, y - 0.11, z - dz * 0.28 + 0.09),
                    ],
                    0.009,
                    iron,
                )
    # Gilded central observatory dial.
    for r, h, m in [(0.305, 0.13, iron), (0.273, 0.16, brass), (0.23, 0.185, lamp)]:
        gear("Observatory", (-1.74, -0.54, 3.002), r, h, m, (0, -1, 0))
    for a in np.arange(0, 2 * pi, pi / 6):
        line(
            [(-1.74 + r * cos(a), -0.73, 3.002 + r * sin(a)) for r in [0.182, 0.22]],
            0.011,
            iron,
        )
    for a, reach in [
        (pi / 2 - pi * MINUTE / 30, 0.165),
        (pi / 2 - pi * (HOUR + MINUTE / 60) / 6, 0.123),
    ]:
        line(
            [(-1.74 + r * cos(a), -0.748, 3.002 + r * sin(a)) for r in [-0.025, reach]],
            0.019,
            iron,
        )
    ball("Dial hub", (-1.74, -0.76, 3.002), 0.029, iron)
    enrich_town()
    # A little silk weather vane above the bell tower.
    flag(-1.75, -0.05, 5.53, 0.45)
    # Suspension wires run from the outlying towers to the observatory.
    anchors = [
        (-5.63, 0, 2.01),
        (-3.15, -0.21, 4.29),
        (-1.75, 0, 5.28),
        (-0.59, 0.20, 3.96),
        (2.04, 0, 2.2),
    ]
    for i in [0, -1]:
        x, y, z = anchors[i]
        line([(x, y, z - 1.61), (x, y, z + 0.14)], 0.025, gold)
        ball("Beacon", (x, y, z + 0.17), 0.065, hot)
        flag(x, y, z + 0.08, 0.48)
    for p, q in itertools.pairwise(anchors):
        for amp in [0.42, 0.68]:
            V = [
                np.array(p) * (1 - t) + np.array(q) * t - [0, 0, amp * 4 * t * (1 - t)]
                for t in np.linspace(0, 1, 40)
            ]
            line(V, 0.0095, iron, "Line")
            if amp > 0.63:
                for pt in V[::4]:
                    ball("Fair lights", pt, 0.029, lamp, 9)


def flotilla():
    def balloon(center, s):
        def at(p):
            return np.array(center) + np.array(p) * s

        def surf(z, a):
            r = (
                math.sqrt(max(0, 1 - z * z))
                * 0.71
                * (1 + 0.32 * z)
                * (1 - 0.033 * math.cos(a * 16))
            )
            return at([r * math.cos(a), r * math.sin(a), z])

        cloth = []
        for n, c in [
            ("Tyrian silk", (0.39, 0.027, 0.012)),
            ("Oatmeal silk", (0.66, 0.32, 0.098)),
        ]:
            m, t, o = mat.new(n)
            p = t.pos()
            z = t.xyz(p)[2]
            l = t.rng(
                z,
                center[2] - 0.96 * s,
                center[2] + 0.51 * s,
                1.63 if NIGHT else 0.37,
                0.025,
            )
            c = t.mix(
                t.rng(t.noise(p, 99, 3), 0.28, 0.72), tuple(0.74 * i for i in c), c
            )
            mat.fin(
                t,
                o,
                c,
                t.rng(t.noise(p, 17, 4), 0.29, 0.72, 0.28, 0.47),
                t.bump(t.noise(p, 230, 3), 0.25, 0.0012),
                Emission_Color=c,
                Emission_Strength=l,
            )
            m.cycles.emission_sampling = "NONE"
            cloth.append(m)
        levels = np.linspace(-0.953, 0.9999, 36)
        for i in range(16):
            angles = np.linspace(pi * i / 8, pi * (i + 1) / 8, 11)
            strip(
                "Silk",
                np.array([[surf(z, a) for a in angles] for z in levels]),
                cloth[(i // 2) % 2],
            )
            if i % 2 == 0:
                line([surf(z, angles[0]) for z in levels], 0.011 * s, gold)
                line(
                    [
                        surf(-0.8, angles[0]),
                        at([0.12 * cos(angles[0]), 0.12 * sin(angles[0]), -1.43]),
                    ],
                    0.013 * s,
                    brass,
                )
        for z in [-0.68, 0.28, 0.79]:
            line([surf(z, a) for a in np.linspace(0, 2 * pi, 96)], 0.018 * s, gold)
        ball("Hot air", at([0, 0, -0.97]), s * 0.133, hot, 12)
        gear("Gondola", at([0, 0, -1.57]), s * 0.166, s * 0.21, brass)
        gear("Gondola", at([0, 0, -1.41]), s * 0.185, s * 0.062, gold)

    # Place two lantern balloons on the far side of the ship, against the open sky.
    balloon((-6.48, 4.36, 3.86), 0.59)
    balloon((-5.69, 5.67, 2.91), 0.332)
    for x, z, s in [
        (4.12, 4.02, 0.99),
        (3.45, 4.31, 0.7),
        (4.78, 3.51, 0.5),
        (-5.76, 2.04, 0.53),
        (-7.01, 2.6, 0.7),
        (4.41, 4.54, 0.56),
    ]:
        yy = 4.2
        if x > 0:
            z += 0.48
            x -= 0.88
        for d in (-1, 1):
            line(
                np.array([x, yy, z])
                + np.array(
                    [
                        [0, 0, 0],
                        [0.1 * d, 0.041, 0.091],
                        [0.22 * d, 0.061, 0.104],
                        [0.32 * d, 0.087, 0.083],
                    ]
                )
                * s,
                np.array([0.02, 0.024, 0.018, 0.003]) * s,
                iron,
            )


def cradle():
    # A steel truss keeps the outside row of the town connected to the keel.
    for sign in [-1, 1]:
        for x0, x1, z, y in [
            (-4.74, 1.27, 1.21, 0.967),
            (-4.94, 1.51, 1.354, 0.62),
            (-5.18, 1.62, 1.465, 0.28),
        ]:
            y = sign * y
            cube(
                ((x0 + x1) * 0.5, y, z - 0.043), (x1 - x0, 0.499, 0.108), blue, "Gantry"
            )
            cube(
                ((x0 + x1) * 0.5, y + sign * 0.229, z - 0.021),
                (x1 - x0, 0.061, 0.054),
                brass,
                "Gantry",
            )
            cube(
                ((x0 + x1) * 0.5, y, z - 0.231), (x1 - x0, 0.18, 0.063), iron, "Gantry"
            )
            for xx in np.arange(x0, x1 - 0.17, 0.195):
                line(
                    [
                        (xx, y, z - 0.055),
                        (xx + 0.088, y, z - 0.226),
                        (xx + 0.178, y, z - 0.055),
                    ],
                    0.019,
                    brass,
                )
                if xx > 0.4 or xx < -4.3:
                    line(
                        [(xx, y, z - 0.207), (xx - 0.072, y * 0.41, z - 0.62)],
                        0.04,
                        deep,
                    )
            for xx in np.arange(x0, x1, 0.38):
                line(
                    [(xx, y + sign * 0.23, z), (xx, y + sign * 0.23, z + 0.134)],
                    0.008,
                    gold,
                )
                ball("Lamp", np.array([xx, y + sign * 0.23, z + 0.135]), 0.021, lamp, 9)
            line(
                [(x0, y + sign * 0.23, z + 0.115), (x1, y + sign * 0.23, z + 0.115)],
                0.009,
                brass,
            )


# Geometry shared by the bearings, architectural mouldings and tiny mail room.


class Detail:
    """Batch repeated, sub-pixel details by material, including actual bevels."""

    def __init__(self):
        self.blocks = defaultdict(list)
        self.beads = defaultdict(list)

    def block(self, n, p, d, ma, angle=0):
        self.blocks[n, ma].append((p, d, angle))

    def bead(self, n, p, r, ma):
        self.beads[n, ma].append((p, np.broadcast_to(r, 3)))

    def flush(self):
        unit = (
            np.array(
                [
                    [-1, -1, -1],
                    [1, -1, -1],
                    [1, 1, -1],
                    [-1, 1, -1],
                    [-1, -1, 1],
                    [1, -1, 1],
                    [1, 1, 1],
                    [-1, 1, 1],
                ]
            )
            * 0.5
        )
        quads = np.array(
            [
                [0, 3, 2, 1],
                [4, 5, 6, 7],
                [0, 1, 5, 4],
                [1, 2, 6, 5],
                [2, 3, 7, 6],
                [3, 0, 4, 7],
            ]
        )
        for (n, ma), parts in self.blocks.items():
            P, D, A = map(np.array, zip(*parts))
            V = unit[None] * D[:, None, :]
            C = np.cos(A[:, None])
            S = np.sin(A[:, None])
            V[:, :, 0], V[:, :, 1] = (
                V[:, :, 0] * C - V[:, :, 1] * S,
                V[:, :, 0] * S + V[:, :, 1] * C,
            )
            o = g.mesh(
                n,
                V + P[:, None, :],
                (quads[None] + 8 * np.arange(len(P))[:, None, None]).reshape(-1, 4),
                ma,
                False,
            )
            b = o.modifiers.new("Eased edges", "BEVEL")
            b.segments = 2
            b.width = min(0.003, float(np.min(D)) * 0.22)
            b.harden_normals = True
        a, b = np.meshgrid(
            np.linspace(0, 2 * pi, 8, endpoint=False), np.linspace(-pi / 2, pi / 2, 6)
        )
        ball = np.stack(
            [np.cos(a) * np.cos(b), np.sin(a) * np.cos(b), np.sin(b)], -1
        ).reshape(-1, 3)
        F = g.gridf(8, 6, wrap=True)
        for (n, ma), parts in self.beads.items():
            P, D = map(np.array, zip(*parts))
            g.mesh(
                n,
                ball[None] * D[:, None, :] + P[:, None, :],
                (F[None] + len(ball) * np.arange(len(P))[:, None, None]).reshape(-1, 4),
                ma,
            )
        self.__init__()


trim = Detail()


def face_ring(p, r, width, ma, n="Gilt", a0=0, a1=2 * pi, s=64):
    return line(
        [np.array(p) + [r * cos(a), 0, r * sin(a)] for a in np.linspace(a0, a1, s)],
        width,
        ma,
        n,
    )


def bearings():
    p = np.array([-2.42, -1.85, -0.63])
    # Bronze recessed fan housing around the axle.
    face_ring(p + [0, -0.001, 0], 0.379, 0.019, gold)
    face_ring(p + [0, -0.036, 0], 0.302, 0.012, brass)
    face_ring(p + [0, -0.046, 0], 0.224, 0.014, gold)
    face_ring(p + [0, -0.125, 0], 0.126, 0.013, brass)
    for i, a in enumerate(np.linspace(0, 2 * pi, 24, endpoint=False)):
        X = np.array([cos(a), 0, sin(a)])
        if i % 2 == 0:
            trim.bead("Acorn nut", p + 0.355 * X, (0.022, 0.021, 0.022), iron)
            trim.bead("Acorn cap", p + 0.355 * X + [0, -0.013, 0], 0.014, gold)
        line(
            [
                p + [0.22 * cos(a), -0.037, 0.22 * sin(a)],
                p + [0.30 * cos(a + 0.093), -0.037, 0.30 * sin(a + 0.093)],
            ],
            0.012,
            brass,
        )
        if i % 4 == 0:
            face_ring(
                p + [0, -0.037, 0], 0.27, 0.011, lamp, "Gilt", a + 0.073, a + 0.27, 10
            )
    # Articulated collar on the tail shaft.
    tailcell = np.array([5.43, -0.405, 1.61])
    for r, h, m in [
        (0.32, 0.23, iron),
        (0.278, 0.28, brass),
        (0.224, 0.296, blue),
        (0.13, 0.319, gold),
        (0.085, 0.333, iron),
        (0.061, 0.345, lamp),
    ]:
        gear("Fluke hub", tailcell + [0, 0.237, 0], r, h, m, (0, -1, 0))
    for a in np.arange(0, 2 * pi, pi / 6):
        trim.bead(
            "Fluke screw",
            tailcell + [0.185 * cos(a), -0.063, 0.185 * sin(a)],
            0.021,
            gold,
        )
    for s in [-1, 1]:
        for i in range(2):
            a = [5.44, -0.4 + i * 0.107, 1.72]
            b = [5.61 + i * 0.13, -0.44, 1.7 + s * 0.31]
            c = [5.94 + i * 0.184, -0.64 if s == 1 else 0.56, 1.5 + s * 0.71]
            line([a, b, c], 0.032, brass)
            line([b, c], 0.018, iron)
            ball("Rod pivot", b, 0.049, gold, 10)


def panelwork(P, jaw, bands):
    # Bolted seams and drain slots, laid out in hull coordinates.
    for i, (x1, x2) in enumerate(itertools.pairwise(bands)):
        if i < 1:
            continue
        for dx in [0.05, 0.954]:
            x = x1 + dx * (x2 - x1)
            for th in np.arange(-0.42, 0.86, 0.104):
                t = th + jaw(x) * np.cos(th) ** 2
                trim.bead(
                    "Clinker rivets", P(x, t, 0.039), 0.014, brass if th < 0 else gold
                )
        for x in np.linspace(x1 + 0.06, x2 - 0.06, max(2, int((x2 - x1) * 8))):
            for th in [0.055, 0.389]:
                a = th + jaw(x) * np.cos(th) ** 2
                trim.bead("Marine studs", P(x, a, 0.038), 0.012, brass)
        if i in [5, 6, 7, 9, 10]:
            for k in np.arange(0.26, 0.71, 0.093):
                x = x1 + (x2 - x1) * k
                A = P(
                    x + np.linspace(0, 0.033, 7),
                    np.linspace(0.12, 0.29, 7) + jaw(x),
                    0.033,
                )
                line(A, 0.021, iron)
                line(A + [0.015, -0.018, 0.001], 0.009, brass)
        if i in (9, 10, 11, 12, 13, 14):
            xx = np.linspace(x1, x2, 28)
            for a in [0.075, 0.246, -0.59]:
                line(P(xx, a, 0.055), 0.017, brass)
                for pt in P(xx, a, 0.058)[::8]:
                    trim.bead("Clutch", pt, (0.025, 0.028, 0.028), gold)
    # Braid the eye socket.
    eye = P(-4.03, 0.081, 0.007)
    face_ring(eye + [0, -0.093, 0], 0.363, 0.012, brass)
    for a in np.linspace(0, 2 * pi, 42, endpoint=False):
        trim.bead(
            "Eye knurl", eye + [0.259 * cos(a), -0.184, 0.259 * sin(a)], 0.013, gold
        )
    for i, a in enumerate(np.arange(0, 2 * pi, pi / 4)):
        face_ring(eye + [0, -0.18, 0], 0.256, 0.006, iron, "Gilt", a + 0.1, a + 0.6, 10)
    bearings()


def wing_detail(point, tail, s):
    # Copper edging, inspection lights and a tapering diagonal feather pattern.
    for t in np.arange(0.127, 0.889, 0.111):
        for a in np.linspace(0.3, 2.88, 10):
            trim.bead("Fin studs", point(t, a), 0.014, gold)
            if tail:
                trim.bead("Rudder studs", point(t, a + pi), 0.0125, brass)
    for angle in [0.21, pi - 0.21, pi + 0.21, 2 * pi - 0.21]:
        line([point(t, angle) for t in np.linspace(0.011, 0.98, 56)], 0.0135, gold)
    if not tail and s < 0:
        for i, j in enumerate(np.linspace(0.2222, 0.778, 6)):
            # Both braces terminate on a longitudinal rib.
            for a, b in [(0.38, 0.70), (pi - 0.38, 2.48)]:
                line(
                    [
                        point(j + 0.054 * t, a + (b - a) * t)
                        for t in np.linspace(0, 1, 15)
                    ],
                    0.012,
                    brass,
                )
                trim.bead("Fin brace cap", point(j + 0.054, b), 0.019, gold)
            for a in [0.38, pi - 0.38]:
                trim.bead("Fin light seat", point(j, a), 0.034, brass)
                trim.bead("Fin light", point(j, a) + [0, -0.023, 0], 0.018, hot)
    if tail:
        for j in np.linspace(0.22, 0.81, 5):
            for a in (0.41, 2.51):
                trim.bead("Tail marker", point(j, a), 0.015, lamp)
                trim.bead("Tail marker", point(j, -a), 0.015, lamp)


def lettering(s, x, y, z, size, ma, spacing=1.08, depth=0.0016, align="CENTER"):
    o = g.text(s, size, ma, h=depth, align=align)
    o.name = "Sign • " + s
    o.data.space_character = spacing
    o.data.bevel_depth = 0.00052
    o.data.bevel_resolution = 2
    g.put(o, (x, y, z), (90, 0, 0))
    return o


def sidelight(p, energy, color, r):
    li = bpy.data.lights.new("Practical", "POINT")
    li.energy = energy
    li.color = color
    li.shadow_soft_size = r
    ob = bpy.data.objects.new("Practical", li)
    g.link(ob)
    ob.location = p
    return ob


def post_office():
    red = enamel("Postbox red", (0.63, 0.027, 0.008), 0.34, 0.316)
    pine = enamel("Painted pine", (0.016, 0.142, 0.103), 0.22, 0.31)
    coal = enamel("Charcoal porcelain", (0.009, 0.012, 0.019), 0.12, 0.41)
    card = enamel("Manila", (0.63, 0.32, 0.113), 0.04, 0.59)
    cherry = enamel("Walnut", (0.19, 0.046, 0.014), 0.29, 0.43)
    pearl = enamel("Ivory linen", (0.96, 0.79, 0.49), 0.03, 0.58)
    ivory = glow("Champagne lettering", (1, 0.71, 0.34), 2.16)
    optic = glow("Lamplight", (1, 0.63, 0.19), 3.2)
    leaf = enamel("Trailing ivy", (0.013, 0.156, 0.053), 0.02, 0.47)
    sage = enamel("Lime", (0.126, 0.368, 0.035), 0.01, 0.55)
    sea = enamel("Kelp", (0.009, 0.056, 0.058), 0.31, 0.32)
    dull = enamel("Satin green", (0.018, 0.099, 0.077), 0.21, 0.55)
    # Soft mottling behind the mullions, like patterned privacy glass.
    glass, t, o = mat.new("Misted amber panes")
    co = t.pos()
    c = t.mix(
        t.rng(t.noise(co, 13.5, 4), 0.28, 0.68),
        (0.97, 0.275, 0.029),
        (1.0, 0.635, 0.237),
    )
    f = t.mix(t.rng(t.noise(co, 133.0, 3), 0.23, 0.77), c, (1.0, 0.416, 0.053))
    mat.fin(
        t,
        o,
        c,
        t.rng(t.noise(co, 41), 0.32, 0.62, 0.21, 0.36),
        t.bump(t.noise(co, 190, 2), 0.37, 0.0008),
        Emission_Color=f,
        Emission_Strength=2.27 if NIGHT else 1.01,
    )
    glass.cycles.emission_sampling = "NONE"

    def block(p, d, m, n="Shop fitting", b=0.0028):
        return g.put(g.rbox(n, d, m, b, 3), p)

    def at(x, z, w, h, y, depth, m, b=0.0023, n="Panel"):
        return block((x, y, z), (w, depth, h), m, n, b)

    def badge(x, z, w, h, y, depth, m, r=0.012, n="Panel"):
        P = g.outline(
            [
                (-w / 2, -h / 2, r),
                (w / 2, -h / 2, r),
                (w / 2, h / 2, r),
                (-w / 2, h / 2, r),
            ]
        )
        return g.put(
            g.extrude(n, P, depth, m, min(depth * 0.28, 0.002), 3),
            (x, y, z),
            (90, 0, 0),
        )

    def disk(x, z, r, depth, y, m):
        return gear("Gilt", (x, y, z), r, depth, m, (0, -1, 0), 48)

    def cord(nodes, r, m):
        from scipy.interpolate import CubicSpline

        path = CubicSpline(np.linspace(0, 1, len(nodes)), nodes)(np.linspace(0, 1, 44))
        return line(path, r, m)

    # Pier and canopy with individual slats and riveted support beams.
    block((0, -0.098, -0.043), (1.68, 0.735, 0.076), sea, b=0.014)
    for i in range(12):
        block(
            (0, -0.432 + i * 0.061, -0.006),
            (1.666, 0.060, 0.012),
            cherry if i % 3 == 0 else card,
            b=0.0014,
        )
        for x in [-0.79, -0.376, 0.37, 0.79]:
            trim.bead("Deck pins", (x, -0.433 + i * 0.061, 0.0005), 0.0033, iron)
    for x in [-0.703, -0.315, 0.315, 0.703]:
        line([(x, -0.396, -0.070), (x, 0.242, -0.36)], 0.023, brass)
        line(
            [
                (x, -0.34, -0.068),
                (x, -0.34, -0.098),
                (x, -0.31, -0.143),
                (x, -0.258, -0.176),
                (x, 0.118, -0.28),
            ],
            0.013,
            gold,
        )
    at(0, -0.037, 1.681, 0.038, -0.457, 0.022, brass)
    for x in np.linspace(-0.803, 0.803, 17):
        trim.bead("Deck bolts", (x, -0.471, -0.037), 0.007, iron)
    block((0, 0.117, 0.31), (1.49, 0.238, 0.62), sea, b=0.008)
    for i in range(16):
        at(
            0,
            0.019 + 0.038 * i,
            1.46,
            0.037,
            -0.005,
            0.012,
            blue if i % 2 else deep,
            0.0014,
        )
    for z, m in [
        (0.024, brass),
        (0.052, pine),
        (0.528, gold),
        (0.56, iron),
        (0.604, gold),
    ]:
        at(0, z, 1.50, 0.016, -0.017, 0.032, m)
    for x in [-0.716, -0.222, 0.222, 0.716]:
        at(x, 0.281, 0.063, 0.548, -0.031, 0.052, pine, 0.0044)
        at(x, 0.289, 0.025, 0.399, -0.059, 0.01, sea)
        for z, w, h, m in [
            (0.066, 0.085, 0.13, sea),
            (0.139, 0.087, 0.014, gold),
            (0.154, 0.064, 0.015, brass),
            (0.49, 0.084, 0.014, brass),
            (0.506, 0.089, 0.012, gold),
            (0.526, 0.1, 0.018, sea),
        ]:
            at(x, z, w, h, -0.049, 0.062, m)
    # Glowing lower panes, physical brass glazing bars and a fanlight.
    for x in [-0.465, 0.465]:
        for y, w, h, m in [
            (-0.021, 0.417, 0.403, cherry),
            (-0.036, 0.399, 0.392, brass),
            (-0.044, 0.377, 0.373, sea),
            (-0.054, 0.345, 0.33, glass),
        ]:
            at(x, 0.299, w, h, y, 0.015, m)
        for dx in [-0.165, -0.083, 0, 0.083, 0.165]:
            at(x + dx, 0.300, 0.008, 0.338, -0.065, 0.012, sea)
        for h in [0.234, 0.373, 0.443]:
            at(x, h, 0.34, 0.009, -0.066, 0.012, sea)
        for dx in [-0.125, -0.041, 0.041, 0.125]:
            at(x + dx, 0.405, 0.045, 0.04, -0.063, 0.004, brass).rotation_euler[1] = (
                pi / 4
            )
            at(x + dx, 0.405, 0.034, 0.031, -0.066, 0.006, optic).rotation_euler[1] = (
                pi / 4
            )
        for z, m in [(0.112, brass), (0.126, pine), (0.471, pine), (0.49, cherry)]:
            at(x, z, 0.433, 0.017, -0.061, 0.078, m)
    for y, w, h, m in [
        (-0.023, 0.365, 0.512, iron),
        (-0.036, 0.344, 0.504, brass),
        (-0.044, 0.318, 0.502, pine),
    ]:
        at(0, 0.259, w, h, y, 0.014, m)
    for dx in [-0.066, 0.066]:
        for w, h, y, m in [
            (0.117, 0.154, -0.054, brass),
            (0.107, 0.145, -0.058, sea),
            (0.087, 0.122, -0.06, pine),
        ]:
            at(dx, 0.115, w, h, y, 0.008, m)
    badge(0, 0.367, 0.263, 0.260, -0.054, 0.009, brass, 0.056)
    badge(0, 0.367, 0.243, 0.241, -0.063, 0.009, sea, 0.047)
    badge(0, 0.367, 0.220, 0.219, -0.073, 0.005, glass, 0.04)
    for x in [-0.036, 0.036]:
        at(x, 0.367, 0.008, 0.223, -0.083, 0.011, sea)
    for z in [0.307, 0.414]:
        at(0, z, 0.218, 0.008, -0.083, 0.011, sea)
    badge(0, 0.221, 0.124, 0.027, -0.059, 0.012, gold)
    at(0, 0.221, 0.094, 0.009, -0.072, 0.006, iron)
    disk(0.128, 0.262, 0.018, 0.013, -0.064, gold)
    ball("Knob", (0.128, -0.09, 0.262), 0.015, gold, 20)
    for i in [0, 1]:
        block(
            (0, -0.124 + i * 0.029, 0.009 + i * 0.017),
            (0.378, 0.177 - i * 0.048, 0.017),
            cherry,
        )
        at(0, 0.012 + i * 0.016, 0.36, 0.005, -0.213 + i * 0.053, 0.004, brass)
    line(
        [(-0.068, -0.091, 0.355), (0, -0.091, 0.405), (0.068, -0.091, 0.355)],
        0.0025,
        brass,
    )
    badge(0, 0.334, 0.153, 0.057, -0.091, 0.008, iron, 0.005)
    lettering("OPEN", 0, -0.102, 0.334, 0.037, ivory, 1.12)
    # Scalloped metal roof with joined individual sheets.
    block((0, 0.033, 0.658), (1.62, 0.529, 0.043), cherry)
    block((0, -0.21, 0.674), (1.63, 0.044, 0.044), gold)
    for i in range(29):
        x = -0.77 + i * 0.055
        o = block(
            (x, 0.018, 0.734), (0.054, 0.55, 0.029), [pine, sea, dull][i % 3], b=0.004
        )
        o.rotation_euler[0] = 0.176
        line([(x - 0.025, -0.247, 0.704), (x - 0.025, 0.29, 0.799)], 0.0042, brass)
        face_ring((x, -0.220, 0.658), 0.026, 0.0045, brass, "Gilt", pi, pi * 2, 12)
    # Silk screen lettering stands proud of the enamel.
    for w, h, y, m in [
        (0.863, 0.14, -0.112, brass),
        (0.843, 0.126, -0.127, gold),
        (0.832, 0.116, -0.142, sea),
    ]:
        badge(0, 0.579, w, h, y, 0.016, m, 0.025)
    lettering("NIGHT  POST", 0.061, -0.165, 0.578, 0.084, ivory, 1.166)
    for x in [-0.39, 0.39]:
        for z in [0.549, 0.609]:
            disk(x, z, 0.005, 0.011, -0.157, gold)

    def letter(x, y, z, size):
        w = size
        h = 0.653 * size
        badge(x, z, w, h, y, 0.004, pearl, 0.005)
        for a in (-1, 1):
            line(
                [
                    (x + a * w * 0.49, y - 0.005, z + h * 0.46),
                    (x, y - 0.005, z - h * 0.084),
                ],
                0.0018,
                brass,
            )
            line(
                [
                    (x + a * w * 0.5, y - 0.005, z - h * 0.49),
                    (x + 0.121 * w * a, y - 0.005, z - h * 0.01),
                ],
                0.0014,
                brass,
            )
        disk(x, z - h * 0.07, 0.062 * size, 0.004, y - 0.005, red)

    letter(-0.309, -0.163, 0.579, 0.107)
    for x in [-0.667, 0.684]:
        cord(
            [
                (x, -0.044, 0.536),
                (x, -0.051, 0.61),
                (x, -0.158, 0.615),
                (x, -0.16, 0.553),
            ],
            0.008,
            brass,
        )
        gear("Gilt", (x, -0.16, 0.529), 0.027, 0.027, brass)
        g.put(
            g.lathe(
                "Lamp hood",
                [
                    (0.0001, 0),
                    (0.063, 0, 0.005),
                    (0.064, 0.009),
                    (0.03, 0.041),
                    (0.001, 0.049),
                ],
                sea,
                36,
            ),
            (x, -0.16, 0.503),
        )
        gear("Lamp glass", (x, -0.16, 0.409), 0.034, 0.103, optic)
        for a in np.arange(0, 2 * pi, pi / 3):
            line(
                [
                    (x + 0.033 * cos(a), -0.16 + 0.033 * sin(a), 0.41),
                    (x + 0.039 * cos(a), -0.16 + 0.039 * sin(a), 0.515),
                ],
                0.0035,
                brass,
            )
        gear("Gilt", (x, -0.16, 0.409), 0.039, 0.009, brass)
        ball("Drop", (x, -0.16, 0.398), 0.013, gold, 16)
        sidelight(
            (x, -0.212, 0.454), 0.106 if NIGHT else 0.035, (1, 0.423, 0.107), 0.042
        )
    # Parcel collection point with enamel slot and one sealed envelope.
    x = 0.471
    y = -0.256
    for z, r, h, m in [
        (0.001, 0.113, 0.027, iron),
        (0.024, 0.103, 0.026, gold),
        (0.048, 0.094, 0.373, red),
        (0.369, 0.103, 0.013, gold),
        (0.391, 0.113, 0.017, iron),
        (0.406, 0.125, 0.017, red),
    ]:
        gear("Mailbox" if z == 0.048 else "Gilt", (x, y, z), r, h, m, s=56)
    g.put(
        g.lathe(
            "Cap",
            [
                (0.001, 0),
                (0.12, 0, 0.008),
                (0.105, 0.021, 0.009),
                (0.058, 0.044, 0.016),
                (0.001, 0.05),
            ],
            red,
            48,
        ),
        (x, y, 0.423),
    )
    ball("Finial", (x, y, 0.477), 0.016, gold, 18)
    for z, r in [
        (0.064, 0.094),
        (0.079, 0.094),
        (0.349, 0.094),
        (0.393, 0.107),
        (0.421, 0.123),
    ]:
        hoop((x, y, z), r, 0.004, gold)
    for y1, w, h, m in [
        (-0.357, 0.161, 0.068, brass),
        (-0.365, 0.144, 0.053, iron),
        (-0.376, 0.142, 0.031, dark),
    ]:
        badge(x, 0.298, w, h, y1, 0.013, m, 0.008)
    badge(x, 0.33, 0.163, 0.013, -0.36, 0.047, gold)
    letter(x, -0.398, 0.260, 0.098)
    lettering("POST", x, -0.373, 0.188, 0.043, ivory)
    for dx in np.linspace(-0.064, 0.064, 9):
        line(
            [
                (x + dx, y - (0.094**2 - dx**2) ** 0.5, 0.085),
                (x + dx, y - (0.094**2 - dx**2) ** 0.5, 0.145),
            ],
            0.0034,
            cherry,
        )

    def parcel(x, y, z, w, d, h, colour):
        block((x, y, z + h * 0.5), (w, d, h), colour, b=0.005)
        block((x, y, z + h - 0.009), (w + 0.004, d + 0.003, 0.021), colour, b=0.004)
        block((x, y, z + h * 0.5), (0.009, d + 0.005, h + 0.005), pearl)
        block((x, y, z + h * 0.5), (w + 0.005, 0.01, h + 0.005), pearl)
        badge(
            x + 0.226 * w,
            z + h * 0.55,
            w * 0.24,
            h * 0.31,
            y - d * 0.5 - 0.001,
            0.005,
            pearl,
            0.001,
        )
        disk(x + 0.316 * w, z + h * 0.57, w * 0.035, 0.004, y - d * 0.5 - 0.007, red)
        for i in [0, 1, 2]:
            at(
                x + 0.211 * w,
                z + h * (0.47 + 0.065 * i),
                w * (0.108 + 0.021 * (i % 2)),
                0.0015,
                y - d * 0.5 - 0.007,
                0.001,
                iron,
            )

    parcel(-0.563, -0.265, 0.0, 0.246, 0.226, 0.122, card)
    parcel(-0.524, -0.251, 0.124, 0.203, 0.18, 0.101, pine)
    parcel(-0.556, -0.241, 0.227, 0.17, 0.148, 0.083, card)
    parcel(-0.327, -0.21, 0.0, 0.165, 0.16, 0.106, cherry)
    parcel(-0.323, -0.218, 0.108, 0.17, 0.14, 0.055, card)
    parcel(0.246, -0.258, 0.0, 0.223, 0.190, 0.115, card)
    # Little porcelain night clerk. Stacked shapes, gilded eyes, striped scarf.
    p = np.array([0.258, -0.276, 0.116])

    def animal(n, x, y, z, r, m):
        return ball(n, p + [x, y, z], np.array(r), m, 40)

    animal("Familiar", 0, 0, 0.073, [0.066, 0.057, 0.084], coal)
    animal("Head", 0.018, -0.012, 0.163, [0.076, 0.057, 0.065], coal)
    for side in [-1, 1]:
        dx = 0.044 * side
        animal("Paw", dx, -0.041, 0.013, [0.024, 0.028, 0.014], coal)
        shape = np.array(
            [
                [dx * 0.37, -0.055, 0.196],
                [dx * 1.61, -0.038, 0.191],
                [dx * 1.52, -0.028, 0.268],
                [dx, 0.015, 0.192],
            ]
        )
        ear = g.mesh(
            "Ear",
            shape + p + [0.018, 0, 0],
            [(0, 1, 2), (2, 1, 3), (2, 3, 0), (3, 1, 0)],
            coal,
            False,
        )
        bevel = ear.modifiers.new("Porcelain rounding", "BEVEL")
        bevel.width = 0.003
        bevel.segments = 3
        g.mesh(
            "Pinna",
            (shape[:3] - shape[:3].mean(0)) * 0.53
            + shape[:3].mean(0)
            + p
            + [0.018, -0.003, 0],
            [(0, 1, 2)],
            brass,
            False,
        )
        xx = 0.03 * side + 0.023
        ye = -0.012 - 0.057 * math.sqrt(
            1 - ((xx - 0.018) / 0.076) ** 2 - (0.005 / 0.065) ** 2
        )
        animal("Iris", xx, ye, 0.168, [0.013, 0.007, 0.014], optic)
        animal("Pupil", xx + 0.003, ye - 0.006, 0.17, [0.005, 0.004, 0.009], iron)
        animal("Glint", xx + 0.001, ye - 0.009, 0.175, 0.0026, ice)
        for t in [-1, 0, 1]:
            line(
                [
                    p + [0.026 + side * 0.017, -0.066, 0.148 + t * 0.003],
                    p + [0.031 + side * 0.086, -0.072, 0.146 + t * 0.017],
                ],
                0.0011,
                brass,
            )
    animal("Nose", 0.026, -0.069, 0.149, [0.005, 0.003, 0.004], red)
    cord(
        [
            p + [0, 0.024, 0.049],
            p + [-0.082, -0.024, 0.04],
            p + [-0.106, -0.066, 0.026],
            p + [-0.114, -0.113, 0.008],
            p + [-0.113, -0.124, -0.028],
            p + [-0.142, -0.121, -0.051],
            p + [-0.164, -0.111, -0.04],
        ],
        0.0135,
        coal,
    )
    for zz in [0.113, 0.128]:
        hoop(p + [0.007, -0.004, zz], 0.052, 0.011, red)
    animal("Bell", 0.016, -0.069, 0.103, 0.013, gold)
    animal("Tinkle", 0.016, -0.081, 0.101, 0.0038, iron)
    for z in [0.117, 0.123]:
        hoop(p + [0.007, -0.004, z], 0.061, 0.002, brass)
    cord(
        [
            p + [-0.021, -0.053, 0.118],
            p + [-0.055, -0.064, 0.094],
            p + [-0.072, -0.068, 0.059],
        ],
        0.011,
        red,
    )
    # Carts and hanging vines frame the gilded windows.
    rng = random.Random(412)
    for x, y, z, r in [
        (-0.697, -0.184, 0.155, 0.048),
        (-0.737, -0.242, 0.0, 0.045),
        (0.714, -0.195, 0.0, 0.065),
        (0.728, -0.307, 0.0, 0.041),
        (-0.727, -0.158, 0.31, 0.041),
    ]:
        gear("Planter", (x, y, z), r, r * 1.12, cherry)
        hoop((x, y, z + r * 1.07), r, 0.005, gold)
        if z > 0.14:
            line([(x, -0.05, z), (x, y, z)], 0.009, brass)
            line([(x, -0.048, z - 0.074), (x, y, z)], 0.008, brass)
            hoop((x, y, z + 0.013), r + 0.002, 0.006, gold)
        for i in range(21):
            a = i * 2.4
            p0 = np.array([x, y, z]) + [0.42 * r * cos(a), 0.42 * r * sin(a), r]
            p1 = p0 + [1.36 * r * cos(a), 1.36 * r * sin(a), r * rng.uniform(0.9, 2.6)]
            line([p0, p1], 0.00165, leaf, seg=6)
            for l in [0.31, 0.6, 0.81]:
                trim.bead(
                    "Leaves",
                    p0 + (p1 - p0) * l,
                    (0.011, 0.011, 0.018),
                    rng.choice([leaf, sage]),
                )
            if i % 3 == 1:
                trim.bead("Poppies", p1, 0.012, red if i % 2 else gold)
                trim.bead("Poppy centre", p1 + [0, -0.009, 0], 0.004, pearl)
    # Low evening rake to pick out letters, whiskers and wrapping string.
    rig.area(
        (-0.12, -0.93, 0.69),
        (0, 0, 0.34),
        (0.93, 0.25),
        1.3 if NIGHT else 0.6,
        (1, 0.663, 0.341),
    )
    rig.area(
        (0.34, -0.05, 0.51), (0.25, -0.29, 0.241), (0.163, 0.065), 0.16, (1, 0.43, 0.19)
    )
    trim.flush()
    for o in list(bpy.context.scene.collection.objects):
        o.location += Vector((-1.74, -1.255, 1.234))


def enrich_town():
    rng = random.Random(1044)
    ivy = enamel("Hedgerow", (0.042, 0.168, 0.068), 0.12, 0.46)
    warm = enamel("Dark fir", (0.073, 0.026, 0.016), 0.41, 0.37)
    ink = enamel("Fascia", (0.024, 0.066, 0.055), 0.24, 0.33)
    # Add glazing bars and slatted shutters to the inhabited façades.
    for ob in list(bpy.context.scene.collection.objects):
        x, y, z = ob.location
        if ob.name.startswith("Fenestration") and y < 0.15 and z > 1.42:
            dx, dy, dz = ob.dimensions
            ang = ob.rotation_euler.z
            if dx > dy:
                ang -= pi / 2
                dx, dy = dy, dx
            if dy < 0.026 or dz < 0.055:
                continue
            if z < 2.1 and -2.53 < x < -0.922:
                continue
            n = np.array([cos(ang), sin(ang), 0])
            v = np.array([-sin(ang), cos(ang), 0])
            p = np.array([x, y, z])
            trim.block(
                "Window • casing",
                p - n * 0.005,
                (dx + 0.004, dy + 0.026, dz + 0.023),
                warm,
                ang,
            )
            o = p + n * (dx * 0.5 + 0.002)
            trim.block(
                "Window • transom",
                o + [0, 0, dz * 0.135],
                (0.006, dy, 0.0064),
                ink,
                ang,
            )
            if dy > 0.052:
                trim.block("Window • mullion", o, (0.006, 0.006, dz), ink, ang)
            trim.block(
                "Window • sill",
                o - [0, 0, dz * 0.55],
                (0.038, dy + 0.029, 0.012),
                brass,
                ang,
            )
            if rng.random() < 0.21 and dy < 0.09:
                trim.block(
                    "Window • flowers",
                    o + 0.021 * n - [0, 0, dz * 0.50],
                    (0.029, dy + 0.021, 0.022),
                    warm,
                    ang,
                )
                for j in range(5):
                    t = o + 0.021 * n + v * dy * (j - 2) / 5 - [0, 0, dz * 0.43]
                    trim.bead(
                        "Geranium", t, [0.018, 0.014, rng.uniform(0.012, 0.026)], ivy
                    )
                    trim.bead(
                        "Blooms",
                        t + [0, 0, 0.018],
                        rng.uniform(0.006, 0.012),
                        roof if j % 2 else gold,
                    )
        if ob.name.startswith("Stone") and y < -0.12:
            dx, dy, dz = ob.dimensions
            if dx > 0.207 and dz > 0.232 and dy > 0.18:
                behind = y - dy * 0.5
                if behind < -0.47:
                    for s in [-1, 1]:
                        trim.block(
                            "Town • timber",
                            (x + dx * 0.451 * s, behind - 0.004, z),
                            (0.018, 0.022, dz),
                            ink,
                        )
                    for h in [-0.46, 0.431, 0.462]:
                        trim.block(
                            "Town • trim",
                            (x, y, z + dz * h),
                            (dx + 0.041, dy + 0.034, 0.019 if h != 0.462 else 0.009),
                            brass if h != 0.431 else warm,
                        )
                    if z + dz * 0.5 > 1.93:
                        # A slender recessed brass oculus in each gable.
                        center = (x, behind - 0.026, z + 0.5 * dz + 0.073)
                        gear("Porthole", center, 0.030, 0.008, warm, (0, -1, 0), 16)
                        gear(
                            "Porthole",
                            np.array(center) + [0, -0.008, 0],
                            0.019,
                            0.006,
                            lamp,
                            (0, -1, 0),
                            16,
                        )
            if dx < 0.075 and dz > 0.1:
                trim.block(
                    "Chimney cap", (x, y, z + dz * 0.5), (0.084, 0.089, 0.021), brass
                )
    # Telescope rings, face and winding mechanism on the master tower.
    p = np.array([-1.74, -0.716, 3.002])
    face_ring(p + [0, 0.015, 0], 0.294, 0.017, gold)
    face_ring(p + [0, -0.004, 0], 0.232, 0.007, iron)
    face_ring(p + [0, -0.010, 0], 0.172, 0.0028, brass)
    for i, t in enumerate(np.linspace(0, 2 * pi, 60, endpoint=False)):
        r = np.array([cos(t), 0, sin(t)])
        if i % 5 != 0:
            line(
                [p + r * dist + [0, -0.015, 0] for dist in (0.209, 0.224)], 0.0029, iron
            )
        else:
            trim.bead("Dial studs", p + r * 0.264, 0.01, gold)
    trim.bead("Axle", p + [0, -0.064, 0], 0.015, gold)
    for r, z in [
        (0.586, 3.22),
        (0.585, 3.17),
        (0.65, 3.358),
        (0.659, 3.386),
        (0.273, 4.62),
        (0.316, 4.76),
    ]:
        hoop((-1.75, -0.05, z), r, 0.008, brass)
    for i, a in enumerate(np.linspace(0, 2 * pi, 47, endpoint=False)):
        p = np.array([-1.75 + 0.665 * cos(a), -0.05 + 0.665 * sin(a), 3.352])
        trim.bead("Cornice • bead", p, 0.014, lamp if i % 3 == 1 else gold)
    # Terrace string lights and hanging pennants.
    for left, right, z1, z2, y in [
        (-4.44, -3.11, 2.62, 2.96, -0.69),
        (-3.12, -2.53, 3.02, 2.97, -0.73),
        (-1.014, 0.015, 2.67, 2.26, -0.90),
        (0.015, 1.19, 2.26, 2.47, -0.92),
    ]:

        def cable(t, left=left, right=right, y=y, z1=z1, z2=z2):
            return np.array(
                [
                    left + (right - left) * t,
                    y - 0.015 * sin(t * pi),
                    z1 * (1 - t) + z2 * t - 0.22 * sin(pi * t),
                ]
            )

        line([cable(t) for t in np.linspace(0, 1, 32)], 0.0067, iron)
        for t in np.arange(0.05, 1, 0.115):
            p = cable(t)
            line([p, p - [0, 0, 0.031]], 0.0057, brass)
            trim.bead("Bulbs", p - [0, 0, 0.037], 0.018, hot)
        for pp in [cable(0), cable(1)]:
            line([[pp[0], pp[1], 1.231], pp + [0, 0, 0.049]], 0.012, brass)
            ball("Beacon", pp + [0, 0, 0.046], 0.032, lamp, 10)
