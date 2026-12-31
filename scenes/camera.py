# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""hard-surface product: a worn black-paint rangefinder, generic, no brand"""

import math, numpy as np, bpy
from mathutils import Matrix, Vector
from kit.geo import *
from kit import mat, rig

SIZES = {"body": (0.138, 0.033, 0.0745)}
CAMS = {
    "hero": dict(
        loc=(-0.175, -0.285, 0.150),
        target=(0.012, -0.010, 0.028),
        lens=50,
        fstop=9,
        focus=(0.0, -0.040, 0.038),
    ),
    "macro": dict(
        loc=(-0.085, -0.150, 0.082),
        target=(0.012, -0.034, 0.037),
        lens=70,
        fstop=11,
        focus=(0.004, -0.050, 0.037),
    ),
    "top": dict(
        loc=(-0.10, -0.115, 0.170),
        target=(0.022, 0.0, 0.074),
        lens=75,
        fstop=10,
        focus=(0.03, -0.004, 0.078),
    ),
}
CONTACT = {"body_bottom": 0.0, "can": 0.0007}
MUST_SEE = {
    "hero": ("focus", "glass1", "speed_dial", "can", "strap"),
    "macro": ("glass1", "focus"),
    "top": ("speed_dial",),
}
DEVELOP = dict(ev=0.25, bloom=0.25)


def build():
    rng = np.random.default_rng(3)
    PA = mat.painted("black_paint", (0.012, 0.012, 0.013), wear=1.9, r=0.0015)
    PB = mat.painted(
        "barrel_paint",
        (0.011, 0.011, 0.012),
        under=(0.58, 0.57, 0.55),
        rough=0.38,
        wear=1.3,
        r=0.0006,
    )
    CH = mat.metal("satin_chrome", (0.60, 0.59, 0.57), 0.27)
    BR = mat.metal("brass", (0.70, 0.50, 0.22), 0.30)
    LE = mat.leather("leatherette")
    SL = mat.metal("polished", (0.72, 0.71, 0.69), 0.12)
    BK = mat.plain("flat_black", (0.010, 0.010, 0.011), 0.8)
    WH = mat.plain("paint_white", (0.72, 0.70, 0.64), 0.55)
    RD = mat.plain("paint_red", (0.55, 0.035, 0.02), 0.5)
    YE = mat.plain("paint_yellow", (0.72, 0.48, 0.08), 0.5)

    def coated(n, th, ior=1.6):
        m, t, o = mat.new(n)
        co = t.obj()
        r = t.mul(t.rng(t.noise(co, 140, 7, 0.7, 1.2), 0.56, 0.78), 0.06)
        p = mat.fin(
            t, o, (1, 1, 1), r, None, **{"Transmission Weight": 1.0, "IOR": ior}
        )
        p.inputs["Thin Film Thickness"].default_value = th
        p.inputs["Thin Film IOR"].default_value = 1.38
        return m

    G1, G2, WG = (
        coated("coat_violet", 330),
        coated("coat_amber", 470),
        coated("window_glass", 300, 1.5),
    )

    body(PA, BK, LE, WG)
    lens(PB, BK, SL, WH, RD, G1, G2)
    controls(rng, PA, BK, CH, SL, WH)
    straps()
    film(BK)
    table(rng)
    light()


