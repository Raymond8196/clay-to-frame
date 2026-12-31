# SPDX-License-Identifier: GPL-3.0-or-later
"""A fictional 6x6 twin-lens camera. Dimensions below are in millimetres."""

from math import cos, sin, radians
from kit import geo, mat, rig

ASPECT = 4 / 5
LESSON_TAGS = ("camera", "lettering", "product")
CAMS = {
    "hero": dict(
        loc=(0.205, -0.382, 0.203),
        target=(0, -0.009, 0.077),
        lens=72,
        fstop=16,
        focus=(0.01, -0.055, 0.076),
    )
}
CONTACT = {"foot": 0.0}
MUST_SEE = {
    "hero": ("view", "take", "focus"),
    "detail": ("view_element", "take_element"),
}
FRONT = (90, 0, 0)
SIDE = (0, 90, 0)


def mm(v):
    return tuple(i * 0.001 for i in v)


def box(name, pos, dims, m, edge=1, rot=(0, 0, 0)):
    return geo.put(geo.rbox(name, mm(dims), m, edge * 0.001, 5), mm(pos), rot)


def turned(name, pos, profile, m, rot=FRONT, grooves=None):
    grip = None
    if grooves:
        a, b, count, d = grooves
        grip = (a * 0.001, b * 0.001, count, d * 0.001)
    return geo.put(
        geo.lathe(name, [mm(p) for p in profile], m, knurl=grip), mm(pos), rot
    )


def disc(name, pos, r, h, m, rot=FRONT, edge=0.4):
    return turned(
        name, pos, [(0.001, 0), (r, 0, edge), (r, h, edge), (0.001, h)], m, rot
    )


def ring(name, pos, outer, inner, h, m, rot=FRONT, edge=0.18, teeth=0):
    return turned(
        name,
        pos,
        [(inner, 0), (outer, 0, edge), (outer, h, edge), (inner, h, edge), (inner, 0)],
        m,
        rot,
        (0.1, h - 0.1, teeth, 0.29) if teeth else None,
    )


def optic(name, z, r, length, metal, paint, inside, glass):
    disc(name, (0, -45, z), r, 3, paint)
    ring("flange", (0, -47, z), r + 0.3, r - 3, 2, metal)
    ring("barrel", (0, -48, z), r - 1, 12, length - 5.38, paint)
    ring("grip", (0, -50, z), r - 0.1, r - 2, 4.2, metal, teeth=92)
    end = 45 + length
    ring("outer_rim", (0, -end + 2, z), r - 0.8, r - 2.1, 2.5, metal)
    ring("retainer", (0, -end + 2.4, z), r - 2, 12, 2, paint)
    for i in range(4):
        ring(
            "baffle",
            (0, -end + 3.5 + i * 0.73, z),
            12.3 - i * 0.35,
            11.5 - i * 0.35,
            0.78,
            inside,
            edge=0.06,
        )
    disc("iris", (0, -48, z), 11, 1, inside)
    turned(
        f"{name}_element",
        (0, -end + 7, z),
        [
            (0.001, -1),
            (11, 0, 0.15),
            (11, 1, 0.15),
            *[(j, (24**2 - j**2) ** 0.5 - 20.36) for j in range(10, 0, -1)],
            (0.001, 3.64),
        ],
        glass,
    )


def print_front(label, x, y, z, size, m, tilt=0):
    geo.put(geo.text(label, size * 0.001, m, h=0.000018), mm((x, y, z)), (90, tilt, 0))


def arc(label, z, y, r, size, m, start, stop):
    for i, letter in enumerate(label):
        a = start + (stop - start) * i / (len(label) - 1)
        theta = radians(a)
        if letter != " ":
            print_front(
                letter,
                r * sin(theta),
                y,
                z + r * cos(theta),
                size,
                m,
                a if stop > start else a - 180,
            )


