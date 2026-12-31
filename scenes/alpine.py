# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later
"""Daybreak. Compressed landscape scale, one scene unit per kilometre."""

import bpy
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates

from kit import geo as g
from kit import mat, rig

CLAY_HIDE = ("inversion", "spindrift")
LESSON_TAGS = ("alpine", "terrain", "snow", "fog")
CAMS = {
    "hero": {"loc": (0, -19, 3.25), "target": (0, 0, 5.03), "lens": 41, "fstop": 11}
}
# Crop boxes in the hero image, normalized from its top left.
REVIEW_REGIONS = {
    "hero": {
        "Rock face / parallel bands and channels": (0.19, 0.24, 0.565, 0.575),
        "Summit / windblown snow and cutoffs": (0.30, 0.035, 0.625, 0.32),
        "Right shoulder / cloud edge and terrain": (0.535, 0.445, 0.955, 0.788),
        "Valley / separation and haze": (0.15, 0.645, 0.615, 1),
    }
}
DEVELOP = {"ev": -0.023, "bloom": 0.169, "grain": 0.012, "vig": 0.225}


def rock(layer):
    """Broken bedding planes, cross-joints and wind-packed snow."""
    m, t, o = mat.new("jointed gneiss")
    p = t.pos()
    h = t.xyz(p)[2]

    def add(a, b):
        return t.m("ADD", a, b)

    def sub(a, b):
        return t.m("SUBTRACT", a, b)

    # Discontinuous joints form where two families of fractures intersect.
    # A warped local frame keeps their strike coherent within one outcrop.
    warp = t(
        "TexNoise", {"Vector": p, "Scale": 3.74, "Detail": 6, "Roughness": 0.63}
    ).outputs[1]
    q = t(
        "VectorMath", {0: p, 1: t.scale(warp, (0.078, 0.099, 0.103))}, operation="ADD"
    ).outputs[0]
    fold = t.noise(q, 1.56, 5, 0.54)
    beds = t.scale(q, (1.36, 1.06, 3.06), rot=(0.56, -0.74, -0.38))
    transverse = t.scale(q, (2.65, 1.18, 0.84), rot=(-0.18, 0.46, 0.33))
    a = t.noise(beds, 6.7, 6, 0.57, 0.17)
    b = t.noise(transverse, 8.1, 6, 0.53, 0.23)
    zone = t.rng(fold, 0.344, 0.61)
    stone = add(t.mul(a, zone), t.mul(b, sub(1, zone)))

    def fracture(co, size):
        return t.rng(t.voro(co, size, feature="DISTANCE_TO_EDGE"), 0.002, 0.067, 1, 0)

    seam = t.mul(fracture(beds, 4.3), t.rng(b, 0.33, 0.59))
    crack = t.mul(fracture(transverse, 7.9), t.rng(a, 0.63, 0.37))
    edge = t.noise(transverse, 13.2, 5, 0.66, 0.22)
    grain = t.noise(p, 78, 5, 0.61)
    pigment = t.mix(
        t.rng(stone, 0.337, 0.645), (0.021, 0.025, 0.032), (0.315, 0.249, 0.184)
    )
    # Local mineral staining stops adjoining masses sharing the same diffuse tone.
    pigment = t.tone(pigment, 0.72, q, 3.58, lo=0.265, hi=1.39)
    pigment = t.mix(
        t.mul(0.73, t.m("MAXIMUM", seam, crack)),
        pigment,
        (0.009, 0.009, 0.014),
    )
    # Keep the rim of a snow shelf sharp even in the middle distance.
    cover = add(t.attr("pack"), t.mul(0.89, t.nz()))
    cover = add(cover, t.mul(0.86, sub(grain, 0.5)))
    cover = add(cover, t.mul(0.974, sub(edge, 0.5)))
    cover = add(cover, t.mul(0.55, sub(stone, 0.5)))
    snow = t.rng(sub(cover, t.mul(0.11, seam)), 0.903, 0.964)
    ice = t.mix(t.rng(edge, 0.24, 0.76), (0.49, 0.623, 0.797), (0.99, 0.99, 0.985))
    # Thin rime catches on the small ledges of otherwise bare slabs.
    lip = t.rng(add(t.mul(0.58, stone), t.mul(0.42, grain)), 0.596, 0.681)
    rime = t.mul(lip, t.rng(h, 3.77, 6.21), t.rng(t.nz(), 0.05, 0.56), 0.78)
    albedo = t.mix(t.m("MAXIMUM", snow, rime), pigment, ice)
    face = t.bump(
        sub(stone, t.mul(0.24, t.m("MAXIMUM", crack, seam))),
        0.63,
        0.015,
        t.bump(edge, 0.6, 0.017),
    )
    normal = t.bump(grain, 0.61, 0.0057, face)
    glaze = t.bump(grain, 0.36, 0.00162)
    nrm = t("Mix", {0: snow, 4: normal, 5: glaze}, data_type="VECTOR").outputs[1]
    veil = t.rng(
        h, 1.1, 5.9, 0.101 if layer == 1 else 0.014, 0.009 if layer == 1 else 0.003
    )
    if layer == 0:
        veil = t.rng(h, 2, 7, 0.56, 0.31)
    mat.fin(
        t,
        o,
        albedo,
        t.rng(grain, 0.22, 0.75, 0.53, 0.85),
        nrm,
        Emission_Color=(0.205, 0.306, 0.478, 1),
        Emission_Strength=veil,
    )
    return m


