# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later
"""Orbit. A trefoil of machined, individually framed titanium lamellae."""

import numpy as np
from mathutils import Matrix
from kit import geo as g, mat, rig

CAMS = {
    "hero": dict(
        loc=(0, -3.98, 1.22),
        target=(0, 0, 0.955),
        lens=41,
        fstop=7.1,
        focus=(0, -0.34, 1),
    )
}
DEVELOP = dict(bloom=0.23, vig=0.39, grain=0.009, ev=-0.3)


def build():
    silver = mat.metal(
        "satin titanium", (0.62, 0.7, 0.74), 0.245, brushed=(70, 1800, 1000), dirt=0.15
    )
    gold = mat.metal(
        "anodized copper", (0.94, 0.39, 0.09), 0.19, brushed=(60, 900, 900), dirt=0.13
    )
    black = mat.metal("obsidian", (0.028, 0.035, 0.055), 0.19, dirt=0.25)

    def path(a):
        return np.array(
            [
                0.337 * (np.sin(a) + 2 * np.sin(2 * a)),
                0.348 * np.sin(3 * a),
                1.026 + 0.247 * (np.cos(a) - 2 * np.cos(2 * a)),
            ]
        )

    def unit(x):
        return x / np.linalg.norm(x)

    for i, a in enumerate(np.linspace(0, 2 * np.pi, 292, endpoint=False)):
        p = path(a)
        tangent = unit(path(a + 0.001) - path(a - 0.001))
        normal = unit(np.cross(tangent, [0, 1, 0]))
        b = np.cross(tangent, normal)
        theta = 3 * a + 0.41
        u = normal * np.cos(theta) + b * np.sin(theta)
        v = np.cross(tangent, u)
        rot = Matrix(np.array([u, v, tangent]).T.tolist()).to_euler()
        plate = g.rbox(
            "fin", (0.43, 0.24, 0.018), gold if i % 12 in (0, 1) else silver, 0.007, 4
        )
        plate.rotation_euler = rot
        plate.location = p
    g.tube(
        "core", [path(a) for a in np.linspace(0, 2 * np.pi, 900)], 0.094, black, seg=36
    )
    g.put(g.rbox("reflector", (20, 20, 0.1), black, 0.018), (0, 0, 0.017))
    rig.world(lambda *_: ((0.005, 0.008, 0.021), 0.72))
    for pos, size, power, rgb in [
        ((-2.2, -0.4, 1.8), (0.6, 3), 174, (0.055, 0.68, 1)),
        ((0.5, 1, 2.65), (3, 0.29), 205, (0.52, 0.76, 1)),
        ((1.84, -0.8, 0.99), (0.22, 2.4), 141, (1, 0.245, 0.044)),
        ((-0.64, -1.81, 2.4), (1.4, 0.28), 74, (1, 0.84, 0.68)),
        ((-0.57, 1.63, 0.7), (0.53, 0.27), 99, (0.035, 0.16, 1)),
    ]:
        rig.area(pos, (0, 0, 1), size, power, rgb)
