# SPDX-License-Identifier: GPL-3.0-or-later
"""RF-35. Dimensions in mm. Front is negative Y."""

from math import sin, cos, pi, radians
import numpy as np
from kit import geo as g, rig, mat

FRONT = (90, 0, 0)
UP = (0, 0, 0)
LESSON_TAGS = ("camera", "lettering", "product")
CAMS = dict(
    hero=dict(
        loc=(-0.174, -0.299, 0.152),
        target=(0.012, -0.011, 0.030),
        lens=51,
        focus=(0, -0.038, 0.036),
        fstop=10.5,
    )
)
CONTACT = {"base": 0}
MUST_SEE = {
    "hero": ("wrap", "objective", "cartridge"),
    "film": ("cartridge",),
    "macro": ("objective",),
}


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
    block("bridge", (-1, -0.6, 74.8), (75, 32.7, 5.6), enamel, 1.42)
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
    for x, y, r, h in [(-55, 0, 10, 5.6), (44.5, -6, 7.8, 4.6), (58, 3.8, 8.1, 3)]:
        plug("dial", (x, y, 73.6), r - 0.4, h, black, UP)
        annulus("bead", (x, y, 73.85), r, r - 1, h - 0.3, gold, UP, 66)
    block("shoe", (-5, 0, 78.25), (20, 18, 1.5), nickel)
    for x in (-14, 4):
        block("rail", (x, 0, 79.5), (1.4, 18, 2.4), nickel)
        block(
            "lip", (x + (0.8 if x < 0 else -0.8), 0, 80.65), (3, 18, 0.64), nickel, 0.18
        )
    plug("button", (58, 2, 76.4), 4.1, 3.6, nickel, UP, 0.83)
    plug("rewind washer", (-55, 0, 79.15), 5.9, 0.46, nickel, UP)
    plug("rewind axle", (-55, 0, 79.5), 2.8, 1.8, black, UP)
    plug("shutter pin", (58, 2, 79.91), 2.88, 0.36, black, UP)
    plug("release", (58, 2, 80.23), 2.38, 0.51, nickel, UP)
    block("crank", (-54, 0, 80.2), (14, 4.1, 1.75), enamel, 0.78, (0, 0, 24))
    plug("pin", (-59, -2.3, 81), 2.28, 2.2, nickel, UP)


def lens(enamel, nickel, black, glass):
    def place(y):
        return (3.5, -y, 34.25)

    plug("objective", place(17.4), 25.4, 2.3, nickel, b=0.71)
    annulus("mount", place(19.5), 23.7, 15, 11, enamel)
    annulus("focus", place(30), 24.2, 15, 7.2, enamel, teeth=76, cut=0.54)
    annulus("core", place(37), 21.7, 14, 5.4, black)
    annulus("iris", place(42), 22.2, 14, 3.4, nickel, teeth=108)
    annulus("hood", place(45.3), 21.8, 18.8, 5.4, enamel, b=0.55)
    annulus("engraving", place(45.3), 19, 14.4, 4.8, black)
    annulus("retainer", place(45), 14.5, 13.4, 4, nickel)
    annulus("baffle", place(25), 15.2, 13, 21, black)
    for y in (45, 46.15, 47.3):
        annulus("blackened rim", place(y), 13.49, 12.89, 0.72, black, b=0.11)
    annulus("thread", place(49.92), 18.5, 18.25, 0.24, enamel, b=0.09)
    annulus("silver fillet", place(49.0), 14.9, 14.25, 0.43, nickel, b=0.11)
    annulus("front groove", place(50.55), 20.82, 20.56, 0.17, black, b=0.06)
    plug("rear", place(24), 14.9, 1.3, black)
    spin(
        "glass",
        place(43.72),
        [
            (0.001, -1.8),
            (13.25, 0, 0.1),
            (13.25, 1, 0.1),
            *[(r, (33**2 - r * r) ** 0.5 - 29.2) for r in range(13, 0, -1)],
            (0.001, 3.8),
        ],
        glass,
    )
    block("tab", (3.5, -33.5, 7.35), (7, 5, 8), black, 1.6)