def catchment(z):
    """Route a thin sheet of meltwater into converging channels at 20 m scale."""
    # A fixed simulation grid keeps ravines in place as the render mesh changes.
    h, w = z.shape
    ny, nx = 651, 1301

    def sample(a, rows, cols):
        coords = np.meshgrid(
            np.linspace(0, a.shape[0] - 1, rows, dtype="f"),
            np.linspace(0, a.shape[1] - 1, cols, dtype="f"),
            indexing="ij",
        )
        return map_coordinates(a, coords, order=1, mode="nearest")

    bed = gaussian_filter(sample(z, ny, nx), 1.34)
    flowpaths = []
    total = np.zeros_like(bed)
    for i, j in [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]:
        drop = np.maximum(bed - np.roll(bed, (-i, -j), axis=(0, 1)), 0)
        if i:
            drop[-1 if i > 0 else 0, :] = 0
        if j:
            drop[:, -1 if j > 0 else 0] = 0
        weight = (drop / (i * i + j * j) ** 0.5) ** 3
        total += weight
        flowpaths.append(((i, j), weight))
    for _, weight in flowpaths:
        weight /= np.maximum(total, 1e-12)
    water = np.ones_like(bed)
    for _ in range(46):
        runoff = np.ones_like(bed)
        for direction, weight in flowpaths:
            runoff += np.roll(water * weight, direction, axis=(0, 1))
        water = runoff
    incised = np.clip(np.log1p(water / 19) * 0.58, 0, 1.5)
    return sample(
        0.61 * gaussian_filter(incised, 0.71) + 0.39 * gaussian_filter(incised, 2.6),
        h,
        w,
    )


