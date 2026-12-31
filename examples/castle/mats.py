# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

import bpy


class NT:
    def __init__(s, nt):
        s.t = nt
        s.n = nt.nodes
        s.l = nt.links

    def __call__(s, ty, ins=None, **kw):
        n = s.n.new("ShaderNode" + ty)
        for k, v in kw.items():
            setattr(n, k, v)
        for k, v in (ins or {}).items():
            i = n.inputs[k]
            if isinstance(v, bpy.types.NodeSocket):
                s.l.new(v, i)
            else:
                i.default_value = v
        return n

    def noise(s, co, sc, det=5, ro=0.55, dist=0):
        return s(
            "TexNoise",
            {
                "Vector": co,
                "Scale": sc,
                "Detail": det,
                "Roughness": ro,
                "Distortion": dist,
            },
        ).outputs[0]

    def rng(s, x, a, b, c=0.0, d=1.0):
        return s("MapRange", {0: x, 1: a, 2: b, 3: c, 4: d}).outputs[0]

    def m(s, op, a, b=0.0, c=0.0):
        return s("Math", {0: a, 1: b, 2: c}, operation=op).outputs[0]

    def mix(s, f, a, b, mode="MIX"):
        n = s("Mix", data_type="RGBA", blend_type=mode)
        I = [i for i in n.inputs if i.enabled]
        for i, v in zip(I, (f, a, b)):
            if isinstance(v, bpy.types.NodeSocket):
                s.l.new(v, i)
            else:
                i.default_value = v if i.type == "VALUE" else (*v, 1)[:4]
        return [o for o in n.outputs if o.enabled][0]

    def scale(s, co, v):
        return s("Mapping", {"Vector": co, "Scale": v}).outputs[0]

    def bump(s, h, st, d, nrm=None):
        return s(
            "Bump",
            {
                "Height": h,
                "Strength": st,
                "Distance": d,
                **({"Normal": nrm} if nrm else {}),
            },
        ).outputs[0]


def new(name):
    m = bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    m.node_tree.nodes.clear()
    t = NT(m.node_tree)
    o = t("OutputMaterial")
    return m, t, o


def fin(t, o, col, rough, nrm=None, **kw):
    p = t(
        "BsdfPrincipled",
        {
            "Base Color": col if isinstance(col, bpy.types.NodeSocket) else (*col, 1),
            "Roughness": rough,
            **kw,
        },
    )
    if nrm:
        t.l.new(nrm, p.inputs["Normal"])
    t.l.new(p.outputs[0], o.inputs[0])
    return p


def common(t):
    g = t("NewGeometry")
    co = g.outputs["Position"]
    z = t("SeparateXYZ", {0: co}).outputs[2]
    nz = t("SeparateXYZ", {0: g.outputs["Normal"]}).outputs[2]
    a = t("Attribute", attribute_name="st")
    s = t("SeparateColor", {0: a.outputs[0]})
    return co, z, nz, s.outputs[0], s.outputs[1], s.outputs[2], a.outputs["Alpha"]


def moss(t, col, co, z, nz, lo=0.35, hi=0.8, amt=1.0):
    f = t.m(
        "MULTIPLY",
        t.rng(nz, lo, hi),
        t.rng(t.noise(co, 1.3, 6, 0.65), 0.42, 0.62, 0, amt),
    )
    return t.mix(
        f, col, t.mix(t.noise(co, 9, 3), (0.035, 0.045, 0.012), (0.10, 0.11, 0.035))
    )


