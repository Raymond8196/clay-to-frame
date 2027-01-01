# Four Worlds in Detail

[简体中文](README.zh-CN.md) · [Gallery](../README.md) · [25-second reel](four-worlds.mp4) · [Reshoot commands](#reshoot)

Open the [interactive viewer](index.html) in a full checkout. Select **+** on a wide shot to move closer. Drag the divider to compare an early study with the final render. In the city, replay the commits or pick a rooftop to find its file.

The four refinement logs contain **42 renders**, with 11, 12, 13 and 6 passes respectively. These counts exclude earlier studies, history frames, separate reshoots and failures before rendering. The web images below show the details that changed the builds.

<a id="city"></a>
## 01　City of Code

[![A light rail line runs past 53 buildings on a chip](city/hero.jpg)](city/hero.jpg)

The camera from our first reel has an address. Look up from [Main Station](city/extra.jpg) to find the [RF-35 on the roof of rf.py](city/detail.jpg). Its body, dials and lens reuse the [original model](../../../scenes/rf.py). Pass 02 cropped out the address. Pulling back brought the sign and camera into one frame. From 04 to 06, fine brushing replaced the mottled finish on the top plate.

| 08 · A plant room covers the helipad on RUN | 09 · The H is clear in the same crop |
|---|---|
| ![The equipment obscures the circle and H](city/roof-08.jpg) | ![The helipad has the roof to itself](city/roof-09.jpg) |

Two rooftop rules picked RUN. Making their choices mutually exclusive cleared the pad. We checked both crops at the same camera and sample count. **Inspect the places where two placement rules meet.**

The [overhead map](city/map.jpg) freezes [`8fc8877`](https://github.com/Raymond8196/clay-to-frame/tree/8fc8877). Excluding `docs/`, its 53 Python files contain 16,180 physical lines, including comments and blanks. Each floor represents up to 23 lines, rounded up with a one-floor minimum. The replay feeds file counts and lengths from 53 first-parent snapshots into one building model. It reuses 38 distinct floor layouts and never runs historical code.

At [commit 15](https://github.com/Raymond8196/clay-to-frame/commit/892192d), Ruff reformatted the same 21 files. The count jumped from 1,733 lines to 8,903. Height tells you little about effort. Even with lots and random streams fixed by path, one unchanged tower failed a check. Blender's automatic numbering of duplicate names had changed collection order. We compared transforms, vertices, face material indices and text per building, ignoring order while retaining duplicates.

[Scene script](../../../scenes/city.py) · [Early study](before/city.jpg) · [Replay 53 commits](index.html#city/history) · [Pick a building](index.html#city/map)

<a id="memory"></a>
## 02　The Last Minute of 1999

[![Fireworks outside, an installer at 99 percent on a CRT](memory/hero.jpg)](memory/hero.jpg)

The [taskbar](memory/extra.jpg) reads 23:59. One percent to go. The red floppy reads “MY FIRST GAME / DO NOT ERASE!” Its tiny rocket also appears in the game sketch at the other end of the desk.

| 02 · Dark speckles on the shutter | 11 · A continuous highlight across brushed metal |
|---|---|
| [![Early disk close-up](memory/study.jpg)](memory/study.jpg) | [![The label, rocket and marker](memory/detail.jpg)](memory/detail.jpg) |

The keys were in place by pass 03, but their legends sank into the caps. We raised the lettering and read it again at native size in pass 10. From the side, the curved CRT glass sits inside a recessed bezel. **Use the close-up to inspect surfaces and contact, then read the clues again in the wide shot.**

Reopening the project confirmed 104 keycaps, three cameras and two packed images. The script draws the desktop and fireworks. The distant city sits on a plane staged for these views. A shot from outside would need a new backdrop.

[Scene script](../../../scenes/memory.py) · [Early study](before/memory.jpg) · [Inspect the floppy](index.html#memory/detail)

<a id="whale"></a>
## 03　Night Mail on a Whale

[![A clock tower and a glowing post office cross the clouds on a mechanical whale](whale/hero.jpg)](whale/hero.jpg)

At 2:20 a.m., the [post office beneath the clock tower](whale/extra.jpg) is still open. A [black cat](whale/detail.jpg) sits on the parcels. Pass 05 revealed a brown stripe across a tower where two buildings overlapped. Pass 06 cleared the duplicate. Pass 11 framed the clock and post office together so you can place the cat in the city.

| 08 · A bright window crosses the rib on the right | 12 · Spacing windows within each bay clears the ribs |
|---|---|
| ![An even array intersects the vertical bands](whale/ribs-08.jpg) | ![The same section with the revised spacing](whale/ribs-12.jpg) |

Both the night and dawn views failed review in passes 08 and 09. Eight of 34 portholes sat too close to a rib. **Reserve the window radius and rib half-width at each end of a bay before spacing windows.** The required axial distance here was 0.114 scene units. The minimum went from 0.002 to 0.1225 with all 34 windows retained. Those values are specific to this hull.

The clock reads 10:08 at [daybreak](whale/dawn.jpg). Two builds from one script matched the camera matrix and 57 mm lens. Outside the sky, 4,220 of 4,222 mesh objects matched in vertex positions and world matrices. The two clock hands accounted for the differences. This check excludes materials, lights and topology. The sky is staged for the front view and the whale has no motion rig.

[Scene script](../../../scenes/whale.py) · [Early study](before/whale.jpg) · [Compare day and night](index.html#whale/pair)

<a id="liner"></a>
## 04　Inside Titanic

[![An open starboard side reveals the lobby and boiler room](liner/hero.jpg)](liner/hero.jpg)

Remove the starboard panel from the [closed hull](liner/closed.jpg) and follow the clock down through the double-height lobby to the boilers. A [higher angle](liner/extra.jpg) shows the lifeboats and funnel interiors. The room layout and proportions are an artistic interpretation for a display model.

| 04 · The hand covers II and the frame cuts off the boilers | Reshoot · Shorter hands, a moved column and a wider view |
|---|---|
| [![The earlier lobby and cropped boilers](liner/study.jpg)](liner/study.jpg) | [![Separate markings and visible boiler bases](liner/detail.jpg)](liner/detail.jpg) |

One camera in one project produced both hull views. Toggle viewport and render visibility for the 558 objects in `00 • Starboard cover`. On reopening, eight hidden panels initially appeared to move. **Record local transforms, reveal the whole collection and update the dependency graph before sampling world matrices.** Comparing at matching visibility confirmed unchanged transforms for all 7,635 original objects. Two small reflections remain at the forward edge of the opening.

[Scene script](../../../scenes/liner.py) · [Early study](before/liner.jpg) · [Slide the hull open](index.html#liner/pair)

<a id="reshoot"></a>
## Reshoot locally

Follow the [setup instructions](../../../README.md#run-the-example), activate the environment and run these previews from the repository root. Add `blend=out/your-name.blend` to save an editable project. Use a new name per variant.

```bash
python run.py scenes/city.py stage=look cam=roof w=960 spp=8 gpu=auto
python run.py scenes/memory.py stage=look cam=disk w=960 spp=8 gpu=auto
python run.py scenes/whale.py stage=look cam=dawn w=960 spp=8 gpu=auto
python run.py scenes/liner.py stage=look cam=closed w=960 spp=8 gpu=auto
```

Use `cam=hero` for each wide shot. Try `platform` for the city, `screen` for the desk, `observatory` or `detail` for the whale and `detail` for the liner. The city script embeds the last snapshot. The overhead map and high bow view used separate camera setups. The originals used Blender 5.3.1, Cycles, Apple Metal and a scripted finishing pass. None of the four studies used a matched reference photograph.

[Modelling checks](../../../references/pitfalls.en.md#close-ups-and-procedural-layouts) · [Media rights](../COPYRIGHT.md)
