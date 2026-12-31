# ClayToFrame

English · [简体中文](README.zh-CN.md) · [44-second demo](docs/gallery/demo.mp4) · [All 14 renders and scripts](docs/gallery/rf/README.md)

**Build Blender scenes in Python and refine them one render at a time.** Each pass saves the image, script and checks so you or a vision-capable agent can decide what to change. The examples need no downloaded models or texture maps.

[![RF-35 black enamel rangefinder, film and stitched strap](docs/gallery/rf/img/14.jpg)](docs/gallery/rf/README.md)

## Quick start

**Start with one sentence.** Open this folder in a coding agent that can edit files, run commands and inspect images. For example, ask it to do the following.

> Follow SKILL.md from setup through review to make a photorealistic blue glazed teapot and cup in morning window light, keeping every iteration.

No skill registration is needed in the checkout. The agent builds, inspects and revises the scene. The Python tools render and archive it without calling an AI service. You can also [install it as a personal skill](docs/guide.md#use-as-an-agent-skill).

**Run an example yourself.** With Git and uv on macOS or Linux, run the commands below. Skip the first two lines inside an existing checkout. The pinned bpy 5.3.1 wheel requires a supported platform and CPython 3.13.

```bash
git clone https://github.com/Raymond8196/clay-to-frame.git
cd clay-to-frame
uv venv --python 3.13 .venv
uv pip install -r requirements.txt
uv pip check
source .venv/bin/activate
python run.py scenes/rf.py stage=look w=640 spp=8
python page.py scenes/rounds out
```

The first run creates `scenes/rounds/rf/01_look_hero.png`. Open `out/index.html` locally. Each pass saves a PNG, entry script, settings and checks. Add `raw=keep` for a numbered EXR. Rendering defaults to CPU. On supported Macs try `gpu=metal`.

[User guide and pip setup](docs/guide.md) · [Agent workflow](references/workflow.en.md) · [Field notes](references/pitfalls.en.md) · [Scene template](scenes/template.py)

## RF-35 in 14 renders

Round 6 revealed a missing stroke on the film label. The lettering cut through the curved canister. Subdividing the glyphs before wrapping them fixed it in round 7. The [render journal](docs/gallery/rf/README.md) also shows how the lens turned violet and why the black top plate washed out.

| 01 · Clay | 04 · Materials | 07 · Repaired type | 09 · Coating |
|---|---|---|---|
| [![01](docs/gallery/rf/img/01.jpg)](docs/gallery/rf/img/01.jpg) | [![04](docs/gallery/rf/img/04.jpg)](docs/gallery/rf/img/04.jpg) | [![07](docs/gallery/rf/img/07.jpg)](docs/gallery/rf/img/07.jpg) | [![09](docs/gallery/rf/img/09.jpg)](docs/gallery/rf/img/09.jpg) |

Open [docs/index.html](docs/index.html) locally for the film and [interactive comparison](docs/gallery/rf/index.html). Drag the divider or step through the original renders.

## Six more scenes

Open an image at full size or follow the script link to build it. Daybreak and Courtyard were rendered at 2560 × 1440. The other four previews are 1600 × 900. The number beside each script is the sample limit.

| | |
|---|---|
| [![Airlock 07 · Brushed steel](docs/gallery/airlock.jpg)](docs/gallery/airlock.jpg)<br>**Airlock 07 · Brushed steel** · [`airlock.py`](scenes/airlock.py) · 48 spp | [![Dahlia · Translucent petals](docs/gallery/dahlia.jpg)](docs/gallery/dahlia.jpg)<br>**Dahlia · Translucent petals** · [`dahlia.py`](scenes/dahlia.py) · 64 spp |
| [![Daybreak · Snow and rock](docs/gallery/alpine.jpg)](docs/gallery/alpine.jpg)<br>**Daybreak · Snow and rock** · [`alpine.py`](scenes/alpine.py) · 64 spp · [27 renders](docs/gallery/studies/README.md#alpine) | [![Amber · Fluted glass](docs/gallery/amber.jpg)](docs/gallery/amber.jpg)<br>**Amber · Fluted glass** · [`amber.py`](scenes/amber.py) · 64 spp |
| [![Orbit · 292 metal fins](docs/gallery/orbit.jpg)](docs/gallery/orbit.jpg)<br>**Orbit · 292 metal fins** · [`orbit.py`](scenes/orbit.py) · 64 spp | [![Courtyard · Lime plaster and water](docs/gallery/courtyard.jpg)](docs/gallery/courtyard.jpg)<br>**Courtyard · Lime plaster and water** · [`courtyard.py`](scenes/courtyard.py) · 64 spp · [21 renders](docs/gallery/studies/README.md#courtyard) |

## Earlier studies

An early castle experiment, from a simple blockout to a rebuilt scene.

| Blockout | Rebuilt |
|---|---|
| ![Blockout](docs/gallery/castle_before.jpg) | ![Castle](docs/gallery/castle.jpg) |

The castle in [examples/castle](examples/castle/) predates the toolkit and runs separately.

| | |
|---|---|
| ![Camera](docs/gallery/camera.jpg) `scenes/camera.py` | ![Lemons](docs/gallery/lemons.jpg) `scenes/lemons.py` |
| ![Mushrooms](docs/gallery/mushrooms.jpg) `scenes/mushrooms.py` | ![Café](docs/gallery/cafe.jpg) `scenes/cafe.py` |
| ![Rain](docs/gallery/rain.jpg) `scenes/rain.py` | ![Drops](docs/gallery/rain_drops.jpg) `scenes/rain.py cam=drops` |
| ![Mug](docs/gallery/mug.jpg) `scenes/template.py` | ![Head](docs/gallery/head.jpg) `scenes/head.py` **Failed experiment** |

The head experiment struggled with facial anatomy. Use a scan or a human base mesh for realistic faces. Animals remain untested. The examples were judged visually without a matched reference photo for every scene.

## Tests

Run `python -m unittest discover -s tests -v` in the activated environment. The suite uses temporary directories and small CPU renders to check numbering, portrait framing, scene loading, snapshots and HTML output.

## Contributing

See the [contribution guide](CONTRIBUTING.md) for CPU tests, scene comparisons and pull requests.

## License and image rights

Copyright © 2026 Raymond8196.

- **Code, scene scripts, the agent skill and original documentation** are licensed under the [GNU General Public License](LICENSE), version 3 or, at your option, any later version (`GPL-3.0-or-later`). This project comes without any warranty.
- **[Gallery images and video](docs/gallery/COPYRIGHT.md)**, including those shown on this page, are excluded from the GPL grant. Raymond8196 reserves all rights in these images.
- **Your own renders** remain subject to the terms of any assets you use. ClayToFrame claims no additional rights in your output.
