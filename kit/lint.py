# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""mechanical checks that catch the usual 'looks fake' causes before anyone looks at a picture"""

import bpy, numpy as np


def visible(name, n=160):
    """share of an object's sampled points that the camera really sees (0 = modelled but hidden)"""
    from mathutils import Vector
    from bpy_extras.object_utils import world_to_camera_view as w2c

    sc = bpy.context.scene
    o = bpy.data.objects.get(name)
    cam = sc.camera
    if not o:
        return None
    dg = bpy.context.evaluated_depsgraph_get()
    V = o.data.vertices
    r = np.random.default_rng(0)
    k = 0
    org = cam.matrix_world.translation
    for i in r.choice(len(V), min(n, len(V)), replace=False):
        p = o.matrix_world @ V[int(i)].co
        u = w2c(sc, cam, p)
        if not (0 < u.x < 1 and 0 < u.y < 1 and u.z > 0):
            continue
        d = p - org
        L = d.length
        o0 = org
        dn = d.normalized()
        for _q in range(
            12
        ):  # names starting with _ are glass, drops, steam: look through them
            ok, h, _, _, ob, _ = sc.ray_cast(
                dg, o0, dn, distance=L * 1.01 - (o0 - org).length
            )
            if ok and ob and ob.name.startswith("_") and ob.name != name:
                o0 = h + dn * 1e-5
            else:
                break
        k += (not ok) or (h - org).length > L * (1 - 0.004)
    return k / min(n, len(V))


def run(sizes=None, ignore=(), contact=None, must_see=()):
    W = []
    dg = bpy.context.evaluated_depsgraph_get()
    used = {}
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
            used.setdefault(m.name, []).append(o.name) if m else None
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
    for n, os_ in used.items():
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
            if o.name.startswith(n) and o.type == "MESH"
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
    for n in must_see:
        v = visible(n)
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