def ridge(layer, y0, peaks, n, m):
    # Warp the bedrock before carving fins. Long, narrow ribs follow the fall line.
    rng = np.random.default_rng(40 + layer)
    x, y = np.meshgrid(
        np.linspace(-13, 13, n, dtype="f"), np.linspace(-8, 5, m, dtype="f")
    )

    def noise(x, y, scale, stretch=1):
        return map_coordinates(
            rng.standard_normal((384, 384), dtype="f"),
            (x * scale, y * scale / stretch),
            order=1,
            mode="grid-wrap",
        )

    wx = (
        x
        + 0.31 * noise(x, y, 0.58)
        + 0.084 * noise(x, y, 1.43)
        + 0.023 * noise(x, y, 4.2)
    )
    wy = (
        y
        + 0.25 * noise(x, y, 0.46)
        + 0.09 * noise(x, y, 1.65)
        + 0.042 * noise(x, y, 4.85)
    )
    z = np.full_like(x, -100)
    for cx, cy, top, wide, steep, tilt in peaks:
        u = wx - cx - (wy - cy) * tilt
        v = wy - cy
        # Intersect unequal rock faces to shape each summit.
        drop = np.maximum.reduce(
            [
                wide * u + 0.41 * abs(v),
                -wide * 0.84 * u + 0.52 * abs(v),
                -v * steep + abs(u) * 0.19,
                v * 1.2 + abs(u) * 0.24,
            ]
        )
        z = np.maximum(z, top - drop)
    # Bend the spurs near each shoulder. Small ledges follow a different
    # direction where glacial scouring has cut into the face.
    cross = wx * 0.65 + x * 0.35 - 0.32 * y
    # Draw curvature from a separate stream so extra outcrops cannot move
    # the drainage basins by changing the order of the base random draws.
    tectonic = np.random.default_rng(368 + layer)

    def field(u, v, frequency, aspect):
        return map_coordinates(
            tectonic.standard_normal((256, 256), dtype="f"),
            (u * frequency, v * (frequency / aspect)),
            order=1,
            mode="grid-wrap",
        )

    turn = field(wx, wy, 0.786, 1.54)
    cross += 0.083 * turn + 0.033 * field(wx - 0.36 * wy, wy, 1.942, 1.25)
    flutes = np.zeros_like(x)
    for k in range(6):
        f = 1.78 * 2.04**k
        flutes += (0.48 - abs(noise(cross, y, f, 4.8))) * 0.212 * 0.48**k
    z += (
        flutes
        + 0.056 * noise(x, y, 4)
        + 0.024 * noise(x, y, 10)
        + 0.011 * noise(x, y, 23)
    )
    # Unequal, terminating shear fractures. Each fault has its own displacement
    # field, so no elevation interval is repeated by the mesh or the shader.
    fold = noise(wx, wy, 0.974)
    wall = x + 0.16 * fold - y * 0.31
    depth = z + 0.35 * x - 0.24 * y + 0.102 * fold
    for frequency, throw in [
        (2.63, 0.066),
        (6.76, 0.042),
        (17.2, 0.019),
        (36.45, 0.008),
    ]:
        shear = noise(wall + depth * 0.51, depth - wall * 0.22, frequency, 1.86)
        crosscut = noise(
            wall - depth * 0.44, depth + wall * 0.26, frequency * 0.73, 0.78
        )
        taper = np.clip(0.56 + 0.56 * crosscut, 0, 1)
        z += throw * (np.tanh(shear * 4.2) * taper - 0.52 * np.abs(crosscut))
    # A few oblique shelves break across the longest exposed slabs. Their
    # edges die out laterally as the rock unit thins.
    bedding = z - 0.47 * wx + 0.21 * wy + 0.156 * turn + 0.039 * fold
    alteration = field(wall, bedding, 1.09, 0.72)
    ledges = field(wall, bedding, 1.53, 0.246)
    outcrop = np.clip(0.43 + 0.4 * alteration, 0, 1)
    z += outcrop * (
        0.053 * np.tanh(ledges * 3.21) + 0.016 * field(wall, bedding, 8.39, 0.4)
    )
    if layer == 1:
        channels = catchment(z)
        z -= 0.063 * channels * np.clip(0.76 + fold * 0.56, 0.13, 1.15)
    else:
        channels = 0
    # Fine joints wander around the high spurs.
    run = x - 0.41 * y + 0.08 * noise(x, y, 1.47, 2.4) + 0.016 * noise(x, y, 8.3, 2.4)
    for k in range(4):
        z -= 0.022 * 0.57**k * np.abs(noise(run, y, 9.4 * 1.86**k, 3.75))
    # Snow smooths the bottoms of gullies, without filling exposed cliffs.
    step = 26 / (n - 1)
    sm = gaussian_filter(z, 0.054 / step)
    dy, dx = np.gradient(sm, 13 / (m - 1), step)
    grade = np.hypot(dx, dy)
    pack = np.clip(
        1.027
        - 0.429 * grade
        + 0.131 * (z - 4.68)
        + 2.37 * (sm - z)
        + 0.058 * channels
        + 0.067 * alteration
        + 0.122 * noise(x + 0.17 * y, y, 5.4, 2.8),
        0,
        1,
    )
    if layer == 2:
        pack *= 0.12
    z += np.maximum(sm - z, 0) * pack * 0.74
    z += 0.009 * noise(x + 0.31 * y, y - 0.27 * x, 34, 1.6) * (
        1 - 0.56 * pack
    ) + 0.0043 * noise(x + 0.43 * y, y, 62)
    g.mesh(
        "ridge",
        np.stack([x, y + y0, z], -1),
        g.gridf(n, m),
        rock(layer),
        attrs={"pack": pack},
    )

    if layer == 1:
        inversion(relief_map(z))
    summit = z.argmax()
    return (x.flat[summit], y.flat[summit] + y0, z.flat[summit])


