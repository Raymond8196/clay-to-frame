# Daybreak and Courtyard · Render journal

[简体中文](README.zh-CN.md) · [Project](../../../README.md)

Open `index.html` locally. The divider starts on the previous gallery image and the latest render. Choose a detail to magnify both sides together. Change the left image in the menu and the right image with the thumbnails. Some rounds use different framing. Click the round number below for a JPEG preview and the filename for the exact scene script. Timings exclude image review and editing.

## Five comparisons to start with

Each of the 48 renders has a matching script and JPEG. Pick a detail below. The first two links open the images and the last opens the later script.

| Earlier | Later | Where to look | Script |
|---|---|---|---|
| [Daybreak 21](alpine/21_final_hero.jpg) | [Daybreak 22](alpine/22_look_hero.jpg) | Where do the long parallel bands break up on the shaded cliff? | [`22_look_hero.py`](alpine/22_look_hero.py) |
| [Daybreak 23](alpine/23_look_hero.jpg) | [Daybreak 27](../alpine.jpg) | Follow the height of the mist along the right shoulder and the valley visible through gaps. | [`27_final_hero.py`](alpine/27_final_hero.py) |
| [Courtyard 15](courtyard/15_final_hero.jpg) | [Courtyard 16](courtyard/16_look_hero.jpg) | Compare the slab lengths and joints beside the pool. Look for the gap at lower right. | [`16_look_hero.py`](courtyard/16_look_hero.py) |
| [Courtyard 15](courtyard/15_final_hero.jpg) | [Courtyard 18](courtyard/18_look_hero.jpg) | Check the upper-left foliage silhouette and how much of the flowers it covers. | [`18_look_hero.py`](courtyard/18_look_hero.py) |
| [Courtyard 20](courtyard/20_final_hero.jpg) | [Courtyard 21](../courtyard.jpg) | Zoom in on the aloe tips, damp paving under the pots and cross joints on the right. | [`21_final_hero.py`](courtyard/21_final_hero.py) |

## Scenes and rendering

The mountain uses a compressed scale. In round 14 the mist sheets come out so the exposed rock can be reviewed. From round 15, light scatters through a three-dimensional density field in the valley. Round 18 adds a separate volume for spindrift. From round 22, irregular faults break up the cliff face. Round 23 models meltwater channels. From round 24, a height field sampled from the terrain controls cloud lift near each ridge. The courtyard uses individual slabs of travertine, modelled foliage and a displaced water surface that refracts the tile bed. The tile shader approximates caustics. Both locations are fictional.

Daybreak from round 14 and Courtyard from round 16 were rendered with `gpu=optix` on Linux with an RTX 3070. Earlier rounds used the CPU. Omit this option to use CPU rendering. Render times and fine noise vary by device.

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
| ![21](alpine/21_final_hero.jpg) | ![27](../alpine.jpg) |

