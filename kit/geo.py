# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""geometry: noise, lathe, extrusions, rounded boxes, scattering. All sizes in metres."""

import bpy, bmesh, math, numpy as np
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree

UP = np.array([0, 0, 1.0])
_L = np.random.default_rng(77).random((64, 64, 64)).astype(np.float32)


def vn(p):
    return (
        map_coordinates(
            _L, (np.asarray(p).reshape(-1, 3).T % 64), order=1, mode="grid-wrap"
        )
        * 2
        - 1
    )


def fbm(p, sc=1.0, oct=5, gain=0.5, lac=2.03):
    p = np.asarray(p, float).reshape(-1, 3) * sc
    o = np.zeros(len(p))
    a = 1
    t = 0
    for i in range(oct):
        o += a * vn(p + i * 17.3)
        t += a
        a *= gain
        p = p * lac
    return o / t * 1.6


def ridged(p, sc=1.0, oct=6, gain=0.5):
    p = np.asarray(p, float).reshape(-1, 3) * sc
    o = np.zeros(len(p))
    a = 1
    t = 0
    w = 1
    for i in range(oct):
        n = np.clip(1 - np.abs(vn(p + i * 31.7)) * 1.6, 0, 1) ** 2 * w
        w = np.clip(n * 1.6, 0, 1)
        o += a * n
        t += a
        a *= gain
        p = p * 2.07
    return o / t


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def cells(p, size, seed, k=2):
    """distances to the k nearest random points, and the index of the nearest"""
    r = np.random.default_rng(seed)
    lo, hi = p.min(0) - size * 2, p.max(0) + size * 2
    n = int(min(600000, max(8, np.prod((hi - lo) / size))))
    d, i = cKDTree(r.uniform(lo, hi, (n, 3))).query(p, k=k, workers=2)
    return d / size, i


def sphere_points(n):
    i = np.arange(n) + 0.5
    ph = np.arccos(1 - 2 * i / n)
    th = math.pi * (1 + 5**0.5) * i
    return np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1)


def gridf(nu, nv, off=0, wrap=False):
    if wrap:
        i = np.arange(nu * (nv - 1))
        r, c = i // nu, i % nu
        d = (c + 1) % nu
        return (
            np.stack([r * nu + c, r * nu + d, (r + 1) * nu + d, (r + 1) * nu + c], 1)
            + off
        )
    i = np.arange((nu - 1) * (nv - 1))
    r, c = i // (nu - 1), i % (nu - 1)
    a = r * nu + c
    return np.stack([a, a + 1, a + nu + 1, a + nu], 1) + off


def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def mesh(name, V, F, mat=None, smooth=True, attrs=None, linked=True):
    V = np.asarray(V, np.float32).reshape(-1, 3)
    F = np.asarray(F, np.int32)
    me = bpy.data.meshes.new(name)
    k = F.shape[1]
    me.vertices.add(len(V))
    me.loops.add(F.size)
    me.polygons.add(len(F))
    me.vertices.foreach_set("co", V.ravel())
    me.loops.foreach_set("vertex_index", F.ravel())
    me.polygons.foreach_set("loop_start", np.arange(0, F.size, k, dtype=np.int32))
    me.update(calc_edges=True)
    me.validate()
    me.polygons.foreach_set("use_smooth", np.full(len(me.polygons), smooth))
    for n, x in (attrs or {}).items():
        me.attributes.new(n, "FLOAT", "POINT").data.foreach_set(
            "value", np.asarray(x, np.float32).ravel()
        )
    o = bpy.data.objects.new(name, me)
    if mat:
        me.materials.append(mat)
    return link(o) if linked else o