def stone():
    m, t, o = new("stone")
    co, z, nz, r, h, ht, tone = common(t)
    c = t.mix(r, (0.095, 0.086, 0.075), (0.285, 0.257, 0.213))
    c = t.mix(t.rng(h, 0.62, 1, 0, 0.75), c, (0.30, 0.205, 0.125))
    c = t.mix(t.rng(h, 0.0, 0.22, 0.6, 0), c, (0.17, 0.18, 0.19))
    c = t.mix(t.rng(tone, 0, 1, 0, 0.75), c, (0.40, 0.355, 0.28))  # dressed sandstone
    c = t.mix(
        0.75,
        c,
        t.mix(t.noise(co, 14, 6, 0.65), (0.45, 0.45, 0.45), (1.5, 1.5, 1.5)),
        "MULTIPLY",
    )
    c = t.mix(
        0.7,
        c,
        t.mix(
            t.rng(t.noise(co, 0.22, 5, 0.6), 0.33, 0.67),
            (0.55, 0.54, 0.52),
            (1.32, 1.29, 1.24),
        ),
        "MULTIPLY",
    )
    c = t.mix(
        0.8,
        c,
        t.mix(
            t.rng(t.noise(co, 0.55, 7, 0.68, 0.3), 0.36, 0.62),
            (0.34, 0.335, 0.32),
            (1.25, 1.21, 1.14),
        ),
        "MULTIPLY",
    )
    # run-off streaks below parapets and sills
    st = t.m(
        "MULTIPLY",
        t.rng(t.noise(t.scale(co, (1.7, 1.7, 0.08)), 1.0, 6, 0.62), 0.40, 0.56),
        t.rng(ht, 0.0, 1.0, 1, 0.22),
    )
    c = t.mix(t.m("MULTIPLY", st, 0.80), c, (0.036, 0.034, 0.03))
    c = t.mix(
        t.rng(t.noise(co, 2.3, 8, 0.72, 0.4), 0.565, 0.64, 0, 0.55),
        c,
        (0.42, 0.42, 0.35),
    )  # pale lichen
    c = t.mix(
        t.rng(t.noise(co, 3.7, 6, 0.7), 0.67, 0.72, 0, 0.6), c, (0.36, 0.19, 0.035)
    )
    dz = t.m("ADD", z, t.rng(t.noise(co, 0.6, 6, 0.65), 0.3, 0.7, -1.6, 1.6))
    c = t.mix(
        t.rng(dz, 5.4, 7.8, 0.72, 0),
        c,
        t.mix(t.noise(co, 5, 5), (0.030, 0.036, 0.016), (0.085, 0.085, 0.045)),
    )
    c = moss(t, c, co, z, nz)
    c = t.mix(t.rng(z, 0.2, 2.2, 0.85, 0), c, (0.03, 0.032, 0.022))
    b = t.bump(
        t("TexVoronoi", {"Vector": co, "Scale": 9.0}, feature="SMOOTH_F1").outputs[0],
        0.35,
        0.035,
    )
    b = t.bump(t.noise(co, 8, 8, 0.70), 0.75, 0.05, b)
    b = t.bump(t.noise(co, 55, 4, 0.65), 0.5, 0.010, b)
    fin(
        t,
        o,
        c,
        t.rng(t.noise(co, 6, 4), 0.3, 0.7, 0.72, 0.95),
        b,
        **{"Specular IOR Level": 0.35},
    )
    return m


def mortar():
    m, t, o = new("mortar")
    co, z, nz, *_ = common(t)
    c = t.mix(t.noise(co, 1.1, 6, 0.65), (0.13, 0.118, 0.098), (0.34, 0.31, 0.255))
    c = t.mix(t.rng(z, 0.2, 2.2, 0.85, 0), c, (0.03, 0.032, 0.022))
    fin(t, o, c, 0.95, t.bump(t.noise(co, 30, 5, 0.65), 0.6, 0.03))
    return m


def slate():
    m, t, o = new("slate")
    co, z, nz, r, h, ht, tone = common(t)
    c = t.mix(r, (0.030, 0.034, 0.040), (0.105, 0.108, 0.112))
    c = t.mix(t.rng(h, 0.78, 1, 0, 0.7), c, (0.115, 0.088, 0.075))
    c = t.mix(
        0.6,
        c,
        t.mix(t.noise(co, 5, 6, 0.65), (0.5, 0.5, 0.5), (1.5, 1.5, 1.5)),
        "MULTIPLY",
    )
    c = t.mix(
        t.rng(t.noise(co, 2.6, 8, 0.72, 0.4), 0.56, 0.63, 0, 0.6), c, (0.33, 0.34, 0.27)
    )
    c = t.mix(
        t.m("MULTIPLY", t.rng(t.noise(co, 0.8, 7, 0.7), 0.52, 0.66), 0.75),
        c,
        (0.055, 0.062, 0.02),
    )
    fin(
        t,
        o,
        c,
        t.rng(t.noise(co, 9, 3), 0.3, 0.7, 0.42, 0.75),
        t.bump(t.noise(co, 22, 4), 0.4, 0.01),
    )
    return m