def build():
    paint = mat.painted("charcoal", (0.018, 0.023, 0.021), wear=0.6)
    metal = mat.metal("satin_nickel", (0.57, 0.54, 0.48), 0.25)
    inside = mat.plain("flock", (0.004, 0.005, 0.006), 0.77)
    glass, t, out = mat.new("coated_glass")
    shader = mat.fin(
        t,
        out,
        (0.87, 0.965, 0.98),
        t.rng(t.noise(t.obj(), 310, 4), 0.3, 0.7, 0.008, 0.024),
        None,
        **{"Transmission Weight": 1.0, "IOR": 1.56},
    )
    shader.inputs["Thin Film Thickness"].default_value = 370
    shader.inputs["Thin Film IOR"].default_value = 1.38
    skin = mat.leather("green_hide", (0.024, 0.052, 0.043), 0.85)
    floor = mat.plain("paper", (0.135, 0.20, 0.19), 0.87)
    box("foot", (0, 0, 2), (76, 74, 4), paint)
    box("base", (0, 0, 5), (80, 78, 3), metal)
    box("case", (0, 0, 61), (80, 78, 110), paint, 4)
    box("crown", (0, 0, 117), (80, 78, 5), metal, 2)
    box("carrier", (0, -41, 57), (66, 8, 100), metal, 3)
    box("face", (0, -45, 57), (63, 1.2, 97), paint, 0.5)
    optic("view", 82, 21, 15, metal, paint, inside, glass)
    optic("take", 33, 23, 18, metal, paint, inside, glass)
    for s in (-1, 1):
        box("grip_panel", (40 * s, 0, 60), (1.5, 68, 102), skin, 0.7)
        box("trim", (40 * s, 26, 60), (2, 1.5, 105), metal, 0.4)
    disc("focus", (39, -4, 62), 19, 4, metal, SIDE)
    disc("collar", (42, -4, 62), 16, 11, paint, SIDE)
    ring("wheel", (44, -4, 62), 17, 14, 8, metal, SIDE, teeth=80)
    disc("dial", (52.8, -4, 62), 11, 1, metal, SIDE)
    disc("hub", (53.6, -4, 62), 8, 1, skin, SIDE)
    box("finder_base", (0, 0, 121), (71, 71, 4), paint)
    for d in (-1, 1):
        box("hood_wall", (d * 33, 0, 136), (1.5, 64, 31), paint, 0.45)
        box("hood_leaf", (0, d * 32, 137), (65, 1.3, 34), paint, 0.35)
        box("fold", (d * 34, 0, 136), (0.7, 61, 0.5), metal, 0.25)
        disc("hinge", (d * 32, -32, 124), 1.6, 32, metal, (0, -90 * d, 0))
    box("screen", (0, 0, 123), (54, 54, 1), glass)
    box("badge", (0, -33, 138), (54, 1.8, 14), metal, 0.7)
    box("inlay", (0, -34, 138), (52, 0.4, 12), paint, 0.16)
    ivory = mat.plain("ivory", (0.92, 0.8, 0.56), 0.44)
    red = mat.painted("vermilion", (0.61, 0.045, 0.012), wear=0.35)
    print_front("V E L A", 0, -34.24, 138, 9.4, ivory)
    print_front("T W I N    /    6 6", 0, -39.2, 110.5, 3.6, ivory)
    for z, y, r, name in [
        (82, -59.65, 15.2, "F I N D E R"),
        (33, -62.65, 16.3, "A N A S T I G M A T"),
    ]:
        arc(name, z, y, r, 2.6, ivory, -53, 53)
        arc("1:3.5   f=75mm", z, y, r, 2.24, ivory, 224, 136)
        for x in (-r, r):
            disc("dot", (x, y, z), 0.6, 0.12, ivory, edge=0.04)
    for x in (-26, 26):
        for z in (14, 99):
            disc("screw", (x, -45.6, z), 1.58, 0.47, metal, edge=0.16)
            box("slot", (x, -46.09, z), (2.2, 0.06, 0.31), inside, 0.02, (0, x + z, 0))
    disc("shutter_mount", (24, -45.3, 57), 5.2, 3.7, metal)
    disc("shutter", (24, -49, 57), 3.8, 2.2, red, edge=0.85)
    ring("sync", (-24, -45.4, 57), 4.1, 2.2, 3.7, metal)
    disc("sync_pin", (-24, -45.5, 57), 0.9, 2.7, metal)
    for y in (-21, 18):
        disc("eyelet", (40, y, 99), 5, 3, metal, SIDE)
        disc("rivet", (43, y, 99), 3, 2, paint, SIDE)
    for j in range(32):
        a = radians(j * 8 - 124)
        box(
            "tick",
            (43.18, -4 + 18 * sin(a), 62 + 18 * cos(a)),
            (0.15, 0.22, 1.65 if j % 4 == 0 else 0.84),
            inside,
            0.04,
            (-j * 8 + 124, 0, 0),
        )
    box("index", (41, -4, 84), (1, 0.8, 4), red, 0.22)
    for z, y, r in [(82, -59.65, 15.2), (33, -62.65, 16.3)]:
        ring("hairline", (0, y + 0.055, z), 12.83, 12.70, 0.065, metal, edge=0.016)
        ring("groove", (0, y + 0.056, z), r + 2.85, r + 2.62, 0.067, inside, edge=0.015)
    # Aperture stops on the lower lens, separate from the lens inscription.
    for i, stop in enumerate(["3.5", "4", "5.6", "8", "11", "16", "22"]):
        a = (i - 3) * 16
        x, z = 19.8 * sin(radians(a)), 33 + 19.8 * cos(radians(a))
        print_front(stop, x, -62.69, z, 1.48, ivory, a)
    box("pointer", (0, -63.55, 54.48), (0.66, 0.16, 0.92), red, 0.06)
    # Badge fasteners on the front hood panel.
    for x in (-25, 25):
        disc("badge_rivet", (x, -34.21, 138), 0.66, 0.25, metal, edge=0.09)
    controls(metal, paint, skin, ivory, red, inside)
    box("floor", (0, 0, -5), (18000, 18000, 10), floor)
    rig.world(lambda *args: ((0.48, 0.56, 0.65), 0.26))
    rig.area((-0.27, -0.21, 0.36), (0, 0, 0.07), (0.23, 0.28), 4.4)
    rig.area((0.22, 0.15, 0.25), (0, 0, 0.075), (0.08, 0.32), 1.9)
    rig.area(
        (-0.051, -0.31, 0.135),
        (0, -0.055, 0.065),
        (0.023, 0.095),
        0.19,
        (0.70, 0.86, 1),
    )
    rig.area(
        (-0.094, -0.29, 0.146),
        (0, -0.055, 0.065),
        (0.016, 0.089),
        0.085,
        (1, 0.72, 0.46),
    )


