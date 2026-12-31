# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""mechanical checks that catch the usual 'looks fake' causes before anyone looks at a picture"""

import bpy
import numpy as np


def _render_objects(layer):
    if layer.exclude or layer.collection.hide_render:
        return
    for obj in layer.collection.objects:
        if not obj.hide_render and obj.visible_camera:
            yield obj.name
    for child in layer.children:
        yield from _render_objects(child)


def _first_surface(sc, dg, origin, direction, distance, name, render_objects):
    # Viewport ray casts also hit render-hidden geometry. Walk past it and
    # transparent helpers (glass, drops, steam) within the camera clip range.
    start = origin
    for _ in range(64):
        remaining = distance - (start - origin).length
        if remaining <= 0:
            break
        ok, point, _, _, obj, _ = sc.ray_cast(dg, start, direction, distance=remaining)
        if not ok:
            break
        if obj.name in render_objects and (
            obj.name == name or not obj.name.startswith("_")
        ):
            return obj.name, point
        start = point + direction * max(1e-6, (point - origin).length * 1e-7)
    return None, None


def _frame_share(name, render_objects):
    """Check close-ups where visible surfaces are underrepresented by vertices."""
    sc = bpy.context.scene
    cam = sc.camera
    if not cam or cam.data.type != "PERSP":
        return 0.0
    dg = bpy.context.evaluated_depsgraph_get()
    tr, br, bl, tl = cam.data.view_frame(scene=sc)
    rotation = cam.matrix_world.to_3x3().normalized()
    hits = 0
    grid = 8
    for i in range(grid):
        x = (i + 0.5) / grid
        upper, lower = tl.lerp(tr, x), bl.lerp(br, x)
        for j in range(grid):
            local = upper.lerp(lower, (j + 0.5) / grid)
            ray = rotation @ (local / -local.z)
            start = cam.matrix_world.translation + ray * cam.data.clip_start
            distance = (cam.data.clip_end - cam.data.clip_start) * ray.length
            first, _ = _first_surface(
                sc, dg, start, ray.normalized(), distance, name, render_objects
            )
            hits += first == name
    return hits / grid**2


def visible(name, n=160, *, render_objects=None):
    """share of an object's sampled points that the camera really sees (0 = modelled but hidden)"""
    from bpy_extras.object_utils import world_to_camera_view as w2c

    sc = bpy.context.scene
    o = sc.objects.get(name)
    cam = sc.camera
    if not o:
        return None
    if render_objects is None:
        render_objects = set(_render_objects(bpy.context.view_layer.layer_collection))
    if name not in render_objects or o.type != "MESH" or not cam or n <= 0:
        return 0.0
    dg = bpy.context.evaluated_depsgraph_get()
    o = o.evaluated_get(dg)
    V = o.data.vertices
    if not V:
        return 0.0
    r = np.random.default_rng(0)
    k = 0
    org = cam.matrix_world.translation
    points = [V[int(i)].co for i in r.choice(len(V), min(n, len(V)), replace=False)]
    # A low-poly object may fill the crop with all front corners off-screen.
    # Use the remaining sample budget for the interiors of its faces.
    if len(points) < n:
        for face in o.data.polygons:
            if len(points) == n:
                break
            points.append(face.center)
            for i in face.vertices:
                if len(points) == n:
                    break
                points.append(face.center.lerp(V[i].co, 0.5))
    for point in points:
        p = o.matrix_world @ point
        u = w2c(sc, cam, p)
        if not (
            0 < u.x < 1
            and 0 < u.y < 1
            and cam.data.clip_start <= u.z <= cam.data.clip_end
        ):
            continue
        d = p - org
        L = d.length
        dn = d.normalized()
        o0 = org + d * (cam.data.clip_start / u.z)
        _, hit = _first_surface(sc, dg, o0, dn, (p - o0).length, name, render_objects)
        if hit is None or (hit - org).length > L * (1 - 0.004):
            k += 1
    return k / len(points)


def _size_match(name, key):
    """Keep named assemblies together without measuring 'panel' as part of 'pan'."""
    if key.endswith("*"):
        return name.startswith(key[:-1])
    if name == key:
        return True
    if not key or not name.startswith(key):
        return False
    separators = " ._-"
    return key[-1] in separators or name[len(key)] in separators