def coords(o):
    a = np.empty(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get("co", a)
    return a.reshape(-1, 3)


def set_coords(o, V):
    o.data.vertices.foreach_set("co", np.asarray(V, np.float32).ravel())
    o.data.update()


def normals(o):
    a = np.empty(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get("normal", a)
    return a.reshape(-1, 3)


def put(o, loc=(0, 0, 0), rot=(0, 0, 0), scale=None, parent=None):
    o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    if scale is not None:
        o.scale = (scale,) * 3 if np.isscalar(scale) else scale
    if parent:
        o.parent = parent
    return o


def fillet(P, seg=5):
    """[(r,z,radius)...] -> polyline with every corner rounded. No real object has a perfectly sharp edge."""
    P = [(*p, 0) if len(p) == 2 else p for p in P]
    o = []
    for i, (x, y, r) in enumerate(P):
        p = np.array([x, y], float)
        if r <= 0 or i in (0, len(P) - 1):
            o.append(p)
            continue
        a = np.array(P[i - 1][:2], float) - p
        b = np.array(P[i + 1][:2], float) - p
        la, lb = np.linalg.norm(a), np.linalg.norm(b)
        a /= la
        b /= lb
        th = math.acos(np.clip(a @ b, -1, 1))
        if th > 3.1:
            o.append(p)
            continue
        t = min(r / math.tan(th / 2), la * 0.49, lb * 0.49)
        for k in range(seg + 1):
            u = k / seg
            o.append(
                (1 - u) ** 2 * (p + a * t) + 2 * u * (1 - u) * p + u * u * (p + b * t)
            )
    return np.array(o)


def lathe(name, P, mat, seg=128, knurl=None, seg_f=5, linked=True):
    """revolve a filleted profile about z. knurl=(z0,z1,count,depth) cuts a grip into that band"""
    Q = fillet(P, seg_f)
    if knurl:
        z0, z1, n, dp = knurl
        seg = max(seg, n * 6)
        R = []  # extra rings so the knurl fades at its ends
        for a, b in zip(Q[:-1], Q[1:]):
            R.append(a)
            if (
                abs(a[1] - b[1]) > 1e-6
                and min(a[1], b[1]) < z1
                and max(a[1], b[1]) > z0
            ):
                for u in np.linspace(0, 1, 12)[1:-1]:
                    R.append(a + (b - a) * u)
        Q = np.array(R + [Q[-1]])
    t = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    r = np.repeat(Q[:, :1], seg, 1)
    z = np.repeat(Q[:, 1:], seg, 1)
    if knurl:
        e = (z1 - z0) * 0.10
        m = ss(z0, z0 + e, z) * ss(z1, z1 - e, z) * (r > Q[:, 0].max() * 0.8)
        tri = np.abs(((t * n / (2 * math.pi)) % 1) * 2 - 1)
        r = r - dp * m * ss(0.25, 0.75, tri)[None]
    V = np.stack([r * np.cos(t), r * np.sin(t), z], -1).reshape(-1, 3)
    return mesh(name, V, gridf(seg, len(Q), wrap=True), mat, linked=linked)


def rbox(name, size, mat, r=0.001, seg=3):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if r > 0:
        bmesh.ops.bevel(
            bm,
            geom=bm.edges[:],
            offset=min(r, min(size) * 0.49),
            segments=seg,
            profile=0.5,
            affect="EDGES",
        )
    return _bm(name, bm, mat)


def _bm(name, bm, mat):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    o = link(bpy.data.objects.new(name, me))
    if mat:
        me.materials.append(mat)
    m = o.modifiers.new("wn", "WEIGHTED_NORMAL")
    m.keep_sharp = True
    return o


def outline(P, seg=10):
    """closed 2D polygon [(x,y,r)] -> rounded outline points"""
    n = len(P)
    o = []
    for i, (x, y, r) in enumerate(P):
        p = np.array([x, y], float)
        a = np.array(P[i - 1][:2], float) - p
        b = np.array(P[(i + 1) % n][:2], float) - p
        la, lb = np.linalg.norm(a), np.linalg.norm(b)
        a /= la
        b /= lb
        th = math.acos(np.clip(a @ b, -1, 1))
        t = min(r / max(math.tan(th / 2), 1e-6), la * 0.499, lb * 0.499)
        if r <= 0:
            o.append(p)
            continue
        c = p + (a + b) / np.linalg.norm(a + b) * (t / math.cos(th / 2))
        q0, q1 = p + a * t - c, p + b * t - c
        R = np.linalg.norm(q0)
        a0 = math.atan2(q0[1], q0[0])
        d = (math.atan2(q1[1], q1[0]) - a0 + math.pi) % (2 * math.pi) - math.pi
        o += [
            c + R * np.array([math.cos(a0 + d * k / seg), math.sin(a0 + d * k / seg)])
            for k in range(seg + 1)
        ]
    return np.array(o)


def extrude(name, pts, h, mat, bev=0.0005, seg=3):
    """prism from a 2D outline, both rims rounded"""
    bm = bmesh.new()
    v = [bm.verts.new((x, y, 0)) for x, y in pts]
    f = bm.faces.new(v)
    bm.normal_update()
    # extrude_face_region copies the source normal to the moving cap.
    if f.normal.z * h < 0:
        f.normal_flip()
    g = bmesh.ops.extrude_face_region(bm, geom=[f])
    t = [e for e in g["geom"] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=(0, 0, h), verts=t)
    bm.normal_update()
    if bev > 0:
        rim = (
            [
                e
                for e in bm.edges
                if len(e.link_faces) == 2
                and len(e.link_faces[0].verts) != len(e.link_faces[1].verts)
            ]
            if len(pts) > 4
            else [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-9]
        )
        bmesh.ops.bevel(
            bm, geom=rim, offset=bev, segments=seg, profile=0.5, affect="EDGES"
        )
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return _bm(name, bm, mat)


def text(s, size, mat, h=0.00004, align="CENTER"):
    c = bpy.data.curves.new("t", "FONT")
    c.body = s
    c.size = size
    c.extrude = h
    c.align_x = align
    c.align_y = "CENTER"
    c.resolution_u = 4
    c.materials.append(mat)
    return link(bpy.data.objects.new("t_" + s[:8], c))


def ring_text(items, r, size, mat, z=0, a0=90, step=None, face="out", flip=1):
    """engraved scale: face='up' lies on a dial, face='out' wraps a barrel"""
    O = []
    n = len(items)
    step = step or 360 / n
    for i, s in enumerate(items):
        o = text(s, size, mat)
        a = math.radians(a0 + flip * i * step)
        from mathutils import Matrix

        M = (
            Matrix.Rotation(a, 4, "Z")
            @ Matrix.Translation((r, 0, z))
            @ (
                Matrix.Rotation(math.radians(-90), 4, "Z")
                if face == "up"
                else Matrix.Rotation(math.radians(90), 4, "Z")
                @ Matrix.Rotation(math.radians(90), 4, "X")
            )
        )
        o.matrix_world = M
        O.append(o)
    return O


def tube(name, P, rad, mat, seg=14, cap=True, attrs=None):
    """round sweep along points; rad may vary"""
    P = np.asarray(P, float)
    n = len(P)
    rad = np.broadcast_to(np.asarray(rad, float), (n,))
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    u = np.cross(T[0], [0, 0, 1.0] if abs(T[0][2]) < 0.9 else [1.0, 0, 0])
    u /= np.linalg.norm(u)
    U = []
    for t in T:
        u = u - t * (u @ t)
        u /= np.linalg.norm(u)
        U.append(u)
    U = np.array(U)
    W = np.cross(T, U)
    a = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    V = (
        P[:, None]
        + rad[:, None, None]
        * (
            np.cos(a)[None, :, None] * U[:, None]
            + np.sin(a)[None, :, None] * W[:, None]
        )
    ).reshape(-1, 3)
    F = gridf(seg, n, wrap=True)
    if cap:
        V = np.concatenate([V, P[:1], P[-1:]])
        j = np.arange(seg)
        k = (j + 1) % seg
        A = np.stack([np.full(seg, n * seg), k, j, j], 1)
        B = np.stack(
            [
                np.full(seg, n * seg + 1),
                (n - 1) * seg + j,
                (n - 1) * seg + k,
                (n - 1) * seg + k,
            ],
            1,
        )
        o = mesh(name, V, F, mat, attrs=attrs)
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.verts.ensure_lookup_table()
        for q in np.concatenate([A, B]):
            bm.faces.new([bm.verts[int(i)] for i in q[:3]]).smooth = True
        bm.to_mesh(o.data)
        bm.free()
        return o
    return mesh(name, V, F, mat, attrs=attrs)


def scatter(name, pts, rot, scl, protos, seed=0):
    """thousands of instances for the memory of a few. rot in radians, scl (n,3)"""
    col = bpy.data.collections.new(name + "_src")
    for o in protos:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(pts))
    me.vertices.foreach_set("co", np.asarray(pts, np.float32).ravel())
    for n, x in (("rot", rot), ("scl", scl)):
        me.attributes.new(n, "FLOAT_VECTOR", "POINT").data.foreach_set(
            "vector", np.asarray(x, np.float32).ravel()
        )
    me.attributes.new("pick", "INT", "POINT").data.foreach_set(
        "value",
        np.random.default_rng(seed).integers(0, len(protos), len(pts)).astype(np.int32),
    )
    o = link(bpy.data.objects.new(name, me))
    ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
    for io in ("INPUT", "OUTPUT"):
        ng.interface.new_socket("Geometry", in_out=io, socket_type="NodeSocketGeometry")
    N, L = ng.nodes, ng.links
    I = N.new("NodeGroupInput")
    O = N.new("NodeGroupOutput")
    mp = N.new("GeometryNodeMeshToPoints")
    ip = N.new("GeometryNodeInstanceOnPoints")
    ci = N.new("GeometryNodeCollectionInfo")
    ci.inputs[0].default_value = col
    ci.inputs["Separate Children"].default_value = True
    ci.inputs["Reset Children"].default_value = True

    def at(n, t):
        q = N.new("GeometryNodeInputNamedAttribute")
        q.data_type = t
        q.inputs[0].default_value = n
        return [s for s in q.outputs if s.enabled][0]

    L.new(I.outputs[0], mp.inputs[0])
    L.new(mp.outputs[0], ip.inputs["Points"])
    L.new(ci.outputs[0], ip.inputs["Instance"])
    ip.inputs["Pick Instance"].default_value = True
    L.new(at("pick", "INT"), ip.inputs["Instance Index"])
    e = N.new("FunctionNodeEulerToRotation")
    L.new(at("rot", "FLOAT_VECTOR"), e.inputs[0])
    L.new(e.outputs[0], ip.inputs["Rotation"])
    L.new(at("scl", "FLOAT_VECTOR"), ip.inputs["Scale"])
    L.new(ip.outputs[0], O.inputs[0])
    o.modifiers.new("gn", "NODES").node_group = ng
    return o


def align(N_, spin=0.0):
    """euler angles that turn +z onto each normal"""
    N_ = np.asarray(N_, float)
    N_ = N_ / np.linalg.norm(N_, axis=1, keepdims=True)
    b = np.arccos(np.clip(N_[:, 2], -1, 1))
    a = np.arctan2(N_[:, 1], N_[:, 0])
    from mathutils import Matrix

    o = []
    sp = np.broadcast_to(spin, (len(N_),))
    for x, y, s in zip(a, b, sp):
        o.append(
            (
                Matrix.Rotation(x, 3, "Z")
                @ Matrix.Rotation(y, 3, "Y")
                @ Matrix.Rotation(s, 3, "Z")
            ).to_euler()
        )
    return np.array([tuple(e) for e in o])


def cached(name, fn, *key):
    """Cache a simulation. Pass every input defined outside fn as a key."""
    import hashlib, inspect, sys, time
    from pathlib import Path
    from tempfile import TemporaryDirectory

    digest = hashlib.sha256(inspect.getsource(fn).encode())
    for value in (bpy.app.version, *key):
        array = np.asarray(value)
        if array.dtype.hasobject:
            raise TypeError("Simulation keys must be scalar values or arrays")
        digest.update(repr((array.dtype.str, array.shape)).encode())
        digest.update(array.tobytes())
    directory = Path(sys.argv[1]).absolute().parent / "cache"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{name}_{digest.hexdigest()[:24]}.npy"
    if path.exists():
        return np.load(path, allow_pickle=False)
    start = time.monotonic()
    result = fn()
    with TemporaryDirectory(dir=directory) as tmp:
        temporary = Path(tmp) / path.name
        np.save(temporary, result, allow_pickle=False)
        temporary.replace(path)
    print(f"SIM {name} {time.monotonic() - start:.0f}s")
    return result


def plate(name, loops, h, mat, bev=0.00003, z=0.0, res=3):
    """flat part cut from sheet: loops=[outer, hole, hole...] as (n,2) arrays. Rims and holes both get a chamfer"""
    c = bpy.data.curves.new(name, "CURVE")
    c.dimensions = "2D"
    c.fill_mode = "BOTH"
    c.extrude = h / 2 - bev
    c.bevel_depth = bev
    c.bevel_resolution = res
    c.offset = -bev
    for L in loops:
        L = np.asarray(L, float)
        s = c.splines.new("POLY")
        s.points.add(len(L) - 1)
        s.points.foreach_set(
            "co",
            np.concatenate([L, np.zeros((len(L), 1)), np.ones((len(L), 1))], 1)
            .astype(np.float32)
            .ravel(),
        )
        s.use_cyclic_u = True
    o = bpy.data.objects.new(name, c)
    link(o)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    bpy.data.objects.remove(o)
    me.name = name
    V = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", V)
    V = V.reshape(-1, 3)
    V[:, 2] += h / 2 + z
    me.vertices.foreach_set("co", V.ravel())
    me.materials.clear()
    me.materials.append(mat)
    # Large faces are cut into slivers; smooth shading would draw a line along each one.
    nz = np.empty(len(me.polygons) * 3, np.float32)
    me.polygons.foreach_get("normal", nz)
    me.polygons.foreach_set("use_smooth", np.abs(nz.reshape(-1, 3)[:, 2]) < 0.9995)
    o = link(bpy.data.objects.new(name, me))
    w = o.modifiers.new("weld", "WELD")
    w.merge_threshold = 1e-7
    return o


def circle(r, n=96, c=(0, 0)):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    return np.stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a)], 1)