def rock():
    m, t, o = new("rock")
    co, z, nz, *_ = common(t)
    gr = t("Attribute", attribute_name="grass").outputs["Fac"]
    cv = t("Attribute", attribute_name="cav").outputs["Fac"]
    pa = t("Attribute", attribute_name="path").outputs["Fac"]
    zz = t.m("ADD", z, t.rng(t.noise(co, 0.5, 5, 0.6), 0, 1, -0.55, 0.55))
    bed = t(
        "Mapping", {"Vector": co, "Rotation": (0.12, -0.32, 0), "Scale": (0.7, 0.7, 6)}
    ).outputs[0]
    c = t.mix(
        t.rng(t.noise(co, 0.6, 9, 0.70, 0.6), 0.32, 0.68),
        (0.050, 0.046, 0.042),
        (0.20, 0.185, 0.16),
    )
    c = t.mix(
        0.85,
        c,
        t.mix(
            t.rng(t.noise(bed, 1.0, 8, 0.72), 0.3, 0.7),
            (0.35, 0.34, 0.33),
            (1.6, 1.55, 1.45),
        ),
        "MULTIPLY",
    )
    c = t.mix(
        0.8,
        c,
        t.mix(
            t.rng(t.noise(co, 6, 8, 0.72), 0.3, 0.7), (0.5, 0.5, 0.5), (1.5, 1.5, 1.5)
        ),
        "MULTIPLY",
    )
    c = t.mix(
        t.rng(t.noise(co, 1.9, 10, 0.78, 0.5), 0.555, 0.60, 0, 0.60),
        c,
        (0.36, 0.36, 0.31),
    )
    c = t.mix(
        t.m(
            "MULTIPLY", t.rng(t.noise(co, 1.2, 7, 0.72), 0.63, 0.68), t.rng(z, 0.9, 1.6)
        ),
        c,
        (0.33, 0.18, 0.03),
    )
    c = t.mix(t.rng(cv, 0.02, 0.16, 0, 0.88), c, (0.014, 0.013, 0.010))
    mo = t.m(
        "MULTIPLY",
        t.rng(nz, 0.55, 0.9),
        t.m(
            "MULTIPLY", t.rng(t.noise(co, 0.9, 8, 0.72), 0.45, 0.60), t.rng(z, 1.6, 2.6)
        ),
    )
    c = t.mix(
        mo, c, t.mix(t.noise(co, 7, 4), (0.040, 0.045, 0.012), (0.12, 0.12, 0.035))
    )
    c = t.mix(t.rng(zz, 1.15, 1.6, 0.92, 0), c, (0.016, 0.016, 0.014))
    k = t.m(
        "MULTIPLY",
        t.rng(zz, 0.35, 0.75, 1, 0),
        t.rng(t.noise(co, 2.2, 6, 0.7), 0.36, 0.5),
    )
    c = t.mix(
        k, c, t.mix(t.noise(co, 8, 4), (0.028, 0.020, 0.006), (0.13, 0.082, 0.018))
    )
    g = t.m("ADD", gr, t.rng(t.noise(co, 1.5, 6, 0.7), 0.3, 0.7, -0.45, 0.45))
    c = t.mix(
        t.rng(g, 0.42, 0.62),
        c,
        t.mix(t.noise(co, 3.5, 5, 0.6), (0.045, 0.052, 0.016), (0.135, 0.125, 0.045)),
    )
    c = t.mix(
        t.rng(
            t.m("ADD", pa, t.rng(t.noise(co, 2.5, 6, 0.7), 0.3, 0.7, -0.3, 0.3)),
            0.45,
            0.62,
        ),
        c,
        t.mix(t.noise(co, 22, 5, 0.7), (0.085, 0.07, 0.052), (0.27, 0.235, 0.185)),
    )
    b = t.bump(t.noise(bed, 1.3, 8, 0.7), 0.9, 0.16)
    b = t.bump(t.noise(co, 3.2, 9, 0.72), 0.9, 0.16, b)
    b = t.bump(t.noise(co, 24, 6, 0.7), 0.7, 0.02, b)
    fin(t, o, c, t.rng(zz, 0.6, 1.7, 0.33, 0.90), b, **{"Specular IOR Level": 0.3})
    return m


def grass():
    m, t, o = new("grass")
    a = t("Attribute", attribute_name="st")
    s = t("SeparateColor", {0: a.outputs[0]})
    i = t("ObjectInfo").outputs["Random"]
    co = t("NewGeometry").outputs["Position"]
    c = t.mix(
        t.rng(t.noise(co, 0.35, 4), 0.35, 0.65),
        (0.05, 0.068, 0.018),
        (0.17, 0.145, 0.055),
    )
    c = t.mix(s.outputs[0], c, (0.24, 0.19, 0.085))
    c = t.mix(t.rng(s.outputs[1], 0, 0.5, 0.7, 0), c, (0.018, 0.02, 0.008))
    p = fin(t, o, c, 0.7)
    tr = t("BsdfTranslucent", {0: c})
    x = t("MixShader", {0: 0.3, 1: p.outputs[0], 2: tr.outputs[0]})
    t.l.new(x.outputs[0], o.inputs[0])
    return m


def simple(n, col, r, **k):
    m, t, o = new(n)
    fin(t, o, col, r, **k)
    return m


def wood():
    m, t, o = new("wood")
    co = t("NewGeometry").outputs["Position"]
    c = t.mix(
        t.noise(t.scale(co, (14, 14, 0.8)), 1, 6, 0.6),
        (0.03, 0.022, 0.015),
        (0.12, 0.085, 0.055),
    )
    fin(t, o, c, 0.75, t.bump(t.noise(t.scale(co, (30, 30, 1)), 1, 4), 0.5, 0.01))
    return m