def spindrift(summit):
    """Fine windblown powder streaming off the lee side of the summit."""
    m, t, o = mat.new("suspended ice")
    p = t.obj()
    x, y, z = t.xyz(p)[:3]

    def add(a, b):
        return t.m("ADD", a, b)

    def dist(a):
        return t.m("ABSOLUTE", a)

    downwind = add(x, 1.14)
    flow = t.noise(t.scale(p, (0.57, 2.1, 2.67)), 2.35, 6, 0.65, 0.43)
    eddy = t.noise(t.scale(p, (0.54, 1.83, 2.39)), 8.71, 5, 0.63, 0.13)
    height = add(add(z, t.mul(0.065, downwind)), t.mul(0.67, add(flow, -0.5)))
    trail = t.rng(downwind, -0.27, 0.16)
    width = t.rng(downwind, -0.2, 2.2, 0.107, 0.416)
    ribbon = t.m("DIVIDE", add(dist(height), t.mul(0.41, dist(y))), width)
    fall = t.rng(ribbon, 0.02, 1.42, 1, 0)
    grains = t.rng(add(flow, t.mul(0.84, eddy)), 0.813, 1.063)
    density = t.mul(
        8.73,
        trail,
        fall,
        grains,
        t.rng(downwind, -0.07, 1.98, 1, 0),
        t.rng(dist(y), 0.42, 0.64, 1, 0),
    )
    vol = t(
        "VolumeScatter",
        {"Color": (1, 1, 1, 1), "Density": density, "Anisotropy": 0.045},
    )
    t.l.new(vol.outputs[0], o.inputs["Volume"])
    g.put(
        g.rbox("spindrift", (3.2, 1.36, 1.9), m, 0.012),
        np.array(summit) + [1.14, -0.077, 0.046],
    )


def relief_map(z):
    """Sample the local mountain and its upwind shoulder in kilometres."""
    # The colour channels hold linear elevations generated by this mesh.
    # No files are read. Pack the field to retain it in a saved .blend.
    h, w = z.shape
    y, x = np.meshgrid(
        np.linspace(0, h - 1, 384, dtype="f"),
        np.linspace(0, w - 1, 768, dtype="f"),
        indexing="ij",
    )
    surface = map_coordinates(z, (y, x), order=1, mode="nearest")
    broad = gaussian_filter(surface, (7.3, 9.2))
    windward = np.roll(broad, 17, axis=1)
    windward[:, :17] = broad[:, :1]
    pixels = np.stack(
        [broad, windward, gaussian_filter(surface, 1.86), np.ones_like(surface)],
        axis=-1,
    )
    field = bpy.data.images.new("cloud relief", 768, 384, float_buffer=True)
    field.colorspace_settings.name = "Non-Color"
    field.pixels.foreach_set(pixels.ravel())
    field.update()
    field.pack()
    return field