def arc(r, a0, a1, n=40, c=(0, 0)):
    a = np.radians(np.linspace(a0, a1, n))
    return np.stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a)], 1)


def gear(n, r, depth, shape="clock", per=14):
    """tooth outline. clock: rounded cycloid teeth; wolf: hooked ratchet teeth; escape: long thin club teeth"""
    u = np.linspace(0, 1, per, endpoint=False)
    P = []
    for i in range(n):
        for x in u:
            if shape == "clock":
                t = abs(x * 2 - 1)
                q = (
                    ss(0.62, 0.50, t) * 0.55
                    + 0.45 * np.sqrt(max(0, 1 - (t / 0.52) ** 2))
                    if t < 0.62
                    else 0
                )
                ang = x
            elif shape == "wolf":
                q = x**1.15 if x < 0.86 else (1 - x) / 0.14
                ang = x + 0.10 * q
            else:
                q = np.interp(
                    x, [0, 0.40, 0.52, 0.80, 0.86, 1], [0, 0.04, 0.35, 1.0, 0.96, 0]
                )
                ang = x + 0.05 * q
            a = 2 * math.pi * (i + ang) / n
            P.append(
                (
                    (r - depth * (1 - q)) * math.cos(a),
                    (r - depth * (1 - q)) * math.sin(a),
                )
            )
    return np.array(P)


