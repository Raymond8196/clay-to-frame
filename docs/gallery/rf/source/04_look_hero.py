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
        target=(0.012, -0.011, 0.030),
        lens=51,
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


def annulus(label, pos, r, bore, h, m, axis=FRONT, teeth=0, b=0.15, cut=0.26):
    return spin(
        label,
        pos,
        [(bore, 0), (r, 0, b), (r, h, b), (bore, h, b), (bore, 0)],
        m,
        axis,
        (0.05, h - 0.05, teeth, cut) if teeth else None,
    )


def housing(enamel, nickel, gold, skin, black, window):
    shell("base", 0, 138.3, 35.6, 4.8, 15, enamel, 0.85)
    shell("trim", 4.65, 138.1, 35.5, 0.52, 15, gold, 0.14)
    shell("wrap", 5, 138, 35.1, 53.8, 15, skin, 0.4)
    shell("ledge", 58.6, 138.1, 35.4, 0.58, 15, gold, 0.18)
    shell("top", 59, 138.3, 35.6, 14.8, 15, enamel, 0.91)
    block("bridge", (-1, -0.6, 74.8), (83, 32.7, 5.6), enamel, 1.42)
    for x, w, h in [(-39, 14, 10), (-10, 19, 10), (29, 8.5, 8)]:
        block("bezel", (x, -18.3, 68), (w, 1.45, h), gold, 0.63)
        block("port", (x, -19.1, 68), (w - 1.1, 0.7, h - 1.15), black, 0.32)
        block("finder", (x, -19.57, 68), (w - 1.9, 0.45, h - 2), window, 0.22)
    plug("lever collar", (-37, -17.4, 43), 5.2, 3.2, nickel, b=0.84)
    block("timer", (-37, -21, 35.7), (4.6, 1.9, 16.4), gold, 0.9, (0, -7, 0))
    block("timer inlay", (-37, -22, 35.7), (3.6, 0.4, 15.1), enamel, 0.19, (0, -7, 0))
    for d in (-1, 1):
        plug("lug", (68 * d, 0, 54), 3.6, 3, nickel, (0, d * 90, 0), 0.65)
    for x in (-54, 55):
        for z in (2.1, 63):
            plug("screw", (x, -17.7, z), 1.24, 0.53, nickel)


def controls(enamel, nickel, gold, black):
    for x, y, r, h in [(-55, 0, 10, 5.6), (45, -6, 7.8, 4.6), (57, 3, 9, 3)]:
        plug("dial", (x, y, 73.6), r - 0.4, h, black, UP)
        annulus("bead", (x, y, 73.85), r, r - 1, h - 0.3, gold, UP, 66)
    block("shoe", (-5, 0, 78.25), (20, 18, 1.5), nickel)
    for x in (-14, 4):
        block("rail", (x, 0, 79.5), (1.4, 18, 2.4), nickel)
        block(
            "lip", (x + (0.8 if x < 0 else -0.8), 0, 80.65), (3, 18, 0.64), nickel, 0.18
        )
    plug("button", (58, 2, 76.4), 4.1, 3.6, nickel, UP, 0.83)
    block("crank", (-54, 0, 80.2), (14, 4.1, 1.75), enamel, 0.78, (0, 0, 24))
    plug("pin", (-59, -2.3, 81), 2.28, 2.2, nickel, UP)


def lens(enamel, nickel, black, glass):
    def place(y):
        return (1, -y, 32)

    plug("objective", place(17.4), 25.4, 2.3, nickel, b=0.71)
    annulus("mount", place(19.5), 23.7, 15, 11, enamel)
    annulus("focus", place(30), 24.2, 15, 7.2, enamel, teeth=76, cut=0.54)
    annulus("core", place(37), 21.7, 14, 5.4, black)
    annulus("iris", place(42), 22.2, 14, 3.4, nickel, teeth=108)
    annulus("hood", place(45.3), 21.8, 18.8, 5.4, enamel, b=0.55)
    annulus("engraving", place(45.3), 19, 14.4, 4.8, black)
    annulus("retainer", place(45), 14.5, 13.4, 4, nickel)
    annulus("baffle", place(25), 15.2, 13, 21, black)
    plug("rear", place(24), 14.9, 1.3, black)
    spin(
        "glass",
        place(41),
        [
            (0.001, -1.8),
            (13.25, 0, 0.1),
            (13.25, 1, 0.1),
            *[(r, (33**2 - r * r) ** 0.5 - 29.2) for r in range(13, 0, -1)],
            (0.001, 3.8),
        ],
        glass,
    )
    block("tab", (1, -33.5, 5.3), (7, 5, 8), black, 1.6)


def film(black, paper):
    plug("cartridge", (79, -43, 12.6), 12, 40, paper)
    for y in [42, 82]:
        plug("end", (79, -y, 12.6), 12.6, 1.65, black)
    annulus("spool", (79, -83.5, 12.6), 5.4, 3.5, 4.6, black)


