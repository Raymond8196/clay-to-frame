# SPDX-License-Identifier: GPL-3.0-or-later
"""RF-35. Dimensions in mm. Front is negative Y."""

from math import sin, cos, pi, radians
import numpy as np
from kit import geo as g, rig, mat

FRONT = (90, 0, 0)
UP = (0, 0, 0)
CAMS = dict(
    hero=dict(
        loc=(-0.174, -0.299, 0.152),
        target=(0.012, -0.011, 0.037),
        lens=52,
        focus=(0, -0.038, 0.036),
        fstop=10,
    )
)
CONTACT = {"base": 0}
MUST_SEE = ("wrap", "objective", "cartridge")


def mm(values):
    return np.asarray(values) * 0.001


def block(label, xyz, size, finish, r=0.35, rot=UP):
    return g.put(g.rbox(label, mm(size), finish, r / 1000, 4), mm(xyz), rot)


def shell(label, z, width, depth, height, rad, finish, fillet=0.45):
    a, b = width / 2, depth / 2
    outline = g.outline([(-a, -b, rad), (a, -b, rad), (a, b, rad), (-a, b, rad)], 24)
    return g.put(
        g.extrude(label, mm(outline), height / 1000, finish, fillet / 1000, 5),
        mm([0, 0, z]),
    )


def spin(label, origin, section, finish, axis=FRONT, grip=None):
    if grip:
        lo, hi, n, cut = grip
        grip = (lo / 1000, hi / 1000, n, cut / 1000)
    profile = [mm(row) for row in section]
    return g.put(g.lathe(label, profile, finish, seg=144, knurl=grip), mm(origin), axis)


def plug(label, origin, r, h, finish, axis=FRONT, b=0.25):
    return spin(
        label, origin, [(0.001, 0), (r, 0, b), (r, h, b), (0.001, h)], finish, axis
    )


def build():
    gray = mat.plain("gray", (0.27, 0.27, 0.27))
    shell("base", 0, 138, 35, 5, 15, gray)
    shell("wrap", 5, 138, 35, 54, 15, gray)
    shell("top", 59, 138, 35, 15, 15, gray)
    block("bridge", (0, 0, 75), (86, 32, 4), gray, 1.5)
    for x, r in [(-56, 10), (48, 8), (60, 6)]:
        plug("knob", (x, 0, 74), r, 5, gray, UP)
    plug("objective", (5, -17.5, 32), 24, 43, gray)
    plug("cartridge", (83, -42, 12.5), 12.5, 45, gray)
    block("table", (0, 0, -10), (3000, 3000, 20), gray)
    rig.world(lambda *args: ((0.44, 0.5, 0.6), 0.31))
    rig.area((-0.32, 0.06, 0.32), (0, 0, 0.045), (0.29, 0.32), 7.5)
    rig.area((0.31, -0.2, 0.16), (0, -0.028, 0.046), (0.3, 0.21), 1.9)