def body(PA, BK, LE, WG):
    def ob(w, d, r=None):
        r = r or d / 2 - 1e-5
        return outline(
            [
                (-w / 2, -d / 2, r),
                (w / 2, -d / 2, r),
                (w / 2, d / 2, r),
                (-w / 2, d / 2, r),
            ],
            14,
        )

    B = []
    put(extrude("body_bottom", ob(0.138, 0.0325), 0.0058, PA, 0.0009, 4))
    put(extrude("body_leather", ob(0.1366, 0.0312), 0.052, LE, 0.0004), (0, 0, 0.0056))
    put(extrude("body_top", ob(0.138, 0.0325), 0.0140, PA, 0.0011, 4), (0, 0, 0.0565))
    put(extrude("body_seam1", ob(0.1372, 0.0318), 0.0006, BK, 0), (0, 0, 0.0563))
    put(extrude("body_seam2", ob(0.1372, 0.0318), 0.0006, BK, 0), (0, 0, 0.0055))
    put(
        extrude(
            "body_hump",
            outline(
                [
                    (-0.052, -0.0150, 0.003),
                    (0.030, -0.0150, 0.003),
                    (0.030, 0.0150, 0.003),
                    (-0.052, 0.0150, 0.003),
                ],
                8,
            ),
            0.0052,
            PA,
            0.0013,
            4,
        ),
        (0, 0, 0.0693),
    )

    # ------- finder windows (front)
    def win(x, z, w, h, g, frame=PA, deep=0.004):
        y = -0.0163
        f = extrude(
            "win_frame",
            outline(
                [
                    (-w / 2 - 0.0012, -h / 2 - 0.0012, 0.0011),
                    (w / 2 + 0.0012, -h / 2 - 0.0012, 0.0011),
                    (w / 2 + 0.0012, h / 2 + 0.0012, 0.0011),
                    (-w / 2 - 0.0012, h / 2 + 0.0012, 0.0011),
                ],
                5,
            ),
            0.0010,
            frame,
            0.0003,
        )
        put(f, (x, y, z), (90, 0, 0))
        put(
            extrude(
                "win_well",
                outline(
                    [
                        (-w / 2, -h / 2, 0.0006),
                        (w / 2, -h / 2, 0.0006),
                        (w / 2, h / 2, 0.0006),
                        (-w / 2, h / 2, 0.0006),
                    ],
                    4,
                ),
                0.0003,
                BK,
                0,
            ),
            (x, y - 0.00095, z),
            (90, 0, 0),
        )
        put(
            extrude(
                "win_glass",
                outline(
                    [
                        (-w / 2, -h / 2, 0.0006),
                        (w / 2, -h / 2, 0.0006),
                        (w / 2, h / 2, 0.0006),
                        (-w / 2, h / 2, 0.0006),
                    ],
                    4,
                ),
                0.0005,
                g,
                0.0001,
            ),
            (x, y - 0.0013, z),
            (90, 0, 0),
        )

    win(-0.041, 0.0662, 0.0125, 0.0080, WG)
    win(0.0245, 0.0662, 0.0060, 0.0050, WG)
    m, t, o = mat.new("frosted")
    co = t.obj()
    rb = t.m("SINE", t.mul(t.xyz(co)[0], 9000.0))
    mat.fin(
        t,
        o,
        t.mix(t.rng(rb, -1, 1), (0.42, 0.43, 0.41), (0.74, 0.75, 0.72)),
        t.rng(t.noise(co, 200), 0.3, 0.7, 0.3, 0.5),
        t.bump(rb, 0.4, 0.0002),
    )
    win(-0.0125, 0.0662, 0.0170, 0.0072, m)


