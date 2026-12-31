# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""the usual from-scratch script: primitives, one flat colour each, a sun and a blue background"""

import bpy, math
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
O = bpy.ops.mesh


def mat(n, c, r=0.5):
    m = bpy.data.materials.new(n)
    p = [x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"][0]
    p.inputs["Base Color"].default_value = (*c, 1)
    p.inputs["Roughness"].default_value = r
    return m


ST = mat("stone", (0.42, 0.38, 0.32))
RF = mat("roof", (0.10, 0.12, 0.18))
GR = mat("grass", (0.10, 0.28, 0.06))
WA = mat("water", (0.03, 0.14, 0.30), 0.1)
DK = mat("dark", (0.02, 0.02, 0.02))
MT = mat("hill", (0.22, 0.26, 0.24))


def box(c, d, m=ST, a=0):
    O.primitive_cube_add(size=1, location=c, rotation=(0, 0, math.radians(a)))
    o = bpy.context.object
    o.scale = d
    o.data.materials.append(m)
    return o


def cyl(c, r, h, m=ST):
    O.primitive_cylinder_add(radius=r, depth=h, location=c, vertices=48)
    bpy.context.object.data.materials.append(m)


def cone(c, r, h, m=RF):
    O.primitive_cone_add(radius1=r, depth=h, location=c, vertices=48)
    bpy.context.object.data.materials.append(m)


def roof(c, L, W, h, a):
    me = bpy.data.meshes.new("r")
    l, w = L / 2, W / 2
    me.from_pydata(
        [(-l, -w, 0), (l, -w, 0), (l, w, 0), (-l, w, 0), (-l, 0, h), (l, 0, h)],
        [],
        [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)],
    )
    o = bpy.data.objects.new("r", me)
    o.location = c
    o.rotation_euler[2] = math.radians(a)
    s.collection.objects.link(o)
    me.materials.append(RF)


def cren(a, b, z, t=0.6):
    a, b = Vector(a), Vector(b)
    d = b - a
    n = int(d.length / 1.95)
    an = math.degrees(math.atan2(d.y, d.x))
    for i in range(n):
        p = a + d * (i + 0.5) / n
        box((p.x, p.y, z + 0.5), (1.15, t, 1), ST, an)


def ring(c, r, z):
    n = int(2 * math.pi * r / 1.95)
    for i in range(n):
        a = i * 2 * math.pi / n
        box(
            (c[0] + r * math.cos(a), c[1] + r * math.sin(a), z + 0.5),
            (0.6, 1.15, 1),
            ST,
            math.degrees(a),
        )


def wall(a, b, z0, z1):
    a, b = Vector(a), Vector(b)
    d = b - a
    m = (a + b) / 2
    box(
        (m.x, m.y, (z0 + z1) / 2),
        (d.length, 1.6, z1 - z0),
        ST,
        math.degrees(math.atan2(d.y, d.x)),
    )
    cren(a, b, z1)


box((3, 7, 14.9), (15.5, 10.5, 20.6), ST, -9)
roof((3, 7, 25.2), 12.2, 7.4, 6, -9)
R = math.radians(-9)
X = Vector((math.cos(R), math.sin(R)))
Y = Vector((-X.y, X.x))
K = Vector((3, 7))
P = [K + X * u * 7.75 + Y * v * 5.25 for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
for i in range(4):
    cren(P[i], P[(i + 1) % 4], 25.2)
for p in P:
    cyl((p.x, p.y, 25), 1.45, 4)
    cone((p.x, p.y, 28.7), 1.7, 3.4)
f = K - Y * 5.27
for u, z in ((-3.7, 15.6), (2.9, 15.6), (-3.3, 20.6), (3.2, 20.5)):
    p = f + X * u
    box((p.x, p.y, z), (0.95, 0.1, 1.5), DK, -9)
box((-12.2, 5.6, 8.9), (16, 8, 8.6), ST, -9)
roof((-12.2, 5.6, 13.2), 16, 8, 4.4, -9)
cyl((-26, 1, 9.2), 4.1, 13.2)
ring((-26, 1), 4.0, 15.8)
cyl((20, 1, 8.2), 3.3, 11.2)
cone((20, 1, 16.5), 3.6, 5.4)
wall((-25, -3), (-15.4, -9.4), 1.6, 11.9)
wall((-15.4, -9.4), (-1.5, -11.6), 1.6, 11.2)
wall((-1.5, -11.6), (11.3, -10.3), 1.6, 12.1)
box((13.6, -8.4, 8), (6.6, 5.4, 11.6), ST, 9)
cren((10.8, -11.5), (17.2, -10.4), 13.8)
box((14.02, -11.05, 6.6), (2.7, 0.15, 3.2), DK, 9)
box((58.6, -6.5, 3.9), (72, 3.4, 2.2), ST, -2)
for i in range(7):
    box((24 + 11.4 * i, -5.4 - 0.4 * i, 1.5), (3, 3.4, 5), ST, -2)
O.primitive_uv_sphere_add(segments=64, ring_count=32, location=(-2.5, -0.5, -1.5))
o = bpy.context.object
o.scale = (42, 25, 7.2)
o.data.materials.append(GR)
bpy.ops.object.shade_smooth()
O.primitive_plane_add(size=9000)
bpy.context.object.data.materials.append(WA)
for x, y, r, h in (
    (-900, 1700, 700, 330),
    (1000, 1900, 800, 480),
    (300, 2600, 900, 300),
):
    cone((x, y, h / 2 - 10), r, h, MT)
w = bpy.data.worlds.new("w")
s.world = w
[n for n in w.node_tree.nodes if n.type == "BACKGROUND"][0].inputs[0].default_value = (
    0.25,
    0.48,
    0.85,
    1,
)
l = bpy.data.lights.new("s", "SUN")
l.energy = 3
o = bpy.data.objects.new("s", l)
o.rotation_euler = (math.radians(50), 0, math.radians(-35))
s.collection.objects.link(o)
c = bpy.data.cameras.new("c")
o = bpy.data.objects.new("c", c)
s.collection.objects.link(o)
s.camera = o
p, t = Vector((-19, -108, 3.4)), Vector((4.5, 0, 14.2))
o.location = p
o.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler()
c.lens = 43
c.clip_end = 20000
r = s.render
r.engine = "CYCLES"
s.cycles.samples = 48
s.cycles.use_denoising = True
r.resolution_x = 1920
r.resolution_y = 1080
s.view_settings.view_transform = "Standard"
r.image_settings.file_format = "PNG"
r.filepath = __import__("os").path.abspath("before.png")
bpy.ops.render.render(write_still=True)