def controls(metal, paint, skin, ivory, red, inside):
    # Folded side gussets and pivot pins on the waist-level finder.
    for d in (-1, 1):
        for side in (-1, 1):
            box(
                "gusset",
                (d * 33.8, side * 15, 143.4),
                (0.26, 33.4, 0.5),
                inside,
                0.1,
                (side * 25.5, 0, 0),
            )
            disc("pivot", (d * 33.7, side * 28, 136), 1.38, 0.88, metal, (0, d * 90, 0))
        box("cap", (0, d * 32, 153.9), (65, 1.7, 1.1), paint, 0.4)
        disc("strap_pin", (d * 40, -26, 88), 2.8, 5, metal, (0, d * 90, 0))
    # Winding crank and locking button.
    disc("spool", (40.4, 9, 27), 9, 2.5, metal, SIDE)
    disc("ratchet", (42.8, 9, 27), 7, 2, paint, SIDE)
    box("lever", (46, -4, 25), (2.5, 30, 5.5), metal, 1.15, (8, 0, 0))
    disc("axle", (47.2, 9, 27), 2.3, 1, metal, SIDE)
    disc("handle", (47, -18, 23), 3.2, 8, paint, SIDE)
    ring("handle_grip", (49, -18, 23), 3.6, 3, 5, metal, SIDE, teeth=28)
    # Two small brass adjustment tabs at the lower lens.
    brass = mat.metal("brass", (0.64, 0.36, 0.095), 0.31)
    for sign in (-1, 1):
        box("tab", (sign * 22, -51, 36), (8, 3, 4), brass, 0.7, (0, sign * 6, 0))
        box("ear", (sign * 26, -51, 36), (2.5, 7, 6), paint, 0.9)
    for i in range(9):
        box("vent", (-15 + i * 3.75, -39.25, 9), (2, 0.68, 0.65), metal, 0.2)
    box("frame_counter", (41, 0, 99), (1.3, 16, 10), metal, 0.55)
    box("window", (41.8, 0, 99), (0.6, 13, 7.5), paint, 0.25)
    geo.put(geo.text("08", 0.006, ivory), mm((42.15, 0, 99)), (90, 0, 90))


CAMS["detail"] = dict(
    loc=(0.071, -0.222, 0.092),
    target=(0, -0.056, 0.055),
    lens=65,
    fstop=20,
    focus=(0.005, -0.06, 0.057),
)

DEVELOP = dict(ev=0.14, bloom=0.16, grain=0.012, vig=0.19)