def lens(PB, BK, SL, WH, RD, G1, G2):
    E = bpy.data.objects.new("lens", None)
    link(E)
    E.location = (0.0065, -0.0155, 0.0335)
    E.rotation_euler = (math.radians(90), 0, math.radians(0))

    def L(n, P, m, **k):
        o = lathe(n, P, m, **k)
        o.parent = E
        return o

    L(
        "mount",
        [
            (0, 0),
            (0.0268, 0),
            (0.0268, 0.0026, 0.0005),
            (0.0246, 0.0030, 0.0003),
            (0.0246, 0.0034),
            (0, 0.0034),
        ],
        SL,
        seg=160,
    )
    L(
        "barrel1",
        [
            (0.020, 0.0032),
            (0.0243, 0.0032, 0.0002),
            (0.0243, 0.0088, 0.0004),
            (0.0225, 0.0092, 0.0002),
            (0.0225, 0.0096),
        ],
        PB,
        seg=160,
    )
    L(
        "focus",
        [
            (0.020, 0.0096),
            (0.0253, 0.0096, 0.0004),
            (0.0253, 0.0128, 0.0004),
            (0.0246, 0.0130, 0.0002),
            (0.0246, 0.0136, 0.0002),
            (0.0257, 0.0138, 0.0005),
            (0.0257, 0.0198, 0.0005),
            (0.0232, 0.0204, 0.0004),
            (0.0226, 0.0204),
        ],
        PB,
        knurl=(0.0138, 0.0198, 66, 0.0007),
    )
    L(
        "barrel2",
        [
            (0.018, 0.0204),
            (0.0222, 0.0204, 0.0002),
            (0.0222, 0.0246, 0.0003),
            (0.0206, 0.0250, 0.0002),
            (0.0206, 0.0252),
        ],
        PB,
        seg=160,
    )
    L(
        "aperture",
        [
            (0.018, 0.0252),
            (0.0220, 0.0252, 0.0003),
            (0.0220, 0.0278, 0.0002),
            (0.0223, 0.0279, 0.0003),
            (0.0223, 0.0312, 0.0004),
            (0.0204, 0.0316, 0.0003),
        ],
        PB,
        knurl=(0.0279, 0.0312, 84, 0.0005),
    )
    L(
        "front",
        [
            (0.0205, 0.0314),
            (0.0209, 0.0318, 0.0002),
            (0.0209, 0.0372, 0.0005),
            (0.0197, 0.0374, 0.0003),
        ],
        PB,
        seg=160,
    )
    th = (
        [(0.0197, 0.0374)]
        + [
            (0.0197 - (0.00022 if i % 2 else 0), 0.0370 - i * 0.00022)
            for i in range(14)
        ]
        + [
            (0.0194, 0.0338, 0.0002),
            (0.0168, 0.0333, 0.0004),
            (0.0164, 0.0318, 0.0003),
            (0.0146, 0.0314, 0.0002),
            (0.0143, 0.0290),
        ]
    )
    L("filter_thread", th, PB, seg=160, seg_f=2)
    L(
        "chrome_ring",
        [
            (0.0150, 0.03150),
            (0.0152, 0.03185, 0.0001),
            (0.0142, 0.03185, 0.0001),
            (0.0140, 0.0312),
        ],
        SL,
        seg=160,
    )
    cap = lambda r, R, z0, th_, s=1: (
        [(1e-5, z0 + s * (R - (R * R - 0) ** 0.5))]
        + [
            (r * u, z0 - s * (R - (R * R - (r * u) ** 2) ** 0.5))
            for u in np.linspace(0.08, 1, 16)
        ]
        + [
            (r, z0 - s * (R - (R * R - r * r) ** 0.5) - th_),
            (1e-5, z0 - s * (R - (R * R - r * r) ** 0.5) - th_),
        ]
    )
    L("glass1", cap(0.0143, 0.027, 0.0332, 0.0012), G1, seg=96, seg_f=1)
    L("glass2", cap(0.0118, 0.021, 0.0262, 0.0010), G2, seg=96, seg_f=1)
    L("glass3", cap(0.0090, 0.030, 0.0120, 0.0010), G1, seg=96, seg_f=1)
    L(
        "tube_in",
        [
            (0.0143, 0.0290),
            (0.0132, 0.0275),
            (0.0130, 0.0262),
            (0.0122, 0.0258),
            (0.0119, 0.0235),
            (0.0105, 0.0228),
            (0.0104, 0.0190),
        ],
        BK,
        seg=96,
    )
    for i in range(10):  # iris
        a = i * 2 * math.pi / 10
        q = [
            (math.cos(a) * 0.0056, math.sin(a) * 0.0056),
            (math.cos(a + 0.63) * 0.0056, math.sin(a + 0.63) * 0.0056),
            (math.cos(a + 1.0) * 0.0122, math.sin(a + 1.0) * 0.0122),
            (math.cos(a + 0.1) * 0.0122, math.sin(a + 0.1) * 0.0122),
        ]
        V = [
            (x, y, 0.0189 + 0.00004 * (j % 2) + 0.00002 * i)
            for j, (x, y) in enumerate(q)
        ]
        o = mesh(
            "_iris",
            V,
            [[0, 1, 2, 3]],
            mat.plain("iris", (0.03, 0.03, 0.034), 0.38)
            if i == 0
            else bpy.data.materials["iris"],
            False,
        )
        o.parent = E
    L("_void", [(1e-5, 0.0060), (0.0104, 0.0060), (0.0104, 0.0190)], BK, seg=64)

    def onlens(O):
        for o in O:
            o.parent = E

    onlens(
        ring_text(
            ["∞" if 0 else "inf", "10", "5", "3", "2", "1.5", "1.2", "1"],
            0.02533,
            0.0021,
            WH,
            z=0.0112,
            a0=110,
            step=26,
            flip=-1,
        )
    )
    onlens(
        ring_text(
            ["16", "11", "8", "5.6", "4", "2.8", "2"],
            0.02205,
            0.0020,
            WH,
            z=0.0265,
            a0=128,
            step=15,
            flip=-1,
        )
    )
    onlens(
        ring_text(
            ["16", "8", "4", "|", "4", "8", "16"],
            0.02435,
            0.0019,
            WH,
            z=0.0064,
            a0=126,
            step=12,
            flip=-1,
        )
    )
    o = lathe(
        "red_dot",
        [(1e-5, 0), (0.0011, 0), (0.0009, 0.0005, 0.0003), (1e-5, 0.0006)],
        RD,
        seg=24,
    )
    o.parent = E
    o.matrix_local = (
        Matrix.Rotation(math.radians(90), 4, "Z")
        @ Matrix.Translation((0.0224, 0, 0.0228))
        @ Matrix.Rotation(math.radians(90), 4, "Y")
    )
    s = " f/2  50 mm   No. 204817   "
    O = []  # engraving around the front ring
    for i, ch in enumerate(s):
        if ch == " ":
            continue
        o = text(ch, 0.0021, WH)
        a = math.radians(200 - i * 8.4)
        o.matrix_world = (
            Matrix.Rotation(a, 4, "Z")
            @ Matrix.Translation((0.0181, 0, 0.03365))
            @ Matrix.Rotation(math.radians(-90), 4, "Z")
        )
        O.append(o)
    onlens(O)
    # focus tab
    o = extrude(
        "tab",
        outline(
            [
                (-0.005, 0, 0.001),
                (0.005, 0, 0.001),
                (0.0032, 0.0075, 0.002),
                (-0.0032, 0.0075, 0.002),
            ],
            6,
        ),
        0.0045,
        PB,
        0.0006,
    )
    o.parent = E
    o.matrix_local = (
        Matrix.Rotation(math.radians(-90), 4, "Z")
        @ Matrix.Translation((0.0250, 0, 0.0146))
        @ Matrix.Rotation(math.radians(-90), 4, "Z")
    )