def water():
    m, t, o = new("water")
    co = t("NewGeometry").outputs["Position"]
    w = t.rng(
        t.noise(t.scale(co, (0.006, 0.03, 1)), 1, 4, 0.55), 0.40, 0.60
    )  # wind lanes / calm slicks
    a = t.noise(t.scale(co, (1, 1.9, 1)), 0.75, 4, 0.55, 0.3)
    b = t.noise(t.scale(co, (1, 1.6, 1)), 3.4, 4, 0.55, 0.2)
    n = t.bump(a, t.rng(w, 0, 1, 0.05, 0.30), 0.55)
    n = t.bump(b, t.rng(w, 0, 1, 0.03, 0.26), 0.09, n)
    c = t.mix(t.noise(co, 0.05, 3), (0.006, 0.012, 0.013), (0.012, 0.021, 0.020))
    fin(t, o, c, 0.035, n, IOR=1.333)
    return m


def hill():
    m, t, o = new("hill")
    g = t("NewGeometry")
    co = g.outputs["Position"]
    x = t("SeparateXYZ", {0: co}).outputs
    nz = t("SeparateXYZ", {0: g.outputs["Normal"]}).outputs[2]
    c = t.mix(
        t.rng(t.noise(co, 0.006, 8, 0.65), 0.35, 0.65),
        (0.050, 0.052, 0.020),
        (0.135, 0.095, 0.048),
    )
    c = t.mix(
        t.rng(t.noise(co, 0.011, 7, 0.7), 0.54, 0.62, 0, 0.8), c, (0.060, 0.030, 0.030)
    )
    s = t.m("ADD", nz, t.rng(t.noise(co, 0.02, 8, 0.72), 0.3, 0.7, -0.22, 0.22))
    c = t.mix(
        t.rng(s, 0.60, 0.76, 1, 0),
        c,
        t.mix(t.noise(co, 0.03, 7, 0.7), (0.055, 0.055, 0.056), (0.19, 0.185, 0.175)),
    )
    h = t.m("ADD", x[2], t.rng(t.noise(co, 0.004, 8, 0.7), 0.3, 0.7, -130, 130))
    c = t.mix(
        t.m("MULTIPLY", t.rng(h, 470, 560), t.rng(s, 0.5, 0.72)), c, (0.72, 0.75, 0.80)
    )
    fin(t, o, c, 0.95, t.bump(t.noise(co, 0.03, 9, 0.7), 0.7, 9.0))
    return m


def needles():
    m, t, o = new("needles")
    i = t("ObjectInfo").outputs["Random"]
    c = t.mix(i, (0.012, 0.022, 0.009), (0.040, 0.050, 0.018))
    fin(t, o, c, 0.8)
    return m


def leaf():
    m, t, o = new("leaf")
    i = t("ObjectInfo").outputs["Random"]
    co = t("NewGeometry").outputs["Position"]
    c = t.mix(t.noise(co, 2.0, 4), (0.012, 0.024, 0.007), (0.055, 0.075, 0.018))
    c = t.mix(t.rng(i, 0.8, 1, 0, 0.8), c, (0.12, 0.060, 0.02))
    p = fin(t, o, c, 0.42)
    tr = t("BsdfTranslucent", {0: c})
    x = t("MixShader", {0: 0.25, 1: p.outputs[0], 2: tr.outputs[0]})
    t.l.new(x.outputs[0], o.inputs[0])
    return m


HC = (0.345, 0.395, 0.47)


def haze(m, H=1.0, mist=0.0):
    """aerial perspective inside the shader, so edges stay clean"""
    t = NT(m.node_tree)
    o = [n for n in t.n if n.type == "OUTPUT_MATERIAL"][0]
    s = o.inputs[0].links[0].from_socket
    d = t("CameraData").outputs["View Distance"]
    f = t.m("SUBTRACT", 1.0, t.m("EXPONENT", t.m("MULTIPLY", d, -H / 4300)))
    z = t("SeparateXYZ", {0: t("NewGeometry").outputs["Position"]}).outputs[2]
    if mist:
        f = t.m(
            "MAXIMUM",
            f,
            t.m(
                "MULTIPLY",
                t.rng(d, 350, 1500, 0, mist),
                t.rng(
                    t.m(
                        "ADD",
                        z,
                        t.rng(
                            t.noise(
                                t.scale(
                                    t("NewGeometry").outputs["Position"], (1, 1, 3)
                                ),
                                0.004,
                                4,
                            ),
                            0.3,
                            0.7,
                            -28,
                            28,
                        ),
                    ),
                    0,
                    75,
                    1,
                    0,
                ),
            ),
        )
    e = t("Emission", {0: (*HC, 1), 1: 1.0})
    x = t("MixShader", {0: f, 1: s, 2: e.outputs[0]})
    t.l.new(x.outputs[0], o.inputs[0])