def inversion(relief):
    """Use the height of the mountain below the air to lift and break a cloud deck."""
    m, t, o = mat.new("orographic cloud")
    p = t.pos()
    x, y, z = t.xyz(p)[:3]

    def add(a, b):
        return t.m("ADD", a, b)

    def sub(a, b):
        return t.m("SUBTRACT", a, b)

    def gap(a, b):
        return t.m("ABSOLUTE", sub(a, b))

    uv = t("CombineXYZ", {0: t.rng(x, -13, 13), 1: t.rng(y, -8, 5)}).outputs[0]
    topo = t("TexImage", {"Vector": uv}, image=relief, extension="EXTEND").outputs[0]
    ground, upwind, local = t.xyz(topo)[:3]
    rise = t.rng(sub(ground, upwind), -0.46, 0.84)
    near = t.rng(sub(z, ground), -0.14, 2.29, 1, 0)
    # The air is pushed up the windward side. The lee side is drier.
    lift = t.mul(near, add(0.32, t.mul(0.96, rise)))
    weather = t.noise(t.scale(p, (0.61, 1.0, 0.46)), 0.418, 4, 0.53, 0.25)
    # Broad-scale lift and descending air open windows to the valley.
    wave = t.noise(t.scale(p, (1.0, 0.7, 0.132)), 0.279, 3, 0.53)
    level = add(
        add(3.05, lift), add(t.mul(2.6, sub(wave, 0.5)), t.mul(2.43, sub(weather, 0.5)))
    )
    wind = t(
        "TexNoise",
        {
            "Vector": t.scale(p, (0.62, 1.18, 1.4)),
            "Scale": 1.7,
            "Detail": 5,
            "Roughness": 0.59,
        },
    ).outputs[1]
    curl = t(
        "VectorMath", {0: p, 1: t.scale(wind, (0.695, 0.62, 0.854))}, operation="ADD"
    ).outputs[0]
    puff = t.noise(t.scale(curl, (0.78, 1.23, 1.42)), 1.41, 6, 0.59)
    ragged = t.noise(t.scale(curl, (0.67, 1.21, 1.62)), 6.2, 5, 0.64)
    shape = add(add(t.mul(1.03, weather), t.mul(1.27, puff)), t.mul(0.88, ragged))
    shape = add(shape, t.mul(-0.374, gap(z, level)))
    bank = t.rng(shape, 1.751, 1.872, 0, 9.24)
    # Detached filaments condense in the gaps immediately above the terrain.
    wisp = t.noise(t.scale(curl, (0.48, 1.41, 3.64)), 3.37, 5, 0.61)
    shelf = t.mul(
        t.rng(gap(z, add(level, 0.32)), 0.07, 1.05, 1, 0),
        t.rng(sub(z, local), 0.05, 1.51, 1, 0),
    )
    streamer = t.mul(shelf, t.rng(add(wisp, t.mul(0.57, puff)), 0.804, 0.957, 0, 3.02))
    low = t.noise(t.scale(p, (0.64, 1.37, 1.36)), 1.822, 6, 0.64, 0.34)
    floor = t.rng(
        add(
            add(low, t.mul(0.44, weather)),
            t.mul(-0.135, gap(z, add(1.82, t.mul(1.65, sub(wave, 0.5))))),
        ),
        0.688,
        0.827,
        0,
        2.7,
    )
    boundary = t.mul(
        t.rng(gap(y, -3.3), 4.41, 5.44, 1, 0), t.rng(gap(z, 3.32), 2.19, 2.69, 1, 0)
    )
    fringe = t.noise(t.scale(curl, (0.72, 1.16, 1.7)), 12.6, 4, 0.63)
    erode = t.rng(add(fringe, t.mul(0.68, ragged)), 0.738, 0.982, 0.02, 1.79)
    density = t.mul(boundary, erode, add(add(bank, streamer), floor))
    volume = t(
        "VolumeScatter",
        {"Color": (0.977, 0.991, 1, 1), "Density": density, "Anisotropy": 0.19},
    )
    t.l.new(volume.outputs[0], o.inputs["Volume"])
    g.put(g.rbox("inversion", (24, 11, 5.46), m, 0.015), (0, -3.3, 3.32))
    cy = bpy.context.scene.cycles
    cy.volume_bounces = 2
    cy.volume_step_rate = 0.179
    cy.volume_biased = True
    cy.volume_max_steps = 640


