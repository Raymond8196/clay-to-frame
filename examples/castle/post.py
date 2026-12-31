# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""atmosphere, bloom, grain on the linear render, then AgX"""

import bpy, sys, numpy as np
from scipy.ndimage import gaussian_filter

src, out = sys.argv[1:3]
arg = dict(x.split("=") for x in sys.argv[3:])
H = float(arg.get("haze", 1.0))
EV = float(arg.get("ev", 0))
import OpenEXR

C = {}
for q in OpenEXR.File(src, separate_channels=True).parts:
    for k, v in q.channels.items():
        C[k] = v
pk = lambda e: [np.array(v.pixels) for k, v in C.items() if k.endswith(e)][0]
rgb = np.stack([pk("Combined.R"), pk("Combined.G"), pk("Combined.B")], -1).astype(
    np.float32
)
z = [np.array(v.pixels) for k, v in C.items() if "Depth" in k or k.endswith("Z")][0]
h, w = z.shape
sky = z > 1e5
zz = np.where(sky, 0, z)
b = (
    sum(
        gaussian_filter(np.clip(rgb - 0.9, 0, 6), (w * s, w * s, 0))
        for s in (0.004, 0.014, 0.04)
    )
    / 3
)
rgb = rgb + b * 0.35
x = np.linspace(-1, 1, w)[None]
y = np.linspace(-1, 1, h)[:, None] * h / w
rgb = rgb * (1 - 0.22 * np.clip((x * x + y * y), 0, 1.4) ** 1.2)[..., None] * 2**EV
rgb = np.clip(rgb * (1 + np.random.default_rng(0).normal(0, 0.018, (h, w, 1))), 0, None)
im = bpy.data.images.new("p", w, h, float_buffer=True, alpha=False)
im.colorspace_settings.name = "Linear Rec.709"
px = np.ones((h, w, 4), np.float32)
px[..., :3] = rgb[::-1]
im.pixels.foreach_set(px.ravel())
s = bpy.context.scene
s.view_settings.view_transform = "AgX"
s.view_settings.look = arg.get("look", "AgX - Medium High Contrast")
s.render.image_settings.file_format = "PNG"
im.save_render(out, scene=s)
print("saved", out, rgb.mean((0, 1)))