def windows(k, r1, r2, w, rc=0.2, rot=0.0):
    """k openings between spokes of constant width w, corners rounded with rc"""
    O = []
    for i in range(k):
        a0 = rot + 2 * math.pi * i / k
        a1 = a0 + 2 * math.pi / k
        g = lambda r: math.asin(min(0.9, w / 2 / r))
        A = np.linspace(a0 + g(r2), a1 - g(r2), 26)
        B = np.linspace(a1 - g(r1), a0 + g(r1), 16)
        P = [
            (r2 * math.cos(a), r2 * math.sin(a), rc if j in (0, 25) else 0)
            for j, a in enumerate(A)
        ] + [
            (r1 * math.cos(a), r1 * math.sin(a), rc if j in (0, 15) else 0)
            for j, a in enumerate(B)
        ]
        q = outline_open(P)
        O.append(q)
    return O


def outline_open(P, seg=6):
    """like outline(), but corner fillets may eat several short edges (for polygons with sampled arcs)"""
    P = [tuple(p) for p in P]
    X = np.array([p[:2] for p in P])
    R = np.array([p[2] for p in P])
    n = len(P)
    d = np.linalg.norm(np.roll(X, -1, 0) - X, axis=1)
    s = np.concatenate([[0], np.cumsum(d)])
    T = s[-1]
    XX = np.concatenate([X, X[:1]])
    at = lambda t: np.array(
        [np.interp(t % T, s, XX[:, 0]), np.interp(t % T, s, XX[:, 1])]
    )
    cor = [(s[i], R[i]) for i in range(n) if R[i] > 0]
    o = []
    for i in range(n):
        if R[i] > 0:
            a, b = at(s[i] - R[i]), at(s[i] + R[i])
            o += [
                (1 - u) ** 2 * a + 2 * u * (1 - u) * X[i] + u * u * b
                for u in np.linspace(0, 1, seg + 1)
            ]
        elif not any(min((s[i] - c) % T, (c - s[i]) % T) < r for c, r in cor):
            o.append(X[i])
    return np.array(o)