| Round | What changed | Script | Width / spp / time |
|---|---|---|---|
| [01 · First terrain](alpine/01_look_hero.jpg) | The first terrain has gaps at its base, a flat orange sky and little depth. | [`01_look_hero.py`](alpine/01_look_hero.py) | 640 / 8 / 6 s |
| [02 · Close the gaps](alpine/02_look_hero.jpg) | Close the terrain edges, separate the ridges and increase the contrast of the snow. | [`02_look_hero.py`](alpine/02_look_hero.py) | 640 / 8 / 6 s |
| [03 · Extend the slopes](alpine/03_final_hero.jpg) | Extend slopes towards the camera to remove vertical cuts at the base. | [`03_final_hero.py`](alpine/03_final_hero.py) | 960 / 12 / 12 s |
| [04 · First gallery frame](alpine/04_final_hero.jpg) | Add fine displacement and side light. This was the first gallery image. | [`04_final_hero.py`](alpine/04_final_hero.py) | 1600 / 40 / 85 s |
| [05 · New ridgelines](alpine/05_look_hero.jpg) | Intersect asymmetric rock faces and carve downhill grooves. Use grade, altitude and hollows to place snow. | [`05_look_hero.py`](alpine/05_look_hero.py) | 832 / 10 / 6 s |
| [06 · Snow cover](alpine/06_look_hero.jpg) | Too much rock was showing. Fill the gullies, twist the main ridge and bring light across its face. | [`06_look_hero.py`](alpine/06_look_hero.py) | 896 / 12 / 6 s |
| [07 · Mist test](alpine/07_look_hero.jpg) | Block low sunlight with an off-camera ridge and try five layers of procedural mist. They obscure too much of the mountain. | [`07_look_hero.py`](alpine/07_look_hero.py) | 960 / 18 / 9 s |
| [08 · Reveal the middle distance](alpine/08_look_hero.jpg) | Lower and thin the mist, increase rock detail and test a cooler sky. | [`08_look_hero.py`](alpine/08_look_hero.py) | 1024 / 18 / 12 s |
| [09 · Fractured rock](alpine/09_look_hero.jpg) | Break up the snow line with surface normals, wind patterns and fissures. Frame the summit with a dark foreground spur. | [`09_look_hero.py`](alpine/09_look_hero.py) | 1152 / 24 / 19 s |
| [10 · Tighter framing](alpine/10_look_hero.jpg) | Refine the mesh, add high clouds and change the lens from 39 mm to 41 mm. | [`10_look_hero.py`](alpine/10_look_hero.py) | 1280 / 24 / 25 s |
| [11 · Cooler background](alpine/11_look_hero.jpg) | Reduce granular snow and add more haze to distant ridges. A dark band appears above the peak. | [`11_look_hero.py`](alpine/11_look_hero.py) | 1120 / 16 / 26 s |
| [12 · Cloud edges](alpine/12_look_hero.jpg) | Soften the band and warm the gaps in the cloud. Check the contrast between the summit and valley. | [`12_look_hero.py`](alpine/12_look_hero.py) | 1152 / 16 / 36 s |
| [13 · First revision](alpine/13_final_hero.jpg) | Retain the 41 mm view, terrain and sky of round 12 for a 2560 × 1440 render with a 64-sample limit. | [`13_final_hero.py`](alpine/13_final_hero.py) | 2560 / 64 / 275 s |
| [14 · Exposed rock](alpine/14_look_hero.jpg) | Remove the mist sheets and cut inclined beds and cross-joints into the terrain. The dark face looks striped and the summit loses too much snow. | [`14_look_hero.py`](alpine/14_look_hero.py) | 1152 / 24 / 8 s |
| [15 · Valley cloud](alpine/15_look_hero.jpg) | Restore snow in the gullies and scatter light through a 3D cloud. The bank hides the foothills and the western shadow cuts a straight line through it. | [`15_look_hero.py`](alpine/15_look_hero.py) | 1152 / 24 / 11 s |
| [16 · Breaks in the bank](alpine/16_look_hero.jpg) | Open gaps above a lower current of fog. An uneven ridge outside the frame lets sunlight through its saddles. | [`16_look_hero.py`](alpine/16_look_hero.py) | 1280 / 32 / 12 s |
| [17 · Branching gullies](alpine/17_look_hero.jpg) | Subdivide the main range and cut finer gullies. Smaller ray-marching steps resolve the cloud tops, though the bank still looks level. | [`17_look_hero.py`](alpine/17_look_hero.py) | 1280 / 40 / 24 s |
| [18 · Summit wind](alpine/18_look_hero.jpg) | Anchor airborne ice to the highest mesh vertex and vary cloud height across the valley. The spindrift is barely visible against the bright sky. | [`18_look_hero.py`](alpine/18_look_hero.py) | 1440 / 48 / 33 s |
| [19 · Cool sky and rime](alpine/19_look_hero.jpg) | Catch light on small ledges, shear the cloud edges and cool the upper sky. The plume is too solid and ends abruptly. | [`19_look_hero.py`](alpine/19_look_hero.py) | 1600 / 48 / 46 s |
| [20 · Fading spindrift](alpine/20_look_hero.jpg) | Fade the plume along the lee slope. Erode the edges of the three-dimensional cloud field and retain mist near the valley floor. | [`20_look_hero.py`](alpine/20_look_hero.py) | 1408 / 40 / 49 s |
| [21 · Previous gallery frame](alpine/21_final_hero.jpg) | Increase the main terrain grid to 3280 × 1712 and lift the spindrift slightly. Inspect the cliffs, snow and cloud gaps with a 64-sample limit. | [`21_final_hero.py`](alpine/21_final_hero.py) | 2560 / 64 / 133 s |
| [22 · Offset fractures](alpine/22_look_hero.jpg) | Remove repeating steps in the terrain and bands in the shader. Two intersecting fracture systems cut the cliff. Keep the clouds from round 21. | [`22_look_hero.py`](alpine/22_look_hero.py) | 1408 / 24 / 26 s |
| [23 · Runoff channels](alpine/23_look_hero.jpg) | Route meltwater down steep slopes and cut channels at confluences. Too much snow collects in the gullies, leaving long white streaks. | [`23_look_hero.py`](alpine/23_look_hero.py) | 1440 / 28 / 29 s |
| [24 · Terrain lift](alpine/24_look_hero.jpg) | Reduce channel depth. Sample elevations from the mesh to lift fog along windward slopes. A thick grey band still covers the right side. | [`24_look_hero.py`](alpine/24_look_hero.py) | 1440 / 28 / 33 s |
| [25 · Breaking up the bank](alpine/25_look_hero.jpg) | Vary the altitude of each current and curl the edges of the bank. Warm mist obscures parts of the cliff. | [`25_look_hero.py`](alpine/25_look_hero.py) | 1440 / 32 / 46 s |
| [26 · Oblique ledges](alpine/26_look_hero.jpg) | Interrupt the long face with tapering ledges, vary mineral colour and thin the wisps at the slope. A few ledges on the left stand out too far. | [`26_look_hero.py`](alpine/26_look_hero.py) | 1600 / 32 / 47 s |
| [27 · Daybreak final](../alpine.jpg) | Reduce the height of the ledges and refine the distant range. A 3392 × 1760 grid defines the main massif. Fine mist rises over cooler valley clouds. | [`27_final_hero.py`](alpine/27_final_hero.py) | 2560 / 64 / 168 s |