def strap(points, facing, m, thread):
    from scipy.interpolate import CubicSpline

    pts = np.array(points, float)
    length = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    curve = CubicSpline(length, pts, bc_type="natural")

    def basis(s):
        center = curve(s)
        center[:, 2] = np.maximum(center[:, 2], 0.81)
        T = curve(s, 1)
        T /= np.linalg.norm(T, axis=1)[:, None]
        W = np.cross(T, facing)
        W /= np.linalg.norm(W, axis=1)[:, None]
        N = np.cross(W, T)
        return center, W, N

    s = np.linspace(0, length[-1], 180)
    c, w, n = basis(s)
    cross = g.outline(
        [
            (-5.45, -0.81, 0.47),
            (5.45, -0.81, 0.47),
            (5.45, 0.81, 0.47),
            (-5.45, 0.81, 0.47),
        ],
        5,
    )
    v = (
        c[:, None, :]
        + cross[None, :, 0:1] * w[:, None, :]
        + cross[None, :, 1:2] * n[:, None, :]
    )
    g.mesh("strap", mm(v), g.gridf(len(cross), len(s), wrap=True), m)
    for sign in [-1, 1]:
        for start in np.arange(1, length[-1] - 2.5, 2.9):
            c, w, n = basis(start + np.array([0, 0.21, 0.55, 1.25, 1.94, 2.23]))
            seam = (
                c
                + w * (4.55 * sign)
                + n * np.array([0.65, 0.83, 0.9, 0.91, 0.85, 0.67])[:, None]
            )
            g.tube("stitch", mm(seam), 0.000118, thread, seg=7)


def accessories(m, thread, nickel):
    for d in (-1, 1):
        a = np.linspace(0, 2 * pi, 70)
        g.tube(
            "split ring",
            mm(
                np.column_stack(
                    [
                        d * (72.2 + 0.7 * np.sin(a)),
                        6 * np.cos(a),
                        48.7 + 6.4 * np.sin(a),
                    ]
                )
            ),
            0.00062,
            nickel,
        )
    strap(
        [
            (-72, 0, 43),
            (-76, -0.4, 33),
            (-84, -8, 19),
            (-99, -11, 7),
            (-120, -10, 1.2),
            (-147, 4, 1),
            (-160, 28, 1),
            (-139, 55, 1),
            (-70, 66, 1),
            (5, 62, 1),
            (79, 22, 1),
        ],
        (0, 0, 1),
        m,
        thread,
    )
    strap(
        [
            (72, 0, 43),
            (78, -0.45, 28),
            (85, -3, 13),
            (101, -6, 3),
            (123, -14, 1),
            (210, -58, 1),
        ],
        (0, 0, 1),
        m,
        thread,
    )


def leader(m):
    # The leader leaves the light trap and curls down onto the table.
    import bpy

    block("felt", (89, -63, 3.2), (2, 35, 6), m, 0.6)
    o = block("leader", (113, -63, 0.38), (49, 34.8, 0.27), m, 0.085)
    for sign in (-1, 1):
        for x in np.arange(94, 137, 4.75):
            cut = block(
                "punch", (x, -63 + sign * 14.85, 0.35), (2.75, 1.91, 2), m, 0.18
            )
            mod = o.modifiers.new("perforate", "BOOLEAN")
            mod.object = cut
            mod.operation = "DIFFERENCE"
            cut.hide_render = True
            cut.hide_set(True)


def build():
    coat = mat.painted(
        "obsidian",
        (0.014, 0.013, 0.014),
        under=(0.58, 0.34, 0.13),
        rough=0.34,
        wear=1.8,
        r=0.0013,
    )
    barrel = mat.painted(
        "graphite", (0.023, 0.025, 0.029), under=(0.46, 0.49, 0.5), wear=1, rough=0.31
    )
    nickel = mat.metal("silver", (0.68, 0.677, 0.643), 0.205)
    gold = mat.metal("aged brass", (0.52, 0.32, 0.117), 0.32)
    skin = mat.leather("black calf", (0.013, 0.011, 0.010), 1.14)
    black = mat.plain("bakelite", (0.007, 0.006, 0.006), 0.44)
    window = mat.glass("finder optic", (0.93, 0.88, 0.8), 1.54, 0.018)
    glass = mat.glass("front element", (0.94, 0.963, 0.998), 1.63, 0.009)
    chestnut = mat.leather("saddle", (0.096, 0.037, 0.016), 0.82)
    thread = mat.plain("linen", (0.7, 0.51, 0.32), 0.74)
    paper = mat.plain("film label", (0.95, 0.56, 0.072), 0.415)
    acetate = mat.plain("negative", (0.13, 0.047, 0.019), 0.24)
    oak = mat.wood("oiled walnut", (0.105, 0.049, 0.021), (0.38, 0.20, 0.094), 0.41)
    housing(coat, nickel, gold, skin, black, window)
    controls(coat, nickel, gold, black)
    lens(barrel, nickel, black, glass)
    film(black, paper)
    accessories(chestnut, thread, nickel)
    leader(acetate)
    for i in range(-14, 15):
        block("board", (i % 7 * 137, i * 88 - 15, -8), (3000, 87.85, 16), oak, 0.56)
    rig.world(lambda *args: ((0.44, 0.5, 0.6), 0.31))
    rig.area((-0.32, 0.06, 0.32), (0, 0, 0.045), (0.29, 0.32), 7.5)
    rig.area((0.31, -0.2, 0.16), (0, -0.028, 0.046), (0.3, 0.21), 1.9)