def controls(rng, PA, BK, CH, SL, WH):
    zt = 0.0705

    def dial(n, x, y, r, h, m, k, z=zt, **kw):
        return put(
            lathe(
                n,
                [
                    (1e-5, 0),
                    (r, 0),
                    (r, h, 0.0005),
                    (r - 0.0010, h + 0.0005, 0.0004),
                    (r - 0.0013, h + 0.0003, 0.0002),
                    (1e-5, h + 0.0003),
                ],
                m,
                knurl=(0.0004, h - 0.0002, k, 0.00035),
            ),
            (x, y, z),
        )

    dial("speed_dial", 0.0405, 0.0015, 0.0082, 0.0050, PA, 54)
    for o in ring_text(
        ["B", "1", "2", "4", "8", "15", "30", "60", "125", "250", "500"],
        0.0052,
        0.0020,
        WH,
        z=0,
        face="up",
        a0=60,
        flip=-1,
    ):
        o.location += Vector((0.0405, 0.0015, zt + 0.00533))
    put(
        lathe(
            "speed_hub",
            [(1e-5, 0), (0.0024, 0), (0.0024, 0.0007, 0.0002), (1e-5, 0.0008)],
            CH,
            seg=48,
        ),
        (0.0405, 0.0015, zt + 0.0053),
    )
    put(
        lathe(
            "index",
            [(1e-5, 0), (0.0007, 0), (0.0006, 0.0003, 0.0002), (1e-5, 0.0003)],
            WH,
            seg=20,
        ),
        (0.0312, -0.004, zt),
    )
    put(
        lathe(
            "adv_base",
            [
                (1e-5, 0),
                (0.0088, 0),
                (0.0088, 0.0018, 0.0004),
                (0.0080, 0.0022, 0.0003),
                (1e-5, 0.0022),
            ],
            PA,
            seg=96,
        ),
        (0.0580, 0.0010, zt),
    )
    put(
        lathe(
            "release_collar",
            [
                (0.0030, 0),
                (0.0048, 0),
                (0.0045, 0.0036, 0.0004),
                (0.0036, 0.0038, 0.0003),
                (0.0032, 0.0022),
            ],
            CH,
            seg=64,
        ),
        (0.0580, 0.0010, zt + 0.0040),
    )
    put(
        lathe(
            "release",
            [
                (1e-5, 0.0),
                (0.0031, 0),
                (0.0031, 0.0030, 0.0006),
                (0.0012, 0.0028, 0.0004),
                (0.0010, 0.0018),
                (1e-5, 0.0018),
            ],
            SL,
            seg=64,
        ),
        (0.0580, 0.0010, zt + 0.0040),
    )
    lv = outline(
        [
            (-0.0085, -0.0060, 0.0059),
            (0.0080, -0.0080, 0.0060),
            (0.0075, 0.0050, 0.004),
            (-0.002, 0.0095, 0.004),
            (-0.0085, 0.0060, 0.005),
        ],
        8,
    )
    put(extrude("adv_plate", lv, 0.0018, PA, 0.0005), (0.0580, 0.0010, zt + 0.0022))
    a = np.linspace(-0.2, 1.15, 16)
    R1 = 0.0098 + a * 0.0050
    arm = np.concatenate(
        [
            np.stack([np.cos(a) * R1, np.sin(a) * R1], 1),
            np.stack(
                [
                    np.cos(a[::-1])
                    * (R1[::-1] - 0.0042 * (1 - 0.35 * np.clip(a[::-1], 0, 1))),
                    np.sin(a[::-1])
                    * (R1[::-1] - 0.0042 * (1 - 0.35 * np.clip(a[::-1], 0, 1))),
                ],
                1,
            ),
        ]
    )
    put(
        extrude("adv_arm", arm, 0.0030, PA, 0.0006),
        (0.0580, 0.0010, zt + 0.0016),
        (0, 0, 28),
    )
    dial("rewind", -0.0580, 0.0005, 0.0098, 0.0056, PA, 60)
    put(
        lathe(
            "rewind_post",
            [(1e-5, 0), (0.0030, 0), (0.0030, 0.0016, 0.0004), (1e-5, 0.0017)],
            CH,
            seg=48,
        ),
        (-0.0580, 0.0005, zt + 0.0054),
    )
    put(
        extrude(
            "crank",
            outline(
                [
                    (-0.0082, -0.0016, 0.0015),
                    (0.0080, -0.0022, 0.0020),
                    (0.0080, 0.0022, 0.0020),
                    (-0.0082, 0.0016, 0.0015),
                ],
                6,
            ),
            0.0011,
            SL,
            0.0003,
        ),
        (-0.0580, 0.0005, zt + 0.0064),
        (0, 0, 35),
    )
    q = math.radians(35)
    put(
        lathe(
            "crank_knob",
            [(1e-5, 0), (0.0021, 0), (0.0024, 0.0030, 0.0006), (1e-5, 0.0033)],
            PA,
            seg=48,
        ),
        (-0.0580 - 0.0068 * math.cos(q), 0.0005 - 0.0068 * math.sin(q), zt + 0.0074),
    )
    # accessory shoe
    zs = 0.0745
    put(
        rbox("shoe_base", (0.0205, 0.0185, 0.0010), CH, 0.0002),
        (-0.011, 0.0015, zs + 0.0004),
    )
    for s in (-1, 1):
        put(
            rbox("shoe_wall", (0.0012, 0.0180, 0.0026), CH, 0.0004),
            (-0.011 + s * 0.0099, 0.0015, zs + 0.0016),
        )
        put(
            rbox("shoe_lip", (0.0036, 0.0180, 0.0008), CH, 0.0003),
            (-0.011 + s * 0.0084, 0.0015, zs + 0.0028),
        )
    for x, y in ((-0.016, -0.004), (-0.006, -0.004), (-0.016, 0.007), (-0.006, 0.007)):
        put(
            lathe(
                "screw",
                [(1e-5, 0), (0.0013, 0), (0.0011, 0.0004, 0.0002), (1e-5, 0.0005)],
                SL,
                seg=32,
            ),
            (x, y, zs + 0.0007),
        )
        put(
            rbox("screw_slot", (0.0024, 0.00035, 0.0002), BK, 0),
            (x, y, zs + 0.00118),
            (0, 0, rng.uniform(0, 180)),
        )
    # body screws, self timer, strap lugs
    for x, z in (
        (-0.055, 0.0610),
        (0.0560, 0.0610),
        (-0.0600, 0.0030),
        (0.0600, 0.0030),
    ):
        put(
            lathe(
                "screw",
                [(1e-5, 0), (0.0013, 0), (0.0011, 0.0004, 0.0002), (1e-5, 0.0005)],
                SL,
                seg=32,
            ),
            (x, -0.0162, z),
            (90, 0, 0),
        )
        put(
            rbox("screw_slot", (0.0024, 0.0002, 0.00035), BK, 0),
            (x, -0.0167, z),
            (0, rng.uniform(0, 180), 0),
        )
    put(
        lathe(
            "timer_hub",
            [
                (1e-5, 0),
                (0.0058, 0),
                (0.0058, 0.0016, 0.0004),
                (0.0040, 0.0030, 0.0004),
                (1e-5, 0.0032),
            ],
            CH,
            seg=80,
        ),
        (-0.0385, -0.0154, 0.0420),
        (90, 0, 0),
    )
    put(
        extrude(
            "timer_arm",
            outline(
                [
                    (-0.0021, 0.001, 0.0015),
                    (0.0021, 0.001, 0.0015),
                    (0.0030, -0.0170, 0.0028),
                    (-0.0030, -0.0170, 0.0028),
                ],
                7,
            ),
            0.0018,
            PA,
            0.0005,
        ),
        (-0.0385, -0.0175, 0.0420),
        (90, 0, 0),
    )
    for s in (-1, 1):
        put(
            lathe(
                "lug",
                [
                    (1e-5, 0),
                    (0.0034, 0),
                    (0.0034, 0.0012, 0.0004),
                    (0.0016, 0.0018, 0.0004),
                    (0.0016, 0.0034, 0.0003),
                    (0.0026, 0.0040, 0.0004),
                    (1e-5, 0.0044),
                ],
                CH,
                seg=48,
            ),
            (s * 0.0683, 0, 0.0530),
            (0, s * 90, 0),
        )
        a = np.linspace(0, 2 * math.pi * 0.97, 50)
        tube(
            "split_ring",
            np.stack(
                [0 * a + s * 0.0710, np.sin(a) * 0.0050, 0.0482 + np.cos(a) * 0.0050], 1
            )
            + np.stack([s * a * 0.00016, 0 * a, 0 * a], 1),
            0.00045,
            SL,
            10,
        )