def cjk():
    """a font with Chinese glyphs, wherever this machine keeps one"""
    import glob, os

    for p in (
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/**/NotoSansCJK*.ttc",
        "/usr/share/fonts/**/NotoSansSC*.[ot]tf",
        "/System/Library/Fonts/Hiragino Sans GB.ttc",
        "/System/Library/Fonts/STHeiti Medium.ttc",
        "C:/Windows/Fonts/msyhbd.ttc",
        "C:/Windows/Fonts/simhei.ttf",
    ):
        for f in sorted(glob.glob(p, recursive=True)):
            try:
                return bpy.data.fonts.load(f, check_existing=True)
            except RuntimeError:
                pass
    print("NOTE no Chinese font found; signs will show boxes")
    return None


def sign(s, size, mat, h=0.004, neon=0.0, line=1.0, font=None):
    """lettering standing up, facing -y. neon=tube radius draws glowing outlines instead of solid letters"""
    c = bpy.data.curves.new("sign", "FONT")
    c.body = s
    c.size = size
    c.align_x = "CENTER"
    c.align_y = "CENTER"
    c.space_line = line
    f = font or cjk()
    if f:
        c.font = f
    if neon:
        c.fill_mode = "NONE"
        c.bevel_depth = neon
        c.bevel_resolution = 2
        c.resolution_u = 5
    else:
        c.extrude = h
        c.bevel_depth = min(h * 0.3, 0.0015)
    c.materials.append(mat)
    o = link(bpy.data.objects.new("t_sign", c))
    o.rotation_euler = (math.pi / 2, 0, 0)
    return o
