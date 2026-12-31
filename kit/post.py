# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

import bpy, numpy as np
from scipy.ndimage import gaussian_filter


def read(src):
    import OpenEXR

    C = {}
    for q in OpenEXR.File(src, separate_channels=True).parts:
        for k, v in q.channels.items():
            C[k] = np.array(v.pixels)
    pk = lambda e: [v for k, v in C.items() if k.endswith(e)][0]
    return np.stack([pk("Combined.R"), pk("Combined.G"), pk("Combined.B")], -1).astype(
        np.float32
    )


def develop(
    src,
    out,
    ev=0.0,
    bloom=0.3,
    vig=0.25,
    grain=0.016,
    look="AgX - Medium High Contrast",
    thr=1.0,
):
    """what a lens and a sensor add: glow, falloff, grain. Returns simple exposure figures"""
    rgb = read(src)
    h, w, _ = rgb.shape
    rgb = rgb * 2**ev
    b = (
        sum(
            gaussian_filter(np.clip(rgb - thr, 0, 6), (w * s, w * s, 0))
            for s in (0.003, 0.012, 0.04)
        )
        / 3
    )
    rgb = rgb + b * bloom
    x = np.linspace(-1, 1, w)[None]
    y = np.linspace(-1, 1, h)[:, None] * h / w
    rgb = rgb * (1 - vig * np.clip(x * x + y * y, 0, 1.4) ** 1.2)[..., None]
    rgb = np.clip(
        rgb * (1 + np.random.default_rng(0).normal(0, grain, (h, w, 1))), 0, None
    )
    im = bpy.data.images.new("p", w, h, float_buffer=True, alpha=False)
    im.colorspace_settings.name = "Linear Rec.709"
    px = np.ones((h, w, 4), np.float32)
    px[..., :3] = rgb[::-1]
    im.pixels.foreach_set(px.ravel())
    s = bpy.context.scene
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = look
    f = s.render.image_settings
    f.media_type = "IMAGE"
    f.file_format = "PNG"
    im.save_render(out, scene=s)
    from PIL import Image

    a = np.asarray(Image.open(out).convert("L")).astype(float) / 255
    return dict(
        mean=round(float(a.mean()), 3),
        white=round(float((a > 0.98).mean()), 4),
        black=round(float((a < 0.02).mean()), 4),
        contrast=round(float(np.percentile(a, 95) - np.percentile(a, 5)), 3),
    )