def straps():
    LB = mat.leather("strap_leather", (0.105, 0.045, 0.018), 0.62)

    def strap(K, n=260, w=0.0095, th=0.0019):
        K = np.array(K, float)
        from scipy.interpolate import CubicSpline

        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K[:, :3], axis=0), axis=1))]
        C = CubicSpline(s, K)
        u = np.linspace(0, s[-1], n)
        q = C(u)
        P = q[:, :3]
        T = np.gradient(P, axis=0)
        T /= np.linalg.norm(T, axis=1, keepdims=True)
        tw = q[:, 3]
        X = np.cross(T, UP)
        X /= np.linalg.norm(X, axis=1, keepdims=True)
        Y = np.cross(X, T)
        X2 = X * np.cos(tw)[:, None] + Y * np.sin(tw)[:, None]
        Y2 = np.cross(X2, T)
        sec = outline(
            [
                (-w / 2, -th / 2, th * 0.45),
                (w / 2, -th / 2, th * 0.45),
                (w / 2, th / 2, th * 0.45),
                (-w / 2, th / 2, th * 0.45),
            ],
            4,
        )
        V = (
            P[:, None] + sec[None, :, :1] * X2[:, None] + sec[None, :, 1:] * Y2[:, None]
        ).reshape(-1, 3)
        mesh("strap", V, gridf(len(sec), n, wrap=True), LB)
        st = np.arange(4, n - 3)
        D = np.stack(
            [
                P[st]
                + X2[st] * (w / 2 - 0.0012) * g
                + Y2[st] * (-th / 2 - 0.0001) * sgn
                for g in (-1, 1)
                for sgn in (-1, 1)
            ],
            0,
        ).reshape(-1, 3)
        TT = np.tile(T[st], (4, 1))
        TH = (
            mat.plain("thread", (0.52, 0.42, 0.28), 0.8)
            if "thread" not in bpy.data.materials
            else bpy.data.materials["thread"]
        )
        sg = lathe(
            "stitch",
            [
                (1e-5, -0.0008),
                (0.00022, -0.0006, 0.0002),
                (0.00022, 0.0006, 0.0002),
                (1e-5, 0.0008),
            ],
            TH,
            seg=8,
        )
        n_ = len(D)
        scatter("stitches", D, align(TT), np.ones((n_, 3)), [sg])

    strap(
        [
            (0.0712, 0.0, 0.0432, 1.45),
            (0.078, 0.002, 0.030, 1.2),
            (0.092, 0.008, 0.0075, 0.35),
            (0.112, 0.030, 0.0016, 0),
            (0.105, 0.075, 0.0016, 0),
            (0.050, 0.100, 0.0016, 0),
            (-0.02, 0.092, 0.0018, 0),
            (-0.075, 0.105, 0.0016, 0),
            (-0.135, 0.090, 0.0016, 0),
            (-0.150, 0.045, 0.0016, 0),
            (-0.118, 0.012, 0.0040, -0.2),
            (-0.083, 0.001, 0.026, -1.1),
            (-0.0712, 0.0, 0.0432, -1.45),
        ]
    )


