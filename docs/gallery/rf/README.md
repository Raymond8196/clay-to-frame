# RF-35 · Building a rangefinder in 14 renders

[简体中文](README.zh-CN.md) · [Project](../../../README.md) · [Interactive replay](index.html) · [Final script](../../../scenes/rf.py)

The body, lens, film and strap started in an empty scene with the shared `kit` and an [earlier render](img/00.jpg) as a visual reference. The previous script had been seen before the experiment. It was neither opened during the rebuild nor imported or copied. This is an appearance study. The optics and mechanics have not been validated.

![RF-35 final frame](img/14.jpg)

Open this folder’s `index.html` locally. Rounds 6–7 inspect the film and 8–9 inspect the lens. Timings cover the original builds and renders, excluding inspection and edits. Each round links to a JPEG preview and its exact script.

| Round | Observation and edit | Settings | Time |
|---|---|---|---|
| [01 · First blockout](img/01.jpg) · [Script](source/01_clay_hero.py) | Start with a rounded body, one barrel, a top plate and a film canister. Check scale and lens position. | `clay hero 832px 8spp` | 2 s |
| [02 · Body proportions](img/02.jpg) · [Script](source/02_clay_hero.py) | The barrel extended too far. Shorten it, reframe the body and add three windows, the timer lever, shoe, winding dial, glass and spool. | `clay hero 832px 8spp` | 2 s |
| [03 · Strap and film leader](img/03.jpg) · [Script](source/03_clay_hero.py) | The lens now looks short. Add 5 mm, sweep the strap and stitching along paths, then cut the film perforations and separate the boards. | `clay hero 960px 8spp` | 4 s |
| [04 · First materials](img/04.jpg) · [Script](source/04_look_hero.py) | Settle the strap on the table. Apply black enamel, brass, silver metal, leather, glass and walnut. | `look hero 960px 12spp` | 5 s |
| [05 · Engraving and film label](img/05.jpg) · [Script](source/05_look_hero.py) | The canister looks empty and the windows look alike. Wrap a label, engrave the rings, rib the meter window and add screws and a red index mark. | `look hero 1120px 16spp` | 8 s |
| [06 · Missing type](img/06.jpg) · [Script](source/06_look_film.py) | Inspect the 35 mm film close up. The first character is incomplete and bright bands cross the leader. | `look film 832px 12spp` | 4 s |
| [07 · Wrap the lettering](img/07.jpg) · [Script](source/07_look_film.py) | Long strokes cut through the cylinder. Subdivide the glyphs before wrapping them. Flat normals remove false highlights around the sprocket holes. | `look film 832px 16spp` | 5 s |
| [08 · Inspect the lens](img/08.jpg) · [Script](source/08_look_macro.py) | The film now reads correctly. Move closer to the lens to check reflections, aperture markings and focus ring edges. | `look macro 960px 16spp` | 8 s |
| [09 · Window reflection](img/09.jpg) · [Script](source/09_look_macro.py) | A small square is the only highlight. Add a low window light, a blue coating and a retaining ring. Tighten the lettering to separate the serial number. | `look macro 960px 16spp` | 8 s |
| [10 · Tame the violet cast](img/10.jpg) · [Script](source/10_look_hero.py) | Reduce the coating index and window intensity. Darken the table and leather and return to the wide view. | `look hero 1152px 16spp` | 9 s |
| [11 · Raise the lens](img/11.jpg) · [Script](source/11_look_hero.py) | Move the lens axis up 2.25 mm and bring the glass forward. Reduce fill and add strap lugs and distance marks. | `look hero 1280px 20spp` | 12 s |
| [12 · Widen the window](img/12.jpg) · [Script](source/12_look_hero.py) | Move the board joint forward and flatten the left strap. Widen the window reflection and narrow the key to restore the shadow. | `look hero 1280px 20spp` | 12 s |
| [13 · Recover the black finish](img/13.jpg) · [Script](source/13_look_hero.py) | The top plate washed out. Raise the warm light and reduce its power from 0.64 W to 0.22 W. Lower window intensity and exposure. | `look hero 1280px 20spp` | 12 s |
| [14 · Final frame](img/14.jpg) · [Script](source/14_final_hero.py) | Keep the lighting, framing and geometry of round 13. Render at 1920 × 1080 with a 128-sample limit and save an editable project. | `final hero 1920px 128spp` | 97 s |

After setup, run these commands from the repository root to inspect round 7 and save the final project.

```bash
python run.py docs/gallery/rf/source/07_look_film.py stage=look cam=film w=832 spp=16
python run.py scenes/rf.py stage=final cam=hero w=1920 spp=128 blend=rf.blend
```

[JSON](rounds.json) · [© Raymond8196](../COPYRIGHT.md)

The archive counts successful renders. A matrix argument and text-object selection were fixed before round 5 produced an image. The [raw checks](rounds.json) retain the sharp-edge warning on the punched film leader and visibility warnings from the two close-ups. Timings exclude unsuccessful runs.

<a id="four-shots"></a>

## Reshoot a saved scene

[Main](views/hero.jpg) · [Overhead](views/overhead.jpg) · [Lens](views/macro.jpg) · [Film](views/film.jpg)

[![Four camera angles](shots.jpg)](shots.jpg)

These later shots came from one `rf.blend`, separate from the 14 build passes. The script changes camera position, orientation, lens, focus and aperture. It checks non-camera world transforms after each render and the input file digest at the end. All 629 other transforms held steady in this run at 1920 × 1080 with a 48-sample cap.

Complete both [quick start renders](../../../README.md#run-the-example) first. Run this from the repository root with a trusted file and a new output directory. The default is 640 pixels wide. Add `--full` for the press resolution.

```bash
python -m tools.rf_views out/rf.blend out/four-shots
```

[View the reshoot script](../../../tools/rf_views.py)