def film(black, paper):
    plug("cartridge", (79, -43, 12.6), 12, 40, paper)
    for y in [42, 82]:
        plug("end", (79, -y, 12.6), 12.6, 1.65, black)
    annulus("seam", (79, -83.5, 12.6), 12.3, 11.4, 0.46, black, b=0.13)
    annulus("seat", (79, -83.5, 12.6), 8.6, 4.9, 0.46, black, b=0.13)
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
        plug("strap stud", (69.8 * d, 0, 54), 2.12, 3.9, nickel, (0, 90 * d, 0))
        plug("post lip", (73 * d, 0, 54), 2.88, 1.18, nickel, (0, 90 * d, 0))
    strap(
        [
            (-72, 0, 43),
            (-77, -1.7, 33),
            (-91, -5.5, 18),
            (-107, -7, 7),
            (-127, -6, 1.2),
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
    for face in o.data.polygons:
        face.use_smooth = False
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
    gold = mat.metal("aged brass", (0.415, 0.258, 0.102), 0.32)
    skin = mat.leather("black calf", (0.007, 0.006, 0.006), 0.97)
    black = mat.plain("bakelite", (0.005, 0.0045, 0.004), 0.44)
    window = mat.glass("finder optic", (0.93, 0.88, 0.8), 1.54, 0.018)
    glass, t, o = mat.new("blue coated front element")
    p = mat.fin(
        t,
        o,
        (0.88, 0.95, 0.99),
        t.rng(t.noise(t.obj(), 116), 0.3, 0.7, 0.004, 0.021),
        None,
        IOR=1.7,
        Transmission_Weight=1,
    )
    p.inputs["Thin Film Thickness"].default_value = 330
    p.inputs["Thin Film IOR"].default_value = 1.052
    chestnut = mat.leather("saddle", (0.06, 0.023, 0.012), 0.82)
    thread = mat.plain("linen", (0.7, 0.51, 0.32), 0.74)
    paper = mat.plain("film label", (0.98, 0.60, 0.055), 0.415)
    acetate = mat.plain("negative", (0.13, 0.047, 0.019), 0.38)
    oak = mat.wood("oiled walnut", (0.084, 0.039, 0.018), (0.3, 0.158, 0.077), 0.41)
    housing(coat, nickel, gold, skin, black, window)
    controls(coat, nickel, gold, black)
    lens(barrel, nickel, black, glass)
    film(black, paper)
    marks(nickel, black, gold)
    accessories(chestnut, thread, nickel)
    leader(acetate)
    for i in range(-14, 15):
        block("board", (i % 7 * 137, i * 104 - 28, -8), (3000, 103.61, 16), oak, 0.65)
    rig.world(lambda *args: ((0.44, 0.5, 0.6), 0.18))
    rig.area((-0.32, 0.128, 0.29), (0, 0, 0.045), (0.207, 0.235), 6.9)
    rig.area(
        (0.31, -0.32, 0.24),
        (0, -0.038, 0.036),
        (0.38, 0.21),
        1.32,
        (1, 0.76, 0.55),
        visible=False,
    )
    rig.area(
        (0.174, -0.262, 0.149),
        (0, -0.042, 0.033),
        (0.342, 0.215),
        1.48,
        (0.78, 0.9, 1),
    )
    rig.area(
        (0.307, -0.182, 0.143),
        (0, -0.042, 0.033),
        (0.103, 0.212),
        0.65,
        (1, 0.95, 0.87),
    )

    rig.area(
        (0.265, -0.375, 0.175),
        (0.022, -0.044, 0.042),
        (0.14, 0.13),
        0.22,
        (1, 0.79, 0.57),
    )


def marks(nickel, black, gold):
    import bpy
    from mathutils import Matrix

    ivory = mat.plain("cream ink", (0.93, 0.88, 0.73), 0.47)
    dot = mat.painted("lacquer", (0.74, 0.022, 0.006), wear=0.1)
    for i in range(26):
        block(
            "diffuser",
            (-17.96 + i * 0.637, -19.84, 68),
            (0.527, 0.63, 7.23),
            ivory,
            0.185,
        )
    for x in (-54, 55):
        for z in (2.1, 63):
            block(
                "slot",
                (x, -18.25, z),
                (2.12, 0.075, 0.28),
                black,
                0.02,
                (0, x + 2 * z, 0),
            )
    for x in (-10, 0):
        plug("shoe rivet", (x, -5, 79), 0.93, 0.22, nickel, UP, 0.1)
    # Front engraving follows the retaining ring.
    for label, start, end in [
        ("1:2   f=50mm", -62, 9),
        ("N° 204817", 37, 94),
    ]:
        for ch, deg in zip(label, np.linspace(start, end, len(label))):
            if ch == " ":
                continue
            a = radians(deg)
            g.put(
                g.text(ch, 0.00138, gold, 0.000013),
                mm((3.5 + 16.66 * sin(a), -50.13, 34.25 + 16.66 * cos(a))),
                (90, deg, 0),
            )
    for a in range(12, 176, 4):
        t = radians(a)
        block(
            "scale line",
            (3.5 + 23.69 * cos(t), -28.3, 34.25 + 23.69 * sin(t)),
            (0.09, 1.5 if a % 16 == 12 else 0.63, 0.115),
            ivory,
            0.022,
            (0, -a, 0),
        )
    # A depth-of-field scale and the aperture index on the barrel.
    for i, txt in enumerate(["0.7", "1", "1.2", "1.5", "2", "3", "5", "10", "∞"]):
        ang = radians(9 + i * 16)
        obj = g.text(txt, 0.00166, ivory, 0.000018)
        obj.matrix_world = (
            Matrix.Translation(mm((3.5, -25, 34.25)))
            @ Matrix.Rotation(pi / 2, 4, "X")
            @ Matrix.Rotation(ang, 4, "Z")
            @ Matrix.Translation((0.02374, 0, 0))
            @ Matrix.Rotation(pi / 2, 4, "Z")
            @ Matrix.Rotation(pi / 2, 4, "X")
        )
    plug("index", (3.5, -39.1, 55.8), 1.13, 0.55, dot, UP, 0.18)
    for j, txt in enumerate(
        ["B", "1", "2", "4", "8", "15", "30", "60", "125", "250", "500"]
    ):
        ang = j * 360 / 11
        a = radians(ang)
        g.put(
            g.text(txt, 0.00177, ivory if j != 7 else dot, 0.000025),
            mm((44.5 + 5.28 * sin(a), -6 + 5.28 * cos(a), 78.24)),
            (0, 0, -ang),
        )
    plug("hub", (44.5, -6, 78.17), 1.91, 0.37, nickel, UP, 0.14)
    # Map the flat type onto the outer wall of the film canister.
    for label, size, mid, theta in [
        ("135-36", 5.75, -58, 0.33),
        ("ISO  400", 3.58, -57, 0.72),
        ("C - 41", 2.36, -56, 0.98),
    ]:
        obj = g.text(label, size * 0.001, black, 0.000012)
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.convert(target="MESH")
        import bmesh

        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bmesh.ops.triangulate(bm, faces=list(bm.faces))
        for _ in range(3):
            long = [
                e for e in bm.edges if abs(e.verts[0].co.y - e.verts[1].co.y) > 0.00054
            ]
            if not long:
                break
            bmesh.ops.subdivide_edges(bm, edges=long, cuts=1, use_grid_fill=True)
            bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
        bm.to_mesh(obj.data)
        bm.free()
        for vertex in obj.data.vertices:
            u, v, h = vertex.co
            a = theta - v / 0.012
            R = 0.012055 + h
            vertex.co = (0.079 - R * sin(a), mid * 0.001 - u, 0.0126 + R * cos(a))
        obj.data.update()
    for y, h, m in [(78.7, 3, ivory), (44, 1.6, black)]:
        annulus("label band", (79, -y, 12.6), 12.04, 11.7, h, m, b=0.025)


CAMS["film"] = dict(
    loc=(0.006, -0.178, 0.105),
    target=(0.081, -0.064, 0.014),
    focus=(0.074, -0.06, 0.023),
    lens=74,
    fstop=16,
)
CAMS["macro"] = dict(
    loc=(-0.066, -0.193, 0.095),
    target=(0.000, -0.042, 0.035),
    focus=(0.0, -0.048, 0.035),
    lens=74,
    fstop=16,
)

DEVELOP = dict(ev=0.01, vig=0.32, bloom=0.23, grain=0.012)