def film(BK):
    FC = bpy.data.objects.new("cassette", None)
    link(FC)
    FC.location = (0.083, -0.066, 0.0131)
    FC.rotation_euler = (math.radians(90), 0, math.radians(-22))
    m, t, o = mat.new("label")
    co = t.obj()
    z = t.xyz(co)[2]
    c = t.mix(t.rng(z, 0.0145, 0.0146), (0.60, 0.36, 0.045), (0.055, 0.055, 0.06))
    c = t.mix(
        t.mul(t.rng(z, 0.0118, 0.0119), t.rng(z, 0.0146, 0.0145)), c, (0.66, 0.64, 0.58)
    )
    c = t.tone(c, 0.4, co, 90, 0.75, 1.2)
    e = t.mul(t.rng(t.noise(co, 260, 7, 0.75), 0.62, 0.66), 0.9)
    mat.fin(
        t,
        o,
        t.mix(e, c, (0.55, 0.54, 0.52)),
        t.rng(t.noise(co, 120, 6), 0.3, 0.7, 0.28, 0.45),
        t.bump(t.noise(co, 90, 5), 0.12, 0.0004),
        Metallic=t.mul(e, 1.0),
    )
    for n, P, mm in (
        ("can", [(0.0124, -0.0175), (0.0124, 0.0175)], m),
        (
            "cap1",
            [
                (1e-5, 0.0186),
                (0.0080, 0.0186),
                (0.0084, 0.0180),
                (0.0116, 0.0182, 0.0003),
                (0.0130, 0.0190, 0.0005),
                (0.0130, 0.0172, 0.0003),
                (0.0124, 0.0170),
            ],
            BK,
        ),
        (
            "cap2",
            [
                (1e-5, -0.0186),
                (0.0080, -0.0186),
                (0.0084, -0.0180),
                (0.0116, -0.0182, 0.0003),
                (0.0130, -0.0190, 0.0005),
                (0.0130, -0.0172, 0.0003),
                (0.0124, -0.0170),
            ],
            BK,
        ),
        (
            "spool",
            [
                (0.0030, 0.0180),
                (0.0058, 0.0180),
                (0.0058, 0.0232, 0.0006),
                (0.0040, 0.0232, 0.0004),
                (0.0038, 0.0190),
            ],
            BK,
        ),
    ):
        o = lathe(n, P, mm, seg=96)
        o.parent = FC
    for tx, sz, an, z0, mm in (
        ("135-36", 0.0070, 112, -0.005, BK),
        ("ISO 400", 0.0036, 140, -0.0085, BK),
        ("36 EXP.", 0.0026, 155, -0.0085, BK),
    ):
        o = text(tx, sz, mm)
        a = math.radians(an)
        X = Vector((0, 0, 1))
        Z = Vector((math.cos(a), math.sin(a), 0))
        Y = Z.cross(X)
        M = Matrix((X, Y, Z)).transposed().to_4x4()
        M.translation = Z * 0.01262 + Vector((0, 0, z0 + 0.0))
        o.parent = FC
        o.matrix_local = M
    m, t, o = mat.new("film")
    co = t.obj()
    mat.fin(
        t,
        o,
        t.tone(t.mix(0.0, (0.075, 0.030, 0.022), (0, 0, 0)), 0.4, co, 60, 0.7, 1.3),
        t.rng(t.noise(co, 100, 5), 0.3, 0.7, 0.12, 0.28),
        None,
        **{"Coat Weight": 0.4},
    )
    # leader with punched sprocket holes: strip built from cells
    W_ = 0.0349
    xs = []
    pitch = 0.00475
    V = []
    F = []
    n = 17

    def bend(x):
        return np.array([0.0015 + x, -0.01285 + 0.0075 * (x / 0.08) ** 2.2])

    ys = [-W_ / 2, -0.01555, -0.0127, 0.0127, 0.01555, W_ / 2]
    for i in range(n):
        for a, b, hole in ((0, 0.35, 0), (0.35, 0.77, 1), (0.77, 1, 0)):
            for j in range(5):
                if hole and j in (1, 3):
                    continue
                p0, p1 = bend((i + a) * pitch), bend((i + b) * pitch)
                k = len(V)
                V += [
                    (p0[0], p0[1], ys[j]),
                    (p1[0], p1[1], ys[j]),
                    (p1[0], p1[1], ys[j + 1]),
                    (p0[0], p0[1], ys[j + 1]),
                ]
                F.append([k, k + 1, k + 2, k + 3])
    o = mesh("leader", V, F, m, True)
    o.parent = FC
    s = o.modifiers.new("s", "SOLIDIFY")
    s.thickness = 0.00014


