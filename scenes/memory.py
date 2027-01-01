# SPDX-License-Identifier: GPL-3.0-or-later

"""The Last Minute of 1999 • a tiny desktop at the end of the millennium."""

import math
import random

import bpy
import numpy as np
from mathutils import Vector

from kit import geo as G
from kit import mat, rig

CAMS = {
    "hero": {
        "loc": (0.596, -1.833, 0.895),
        "target": (-0.01, -0.016, 0.205),
        "lens": 48.9,
        "fstop": 4.6,
        "focus": (-0.05, -0.146, 0.194),
    },
    "disk": {
        "loc": (-0.436, -0.642, 0.322),
        "target": (-0.406, -0.315, 0.012),
        "lens": 68,
        "fstop": 12,
        "focus": (-0.426, -0.335, 0.013),
    },
    "screen": {
        "loc": (0.184, -0.825, 0.375),
        "target": (-0.057, -0.098, 0.237),
        "lens": 46.5,
        "fstop": 5.6,
        "focus": (-0.047, -0.115, 0.24),
    },
}
ASPECT = 1.55
DEVELOP = {"ev": -0.24, "grain": 0.009, "bloom": 0.24, "vig": 0.36}
MUST_SEE = {
    "hero": ("Tube", "Keyboard", "Faceplate", "Mug"),
    "screen": ("Tube", "CRT"),
    "disk": ("Floppy.002", "Label.002"),
}
CONTACT = {"Keyboard": 0, "Mug": 0, "Swivel": 0, "Foot": 0, "Mousepad": 0}
REVIEW_REGIONS = {
    "hero": {
        "CRT与键盘": (0.264, 0.268, 0.611, 0.875),
        "日历与机箱": (0.655, 0.135, 0.92, 0.72),
        "灯光与茶杯": (0.055, 0.09, 0.29, 0.81),
        "鼠标与笔记": (0.608, 0.705, 0.995, 0.994),
        "窗框与烟火": (0.23, 0, 0.754, 0.248),
    },
    "screen": {
        "磷光管": (0.235, 0.265, 0.745, 0.663),
        "品牌与时钟": (0.175, 0.655, 0.86, 0.955),
        "机壳": (0.652, 0.027, 0.936, 0.357),
    },
    "disk": {
        "标签": (0.13, 0.23, 0.672, 0.83),
        "金属滑盖": (0.116, 0.074, 0.618, 0.416),
        "周围物件": (0.568, 0.37, 0.986, 0.893),
    },
}
SIZES = {"Keyboard": (0.461, 0.158, 0.023), "Tower": (0.188, 0.397, 0.416)}
LESSON_TAGS = ("memory", "lettering", "wood", "lighting")
front = (90, 0, 0)


def box(n, x, y, z, w, d, h, m, b=0.002, rot=(0, 0, 0)):
    return G.put(G.rbox(n, (w, d, h), m, b, 4), (x, y, z), rot)


def txt(s, x, y, z, h, m, rot=front):
    return G.put(G.text(s, h, m, h=0.000035), (x, y, z), rot)


def disc(n, x, y, z, r, h, m, rot=front, b=0.001):
    return G.put(
        G.lathe(n, [(0.000001, 0), (r, 0, b), (r, h, b), (0.000001, h)], m, seg=72),
        (x, y, z),
        rot,
    )


def rod(n, start, end, r, m):
    p = Vector(start)
    q = Vector(end)
    h = (q - p).length
    o = disc(n, *p, r, h, m, (0, 0, 0), b=min(r * 0.22, h * 0.18))
    o.rotation_euler = (q - p).to_track_quat("Z", "Y").to_euler()
    return o


def cable(P, r, m):
    from scipy.interpolate import PchipInterpolator

    return G.tube(
        "Cord",
        PchipInterpolator(np.arange(len(P)), P, axis=0)(
            np.linspace(0, len(P) - 1, 100)
        ),
        r,
        m,
    )


def glow(name, c, p):
    m, t, o = mat.new(name)
    t.l.new(t("Emission", {"Color": (*c, 1), "Strength": p}).outputs[0], o.inputs[0])
    return m


def lit(name, c, p, xyz, r):
    l = bpy.data.lights.new(name, "POINT")
    l.energy = p
    l.color = c
    l.shadow_soft_size = r
    ob = G.link(bpy.data.objects.new(name, l))
    ob.location = xyz


def pixels():
    """An original miniature desktop OS. All raster art is generated in memory."""
    h, w = 216, 288
    u, v = np.meshgrid(np.arange(w), np.arange(h))
    frame = np.zeros((h, w, 3))
    frame[:, :, :] = np.interp(v[:, :], (0, 75, 143, 216), (0.008, 0.043, 0.83, 0.04))[
        :, :, None
    ]
    frame[:, :, 1] = np.interp(v, (0, 70, 145, 216), (0.019, 0.14, 0.198, 0.09))
    frame[:, :, 2] = np.interp(v, (0, 50, 150, 216), (0.09, 0.54, 0.35, 0.02))

    def rect(x, y, a, b, c):
        frame[y : y + b, x : x + a] = c

    def circle(x, y, r, c):
        frame[(u - x) ** 2 + (v - y) ** 2 <= r**2] = c

    r = random.Random(542)
    ash = (0.44, 0.49, 0.51)
    snow = (0.85, 0.93, 0.86)
    blue = (0.002, 0.026, 0.347)
    deep = (0.002, 0.003, 0.018)
    sun = (0.89, 0.64, 0.22)
    # Moon, clustered stars, distant pixel peaks and pine trees.
    for i in range(132):
        x, y = r.randint(2, w - 4), r.randint(2, 107)
        if x < 37:
            continue
        if i % 15 == 0:
            rect(x - 1, y, 3, 1, ash)
            rect(x, y - 1, 1, 3, ash)
        rect(x, y, 1, 1, snow)
    shadow = frame.copy()
    circle(218, 37, 19, (0.72, 0.97, 1))
    darkside = (u - 211) ** 2 + (v - 32) ** 2 <= 15**2
    frame[darkside] = shadow[darkside]
    for i, colour in enumerate(
        [(0.119, 0.067, 0.37), (0.037, 0.046, 0.233), (0.007, 0.014, 0.073)]
    ):
        ybase = 122 + i * 24
        prev = ybase
        for x in range(w):
            f = ybase + 18 * math.sin(x * 0.042 + i) + 7 * math.sin(x * 0.109 + i * 7)
            prev = prev + max(-2, min(2, int(f - prev) + r.randint(-1, 1)))
            rect(x, prev, 1, h - prev, colour)
            if i == 2 and r.random() < 0.2:
                tall = r.randint(5, 24)
                for H in range(tall):
                    a = H // 6
                    if x - a > 0:
                        rect(x - a, prev - tall + H, 2 * a + 1, 1, colour)

    def bevel(x, y, a, b, c):
        rect(x, y, a, b, deep)
        rect(x, y, a - 1, b - 1, snow)
        rect(x + 1, y + 1, a - 2, b - 2, (0.126, 0.154, 0.158))
        rect(x + 1, y + 1, a - 3, b - 3, c)

    # Desktop shortcuts
    for i in range(5):
        x, y = 10, 10 + i * 34
        if i == 0:
            bevel(x, y, 17, 14, ash)
            rect(x + 2, y + 2, 12, 8, blue)
            rect(x + 4, y + 4, 8, 4, (0.035, 0.36, 0.38))
            rect(x - 1, y + 14, 18, 3, ash)
        elif i == 1:
            rect(x, y, 16, 16, blue)
            rect(x + 3, y, 9, 8, ash)
            rect(x + 2, y + 10, 11, 6, snow)
        elif i == 3:
            circle(x + 8, y + 8, 8, (0.1, 0.18, 0.85))
            circle(x + 7, y + 5, 4, (0.05, 0.63, 0.15))
            circle(x + 11, y + 11, 3, (0.17, 0.75, 0.25))
        else:
            rect(x, y + 2, 9, 4, sun)
            rect(x, y + 5, 16, 11, sun)
            rect(x, y + 6, 16, 1, snow)
    bitmap = {
        "C": [14, 17, 16, 16, 16, 17, 14],
        "D": [30, 17, 17, 17, 17, 17, 30],
        "K": [17, 18, 20, 24, 20, 18, 17],
        "F": [31, 16, 16, 30, 16, 16, 16],
        "0": [14, 17, 19, 21, 25, 17, 14],
        "1": [4, 12, 4, 4, 4, 4, 14],
        "2": [14, 17, 1, 2, 4, 8, 31],
        "3": [30, 1, 1, 14, 1, 1, 30],
        "4": [2, 6, 10, 18, 31, 2, 2],
        "5": [31, 16, 16, 30, 1, 1, 30],
        "9": [14, 17, 17, 15, 1, 1, 14],
        "%": [25, 25, 2, 4, 8, 19, 19],
        ":": [0, 4, 4, 0, 4, 4, 0],
        "I": [14, 4, 4, 4, 4, 4, 14],
        "N": [17, 25, 21, 21, 19, 17, 17],
        "S": [15, 16, 16, 14, 1, 1, 30],
        "T": [31, 4, 4, 4, 4, 4, 4],
        "A": [14, 17, 17, 31, 17, 17, 17],
        "L": [16, 16, 16, 16, 16, 16, 31],
        "G": [14, 17, 16, 23, 17, 17, 14],
        ".": [0, 0, 0, 0, 0, 0, 4],
        "Y": [17, 17, 17, 10, 4, 4, 4],
        "E": [31, 16, 16, 30, 16, 16, 31],
        "R": [30, 17, 17, 30, 20, 18, 17],
        "P": [30, 17, 17, 30, 16, 16, 16],
        "U": [17, 17, 17, 17, 17, 17, 14],
        "M": [17, 27, 21, 17, 17, 17, 17],
        "W": [17, 17, 17, 21, 21, 21, 10],
    }

    def lettering(x, y, s, c, k=1):
        for n, ch in enumerate(s):
            for j, row in enumerate(bitmap.get(ch, [])):
                for i in range(5):
                    if row & (16 >> i):
                        rect(x + (n * 6 + i) * k, y + j * k, k, k, c)

    for i, name in enumerate(("PC", "DISK", "FILES", "NET", "GAMES")):
        x = 19 - len(name) * 3
        lettering(x + 1, 30 + i * 34, name, deep)
        lettering(x, 29 + i * 34, name, snow)
    bevel(41, 65, 214, 75, ash)
    rect(43, 67, 209, 13, blue)
    lettering(48, 70, "SYSTEM INSTALLER", snow)
    bevel(238, 69, 11, 9, ash)
    for i in range(5):
        rect(240 + i, 70 + i, 2, 1, deep)
        rect(240 + i, 74 - i, 2, 1, deep)
    lettering(55, 90, "INSTALLING 2000", deep, 2)
    rect(56, 112, 141, 15, snow)
    rect(56, 112, 140, 14, deep)
    rect(57, 113, 139, 13, ash)
    for k in range(19):
        rect(58 + k * 7, 114, 6, 11, blue)
    rect(191, 114, 4, 11, blue)
    lettering(206, 113, "99%", deep, 2)
    for i in range(11):
        rect(184, 131 + i, 1 + i, 1, deep)
        if i > 1:
            rect(185, 131 + i, i - 1, 1, snow)
    rect(188, 141, 3, 5, snow)
    rect(0, 200, 288, 16, ash)
    rect(0, 199, 288, 1, snow)
    bevel(2, 202, 42, 13, ash)
    rect(5, 205, 7, 7, blue)
    rect(6, 206, 3, 3, sun)
    lettering(14, 205, "START", deep)
    bevel(46, 202, 104, 13, (0.53, 0.59, 0.61))
    lettering(50, 205, "SYSTEM INSTALLER", deep)
    lettering(253, 205, "23:59", deep)
    # Simulate separated phosphor triads and reduced current between scan lines.
    from scipy.ndimage import gaussian_filter

    edge = np.clip(
        1.03
        - 0.11 * ((u - w / 2) ** 2 / (w / 2) ** 2 + (v - h / 2) ** 2 / (h / 2) ** 2),
        0.7,
        1,
    )
    dx = np.maximum(0, np.abs(u - (w - 1) * 0.5) - (w / 2 - 7))
    dy = np.maximum(0, np.abs(v - (h - 1) * 0.5) - (h / 2 - 7))
    edge *= np.clip((7 - np.sqrt(dx * dx + dy * dy)) / 1.8, 0, 1)
    a = np.repeat(np.repeat((frame * edge[:, :, None])[::-1], 4, 0), 3, 1)
    a[3::4] *= 0.60
    for channel in range(3):
        a[:, channel::3, channel] *= 1.12
    a = gaussian_filter(a, (0.64, 0.60, 0))
    a += 0.035 * gaussian_filter(a, (3, 3, 0))
    rgba = np.concatenate([a, np.ones((*a.shape[:2], 1))], axis=2)
    im = bpy.data.images.new(
        "Last minute of 1999",
        width=w * 3,
        height=h * 4,
        float_buffer=False,
        alpha=False,
    )
    im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(rgba.astype("f").ravel())
    im.update()
    im.pack()
    m, t, o = mat.new("Phosphor")
    node = t("TexImage", {0: t("TexCoord").outputs["UV"]})
    node.image = im
    node.interpolation = "Linear"
    mat.fin(
        t,
        o,
        t.mix(t.noise(t.obj(), 75, 3), (0.004, 0.007, 0.011), (0.006, 0.009, 0.014)),
        t.rng(t.noise(t.obj(), 35, 4), 0.1, 0.9, 0.092, 0.135),
        Emission_Color=node.outputs[0],
        Emission_Strength=2.25,
        Coat_Weight=0.12,
        Coat_Roughness=0.085,
    )
    return m


