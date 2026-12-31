# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""camera, light, world"""

import bpy, math
from mathutils import Vector
from . import mat


def camera(loc, target, lens=70, fstop=5.6, focus=None):
    c = bpy.data.cameras.new("cam")
    o = bpy.data.objects.new("cam", c)
    s = bpy.context.scene
    s.collection.objects.link(o)
    s.camera = o
    l, t = Vector(loc), Vector(target)
    o.location = l
    o.rotation_euler = (t - l).to_track_quat("-Z", "Y").to_euler()
    c.lens = lens
    c.clip_start = 0.002
    c.clip_end = 20000
    if fstop:
        c.dof.use_dof = True
        c.dof.aperture_fstop = fstop
        c.dof.aperture_blades = 9
        c.dof.focus_distance = (Vector(focus or target) - l).dot((t - l).normalized())
    return o


def area(loc, target, size, power, col=(1, 1, 1), spread=180, visible=True):
    l = bpy.data.lights.new("area", "AREA")
    l.shape = "RECTANGLE"
    l.size, l.size_y = size
    l.energy = power
    l.color = col
    l.spread = math.radians(spread)
    o = bpy.data.objects.new("area", l)
    bpy.context.scene.collection.objects.link(o)
    v = Vector(loc)
    o.location = v
    o.rotation_euler = (Vector(target) - v).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = False
    o.visible_glossy = visible
    return o


def sun(az, el, power, angle=0.6, col=(1, 0.85, 0.68)):
    l = bpy.data.lights.new("sun", "SUN")
    l.energy = power
    l.angle = math.radians(angle)
    l.color = col
    o = bpy.data.objects.new("sun", l)
    bpy.context.scene.collection.objects.link(o)
    a, e = math.radians(az), math.radians(el)
    o.rotation_euler = (
        Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        .to_track_quat("Z", "Y")
        .to_euler()
    )
    return o


def world(paint):
    """paint(t,x,y,z,dir)->(colour socket, strength): a procedural environment, for when no HDRI is at hand"""
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    if w.node_tree is None:
        w.use_nodes = True
    w.node_tree.nodes.clear()
    t = mat.NT(w.node_tree)
    o = t("OutputWorld")
    d = t("TexCoord").outputs["Generated"]
    x = t("SeparateXYZ", {0: d}).outputs
    c, s = paint(t, x[0], x[1], x[2], d)
    b = t(
        "Background", {0: c if isinstance(c, bpy.types.NodeSocket) else (*c, 1), 1: s}
    )
    t.l.new(b.outputs[0], o.inputs[0])


def room(
    warm=(0.30, 0.22, 0.15), cool=(0.35, 0.42, 0.52), dark=(0.012, 0.010, 0.009), s=1.0
):
    """dim interior: window side cool, lamp side warm, soft clutter so that reflections have something to show"""

    def p(t, x, y, z, d):
        c = t.mix(t.rng(x, -0.9, -0.2, 1, 0), dark, cool)
        c = t.mix(t.rng(x, 0.3, 0.95), c, warm)
        c = t.mix(
            t.rng(t.noise(d, 2.6, 5, 0.6), 0.42, 0.62), tuple(v * 0.6 for v in dark), c
        )
        return t.mix(t.rng(z, -0.2, -0.6), c, dark), s

    world(p)