def table(rng):
    WD = mat.wood(
        "table",
        (0.050, 0.024, 0.011),
        (0.205, 0.105, 0.048),
        0.40,
        axis=0,
        s=1.0,
        plank="board",
    )
    y = -0.55
    i = 0
    while y < 1.2:
        w = 0.118 + 0.02 * math.sin(i * 2.3)
        o = rbox("board", (2.4, w - 0.0012, 0.03), WD, 0.0016, 3)
        put(
            o,
            (0.1 * math.sin(i * 5.1), y + w / 2, -0.0151 + 0.0002 * math.sin(i * 3.0)),
        )
        o.data.attributes.new("board", "FLOAT", "POINT").data.foreach_set(
            "value", np.full(len(o.data.vertices), (i * 0.618) % 1, np.float32)
        )
        y += w
        i += 1
    # dust and crumbs on the table
    p = np.stack(
        [
            rng.uniform(-0.3, 0.3, 900),
            rng.uniform(-0.25, 0.3, 900),
            np.full(900, 0.0002),
        ],
        1,
    )
    s = rng.uniform(0.00003, 0.00015, 900)
    sp = lathe(
        "_speck",
        [(1e-5, -1), (0.8, -0.6), (1, 0), (0.7, 0.7), (1e-5, 1)],
        mat.plain("dust", (0.30, 0.27, 0.23), 0.9),
        seg=7,
    )
    scatter(
        "_dust",
        p,
        rng.uniform(0, 6, (900, 3)),
        np.stack([s, s * rng.uniform(0.4, 1, 900), s * 0.6], 1),
        [sp],
    )


def light():
    rig.room(s=0.35)
    for i in range(2):
        for j in range(3):
            rig.area(
                (-0.62 + 0.10 * i, 0.52 - 0.42 * i + 0.0, 0.38 + 0.30 * j),
                (0, 0, 0.03),
                (0.37, 0.26),
                9.0,
                (0.80, 0.90, 1.0),
            )  # six window panes
    rig.area((0.9, -0.35, 0.55), (0, 0, 0.04), (0.5, 0.5), 1.6, (1, 0.72, 0.46))
    rig.area((0.15, -1.1, 0.9), (0, 0, 0.03), (0.9, 0.25), 1.5, (0.9, 0.95, 1))
