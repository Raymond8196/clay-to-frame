# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later
"""Dahlia after rain. Curled petals with longitudinal veins and refracting droplets."""

from math import pi
import numpy as np
from kit import geo as g, mat, rig

CAMS = {
    "hero": dict(
        loc=(0.022, -0.083, 0.199),
        target=(0.008, -0.007, 0.018),
        focus=(0, -0.014, 0.023),
        lens=90,
        fstop=18,
    )
}
DEVELOP = dict(ev=-0.59, bloom=0.17, vig=0.38, grain=0.012)
BOUNCES = 10


def build():
    rng = np.random.default_rng(313)
    tissue, t, o = mat.new("anthocyanin")
    u, v = t.attr("edge"), t.attr("length")
    co = t(
        "CombineXYZ", {0: t.mul(u, 26), 1: t.mul(v, 3), 2: t.mul(t.rand(), 50)}
    ).outputs[0]
    veins = t.noise(co, 1.6, 5, 0.69, 0.18)
    grain = t.noise(t.pos(), 7400, 3)
    base = t.mix(t.rng(v, 0.12, 1), (0.115, 0.001, 0.008), (0.95, 0.012, 0.056))
    lip = t.m("ADD", t.mul(0.17, veins), t.m("ADD", v, t.mul(0.18, t.m("ABSOLUTE", u))))
    c = t.mix(t.rng(lip, 1.02, 1.27), base, (1, 0.30, 0.18))
    c = t.mix(t.rng(t.attr("core"), 0.68, 1), c, (0.96, 0.26, 0.018))
    c = t.mix(0.63, c, t.mix(veins, (0.22, 0.14, 0.23), (1.52, 1.43, 1.3)), "MULTIPLY")
    bs = mat.fin(
        t,
        o,
        c,
        t.rng(grain, 0.15, 0.75, 0.31, 0.53),
        t.bump(grain, 0.24, 0.000015, t.bump(veins, 0.37, 0.00012)),
        Sheen_Weight=0.12,
    )
    mat.add_translucent(t, o, bs, c, 0.32)
    water = mat.clear("dew", (0.99, 1, 1), 1.333, smudge=0)
    # Rings close into a tight crown. Each petal carries its own vein coordinates.
    for k, count in enumerate([21, 20, 18, 17, 16, 15, 14, 13, 11, 10, 8, 6, 5]):
        f = k / 12
        for j in range(count):
            a = (j + rng.uniform(-0.09, 0.09)) * 2 * pi / count + k * 2.39996
            axis = np.array([np.cos(a), np.sin(a), 0])
            side = np.array([-np.sin(a), np.cos(a), 0])
            u, v = np.meshgrid(
                np.linspace(-1, 1, 29), 0.5 - 0.5 * np.cos(np.linspace(0, pi, 47))
            )
            u, v = u.ravel(), v.ravel()
            width = (0.0086 - 0.0069 * f) * rng.uniform(0.88, 1.15)
            length = (0.045 - 0.043 * f) * rng.uniform(0.96, 1.07)
            curl = (0.78 + 0.74 * f) * u
            lamina = (0.008 + 0.992 * np.sin(pi * v**1.42) ** 0.46) * width
            dr = 0.00035 + 0.013 * (1 - f) ** 1.7 + length * v**1.25
            z = (
                0.002
                + 0.014 * f
                + 0.009 * np.sin(v * (2.82 - 1.45 * f))
                + rng.uniform(-0.0008, 0.0008) * v
            )
            z += (
                lamina * (1 - np.cos(curl))
                + 0.00048 * v * u * np.sin(a * 12 + v * 3)
                + 0.000083 * np.sin(24 * u + v * 3) * v
            )
            p = dr[:, None] * axis + (lamina * np.sin(curl))[:, None] * side
            p[:, 2] = z
            g.mesh(
                "ray floret",
                p,
                g.gridf(29, 47),
                tissue,
                attrs={"edge": u, "length": v, "core": np.full(len(v), f)},
            )
            if k > 8:
                continue
            for _ in range(rng.poisson(2.6)):
                i = rng.integers(32, 43) * 29 + rng.integers(6, 23)
                normal = np.cross(p[i + 29] - p[i - 29], p[i + 1] - p[i - 1])
                normal /= np.linalg.norm(normal)
                r = rng.uniform(0.00021, 0.00125)
                angles = np.linspace(-1.56, 1.56, 17)
                bead = g.lathe(
                    "droplet",
                    list(zip(r * np.cos(angles), r * np.sin(angles))),
                    water,
                    seg=28,
                )
                g.put(bead, p[i] + normal * r * 0.74)
    rig.world(lambda *_: ((0.054, 0.014, 0.033), 0.23))
    rig.area((-0.075, 0.09, 0.062), (0, 0, 0.019), (0.077, 0.04), 1.42, (1, 0.75, 0.52))
    rig.area((0.06, -0.016, 0.11), (0, 0, 0.01), (0.08, 0.12), 0.18, (0.89, 0.82, 1))
    rig.area(
        (-0.056, -0.06, 0.038), (0, 0, 0.012), (0.006, 0.067), 0.13, (1, 0.36, 0.19)
    )
    rig.area(
        (-0.046, -0.045, 0.14), (0, 0, 0.021), (0.014, 0.009), 0.095, (1, 0.95, 0.76)
    )