def run(sizes=None, ignore=(), contact=None, must_see=()):
    W = []
    dg = bpy.context.evaluated_depsgraph_get()
    used = set()
    for o in bpy.context.scene.objects:
        if (
            o.type != "MESH"
            or o.name.startswith("_")
            or any(o.name.startswith(i) for i in ignore)
        ):
            continue
        e = o.evaluated_get(dg)
        try:
            me = e.to_mesh()
        except RuntimeError:
            continue
        for m in o.data.materials:
            if m:
                used.add(m.name)
        if not len(o.data.materials) and len(me.polygons):
            W.append(("no-material", o.name, "no material at all"))
        n = len(me.edges)
        if 0 < n < 400000 and len(me.polygons):
            sm = np.empty(len(me.polygons) * 3, np.float32)
            me.polygons.foreach_get("normal", sm)
            sm = sm.reshape(-1, 3)
            le = np.empty(len(me.loops), np.int32)
            me.loops.foreach_get("edge_index", le)
            st = np.empty(len(me.polygons), np.int32)
            tot = st.copy()
            me.polygons.foreach_get("loop_start", st)
            me.polygons.foreach_get("loop_total", tot)
            pf = np.repeat(np.arange(len(st)), tot)
            od = np.argsort(le, kind="stable")
            E, F = le[od], pf[od]
            k = np.nonzero(E[1:] == E[:-1])[0]
            d = (sm[F[k]] * sm[F[k + 1]]).sum(1)
            bad = d < 0.5
            if bad.any():
                ev = np.empty(n * 2, np.int32)
                me.edges.foreach_get("vertices", ev)
                co = np.empty(len(me.vertices) * 3, np.float32)
                me.vertices.foreach_get("co", co)
                co = co.reshape(-1, 3)
                ev = ev.reshape(-1, 2)
                L = np.linalg.norm(co[ev[:, 0]] - co[ev[:, 1]], axis=1)
                sh = L[E[k][bad]].sum()
                big = max(o.dimensions) or 1
                if sh > big * 3.6:
                    W.append(
                        (
                            "sharp-edge",
                            o.name,
                            f"{sh / big:.1f}x its own size in unbevelled edges",
                        )
                    )
        e.to_mesh_clear()
    for n in sorted(used):
        nt = bpy.data.materials[n].node_tree
        for p in [x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"] if nt else []:
            f = [k for k in ("Base Color", "Roughness") if not p.inputs[k].is_linked]
            if p.inputs["Transmission Weight"].default_value > 0.5:
                f = [k for k in f if k != "Base Color"]
            if f:
                W.append(("flat-material", n, "constant " + " and ".join(f)))
    seen = {}
    for o in bpy.context.scene.objects:
        if o.type == "MESH" and o.data.users > 3:
            seen.setdefault(
                (
                    o.data.name,
                    tuple(round(v, 3) for v in o.rotation_euler),
                    tuple(round(v, 3) for v in o.scale),
                ),
                [],
            ).append(o.name)
    for k, v in seen.items():
        if len(v) > 4:
            W.append(
                ("clones", k[0], f"{len(v)} copies with identical rotation and scale")
            )
    for n, sz in (sizes or {}).items():
        P = [
            o
            for o in bpy.context.scene.objects
            if o.type == "MESH" and _size_match(o.name, n)
        ]
        if not P:
            W.append(("size", n, "object not found"))
            continue
        if len(P) == 1:
            d = np.sort(
                np.array(P[0].dimensions)
            )  # its own axes: a turned object is not a bigger one
        else:
            d = np.sort(
                np.ptp(
                    np.concatenate(
                        [
                            np.array(
                                [
                                    tuple(
                                        o.matrix_world
                                        @ __import__("mathutils").Vector(b)
                                    )
                                    for b in o.bound_box
                                ]
                            )
                            for o in P
                        ]
                    ),
                    axis=0,
                )
            )
        t = np.sort(np.array(sz))
        if (np.abs(d / t - 1) > 0.2).any():
            W.append(
                ("size", n, f"is {np.round(d, 3).tolist()} m, reference {t.tolist()} m")
            )
    for n, z in (
        contact or {}
    ).items():  # resting objects: lowest point must meet the support
        o = bpy.data.objects.get(n)
        if not o:
            W.append(("contact", n, "object not found"))
            continue
        if o.type != "MESH" or not o.data.vertices:
            W.append(("contact", n, "no mesh vertices"))
            continue
        a = np.empty(len(o.data.vertices) * 3, np.float32)
        o.data.vertices.foreach_get("co", a)
        M = np.array(o.matrix_world)
        lo = (a.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])[:, 2].min()
        g = lo - z
        if abs(g) > max(o.dimensions) * 0.015:
            W.append(
                (
                    "contact",
                    n,
                    f"{'floats' if g > 0 else 'sinks'} {abs(g) * 1000:.1f} mm",
                )
            )
    if must_see:
        render_objects = set(_render_objects(bpy.context.view_layer.layer_collection))
    for n in must_see:
        v = visible(n, render_objects=render_objects)
        # A macro shot can show almost nothing but one part of a larger mesh.
        if (
            v is not None
            and v < 0.12
            and n in render_objects
            and _frame_share(n, render_objects) >= 0.12
        ):
            continue
        if v is None or v < 0.12:
            W.append(
                (
                    "hidden",
                    n,
                    "not found"
                    if v is None
                    else f"only {v * 100:.0f}% of it can be seen from this camera",
                )
            )
    if bpy.context.scene.camera and not bpy.context.scene.camera.data.dof.use_dof:
        W.append(("camera", "cam", "no depth of field"))
    o = []
    k = set()  # one line per kind of object; .001 .002 copies say the same thing
    for w in W:
        q = (w[0], w[1].split(".")[0])
        if q not in k:
            k.add(q)
            o.append(w)
    return o
