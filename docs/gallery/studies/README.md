# Daybreak and Courtyard · Render journal

[简体中文](README.zh-CN.md) · [Project](../../../README.md)

Open `index.html` locally. The divider starts on the previous gallery image and the latest render. Change the left image in the menu and the right image with the thumbnails. Some rounds use different framing. Click the round number below for a JPEG preview and the filename for the exact scene script. Timings exclude image review and editing.

The mountain uses a compressed scale, a procedural sky and translucent noise layers at different depths to suggest mist. The pool refracts the tiles through a displaced surface. A pattern in the tile shader approximates caustics. These are visual studies of fictional places.

To render an archived scene, follow the [setup instructions](../../../README.md#quick-start) and run a command from the repository root. Width and sample limits are listed below.

```bash
python run.py docs/gallery/studies/alpine/07_look_hero.py stage=look w=960 spp=18
python run.py docs/gallery/studies/courtyard/12_look_hero.py stage=look w=1088 spp=16
```

<a name="alpine"></a>

## Daybreak

[Compare locally](index.html#alpine-en) · [Final script](../../../scenes/alpine.py)

| Previous | New |
|---|---|
| ![4](alpine/04_final_hero.jpg) | ![13](../alpine.jpg) |

| Round | What changed | Script | Width / spp / time |
|---|---|---|---|
| [01 · First terrain](alpine/01_look_hero.jpg) | The first terrain has gaps at its base, a flat orange sky and little depth. | [`01_look_hero.py`](alpine/01_look_hero.py) | 640 / 8 / 6 s |
| [02 · Close the gaps](alpine/02_look_hero.jpg) | Close the terrain edges, separate the ridges and increase the contrast of the snow. | [`02_look_hero.py`](alpine/02_look_hero.py) | 640 / 8 / 6 s |
| [03 · Extend the slopes](alpine/03_final_hero.jpg) | Extend slopes towards the camera to remove vertical cuts at the base. | [`03_final_hero.py`](alpine/03_final_hero.py) | 960 / 12 / 12 s |
| [04 · Previous cover](alpine/04_final_hero.jpg) | Add fine displacement and side light. This was the previous gallery image. | [`04_final_hero.py`](alpine/04_final_hero.py) | 1600 / 40 / 85 s |
| [05 · New ridgelines](alpine/05_look_hero.jpg) | Intersect asymmetric rock faces and carve downhill grooves. Use grade, altitude and hollows to place snow. | [`05_look_hero.py`](alpine/05_look_hero.py) | 832 / 10 / 6 s |
| [06 · Snow cover](alpine/06_look_hero.jpg) | Too much rock was showing. Fill the gullies, twist the main ridge and bring light across its face. | [`06_look_hero.py`](alpine/06_look_hero.py) | 896 / 12 / 6 s |
| [07 · Mist test](alpine/07_look_hero.jpg) | Block low sunlight with an off-camera ridge and try five layers of procedural mist. They obscure too much of the mountain. | [`07_look_hero.py`](alpine/07_look_hero.py) | 960 / 18 / 9 s |
| [08 · Reveal the middle distance](alpine/08_look_hero.jpg) | Lower and thin the mist, increase rock detail and test a cooler sky. | [`08_look_hero.py`](alpine/08_look_hero.py) | 1024 / 18 / 12 s |
| [09 · Fractured rock](alpine/09_look_hero.jpg) | Break up the snow line with surface normals, wind patterns and fissures. Frame the summit with a dark foreground spur. | [`09_look_hero.py`](alpine/09_look_hero.py) | 1152 / 24 / 19 s |
| [10 · Tighter framing](alpine/10_look_hero.jpg) | Refine the mesh, add high clouds and change the lens from 39 mm to 41 mm. | [`10_look_hero.py`](alpine/10_look_hero.py) | 1280 / 24 / 25 s |
| [11 · Cooler background](alpine/11_look_hero.jpg) | Reduce granular snow and add more haze to distant ridges. A dark band appears above the peak. | [`11_look_hero.py`](alpine/11_look_hero.py) | 1120 / 16 / 26 s |
| [12 · Cloud edges](alpine/12_look_hero.jpg) | Soften the band and warm the gaps in the cloud. Check the contrast between the summit and valley. | [`12_look_hero.py`](alpine/12_look_hero.py) | 1152 / 16 / 36 s |
| [13 · Final frame](../alpine.jpg) | Retain the 41 mm view, terrain and sky of round 12 for a 2560 × 1440 render with a 64-sample limit. | [`13_final_hero.py`](alpine/13_final_hero.py) | 2560 / 64 / 275 s |

<a name="courtyard"></a>

## Courtyard

[Compare locally](index.html#courtyard-en) · [Final script](../../../scenes/courtyard.py)

| Previous | New |
|---|---|
| ![8](courtyard/08_final_hero.jpg) | ![15](../courtyard.jpg) |

| Round | What changed | Script | Width / spp / time |
|---|---|---|---|
| [01 · Courtyard blockout](courtyard/01_look_hero.jpg) | Block out the pool, stairs and terracotta arches. The leaves have no material yet. | [`01_look_hero.py`](courtyard/01_look_hero.py) | 640 / 8 / 1 s |
| [02 · Leaf colour](courtyard/02_look_hero.jpg) | Assign the agave material and check clearance around the pots. | [`02_look_hero.py`](courtyard/02_look_hero.py) | 640 / 8 / 1 s |
| [03 · Stair clearance](courtyard/03_look_hero.jpg) | Resolve the overlap between the arch and stairs and rebuild the landing. | [`03_look_hero.py`](courtyard/03_look_hero.py) | 640 / 8 / 4 s |
| [04 · Palm shadows](courtyard/04_look_hero.jpg) | Use off-camera fronds to break up the sunlight on the plaster and pool. | [`04_look_hero.py`](courtyard/04_look_hero.py) | 640 / 8 / 2 s |
| [05 · Pots and plaster](courtyard/05_final_hero.jpg) | Reshape the urns and their rims and adjust the plaster grain. | [`05_final_hero.py`](courtyard/05_final_hero.py) | 960 / 12 / 4 s |
| [06 · Full-size inspection](courtyard/06_final_hero.jpg) | The larger render reveals a dark gap beside the stairs. | [`06_final_hero.py`](courtyard/06_final_hero.py) | 1600 / 40 / 35 s |
| [07 · Coping stones](courtyard/07_look_hero.jpg) | Close the gap, divide the coping into individual stones and move the palm shadows. | [`07_look_hero.py`](courtyard/07_look_hero.py) | 832 / 12 / 3 s |
| [08 · Previous cover](courtyard/08_final_hero.jpg) | This was the previous gallery image. The space behind the arches still looks empty. | [`08_final_hero.py`](courtyard/08_final_hero.py) | 1600 / 40 / 21 s |
| [09 · Cedar doors](courtyard/09_look_hero.jpg) | Deepen the arcade. Add cedar doors with studs and knockers, lanterns, beams and stone treads. | [`09_look_hero.py`](courtyard/09_look_hero.py) | 896 / 12 / 5 s |
| [10 · Pool refraction](courtyard/10_look_hero.jpg) | Refract a celadon mosaic through a displaced surface. Approximate caustics in the tile shader and add fill to the doors. | [`10_look_hero.py`](courtyard/10_look_hero.py) | 960 / 16 / 7 s |
| [11 · Bougainvillea](courtyard/11_look_hero.jpg) | Test the canopy, translucent bracts and shadows. Some leaves are still detached. | [`11_look_hero.py`](courtyard/11_look_hero.py) | 1024 / 16 / 9 s |
| [12 · Stems and tiles](courtyard/12_look_hero.jpg) | Connect petioles to branches. Add planting beds, fallen bracts and glazed risers. | [`12_look_hero.py`](courtyard/12_look_hero.py) | 1088 / 16 / 11 s |
| [13 · Foreground palm](courtyard/13_look_hero.jpg) | Refine agave margins and petioles, mute the glazed tiles and introduce three palm fronds near the camera. | [`13_look_hero.py`](courtyard/13_look_hero.py) | 1152 / 20 / 14 s |
| [14 · Weathering and sun](courtyard/14_look_hero.jpg) | Keep one foreground frond and ground the vines. Add moisture marks, step lights, pool bounce and paving joints. | [`14_look_hero.py`](courtyard/14_look_hero.py) | 1152 / 20 / 19 s |
| [15 · Final frame](../courtyard.jpg) | Keep the previous view. Fine-tune glaze roughness, sky fill and vignette for the 2560 × 1440 frame with a 64-sample limit. | [`15_final_hero.py`](courtyard/15_final_hero.py) | 2560 / 64 / 250 s |

[© Raymond8196 · Media rights](../COPYRIGHT.md)
