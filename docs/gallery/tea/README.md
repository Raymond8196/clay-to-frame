# Morning service · One brief, eight renders

[简体中文](README.zh-CN.md) · [Gallery](../README.md) · [Project](../../../README.md)

> Create a photorealistic product shot of a terracotta teapot with a curved handle, a matching cup of tea and a folded blue linen napkin on a pale oak table in soft morning window light.

[![Pass 08 with two clay studies and a cup detail](brief.jpg)](img/08.jpg)

A fresh agent session installed the dependencies from a clean source snapshot with access to a local download cache. The test set a device, a render budget and an archive requirement. There was no reference photo or art direction along the way. Review stalled after render 07. A fresh session picked up the existing files, reviewed 07 and completed 08. This run included a handoff.

## All eight passes

Each entry links to a JPEG preview and the original Python snapshot. Settings show the original dimensions and sample cap. Rendered with Blender 5.3.1 on Metal.

| Pass | Original settings | Change and review |
|---|---|---|
| [01 · Clay](img/01.jpg) · [Script](source/01_clay_hero.py) | 810 × 540 · 10 spp | Set the framing. The handle floated, the spout was closed and the napkin looked solid. |
| [02 · Clay](img/02.jpg) · [Script](source/02_clay_hero.py) | 810 × 540 · 10 spp | Fit the handle, open the spout and fold four layers of cloth. The spout almost touched the cup in projection. |
| [03 · Main](img/03.jpg) · [Script](source/03_look_hero.py) | 990 × 660 · 14 spp | Raise the spout and add terracotta, tea, linen and oak. The window dominated the cup. |
| [04 · Detail](img/04.jpg) · [Script](source/04_look_macro.py) | 870 × 580 · 18 spp | Check the rim and cloth contact up close. A hard reflection covered half the tea. |
| [05 · Main](img/05.jpg) · [Script](source/05_look_hero.py) | 990 × 660 · 14 spp | Move the light, add bubbles and stitching, raise exposure by 0.26 EV. The stripe repeated on every fold. |
| [06 · Detail](img/06.jpg) · [Script](source/06_look_macro.py) | 870 × 580 · 18 spp | Narrow the reflection. Leave the stripe on the top fold alone. The bubbles were hard to see. |
| [07 · Candidate](img/07.jpg) · [Script](source/07_final_hero.py) | 1200 × 800 · 32 spp | Darken the spout and increase foam contrast. Reject this candidate because the dark spots looked like grit. |
| [08 · Candidate](img/08.jpg) · [Script](source/08_final_hero.py) | 1200 × 800 · 32 spp | Remove the foam geometry. Keep the amber rim and reflected light. Accept this frame. |

Passes 07 and 08 use the same framing, exposure and sample cap. The spout seam is sharp and the cloth folds look regular. The model was built for a still photograph. Pouring was never tested.