def build():

    def sky(t, x, y, z, d):
        cloud = t.noise(t.scale(d, (1, 1, 3.3)), 7.3, 10, 0.65, 0.34)
        c = t.mix(t.rng(z, 0.105, 0.301), (1.25, 0.461, 0.173), (0.026, 0.083, 0.166))
        clouds = t.mix(
            t.rng(z, 0.128, 0.32), (2.43, 0.81, 0.283), (0.099, 0.147, 0.229)
        )
        sky = t.mix(t.rng(cloud, 0.411, 0.615, 0, 0.988), c, clouds)
        sky = t.mix(
            t.rng(z, 0.139, 0.321, 0, 0.923),
            sky,
            t.mix(cloud, (0.016, 0.047, 0.089), (0.162, 0.238, 0.374)),
        )
        sunward = t.rng(x, -0.41, 0.38, 0.73, 0)
        sky = t.mix(
            t.mul(sunward, t.rng(z, 0.129, 0.314, 1, 0.01)), sky, (2.26, 0.755, 0.207)
        )
        high = t.noise(
            t.scale(d, (0.78, 1.1, 4.6), rot=(0, 0.16, 0)), 4.2, 10, 0.63, 0.18
        )
        edge = t.rng(t.m("ADD", high, t.mul(0.94, z)), 0.612, 0.861)
        colour = t.mix(
            t.rng(z, 0.141, 0.335), (1.23, 0.421, 0.182), (0.045, 0.098, 0.153)
        )
        sky = t.mix(t.mul(edge, 0.51), sky, t.tone(colour, 0.73, d, 15))
        blue = t.rng(t.m("ADD", z, t.mul(high, 0.066)), 0.204, 0.355, 0.0, 0.723)
        sky = t.mix(
            blue, sky, t.mix(cloud, (0.012, 0.053, 0.157), (0.183, 0.276, 0.402))
        )
        streak = t.noise(
            t.scale(d, (1.0, 2.6, 7.6), rot=(0, 0.19, 0)), 8.8, 7, 0.64, 0.276
        )
        volume = t.rng(t.m("ADD", high, t.mul(0.55, streak)), 0.761, 1.025, 0, 0.68)
        sky = t.mix(
            volume,
            sky,
            t.mix(t.rng(z, 0.19, 0.34), (1.87, 0.74, 0.28), (0.351, 0.268, 0.356)),
        )
        return t.mix(
            t("LightPath").outputs["Is Camera Ray"], (0.108, 0.173, 0.271), sky
        ), 1

    rig.world(sky)
    rig.sun(-75, 4.5, 14.05, 0.84, (1, 0.331, 0.108))
    ridge(
        0,
        7,
        [
            (
                i,
                0.75 * np.sin(i),
                6.72 + 1.31 * np.cos(i * 2.3),
                0.89 + 0.215 * np.sin(i * 1.45),
                0.91,
                0.18 * np.cos(i),
            )
            for i in range(-14, 15, 3)
        ],
        1360,
        702,
    )
    summit = ridge(
        1,
        0,
        [
            (-10, 1, 6, 0.83, 1.1, -0.55),
            (-6, 0.15, 5.2, 1, 1, 0.27),
            (-4.03, 0.22, 6.37, 1.3, 0.93, -0.03),
            (-1.45, 0.62, 8.77, 1.01, 1.03, -0.34),
            (-0.55, 1.9, 7.22, 1.32, 1.14, -0.31),
            (1.8, 1.96, 5.67, 0.89, 0.86, -0.5),
            (5.67, 1, 5.05, 0.81, 0.78, -0.42),
            (9, 1, 5.9, 0.76, 0.78, 0.14),
        ],
        3392,
        1760,
    )
    spindrift(summit)
    ridge(
        2,
        -6,
        [(-7, -1, 3.29, 0.62, 0.83, -0.52), (6.8, -1, 3.34, 0.67, 0.91, 0.38)],
        620,
        335,
    )

    # A dark scree spur in front of the cloud belt.
    ridge(
        2,
        -8,
        [(-6.45, -0.52, 3.32, 0.57, 0.72, -0.67), (5.16, -0.2, 3.02, 0.54, 0.89, 0.66)],
        660,
        342,
    )
    # A broken silhouette to the west lets the sun through isolated saddles.
    y = np.linspace(-36, 25, 580)
    height = (
        5.59
        + 0.32 * np.sin(y * 1.38)
        + 0.23 * np.sin(y * 2.83)
        + 0.09 * np.cos(y * 5.3)
        + 0.052 * np.sin(y * 14.3)
    )
    v = np.stack([y * 0 - 20, y, height], axis=1)
    g.mesh(
        "western ridge",
        np.vstack([v * [1, 1, 0], v]),
        g.gridf(len(y), 2),
        mat.plain("shadow caster", (0.03, 0.035, 0.04)),
        smooth=False,
    )
