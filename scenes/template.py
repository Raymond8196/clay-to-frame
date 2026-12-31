# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""Describe the subject and setting in one sentence. 用一句话说明物体和场景。"""

import numpy as np

from kit import mat, rig
from kit.geo import lathe, put, rbox, tube

SIZES = {"mug": (0.082, 0.082, 0.095)}  # Object dimensions in metres / 真实尺寸（米）
CONTACT = {"mug": 0.0}  # Support height / 接触面的高度
MUST_SEE = {
    "hero": ("mug", "handle"),
    "macro": ("mug",),
}
LESSON_TAGS = ("ceramic",)
CAMS = {
    "hero": {
        "loc": (0.22, -0.42, 0.20),
        "target": (0, 0, 0.045),
        "lens": 70,
        "fstop": 5.6,
    },
    "macro": {
        "loc": (0.10, -0.20, 0.13),
        "target": (0.02, -0.03, 0.07),
        "lens": 80,
        "fstop": 8,
    },
}
DEVELOP = {"ev": 0.0}


def build():
    # 1. Vary color, roughness and relief / 颜色、粗糙度、凹凸都要有变化
    m, t, o = mat.new("stoneware")
    co = t.obj()
    z = t.xyz(co)[2]
    glaze = t.tone(
        t.mix(
            t.rng(t.noise(co, 60, 6), 0.35, 0.65),
            (0.10, 0.17, 0.20),
            (0.22, 0.32, 0.34),
        ),
        0.5,
        co,
        220,
    )
    clay = t.tone(t.mix(0.0, (0.34, 0.23, 0.15), (0, 0, 0)), 0.6, co, 400)
    edge = t.rng(
        t.m("ADD", z, t.rng(t.noise(co, 45, 5), 0.3, 0.7, -0.004, 0.004)), 0.016, 0.0168
    )
    c = t.mix(edge, clay, glaze)
    c = t.mix(t.rng(t.noise(co, 900, 2), 0.68, 0.72, 0, 0.7), c, (0.05, 0.03, 0.02))
    mat.fin(
        t,
        o,
        c,
        t.mix(edge, (0.85,) * 3, (0.22,) * 3),
        t.bump(t.noise(co, 150, 5), 0.12, 0.0004),
    )
    # 2. Model separate parts with rounded edges / 零件分开做，每个角都带圆角
    lathe(
        "mug",
        [
            (1e-5, 0.004),
            (0.030, 0.004, 0.002),
            (0.033, 0, 0.0015),
            (0.037, 0, 0.002),
            (0.041, 0.012, 0.010),
            (0.041, 0.090, 0.004),
            (0.0405, 0.095, 0.0018),
            (0.0372, 0.095, 0.0018),
            (0.0368, 0.088, 0.004),
            (0.0365, 0.012, 0.010),
            (1e-5, 0.008),
        ],
        m,
    )
    a = np.linspace(-1.25, 1.25, 40)
    tube(
        "handle",
        np.stack(
            [0.040 + 0.026 * np.cos(a) - 0.008, 0 * a, 0.050 + 0.027 * np.sin(a)], 1
        ),
        0.0052 + 0.0016 * np.abs(np.sin(a)) ** 3,
        m,
        20,
    )
    put(
        rbox(
            "table",
            (1.6, 1.2, 0.03),
            mat.wood("oak", (0.13, 0.07, 0.03), (0.36, 0.22, 0.12)),
            0.002,
        ),
        (0, 0.1, -0.0151),
    )
    # 3. Window light and soft fill / 侧面大窗光加弱补光
    rig.room(s=0.3)
    for i in range(3):
        rig.area(
            (-0.8, 0.25, 0.30 + 0.30 * i), (0, 0, 0.05), (0.5, 0.26), 7, (0.85, 0.93, 1)
        )
    rig.area((0.7, -0.4, 0.4), (0, 0, 0.05), (0.5, 0.5), 0.8, (1, 0.85, 0.7))
