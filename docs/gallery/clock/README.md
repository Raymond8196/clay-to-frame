# The clock shop · 10:10 to 4:40

[简体中文](README.zh-CN.md) · [Gallery](../README.md) · [Project](../../../README.md)

> Move the street clock from 10:10 to 4:40. Keep the buildings, bicycle, lighting, reflections and camera in place.

[![Two full frames with enlarged crops of the street clock](change.jpg)](change.jpg)

**Both faces read 4:40.** In a fresh session, the agent opened the saved pass 12 project and rotated four hand pivots. A separate session saw only two randomly labeled, full-resolution JPEGs. It read both times correctly, noticed the center mantel clock still read about 10:10 and reported no other obvious changes. This was one blind comparison by an AI reader.

## What stayed fixed

The main camera stayed at 26.65 mm and f/4. All 2,449 objects kept their parent, location and scale. Only the four pivots changed local rotation. Their child meshes moved with them. Measuring the actual hand tips clockwise from twelve gave 60° → 240° for each minute hand and 305° → 140° for each hour hand. At 4:40 the hour hand is two thirds of the way to five.

| Full-frame comparison | 10:10 | 4:40 |
|---|---|---|
| Main view · 1920 × 1080 | [01 Original project rendered again](before.jpg) | [02 Edited project](after.jpg) |
| Same settings, repeated | [03 Original control](repeat-before.jpg) | [04 Edited control](repeat-after.jpg) |
| Reverse dial · 768 × 768 | [05 Original](back-before.jpg) | [06 Edited](back-after.jpg) |

All six are Blender renders. Only the last two use a temporary inspection camera. The bracket obscures part of the upper-right rim from behind. The four main views used Cycles on Metal, seed 0, a 64-sample cap and +0.42 EV. Both comparison frames were rendered in full. The images above are JPEG previews.

**Reflection check.** The water retained the window reflection, with small pixel differences. In the original PNGs converted to 8-bit RGB, 22 of 326,400 pixels in a foreground patch changed by more than two levels in at least one channel. The same test on repeat renders gave 12 pixels for 01 vs 03 and zero for 02 vs 04. The patch spans x = 260–1619 and y = 810–1049 from the top left. Repeat variability alone does not explain every change.

## Replay the edit

In an activated environment at the repository root, use a new directory. The [replay script](retime.py) applies the same four rotations to a trusted project. This small CPU build checks the edit. The published comparison used the saved original project at full resolution.

```bash
mkdir -p out
mkdir out/clock-test
cp docs/gallery/clock/source/12_final_hero.py out/clock-test/shop.py
python run.py out/clock-test/shop.py stage=look w=640 spp=8 blend=out/clock-test/before.blend
python docs/gallery/clock/retime.py out/clock-test/before.blend out/clock-test/after.blend
```

Open the two projects in Blender to inspect the hands. A standard Blender render omits the toolkit’s finishing pass.

## Original twelve-pass build

The initial brief called for a wet cobbled street at blue hour, a warm clock shop, three mantel clocks behind an arched window, a vintage bicycle, a double-sided brass clock at 10:10 and the window reflected in a puddle. The 12-pass study included three clay passes. A later bicycle contact test shifted the bike by about 2.4 mm in a separate project. Both renders here start from the version **before** that follow-up. Links below lead to the original scripts and JPEG previews. Settings refer to the source renders.

| Pass | Original settings | Change and review |
|---|---|---|
| [01 · Clay](img/01.jpg) · [Script](source/01_clay_hero.py) | 1280 × 720 · 8 spp | Block in the arch, clock and bicycle. The sign almost touched the frame. |
| [02 · Clay](img/02.jpg) · [Script](source/02_clay_hero.py) | 1280 × 720 · 8 spp | Reframe and build the masonry. Flat mortar buried the lower cobbles. |
| [03 · Clay](img/03.jpg) · [Script](source/03_clay_hero.py) | 1440 × 810 · 10 spp | Match the mortar to the road. Add the bicycle and three mantel clocks. A mullion crossed the right dial. |
| [04 · Main](img/04.jpg) · [Script](source/04_look_hero.py) | 1280 × 720 · 12 spp | Add materials. Bright light panels showed through the glass. |
| [05 · Main](img/05.jpg) · [Script](source/05_look_hero.py) | 1440 × 810 · 16 spp | Hide the light panels from transmission rays. Furnish the room and raise exposure by 0.42 EV. |
| [06 · Main](img/06.jpg) · [Script](source/06_look_hero.py) | 1440 × 810 · 16 spp | Dress the alley. The left gate base hovered above the street. Check the clock next. |
| [07 · Detail](img/07.jpg) · [Script](source/07_look_macro.py) | 1280 × 720 · 20 spp | Inspect the dial. The hands obscured parts of 10 and 2. |
| [08 · Detail](img/08.jpg) · [Script](source/08_look_macro.py) | 1280 × 720 · 24 spp | Reduce the lettering and reshape the hands. The clock reads 10:10. |
| [09 · Main](img/09.jpg) · [Script](source/09_look_hero.py) | 1440 × 810 · 20 spp | Ground the base, reposition the bicycle and add rain details. Rectangular reflections remained. |
| [10 · Candidate](img/10.jpg) · [Script](source/10_final_hero.py) | 1920 × 1080 · 64 spp | Remove the glare. Reject this candidate after spotting floating crosses on the wheels and a floor extending through the wall. |
| [11 · Main](img/11.jpg) · [Script](source/11_look_hero.py) | 1440 × 810 · 20 spp | Fix the bicycle, floor and sign. Some brick shadows became more pronounced. |
| [12 · Candidate](img/12.jpg) · [Script](source/12_final_hero.py) | 1920 × 1080 · 64 spp | Correct the brick normals and move a small lamp. Keep this image and its matching Blender file as the baseline. |