def crt(X):
    x, y = np.meshgrid(np.linspace(-1, 1, 65), np.linspace(-1, 1, 49))
    # A slight barrel-shaped edge and convex CRT face.
    verts = np.stack(
        [
            X + x * (0.174 - 0.003 * y * y),
            -0.0825 - 0.011 * (1 - 0.49 * (x * x + y * y)),
            0.26 + y * (0.1305 - 0.002 * x * x),
        ],
        -1,
    )
    m = G.mesh("Tube", verts, G.gridf(65, 49), pixels()).data
    uv = m.uv_layers.new()
    points = np.stack([(x + 1) * 0.5, (y + 1) * 0.5], axis=-1).reshape(-1, 2)
    topo = G.gridf(65, 49).ravel()
    uv.data.foreach_set("uv", points[topo].astype("f").ravel())


def bezel(name, x, profile, material):
    # Cross section swept around the four rounded edges. The front bezel is hollow.
    P = []
    for width, height, r, y, z in profile:
        a, b = width * 0.5, height * 0.5
        rect = G.outline([(-a, -b, r), (a, -b, r), (a, b, r), (-a, b, r)], seg=14)
        P.extend((x + u, y, z + v) for u, v in rect)
    return G.mesh(name, P, G.gridf(len(rect), len(profile), wrap=True), material)


def night():
    from scipy.ndimage import gaussian_filter

    r = random.Random(999)
    w, h = 2400, 1200
    scale = 1600
    sky = np.zeros((h, w, 3), dtype=np.float32)
    yy, xx = np.ogrid[0:h, 0:w]
    for i, c in enumerate((0.015, 0.038, 0.12)):
        sky[:, :, i] = c * np.exp(-yy / 440)
    for x, z, size, count, tint in [
        (-0.563, 0.486, 0.125, 110, (1, 0.33, 0.105)),
        (-0.392, 0.412, 0.066, 42, (0.25, 0.5, 1)),
        (-0.067, 0.559, 0.059, 64, (1, 0.15, 0.08)),
        (0.251, 0.488, 0.093, 106, (0.92, 0.56, 0.25)),
        (0.515, 0.433, 0.049, 33, (0.62, 0.16, 0.087)),
        (0.119, 0.34, 0.065, 71, (0.18, 0.56, 1)),
    ]:
        cx, cy = int((x + 0.75) * scale), int(z * scale)
        rad = size * scale
        rgb = np.array(tint)
        fog = np.exp(-((yy - cy) ** 2 + (xx - cx) ** 2) / (rad * 0.85) ** 2)
        sky += fog[:, :, None] * rgb * 0.047
        for k in range(count):
            a = r.uniform(0, 2 * math.pi)
            sz = (
                rad * math.sqrt(1 - r.uniform(-0.95, 0.95) ** 2) * r.uniform(0.68, 1.16)
            )
            f = np.linspace(r.uniform(0.14, 0.45), 1, 120)
            xi = (cx + sz * math.cos(a) * f).astype(int)
            yi = (cy + sz * math.sin(a) * f - f**3 * rad * 0.17).astype(int)
            lum = 10 ** r.uniform(-0.5, 0.52)
            sky[yi, xi, :] += rgb * (f**2)[:, None] * lum
            for i in range(12):
                z0 = r.randrange(36, 119)
                x0 = xi[z0] + r.randint(-3, 3)
                y0 = yi[z0] - r.randint(1, 9)
                sky[y0 : y0 + 2, x0 : x0 + 2] += rgb * lum * r.random() * 0.45
            if r.random() < 0.62:
                sky[yi[-1] - 2 : yi[-1] + 2, xi[-1] - 2 : xi[-1] + 2] += rgb * lum * 1.8
    for layer in range(2):
        x = 0
        while x < w:
            a = r.randint(36, 114)
            b = r.randint(300, 606) - layer * 83
            sky[:b, x : x + a] = np.array((0.003, 0.008, 0.033)) * (1.0 - 0.45 * layer)
            for X in range(x + 5, min(w - 3, x + a - 9), 10):
                for Y in range(143, b - 10, 13):
                    if r.random() < 0.19:
                        sky[Y : Y + 5, X : X + 4, :] = r.uniform(0.07, 1.54) * np.array(
                            r.choice([(1, 0.5, 0.13), (0.12, 0.56, 1), (1, 0.28, 0.1)])
                        )
            if r.random() < 0.4:
                sky[b : b + 42, x + 14 : x + 17] = 0
                sky[b + 41 : b + 46, x + 14 : x + 18] = (0.8, 0.01, 0.01)
            x += a
    sky = gaussian_filter(sky, (1.4, 1.4, 0)) + 0.24 * gaussian_filter(sky, (8, 8, 0))
    rgba = np.concatenate([np.sqrt(np.maximum(0, sky)), np.ones((h, w, 1))], axis=-1)
    im = bpy.data.images.new(
        "First fireworks", width=w, height=h, float_buffer=False, alpha=False
    )
    im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(rgba.astype("f").ravel())
    im.update()
    im.pack()
    m, t, o = mat.new("Midnight skyline")
    node = t("TexImage", {0: t("TexCoord").outputs["UV"]})
    node.image = im
    colour = t(
        "VectorMath", {0: node.outputs[0], 1: node.outputs[0]}, operation="MULTIPLY"
    ).outputs[0]
    t.l.new(t("Emission", {"Color": colour, "Strength": 2.2}).outputs[0], o.inputs[0])
    ob = G.mesh(
        "Outside",
        [
            (-0.75, 0.436, 0),
            (0.75, 0.436, 0),
            (0.75, 0.436, 0.75),
            (-0.75, 0.436, 0.75),
        ],
        [(0, 1, 2, 3)],
        m,
    )
    # Push the city back from the window for photographic parallax and bokeh.
    origin = np.array(CAMS["hero"]["loc"])
    G.set_coords(ob, origin + (G.coords(ob) - origin) * 2.25)
    ob.data.uv_layers.new().data.foreach_set(
        "uv", np.array([0, 0, 1, 0, 1, 1, 0, 1], dtype="f")
    )


