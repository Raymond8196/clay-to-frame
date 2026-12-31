# Headless Blender castle

[简体中文](README.zh-CN.md) · [Project](../../README.md)

This early example has its own builder and post-processing scripts. Follow [Quick start](../../README.md#quick-start) to install and activate the Python 3.13 environment. Run `cd examples/castle` from the repository root. The original test used bpy 5.3.1 and the CPU.

## Render

```bash
./r.sh wide  wide  960 16 az=-77 el=13.5 sun=9 sky=.075 cb=.52 haze=.65 -- ev=.6
./r.sh final wide 1920 64 az=-77 el=13.5 sun=9 sky=.075 cb=.52 haze=.65 -- ev=.6
./r.sh close close 1920 48 az=-77 el=13.5 sun=9 sky=.075 cb=.52 haze=.65 -- ev=.95
```

The first four arguments set the output name, camera (`wide`, `close` or `keep`), width and samples. Add `clay=1` before `--` for a clay pass or `blend=castle.blend` to save the project.

| File | Purpose |
|---|---|
| lib.py | Noise, masonry and bevelled blocks |
| mats.py | Procedural stone, rock and water materials and atmospheric perspective |
| build.py | Towers, walls, windows, battlements and tiled roofs |
| castle.py | Castle layout, rocky island, plants, distant mountains, lighting and cameras |
| post.py | Bloom, vignette, grain and AgX output |
| before.py | Initial blockout for comparison |