<a name="courtyard"></a>

## Courtyard

[Compare locally](index.html#courtyard-en) · [Final script](../../../scenes/courtyard.py)

| Previous | New |
|---|---|
| ![15](courtyard/15_final_hero.jpg) | ![21](../courtyard.jpg) |

| Round | What changed | Script | Width / spp / time |
|---|---|---|---|
| [01 · Courtyard blockout](courtyard/01_look_hero.jpg) | Block out the pool, stairs and terracotta arches. The leaves have no material yet. | [`01_look_hero.py`](courtyard/01_look_hero.py) | 640 / 8 / 1 s |
| [02 · Leaf colour](courtyard/02_look_hero.jpg) | Assign the agave material and check clearance around the pots. | [`02_look_hero.py`](courtyard/02_look_hero.py) | 640 / 8 / 1 s |
| [03 · Stair clearance](courtyard/03_look_hero.jpg) | Resolve the overlap between the arch and stairs and rebuild the landing. | [`03_look_hero.py`](courtyard/03_look_hero.py) | 640 / 8 / 4 s |
| [04 · Palm shadows](courtyard/04_look_hero.jpg) | Use off-camera fronds to break up the sunlight on the plaster and pool. | [`04_look_hero.py`](courtyard/04_look_hero.py) | 640 / 8 / 2 s |
| [05 · Pots and plaster](courtyard/05_final_hero.jpg) | Reshape the urns and their rims and adjust the plaster grain. | [`05_final_hero.py`](courtyard/05_final_hero.py) | 960 / 12 / 4 s |
| [06 · Full-size inspection](courtyard/06_final_hero.jpg) | The larger render reveals a dark gap beside the stairs. | [`06_final_hero.py`](courtyard/06_final_hero.py) | 1600 / 40 / 35 s |
| [07 · Coping stones](courtyard/07_look_hero.jpg) | Close the gap, divide the coping into individual stones and move the palm shadows. | [`07_look_hero.py`](courtyard/07_look_hero.py) | 832 / 12 / 3 s |
| [08 · First gallery frame](courtyard/08_final_hero.jpg) | This was the first gallery image. The space behind the arches still looks empty. | [`08_final_hero.py`](courtyard/08_final_hero.py) | 1600 / 40 / 21 s |
| [09 · Cedar doors](courtyard/09_look_hero.jpg) | Deepen the arcade. Add cedar doors with studs and knockers, lanterns, beams and stone treads. | [`09_look_hero.py`](courtyard/09_look_hero.py) | 896 / 12 / 5 s |
| [10 · Pool refraction](courtyard/10_look_hero.jpg) | Refract a celadon mosaic through a displaced surface. Approximate caustics in the tile shader and add fill to the doors. | [`10_look_hero.py`](courtyard/10_look_hero.py) | 960 / 16 / 7 s |
| [11 · Bougainvillea](courtyard/11_look_hero.jpg) | Test the canopy, translucent bracts and shadows. Some leaves are still detached. | [`11_look_hero.py`](courtyard/11_look_hero.py) | 1024 / 16 / 9 s |
| [12 · Stems and tiles](courtyard/12_look_hero.jpg) | Connect petioles to branches. Add planting beds, fallen bracts and glazed risers. | [`12_look_hero.py`](courtyard/12_look_hero.py) | 1088 / 16 / 11 s |
| [13 · Foreground palm](courtyard/13_look_hero.jpg) | Refine agave margins and petioles, mute the glazed tiles and introduce three palm fronds near the camera. | [`13_look_hero.py`](courtyard/13_look_hero.py) | 1152 / 20 / 14 s |
| [14 · Weathering and sun](courtyard/14_look_hero.jpg) | Keep one foreground frond and ground the vines. Add moisture marks, step lights, pool bounce and paving joints. | [`14_look_hero.py`](courtyard/14_look_hero.py) | 1152 / 20 / 19 s |
| [15 · Previous gallery frame](courtyard/15_final_hero.jpg) | Keep the previous view. Fine-tune glaze roughness, sky fill and vignette for the 2560 × 1440 frame with a 64-sample limit. | [`15_final_hero.py`](courtyard/15_final_hero.py) | 2560 / 64 / 250 s |
| [16 · Travertine paving](courtyard/16_look_hero.jpg) | Lay variable-length slabs with pores, mortar and small bevels. Soften the underwater grout. A gap opens at the lower right. | [`16_look_hero.py`](courtyard/16_look_hero.py) | 1280 / 24 / 8 s |
| [17 · Pots and planting](courtyard/17_look_hero.jpg) | Close the poolside gap. Pair a potted olive with two groups of aloe. Model rolled rims and soil, and vary mineral deposits on the clay. | [`17_look_hero.py`](courtyard/17_look_hero.py) | 1440 / 32 / 11 s |
| [18 · Foreground branches](courtyard/18_look_hero.jpg) | Replace the palm with olive branches. Vary leaf orientation and near-field focus. The nearest sprays overlap the flowers. | [`18_look_hero.py`](courtyard/18_look_hero.py) | 1280 / 32 / 10 s |
| [19 · Dappled light](courtyard/19_look_hero.jpg) | Pull the leaves towards the edge and darken damp limestone. Broken sunlight adds depth to the paving, but shadows weigh down the steps. | [`19_look_hero.py`](courtyard/19_look_hero.py) | 1536 / 40 / 18 s |
| [20 · Full-resolution check](courtyard/20_final_hero.jpg) | Thin the shadow pattern, remove lingering palm leaves and soften salts on the pots. In the large render, cross joints almost disappear and the aloe tips look uniform. | [`20_final_hero.py`](courtyard/20_final_hero.py) | 2560 / 64 / 49 s |
| [21 · Courtyard final](../courtyard.jpg) | Raise the mortar, adjust cross joints and add watering marks, ridged bark and cupped aloe leaves. Check ground contact at 2560 × 1440. | [`21_final_hero.py`](courtyard/21_final_hero.py) | 2560 / 64 / 92 s |

[© Raymond8196 · Media rights](../COPYRIGHT.md)