def build():
    scene = bpy.context.scene
    collected = set()

    def collect(name):
        c = bpy.data.collections.new(name)
        scene.collection.children.link(c)
        for ob in list(scene.collection.objects):
            if ob in collected:
                continue
            c.objects.link(ob)
            scene.collection.objects.unlink(ob)
            collected.add(ob)

    rng = random.Random(1999)

    def paint(n, c, r=0.44):
        m, t, o = mat.new(n)
        co = t.obj()
        # Injection moulding: a fine orange peel; large-scale variation kept subtle.
        tint = t.mix(
            t.noise(co, 9, 3), tuple(k * 0.944 for k in c), tuple(k * 1.047 for k in c)
        )
        tint = t.tone(tint, 0.12, co, 236, 0.91, 1.08, 3)
        rough = t.rng(t.noise(co, 51, 3), 0.19, 0.82, r - 0.036, r + 0.036)
        b = t.bump(t.noise(co, 1530, 2), 0.092, 0.000038)
        mat.fin(
            t,
            o,
            tint,
            rough,
            b,
            Coat_Weight=(0.26 if r < 0.33 else 0.036),
            Coat_Roughness=0.135,
        )
        return m

    bone = paint("ABS", (0.69, 0.625, 0.48))
    ivory = paint("Double shot", (0.84, 0.78, 0.64))
    grey = paint("Smoke", (0.36, 0.355, 0.30))
    slate = paint("Cone", (0.071, 0.081, 0.096))
    dark = paint("Vinyl", (0.018, 0.017, 0.018))
    ink = paint("Print", (0.003, 0.006, 0.011))
    red = paint("Vermilion", (0.68, 0.046, 0.022), 0.26)
    sea = paint("Pacific", (0.02, 0.13, 0.24))
    amber = paint("Manila", (0.98, 0.52, 0.08))
    table = mat.wood("Maple", (0.16, 0.051, 0.016), (0.48, 0.23, 0.094), 0.41)
    led = glow("LED", (0.25, 1, 0.025), 3)

    lamp = glow("Tungsten", (1, 0.38, 0.08), 7)
    box("Table", 0, 0, -0.028, 2, 0.97, 0.056, table, 0.012)

    # Mounted artwork to the left of the window.
    box(
        "Left wall",
        -1.035,
        0.392,
        0.55,
        0.575,
        0.045,
        1.6,
        paint("Denim", (0.055, 0.095, 0.14)),
    )
    box("Poster", -0.936, 0.3665, 0.448, 0.299, 0.006, 0.397, sea)
    # A stylised astronomy print, pinned to the wall.
    for x in [-1.07, -0.802]:
        for z in [0.265, 0.632]:
            disc("Push pin", x, 0.364, z, 0.006, 0.006, red)
    for i in range(25):
        x, z = rng.uniform(-1.075, -0.796), rng.uniform(0.343, 0.613)
        if (x + 0.925) ** 2 + (z - 0.454) ** 2 > 0.009:
            disc(
                "Star",
                x,
                0.3635,
                z,
                rng.uniform(0.0008, 0.0023),
                0.00034,
                ivory,
                b=0.00015,
            )
    disc("Saturn", -0.925, 0.3636, 0.454, 0.082, 0.0091, amber)
    a = np.linspace(0, math.pi * 2, 145)
    for radius in [0.104, 0.111, 0.118]:
        u, v = radius * np.cos(a), radius * 0.16 * np.sin(a)
        G.tube(
            "Saturn ring",
            np.stack(
                [
                    -0.925 + u * 0.947 - v * 0.321,
                    0.354 - 0.008 * np.sign(np.sin(a)),
                    0.454 + u * 0.321 + v * 0.947,
                ],
                1,
            ),
            0.002,
            ivory,
            10,
        )
    txt("S A T U R N", -0.927, 0.36334, 0.299, 0.037, ivory)
    for x in [-0.52, -0.073, 0.37]:
        box("Frame", x - 0.22, 0.408, 0.52, 0.036, 0.072, 1, table)
    night()
    box("Window sill", -0.08, 0.415, 0.061, 1.5, 0.128, 0.038, table)
    box("Rear panel", 0, 0.438, -0.254, 2.5, 0.037, 0.618, table)
    for x in [-0.74, -0.293, 0.15, 0.735]:
        box("Sash", x, 0.375, 0.48, 0.051, 0.03, 0.97, table, 0.003)
        for dx in [-0.021, 0.021]:
            box("Stop", x + dx, 0.385, 0.48, 0.016, 0.048, 0.96, table, 0.004)
    # A thin pane adds subtle reflected highlights without darkening the skyline.
    m, t, o = mat.new("Window glass")
    tr = t("BsdfTransparent")
    gl = t("BsdfAnisotropic", {"Color": (0.65, 0.79, 0.95, 1), "Roughness": 0.127})
    mix = t("MixShader", {0: 0.008, 1: tr.outputs[0], 2: gl.outputs[0]})
    t.l.new(mix.outputs[0], o.inputs[0])
    G.mesh(
        "_Pane",
        [(-0.75, 0.402, 0), (0.75, 0.402, 0), (0.75, 0.402, 1), (-0.75, 0.402, 1)],
        [(0, 1, 2, 3)],
        m,
    )

    collect("01  Room & night sky")
    # Casework
    X = -0.064
    disc("Swivel", X, 0.085, 0.0, 0.145, 0.031, grey, (0, 0, 0), 0.007)
    box("Pedestal", X, 0.078, 0.049, 0.295, 0.243, 0.045, bone, 0.008)
    box("Back", X, 0.185, 0.236, 0.36, 0.317, 0.304, bone, 0.03)
    box("Rear chassis", X, -0.006, 0.245, 0.418, 0.114, 0.359, bone, 0.014)
    bezel(
        "CRT",
        X,
        [
            (0.398, 0.346, 0.014, -0.04, 0.245),
            (0.414, 0.361, 0.017, -0.043, 0.245),
            (0.421, 0.365, 0.017, -0.047, 0.245),
            (0.421, 0.365, 0.017, -0.079, 0.245),
            (0.419, 0.363, 0.016, -0.085, 0.245),
            (0.416, 0.36, 0.015, -0.0873, 0.245),
            (0.411, 0.355, 0.014, -0.088, 0.245),
            (0.397, 0.34, 0.0135, -0.088, 0.245),
            (0.381, 0.3, 0.013, -0.088, 0.26),
            (0.366, 0.287, 0.013, -0.088, 0.26),
            (0.363, 0.284, 0.013, -0.0873, 0.26),
            (0.349, 0.271, 0.012, -0.078, 0.26),
            (0.349, 0.271, 0.012, -0.073, 0.26),
        ],
        bone,
    )
    bezel(
        "Bezel reveal",
        X,
        [
            (0.361, 0.282, 0.012, -0.079, 0.26),
            (0.35, 0.27, 0.012, -0.0788, 0.26),
            (0.347, 0.268, 0.012, -0.077, 0.26),
            (0.347, 0.268, 0.012, -0.073, 0.26),
        ],
        slate,
    )
    box("Seal", X, -0.07, 0.26, 0.357, 0.014, 0.28, dark, 0.006)
    for k in range(38):
        x = X - 0.167 + 0.009 * k
        box("Heat slot", x, 0.0002, 0.4244, 0.004, 0.07, 0.0009, slate, 0.00042)
    for x in [X - 0.203, X + 0.203]:
        box("Case joint", x, -0.044, 0.245, 0.013, 0.0013, 0.312, slate, 0.00062)
    for i in range(11):
        for xx in [-1, 1]:
            box(
                "Slit",
                X + xx * 0.209,
                -0.032 + 0.0069 * i,
                0.302,
                0.0006,
                0.00194,
                0.143,
                dark,
                0.00027,
            )
    crt(X)
    collect("02  ORBITA CRT")
    T = 0.429
    box("Tower", T, 0.116, 0.213, 0.188, 0.397, 0.416, grey, 0.009)
    box("Faceplate", T, -0.084, 0.214, 0.19, 0.048, 0.421, bone, 0.012)
    for z in [0.368, 0.32, 0.272]:
        box("Drive", T, -0.109, z, 0.153, 0.013, 0.046, grey, 0.003)
        box("Tray", T, -0.116, z, 0.148, 0.007, 0.043, bone, 0.002)
    collect("03  Tower case")
    for x in (-0.349, 0.221):
        box("Speaker", x, 0.009, 0.119, 0.096, 0.158, 0.238, bone, 0.009)
        box("Baffle", x, -0.0703, 0.135, 0.085, 0.005, 0.184, grey, 0.0024)
        box("Front plate", x, -0.072, 0.135, 0.083, 0.004, 0.182, bone, 0.0019)
        for z, r in ((0.095, 0.038), (0.185, 0.022)):

            def driver(name, p, m, x=x, z=z, r=r):
                return G.put(
                    G.lathe(name, [(a * r, b * r) for a, b in p], m),
                    (x, -0.074, z),
                    front,
                )

            driver(
                "Speaker ring",
                [
                    (0.9, -0.05),
                    (1, 0),
                    (1, 0.053),
                    (0.976, 0.11),
                    (0.94, 0.136),
                    (0.898, 0.138),
                    (0.85, 0.10),
                    (0.785, 0.046),
                ],
                dark,
            )
            driver(
                "Flexible suspension",
                [
                    (0.915, 0.097),
                    (0.86, 0.151),
                    (0.79, 0.176),
                    (0.735, 0.15),
                    (0.702, 0.123),
                    (0.687, 0.078),
                ],
                slate,
            )
            driver(
                "Paper cone",
                [
                    (0.72, 0.13),
                    (0.695, 0.116),
                    (0.68, 0.096),
                    (0.652, 0.075),
                    (0.585, 0.056),
                    (0.516, 0.043),
                    (0.39, 0.018),
                    (0.01, 0),
                ],
                dark,
            )
            driver(
                "Dust cover",
                [
                    (0.36, 0.03),
                    (0.338, 0.073),
                    (0.284, 0.105),
                    (0.211, 0.13),
                    (0.105, 0.147),
                    (0.0001, 0.15),
                ],
                slate,
            )
            for i in range(4):
                a = math.pi * (0.25 + 0.5 * i)
                xx, zz = x + r * 1.08 * math.sin(a), z + r * 1.08 * math.cos(a)
                disc("Driver screw", xx, -0.074, zz, 0.0022, 0.0006, slate)
                for rot in [23, 113]:
                    box(
                        "Seat",
                        xx,
                        -0.07463,
                        zz,
                        0.003,
                        0.00011,
                        0.00066,
                        ink,
                        0.00005,
                        (0, rot, 0),
                    )
        txt("ORBITA", x, -0.0741, 0.144, 0.0052, slate)
        txt("VOL", x, -0.0701, 0.010, 0.0043, slate)
        for i in range(13):
            a = (i - 6) * 0.328
            box(
                "Tick",
                x + 0.015 * math.sin(a),
                -0.07013,
                0.027 + 0.015 * math.cos(a),
                0.0007,
                0.00023,
                0.0025,
                slate,
                0.0001,
                (0, math.degrees(a), 0),
            )
    collect("04  Stereo monitors")
    box("Keyboard", X, -0.29, 0.0115, 0.461, 0.158, 0.023, bone, 0.006)

    def pad(name, p, w, h, r, d, material):
        a, b = w / 2, h / 2
        profile = G.outline([(-a, -b, r), (a, -b, r), (a, b, r), (-a, b, r)])
        return G.put(
            G.extrude(name, profile, d, material, min(0.00055, d * 0.33), 4), p
        )

    pad("Mousepad", (0.326, -0.287, 0), 0.227, 0.209, 0.011, 0.003, dark)
    pad("Fabric", (0.326, -0.287, 0.003), 0.227, 0.209, 0.011, 0.001, sea)

    # Double-button ball mouse. Superelliptic top, narrow parting line and feather seam.
    def mouse_shape(a):
        return np.sign(a) * np.abs(a) ** 0.76

    u = np.linspace(-math.pi, math.pi, 192, endpoint=False)
    xx = mouse_shape(np.cos(u))
    yy = mouse_shape(np.sin(u))

    def mouse_surface(t, yy, xx):
        return np.stack(
            [
                0.308 + 0.0325 * t * xx * (1 - 0.072 * t * yy),
                -0.295 + 0.058 * t * yy,
                0.016
                + 0.0275
                * np.sqrt(1 - np.minimum(0.999999, t) ** 2)
                * (1 - 0.45 * t * yy),
            ],
            axis=-1,
        )

    v = np.linspace(1, 0.0001, 51)[:, None]
    dome = mouse_surface(v, yy, xx)
    G.mesh("Mouse", dome, G.gridf(192, len(v), wrap=True), bone)
    base = np.stack(
        [
            np.stack(
                [
                    0.308 + 0.0325 * t * xx * (1 - 0.072 * t * yy),
                    -0.295 + 0.058 * t * yy,
                    xx * 0 + h,
                ],
                -1,
            )
            for h, t in [
                (0.004, 0.01),
                (0.004, 0.87),
                (0.005, 0.915),
                (0.007, 0.953),
                (0.014, 0.999),
                (0.015, 0.9999),
                (0.0161, 0.997),
            ]
        ]
    )
    G.mesh("Lower shell", base, G.gridf(192, len(base), wrap=True), grey)
    band = mouse_surface(0.999999, yy, xx)
    band[:, 2] = 0.01563
    G.tube("Seam", np.vstack((band, band[0])), 0.00057, slate)
    # Solve t on the cross seam for each lateral position, near the finger pads.
    x = np.linspace(-0.974, 0.974, 90)
    y = 0.319 - 0.17 * x**2
    t = (np.abs(x) ** (2 / 0.76) + np.abs(y) ** (2 / 0.76)) ** (0.76 / 2)
    G.tube("Mouse split", mouse_surface(t, y / t, x / t), 0.00071, slate)
    t = np.linspace(0.316, 1, 70)
    G.tube("Left and right", mouse_surface(t, 1, 0), 0.00057, slate)
    rod("Strain relief", (0.308, -0.241, 0.016), (0.308, -0.226, 0.016), 0.0037, grey)
    collect("05  Mouse & keyboard base")
    # Enamel desk lamp
    disc("Lamp base", -0.509, 0.134, 0, 0.106, 0.024, red, (0, 0, 0), 0.01)
    rod("Stem", (-0.509, 0.134, 0.014), (-0.612, 0.116, 0.343), 0.01, dark)
    rod("Arm", (-0.612, 0.116, 0.343), (-0.455, 0.007, 0.512), 0.01, dark)
    shade = [
        (0.109, 0, 0.005),
        (0.094, 0.052, 0.012),
        (0.041, 0.103, 0.012),
        (0.04, 0.13, 0.004),
        (0.0001, 0.13),
    ]
    G.put(G.lathe("Shade", shade, red), (-0.422, 0, 0.396), (0, -15, 0))
    disc("Glow", -0.422, 0, 0.396, 0.107, 0.004, lamp, (0, -15, 0))
    G.put(
        G.lathe(
            "Enamel lip",
            [
                (0.107, -0.003),
                (0.110, -0.003, 0.001),
                (0.11, 0.001, 0.001),
                (0.108, 0.002),
            ],
            red,
        ),
        (-0.422, 0, 0.396),
        (0, -15, 0),
    )
    G.put(
        G.lathe(
            "Bulb",
            [
                (0.0001, -0.046),
                (0.016, -0.042, 0.012),
                (0.028, -0.027, 0.013),
                (0.03, -0.012, 0.012),
                (0.025, 0.004),
            ],
            lamp,
        ),
        (-0.422, 0, 0.396),
        (0, -15, 0),
    )
    lit("Warm", (1, 0.45, 0.12), 10, (-0.42, -0.02, 0.375), 0.078)
    collect("06  Lamp")
    G.put(
        G.lathe(
            "Mug",
            [
                (0.0001, 0),
                (0.041, 0, 0.006),
                (0.045, 0.112, 0.002),
                (0.04, 0.112, 0.002),
                (0.038, 0.01),
                (0.0001, 0.01),
            ],
            red,
        ),
        (-0.398, -0.17, 0),
    )
    for xx in [T - 0.075, T + 0.075]:
        for yy in [-0.066, 0.265]:
            disc("Foot", xx, yy, 0, 0.014, 0.006, dark, (0, 0, 0))
    collect("07  Cup & feet")
    # Full size keyboard and control cluster.
    box("Tray", X, -0.29, 0.023, 0.449, 0.142, 0.003, slate)
    # US ANSI layout. Six rows including function, navigation and keypad clusters.
    keys = [
        [
            ("Ctrl", 1.25),
            ("◆", 1.25),
            ("Alt", 1.25),
            (" ", 6.25),
            ("Alt", 1.25),
            ("◆", 1.25),
            ("Menu", 1.25),
            ("Ctrl", 1.25),
        ],
        [("Shift", 2.25), *list("ZXCVBNM,./"), ("Shift", 2.75)],
        [("Caps", 1.75), *list("ASDFGHJKL;'"), ("Enter", 2.25)],
        [("Tab", 1.5), *list("QWERTYUIOP[]"), ("\\", 1.5)],
        [*list("`1234567890-="), ("Back", 2)],
        [
            "Esc",
            None,
            "F1",
            "F2",
            "F3",
            "F4",
            None,
            "F5",
            "F6",
            "F7",
            "F8",
            None,
            "F9",
            "F10",
            "F11",
            "F12",
        ],
    ]

    def key(x, y, face, wid=1, tall=1, shade=ivory):
        if face in (
            "Shift",
            "Caps",
            "Tab",
            "Ctrl",
            "Alt",
            "Menu",
            "Back",
            "Enter",
            "◆",
        ):
            shade = grey
        if face == "Esc":
            shade = red
        cap = box(
            "Key",
            x,
            y,
            0.029,
            0.0195 * wid - 0.0017,
            0.0205 * tall - 0.0018,
            0.014,
            shade,
            0.00165,
        )
        # A stepped profile with taper and a shallow scoop across each moulding.
        pts = G.coords(cap)
        t = np.clip((pts[:, 2] + 0.0045) / 0.0115, 0, 1)
        pts[:, 0] *= 1 - 0.191 * t / wid
        pts[:, 1] *= 1 - 0.128 * t / tall
        pts[:, 2] += 0.00039 * (pts[:, 0] / (0.008 * wid)) ** 2 * t
        G.set_coords(cap, pts)
        z = 0.02906 + pts[:, 2].max()
        height = [0, 0.0006, 0.0015, 0.0028, 0.0044, 0.0058][row]
        cap.location.z += height
        z += height
        if height > 0.002:
            box(
                "Stem",
                x,
                y,
                0.024 + height / 2,
                0.011,
                0.011,
                0.002 + height,
                slate,
                0.001,
            )

        if face == "◆":
            box("Meta", x, y, z, 0.004, 0.004, 0.0003, slate, 0.0001, (0, 0, 45))
        else:
            if len(face) == 1 and face.strip():
                # Move short legends towards the upper left. Keep the homing marks.
                legend = txt(
                    face, x - 0.0018, y + 0.0016, z + 0.00004, 0.00755, ink, (0, 0, 0)
                )
                legend.data.offset = 0.000051
                if face in ("F", "J"):
                    box(
                        "Home marker",
                        x,
                        y - 0.00375,
                        z,
                        0.005,
                        0.00075,
                        0.00063,
                        ivory,
                        0.00022,
                    )
            elif face.strip():
                legend = txt(
                    face,
                    x,
                    y,
                    z + 0.00006,
                    0.0045 if len(face) > 3 else 0.0057,
                    ink,
                    (0, 0, 0),
                )
                legend.data.offset = 0.000038

    for row, rowkeys in enumerate(keys):
        y = -0.346 + row * 0.0205 + (0.01 if row == 5 else 0)
        x = X - 0.218
        for k in rowkeys:
            if k is None:
                x += 0.013
                continue
            ch, w = k if isinstance(k, tuple) else (k, 1)
            key(x + w * 0.00975, y, ch, w, shade=grey if row == 5 else ivory)
            x += w * 0.0195
        for i, k in enumerate(
            [
                ["<", "v", ">"],
                ["", "^", ""],
                [],
                ["Del", "End", "PgD"],
                ["Ins", "Home", "PgU"],
                ["Prt", "Scr", "Brk"],
            ][row]
        ):
            if k:
                key(X + 0.090 + i * 0.0195, y, k, shade=grey)
        if row == 5:
            continue
        for i, k in enumerate(
            [
                ["0", "", ".", ""],
                ["1", "2", "3", "Enter"],
                ["4", "5", "6", ""],
                ["7", "8", "9", "+"],
                ["Num", "/", "*", "-"],
            ][row]
        ):
            if k:
                w = 2 if k == "0" else 1
                h = 2 if k in ("+", "Enter") else 1
                key(
                    X + 0.1565 + i * 0.0195 + (w - 1) * 0.00975,
                    y + (h - 1) * 0.01025,
                    k,
                    w,
                    h,
                    grey if row == 4 else ivory,
                )
    for i in range(3):
        box(
            "Lock",
            X + 0.17 + i * 0.015,
            -0.23,
            0.025,
            0.007,
            0.003,
            0.001,
            led if i == 0 else dark,
        )
    cable(
        [
            (0.308, -0.23, 0.016),
            (0.305, -0.199, 0.012),
            (0.347, -0.172, 0.004),
            (0.301, -0.134, 0.0026),
            (0.313, 0.059, 0.0026),
            (0.364, 0.31, 0.03),
        ],
        0.0026,
        grey,
    )
    cable(
        [
            (-0.14, -0.22, 0.01),
            (-0.17, -0.174, 0.012),
            (-0.251, -0.124, 0.004),
            (-0.274, -0.079, 0.003),
            (-0.275, 0.07, 0.003),
            (-0.146, 0.31, 0.019),
        ],
        0.003,
        grey,
    )
    collect("08  Keycaps & leads")
    # Tower, disc and floppy drives, LED bank.
    box("Bay", T, -0.12, 0.37, 0.14, 0.003, 0.026, dark)
    box("CDROM", T, -0.122, 0.37, 0.138, 0.003, 0.024, bone, 0.0013)
    txt("48x CD-ROM", T, -0.124, 0.37, 0.009, slate)
    box("Eject", T + 0.05, -0.122, 0.352, 0.023, 0.005, 0.006, grey)
    box("Access", T + 0.02, -0.12, 0.352, 0.008, 0.004, 0.003, led)
    box("Slot", T, -0.12, 0.322, 0.113, 0.003, 0.009, dark)
    box("3.5", T, -0.121, 0.322, 0.109, 0.002, 0.006, slate)
    box("Eject", T + 0.044, -0.121, 0.308, 0.018, 0.007, 0.008, grey)
    for i in range(10):
        box("Vent", T + 0.094, 0.085 + 0.012 * i, 0.321, 0.002, 0.006, 0.106, dark)
    for i in range(7):
        box("Front vent", T, -0.108, 0.033 + 0.009 * i, 0.145, 0.003, 0.004, dark)
        for xx in (-0.049, -0.019, 0.019, 0.049):
            box(
                "Brace",
                T + xx,
                -0.109,
                0.033 + 0.009 * i,
                0.002,
                0.002,
                0.005,
                bone,
                0.00062,
            )
    for x, r in [(T + 0.048, 0.017), (T + 0.008, 0.009)]:
        disc("Bezel", x, -0.108, 0.136, r, 0.003, slate)
        disc("Power", x, -0.111, 0.136, r - 0.002, 0.006, bone)
    box("Turbo", T - 0.045, -0.109, 0.143, 0.048, 0.006, 0.029, dark)
    for i, ch in enumerate(["bc", "acdefg", "acdefg"]):
        for seg, (xx, zz) in zip(
            "abcdefg", [(0, 8), (4, 4), (4, -4), (0, -8), (-4, -4), (-4, 4), (0, 0)]
        ):
            w, h = (0.0069, 0.0017) if xx == 0 else (0.0017, 0.0068)
            box(
                "Digit",
                T - 0.0586 + i * 0.0124 + xx * 0.001,
                -0.11212,
                0.143 + zz * 0.001,
                w,
                0.0003,
                h,
                led if seg in ch else slate,
                0.000135,
            )
    txt("M H z", T - 0.045, -0.10815, 0.12, 0.005, slate)
    txt("RESET", T + 0.008, -0.10815, 0.112, 0.005, slate)
    disc("Headphones", T - 0.066, -0.1201, 0.352, 0.0032, 0.0014, dark)
    for i in range(7):
        box(
            "Volume grip",
            T - 0.048 + 0.0019 * i,
            -0.1203,
            0.352,
            0.00145,
            0.0016,
            0.005,
            slate,
            0.00055,
        )
    txt("A U D I O", T - 0.014, -0.120, 0.352, 0.0038, slate)
    txt("POWER", T + 0.048, -0.109, 0.106, 0.007, dark)
    collect("09  Drives & front panel")
    box(
        "Monitor button seat",
        X + 0.17,
        -0.088,
        0.088,
        0.033,
        0.003,
        0.020,
        dark,
        0.0014,
    )
    box("Monitor power", X + 0.17, -0.090, 0.088, 0.030, 0.005, 0.017, grey)
    phi = np.linspace(-math.pi * 0.29, math.pi * 1.29, 42)
    G.tube(
        "Power symbol",
        np.stack(
            [
                X + 0.17 + 0.004 * np.cos(phi),
                0 * phi - 0.09262,
                0.088 - 0.004 * np.sin(phi),
            ],
            -1,
        ),
        0.00045,
        ink,
    )
    rod("Bar", (X + 0.17, -0.09262, 0.088), (X + 0.17, -0.09262, 0.093), 0.00045, ink)
    disc("LED", X + 0.145, -0.089, 0.088, 0.003, 0.003, led)
    for i in range(5):
        xx = X - 0.03 + 0.015 * i
        disc("Button ring", xx, -0.088, 0.087, 0.0055, 0.001, slate)
        disc("OSD", xx, -0.089, 0.087, 0.0045, 0.003, grey)
        txt(
            ["MENU", "<", ">", "-", "+"][i],
            xx,
            -0.08812,
            0.0975,
            0.0048 if i else 0.0032,
            slate,
        )
    txt("O R B I T A", X - 0.144, -0.0881, 0.087, 0.011, slate)
    txt("VX • 170", X + 0.096, -0.0881, 0.087, 0.0055, slate)
    collect("10  Display controls")
    # Mug with enamel rim and handle.
    cable(
        [
            (-0.440, -0.17, 0.091),
            (-0.465, -0.17, 0.091),
            (-0.471, -0.17, 0.064),
            (-0.454, -0.17, 0.031),
            (-0.438, -0.17, 0.026),
        ],
        0.007,
        red,
    )
    tea = paint("Black tea", (0.045, 0.010, 0.003), 0.065)
    G.put(
        G.lathe(
            "Tea",
            [
                (0.04, 0.092),
                (0.04, 0.0968, 0.001),
                (0.039, 0.095, 0.001),
                (0.037, 0.0948),
                (0.00001, 0.0948),
            ],
            tea,
        ),
        (-0.398, -0.17, 0),
    )
    rim = paint("Cream enamel", (0.91, 0.815, 0.622), 0.18)
    G.put(
        G.lathe(
            "Mug rim",
            [
                (0.045, 0.107),
                (0.0453, 0.11, 0.0018),
                (0.0442, 0.11225, 0.0015),
                (0.04, 0.1121, 0.001),
                (0.0399, 0.107),
            ],
            rim,
        ),
        (-0.398, -0.17, 0),
    )
    for x in (-0.349, 0.221):
        disc("Ring", x, -0.07, 0.027, 0.011, 0.0015, slate)
        disc("Volume", x, -0.071, 0.027, 0.01, 0.013, grey, b=0.0016)
        box(
            "Index",
            x - 0.0028,
            -0.0841,
            0.032,
            0.001,
            0.0004,
            0.005,
            ink,
            0.00015,
            (0, -29, 0),
        )
        disc("LED", x + 0.025, -0.07, 0.027, 0.0016, 0.0011, led)
    collect("11  Handle, tea & volume dials")
    # Calendar on top of the computer.
    box("Easel", T, -0.025, 0.427, 0.158, 0.11, 0.012, slate)
    box("Calendar", T, -0.068, 0.489, 0.154, 0.02, 0.119, ivory, 0.003)
    box("Calendar strip", T, -0.079, 0.532, 0.155, 0.003, 0.034, red)
    txt("DEC   1999", T, -0.081, 0.53, 0.022, ivory)
    txt("31", T, -0.07813, 0.478, 0.088, ink)
    txt("F R I D A Y", T, -0.07813, 0.439, 0.0095, red)
    for i in range(5):
        box(
            "Calendar page",
            T,
            -0.071 + i * 0.002,
            0.489,
            0.1543,
            0.0005,
            0.1194,
            bone,
            0.0002,
        )
    for i in range(8):
        cable(
            [
                (T - 0.062 + i * 0.018, y, z)
                for y, z in [
                    (-0.08, 0.541),
                    (-0.079, 0.555),
                    (-0.066, 0.56),
                    (-0.059, 0.541),
                ]
            ],
            0.0014,
            dark,
        )

    collect("12  Calendar")
    # Things left behind before running out to see the fireworks.
    silver = mat.metal(
        "Nickel", (0.74, 0.78, 0.8), 0.22, brushed=(64, 2800, 2000), dirt=0.065, s=0.22
    )
    m, t, o = mat.new("Anodized steel")
    co = t.obj()
    f = t.noise(t.scale(co, (18, 1250, 500)), 1.0, 3, 0.55)
    mat.fin(
        t,
        o,
        t.mix(f, (0.52, 0.54, 0.55), (0.73, 0.74, 0.75)),
        t.rng(f, 0.15, 0.85, 0.26, 0.36),
        t.bump(f, 0.09, 0.000019),
        Metallic=0.88,
    )
    steel = m

    def group(objects, p, rot):
        root = G.link(bpy.data.objects.new("Desk things", None))
        G.put(root, p, rot)
        for ob in objects:
            ob.parent = root
        root.name = objects[0].name + " assembly"
        root.empty_display_size = 0.016
        return root

    # Kept safe since 1999. Monoline pen marks with deterministic hand variance.
    marker = paint("Felt pen", (0.002, 0.013, 0.066), 0.59)
    strokes = {
        "A": ["004870", "1464"],
        "B": ["0008688765630303", "0373716000"],
        "C": ["681807011060"],
        "D": ["00085876725100"],
        "E": ["68080060", "0363"],
        "F": ["000868", "0464"],
        "G": ["6818070110606343"],
        "I": ["1868", "3830", "1060"],
        "L": ["080060"],
        "M": ["0008346870"],
        "N": ["00087078"],
        "O": ["180702106071776818"],
        "R": ["00085867755303", "3370"],
        "S": ["6818061563615000"],
        "T": ["0878", "3830"],
        "Y": ["083468", "3430"],
        "!": ["3932", "3031"],
        "0": ["180702106071776818", "0167"],
        "1": ["163830", "1060"],
        "2": ["0718687653300070"],
        "3": ["081868765443", "4372615000"],
        "9": ["6030180704146477681807"],
        "/": ["0068"],
    }

    def hand(s, x, y, z, h, width, pen=marker, seed=7):
        rng = random.Random(seed)
        lines = []
        advance = width / max(1, len(s))
        for i, ch in enumerate(s):
            x0 = x + i * advance
            y0 = y + h * rng.uniform(-0.05, 0.05)
            tilt = rng.uniform(0.03, 0.21)
            scale = rng.uniform(0.93, 1.06)
            for line in strokes.get(ch, []):
                pts = []
                for a, b in zip(line[0::2], line[1::2]):
                    xx, yy = (
                        float(a) + rng.uniform(-0.25, 0.25),
                        float(b) + rng.uniform(-0.22, 0.22),
                    )
                    pts.append(
                        [
                            x0 + (xx + tilt * yy) * advance / 9.1,
                            y0 + yy * scale * h / 8,
                            z,
                        ]
                    )
                # Equalize accidental duplicated corners in an angular stroke.
                if len(pts) > 1:
                    # Flat, rounded pen strokes sit on the paper; no raised wires.
                    path = np.array(pts)
                    dist = np.linalg.norm(np.diff(path, axis=0), axis=1)
                    for ix, d in enumerate(dist):
                        if d < 0.000075:
                            continue
                        mid = 0.5 * (path[ix] + path[ix + 1])
                        theta = math.degrees(
                            math.atan2(*(path[ix + 1] - path[ix])[[1, 0]])
                        )
                        width = max(0.00017, h * rng.uniform(0.087, 0.124))
                        lines.append(
                            box(
                                "Ink stroke",
                                *mid,
                                d + width * 0.77,
                                width,
                                0.000045,
                                pen,
                                0.000017,
                                (0, 0, theta),
                            )
                        )
        return lines

    for n, (x, y, z, a, material) in enumerate(
        [
            (-0.459, -0.312, 0, -13, ink),
            (-0.438, -0.319, 0.00405, 4, sea),
            (-0.424, -0.325, 0.00810, 19, red),
        ]
    ):
        P = [
            (-0.045, -0.047, 0.001),
            (0.045, -0.047, 0.001),
            (0.045, 0.042, 0.0006),
            (0.04, 0.047, 0.0006),
            (-0.045, 0.047, 0.001),
        ]
        objects = [
            G.extrude("Floppy", G.outline(P), 0.0033, material, 0.00048, 4),
            box("Half shell", 0, 0, 0.00154, 0.08995, 0.092, 0.00016, dark, 0.00007),
            box("Label", 0, -0.013, 0.00341, 0.072, 0.050, 0.00022, ivory, 0.0001),
            box("Band", 0, 0.008, 0.00356, 0.072, 0.008, 0.00012, sea, 0.00004),
            txt('HD  |  3.5"', -0.025, 0.008, 0.00368, 0.00365, ivory, (0, 0, 0)),
            txt("1.44 MB", 0.0245, 0.008, 0.00368, 0.0043, ivory, (0, 0, 0)),
            box(
                "Metal channel",
                -0.004,
                0.032,
                0.00336,
                0.064,
                0.027,
                0.00018,
                ink,
                0.00008,
            ),
            box(
                "Shutter",
                -0.006,
                0.0325,
                0.00363,
                0.049,
                0.027,
                0.00052,
                steel,
                0.00024,
            ),
            box(
                "Slider recess",
                0.005,
                0.0326,
                0.00391,
                0.009,
                0.021,
                0.00014,
                dark,
                0.00006,
            ),
            box("Disc", 0.005, 0.0326, 0.004, 0.0079, 0.019, 0.0001, material, 0.00004),
            box("Slot", -0.026, 0.033, 0.00392, 0.0011, 0.016, 0.00008, grey, 0.00003),
            box(
                "Press", -0.024, 0.033, 0.00392, 0.00047, 0.016, 0.00008, grey, 0.00003
            ),
            box(
                "Label rule", 0, -0.011, 0.00356, 0.067, 0.00028, 0.00008, grey, 0.00003
            ),
            box(
                "Label rule", 0, -0.024, 0.00356, 0.067, 0.00028, 0.00008, grey, 0.00003
            ),
            txt("HD", 0.034, 0.03, 0.00336, 0.008, ivory, (0, 0, 0)),
        ]
        if n == 2:
            objects += hand("MY FIRST GAME", -0.031, -0.0084, 0.00356, 0.0069, 0.062)
            objects += hand("DO NOT ERASE!", -0.029, -0.021, 0.00356, 0.0059, 0.059)
            objects += [
                txt("31 DEC 1999", 0.017, -0.031, 0.00364, 0.004, marker, (0, 0, 0))
            ]
            # A small blue rocket doodle.
            for i, bits in enumerate(
                ["00100", "01110", "01110", "01010", "11111", "10101", "00100"]
            ):
                for j, k in enumerate(bits):
                    if k == "1":
                        objects.append(
                            box(
                                "Launch",
                                -0.03 + 0.00105 * j,
                                -0.0268 - 0.00105 * i,
                                0.00364,
                                0.00105,
                                0.00105,
                                0.00009,
                                marker,
                                0.00004,
                            )
                        )
        for dx in [-1, 1]:
            objects.append(
                box(
                    "Lock",
                    0.039 * dx,
                    -0.04,
                    0.00342,
                    0.0045,
                    0.005,
                    0.00032,
                    ink,
                    0.00014,
                )
            )
        for k in range(7):
            objects.append(
                box(
                    "Grip",
                    -0.04,
                    -0.024 + k * 0.002,
                    0.00332,
                    0.005,
                    0.00092,
                    0.00026,
                    material,
                    0.00012,
                )
            )
        group(objects, (x, y, z), (0, 0, a))
    # The capped marker that wrote the disk label. Two contact bands stop it rolling.
    barrel = paint("Fibre pen", (0.322, 0.345, 0.318), 0.32)
    cap = paint("Ink blue", (0.009, 0.032, 0.104), 0.225)

    def pen_ring(name, a, b, r, m, edge=0.00034):
        return disc(name, 0, a, 0, r, b - a, m, (-90, 0, 0), b=edge)

    group(
        [
            pen_ring("Felt tip pen", -0.067, 0.034, 0.00585, barrel),
            pen_ring("End plug", -0.0698, -0.065, 0.0061, cap),
            pen_ring("Foot band", -0.0648, -0.062, 0.00665, cap),
            pen_ring("Pen cap", 0.032, 0.069, 0.00665, cap, 0.0009),
            pen_ring("Rim", 0.031, 0.033, 0.00666, steel, 0.0002),
            pen_ring("End button", 0.0688, 0.0697, 0.0051, cap),
            pen_ring("Ink colour", 0.023, 0.0244, 0.00593, cap, 0.00015),
            pen_ring("Ink colour", 0.0255, 0.026, 0.00593, cap, 0.00014),
            box("Clip head", 0, 0.063, 0.007, 0.0038, 0.005, 0.0035, cap, 0.00143),
            box("Spring clip", 0, 0.049, 0.0085, 0.0036, 0.034, 0.0014, steel, 0.00065),
            box("Clip toe", 0, 0.033, 0.0075, 0.0034, 0.004, 0.0016, steel, 0.00076),
            txt("PERMANENT", 0.0011, -0.023, 0.00582, 0.0032, marker, (0, 0, 90)),
            txt("0.7", 0, 0.011, 0.00594, 0.0039, marker, (0, 0, 90)),
            txt("FINELINE", -0.0015, -0.028, 0.00584, 0.0021, marker, (0, 0, 90)),
            *[
                box(
                    "Rib",
                    0,
                    0.036 + i * 0.002,
                    0.0062,
                    0.005,
                    0.00047,
                    0.0004,
                    cap,
                    0.00017,
                )
                for i in range(11)
            ],
        ],
        (-0.333, -0.307, 0.00665),
        (0, 0, 13),
    )
    collect("13  Games & pen")
    # Two jewel cases, one with a disc on top.
    for i, color in enumerate([amber, sea]):
        group(
            [
                box("Jewel", 0, 0, 0.006, 0.144, 0.122, 0.012, slate),
                box("Artwork", 0.006, 0, 0.012, 0.131, 0.118, 0.001, color),
                box("Spine", 0, -0.061, 0.006, 0.14, 0.001, 0.009, color),
                txt(("MIXTAPE  99", "SPACE TRAVEL")[i], 0, -0.062, 0.006, 0.008, ivory),
            ],
            (-0.592 + i * 0.008, -0.114 + i * 0.016, i * 0.013),
            (0, 0, -5 + 14 * i),
        )
    diskcolors = [
        paint("Iridescence" + str(i), c, 0.22)
        for i, c in enumerate(
            [
                (0.4, 0.84, 0.92),
                (0.89, 0.64, 0.72),
                (0.88, 0.76, 0.29),
                (0.25, 0.84, 0.44),
            ]
        )
    ]
    p = (-0.577, -0.098, 0.026)
    G.put(
        G.lathe(
            "CD",
            [(0.0075, 0), (0.06, 0, 0.00035), (0.06, 0.001, 0.00035), (0.0075, 0.001)],
            steel,
        ),
        p,
    )
    for i, m in enumerate(diskcolors):
        for offset in (0, math.pi):
            a, b = i * 0.061 - 0.22 + offset, i * 0.061 - 0.16 + offset
            G.mesh(
                "Prism",
                [
                    (p[0] + rad * math.cos(t), p[1] + rad * math.sin(t), p[2] + 0.0011)
                    for t, rad in [(a, 0.023), (a, 0.059), (b, 0.059), (b, 0.023)]
                ],
                [(0, 1, 2, 3)],
                m,
            )
    G.put(G.lathe("CD ring", [(0.016, 0.0011), (0.009, 0.0011)], grey), p)
    collect("14  Music & software")
    # Dog-eared technical manuals. Printed covers and page blocks.
    for i, (w, h, m) in enumerate(
        [
            (0.043, 0.28, sea),
            (0.044, 0.244, amber),
            (0.021, 0.273, red),
            (0.032, 0.249, slate),
        ]
    ):
        x = [0.571, 0.616, 0.65, 0.6785][i]
        box("Paper", x, 0.065, h / 2, w - 0.004, 0.229, h - 0.008, ivory, 0.0014)
        box("Book", x, -0.053, h / 2, w, 0.012, h, m, 0.002)
        for sign in (-1, 1):
            box(
                "Cover",
                x + sign * (w / 2 - 0.001),
                0.061,
                h / 2,
                0.002,
                0.233,
                h,
                m,
                0.00075,
            )
        for j in range(4):
            box(
                "Page split",
                x + (0.5 - j / 3) * (w - 0.009),
                0.064,
                h - 0.004,
                0.00024,
                0.216,
                0.00012,
                grey,
                0.00005,
            )
        txt(["VOL 1", "1998", "VOL 2", "ED 2"][i], x, -0.05911, 0.034, 0.0047, ivory)
        for z in [0.021, h - 0.022, h - 0.031]:
            box("Spine tape", x, -0.06, z, w, 0.002, 0.003, ivory)
        txt(
            ["DOS 6", "C++", "BASIC", "Pascal"][i],
            x,
            -0.061,
            h * 0.61,
            0.017,
            ivory,
            (90, -90, 0),
        )
    collect("15  Books")
    # Memo on the tower, owner's doodled Y2K warning.
    group(
        [
            box("Note", 0, 0, 0, 0.072, 0.001, 0.061, amber, 0.0003),
            txt("Y2K", 0, -0.00065, 0.01, 0.019, ink),
            txt("READY?", 0, -0.00065, -0.012, 0.014, ink),
            box("Tape", 0, -0.0009, 0.03, 0.025, 0.0003, 0.011, bone, 0.0001),
        ],
        (0.391, -0.122, 0.218),
        (-5, -6, 0),
    )
    collect("16  Note")
    # A game designer's pencilled notebook. The little rocket matches the disk.
    sketch = []
    for i, bits in enumerate(
        [
            "0001000",
            "0011100",
            "0011100",
            "0010100",
            "0111110",
            "1111111",
            "1010101",
            "0010100",
            "0001000",
        ]
    ):
        for j, k in enumerate(bits):
            if k == "1":
                sketch.append(
                    box(
                        "Pixel",
                        -0.042 + j * 0.0044,
                        0.047 - i * 0.0044,
                        0.02132,
                        0.0041,
                        0.0041,
                        0.00007,
                        marker,
                        0.000025,
                    )
                )
    for i in range(11):
        for j in range(10):
            if j == 0 or j == 9 or (j == 5 and i == 10) or (j % 3 == 1 and i == 4):
                sketch.append(
                    box(
                        "Level block",
                        0.014 + i * 0.0036,
                        0.05 - j * 0.0036,
                        0.02132,
                        0.0034,
                        0.0034,
                        0.00007,
                        slate,
                        0.000025,
                    )
                )
    for i in range(17):
        a = 0.011 * i
        sketch.append(
            box(
                "Margin",
                -0.069,
                0.087 - a,
                0.0213,
                0.006,
                0.003,
                0.00014,
                dark,
                0.00005,
            )
        )
        phi = np.linspace(-0.32, math.pi + 0.52, 34)
        sketch.append(
            G.tube(
                "Binding",
                np.stack(
                    [
                        -0.074 + 0.008 * np.cos(phi),
                        0 * phi + 0.087 - a,
                        0.015 + 0.012 * np.sin(phi),
                    ],
                    -1,
                ),
                0.001,
                silver,
            )
        )
    for t, xx, yy in [
        ("<  >   MOVE", -0.031, -0.025),
        ("SPACE   FIRE", -0.031, -0.045),
        ("ENTER   START", -0.031, -0.065),
    ]:
        sketch.append(txt(t, xx, yy, 0.02134, 0.0064, marker, (0, 0, 0)))
    for i in range(8):
        sketch.append(
            box(
                "Leaf",
                0.0003,
                0,
                0.0092 + i * 0.0015,
                0.1473,
                0.2004,
                0.00017,
                grey,
                0.00006,
            )
        )
    sketch += hand("GAME IDEAS", -0.049, 0.069, 0.02136, 0.010, 0.095, seed=18)
    for i in range(15):
        sketch.append(
            box(
                "Grid",
                -0.052 + i * 0.0075,
                0.03,
                0.02122,
                0.00024,
                0.055,
                0.00009,
                grey,
                0.00003,
            )
        )
    for j in range(8):
        sketch.append(
            box(
                "Grid",
                0,
                0.003 + 0.0075 * j,
                0.02122,
                0.105,
                0.00024,
                0.00009,
                grey,
                0.00003,
            )
        )
    # Sharpened wood, graphite point, crimped ferrule and eraser.
    holder = G.put(
        G.lathe(
            "Pencil point", [(0.0002, -0.012), (0.004, 0, 0.0002), (0.004, 0.001)], bone
        ),
        (-0.021, -0.065, 0.0252),
    )
    holder.rotation_euler = (
        Vector((0.084, 0.1175, 0)).to_track_quat("Z", "Y").to_euler()
    )
    sketch.append(holder)
    sketch.append(
        rod("Lead", (-0.0294, -0.0767, 0.0252), (-0.027, -0.0734, 0.0252), 0.00075, ink)
    )
    group(
        [
            box("Book cover", 0, 0, 0.004, 0.152, 0.203, 0.008, sea, 0.003),
            box("Paper block", 0, 0, 0.014, 0.147, 0.2, 0.014, ivory),
            *[
                box("Rule", 0, -0.005 - i * 0.01, 0.0211, 0.117, 0.00038, 0.00015, grey)
                for i in range(9)
            ],
            *sketch,
            rod(
                "Pencil", (-0.021, -0.065, 0.0252), (0.063, 0.052, 0.0252), 0.004, amber
            ),
            rod(
                "Ferrule",
                (0.063, 0.052, 0.0252),
                (0.068, 0.058, 0.0252),
                0.0042,
                silver,
            ),
            rod("Eraser", (0.068, 0.058, 0.0252), (0.072, 0.063, 0.0252), 0.004, red),
        ],
        (0.548, -0.265, 0),
        (0, 0, -9),
    )
    collect("17  Game ideas")
    # Authentic front panel hardware and a seven-segment speed readout.
    box("Badge", T + 0.056, -0.109, 0.19, 0.042, 0.002, 0.044, sea)
    txt("inside", T + 0.056, -0.11012, 0.182, 0.011, ivory)
    txt("PC", T + 0.056, -0.11012, 0.199, 0.022, ivory)
    # Screen-printed mouse mat.
    box("Underline", 0.388, -0.378, 0.00407, 0.058, 0.00038, 0.00012, ivory, 0.00004)
    txt("ORBITA", 0.388, -0.372, 0.00412, 0.016, ivory, (0, 0, 0))
    txt("M U L T I M E D I A", 0.388, -0.384, 0.00412, 0.005, ivory, (0, 0, 0))
    # Reinforce lamp joints and cord.
    for x, y, z in [
        (-0.509, 0.134, 0.021),
        (-0.612, 0.116, 0.343),
        (-0.452, 0.013, 0.512),
    ]:
        disc("Pivot", x, y, z, 0.021, 0.016, dark)
        disc("Screw", x, y - 0.016, z, 0.008, 0.004, silver)
    cable(
        [
            (-0.509, 0.16, 0.01),
            (-0.521, 0.232, 0.008),
            (-0.401, 0.32, 0.005),
            (-0.283, 0.238, 0.012),
        ],
        0.003,
        dark,
    )
    # A pencil cup in the pool of light.
    G.put(
        G.lathe(
            "Tin",
            [
                (0.0001, 0),
                (0.04, 0, 0.003),
                (0.04, 0.086, 0.001),
                (0.038, 0.086, 0.001),
                (0.038, 0.004),
                (0.0001, 0.004),
            ],
            sea,
        ),
        (-0.635, 0.036, 0),
    )
    G.put(
        G.lathe(
            "Lip",
            [
                (0.04, 0.081),
                (0.0406, 0.085, 0.0006),
                (0.038, 0.0864, 0.0008),
                (0.0375, 0.083),
            ],
            silver,
        ),
        (-0.635, 0.036, 0),
    )
    for i in range(9):
        a = i * math.pi * 2 / 9
        r = rng.uniform(0.032, 0.045)
        x, y, z = (
            -0.635 + r * math.cos(a),
            0.036 + r * math.sin(a),
            rng.uniform(0.132, 0.184),
        )
        rod(
            "Pencil",
            (-0.635 + 0.014 * math.cos(a), 0.036 + 0.014 * math.sin(a), 0.004),
            (x, y, z),
            0.0042,
            rng.choice([red, amber, ivory, slate]),
        )
        rod("Ferrule", (x, y, z), (x, y, z + 0.009), 0.0043, silver)
        rod("Eraser", (x, y, z + 0.009), (x, y, z + 0.015), 0.0041, red)

    collect("18  Desk hardware")
    # Give the screen a shallow reflective highlight from an off-camera window.
    rig.area(
        (-0.58, -0.9, 0.72),
        (-0.07, -0.088, 0.251),
        (0.096, 0.55),
        0.58,
        (0.75, 0.88, 1),
    )
    # Lighting
    rig.room(s=0.05)
    rig.area(
        (-0.4, -0.59, 0.62),
        (0.1, -0.15, 0.1),
        (0.56, 0.48),
        2.25,
        (1, 0.52, 0.28),
        visible=False,
    )
    rig.area(
        (0.85, -0.22, 0.51), (0.41, -0.06, 0.11), (0.21, 0.29), 1.7, (1, 0.32, 0.13)
    )
    lit("Bounce", (1, 0.33, 0.06), 1.32, (-0.43, -0.125, 0.317), 0.09)
    rig.area(
        (-0.062, -0.145, 0.255), (-0.064, -0.42, 0), (0.29, 0.21), 4.3, (0.07, 0.51, 1)
    )
    rig.area(
        (-0.1, 0.385, 0.65),
        (0, 0, 0.05),
        (1, 0.34),
        7.5,
        (0.05, 0.36, 1),
        visible=False,
    )
    rig.area((0.77, -0.65, 0.77), (0, 0, 0.16), (0.45, 0.55), 4.6, (0.2, 0.47, 1))

    collect("19  Lights")
    # Keep the two detail cameras in the saved file as well as the active render camera.
    for angle in ("disk", "screen"):
        camera = rig.camera(**CAMS[angle])
        camera.name = "View " + angle
        camera.data.display_size = 0.06
    collect("20  Detail views")
    # Join parts by subject to keep the Outliner usable for edits.
    sets = list(scene.collection.children)

    def relocate(sources, target, predicate=lambda ob: True):
        for index in sources:
            old = sets[index - 1]
            new = sets[target - 1]
            for ob in list(old.objects):
                if predicate(ob):
                    new.objects.link(ob)
                    old.objects.unlink(ob)

    relocate([10], 2)
    relocate([9, 16], 3)
    relocate([7], 3, lambda ob: ob.name.startswith("Foot"))
    relocate([11], 7, lambda ob: ob.name.startswith(("Mug", "Tea", "Cord")))
    relocate([11], 4)
    relocate([18], 3, lambda ob: ob.name.startswith(("Badge", "t_inside", "t_PC")))
    relocate([18], 5, lambda ob: ob.name.startswith(("Underline", "t_ORBITA", "t_M U")))
    relocate([5], 8, lambda ob: ob.name == "Keyboard")
    relocate([18], 6, lambda ob: ob.name.startswith(("Pivot", "Screw", "Cord")))
    for num, name in [
        (5, "Ball mouse"),
        (7, "Tea"),
        (8, "Keyboard"),
        (18, "Pencil tin"),
    ]:
        sets[num - 1].name = f"{num:02d}  {name}"
    for c in sets:
        if not c.objects:
            bpy.data.collections.remove(c)
    for area in bpy.context.screen.areas if bpy.context.screen else ():
        if area.type == "VIEW_3D":
            area.spaces.active.region_3d.view_perspective = "CAMERA"
            area.spaces.active.overlay.show_overlays = False
