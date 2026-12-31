# ClayToFrame

English · [简体中文](README.zh-CN.md) · **Experimental**

**Describe a shot. Watch a vision-capable coding agent build it in Blender, inspect the renders and fix the scene.** Keep the Python, the images and a record of each pass. Come back for a different lens, light or angle.

[See 14 renders](docs/gallery/rf/README.md) · [Run it locally](#run-the-example) · [Make your own scene](#start-with-one-sentence)

[![RF-35 black enamel rangefinder, film and stitched strap](docs/gallery/rf/img/14.jpg)](docs/gallery/rf/README.md)

### Where did the 1 go?

| 06 · A missing stroke | 07 · The same label after repair |
|---|---|
| [![Film canister with a broken 135-36 label](docs/gallery/rf/img/06.jpg)](docs/gallery/rf/source/06_look_film.py) | [![Complete 135-36 label](docs/gallery/rf/img/07.jpg)](docs/gallery/rf/source/07_look_film.py) |

The long strokes of “135-36” cut through the cylinder. Subdividing the letters before wrapping them restored the missing type. Click either image for its script.

[44-second film](docs/gallery/demo.mp4) · [All 14 passes](docs/gallery/rf/README.md) · Open [the interactive gallery](docs/index.html) locally after cloning. The RF-35 rebuild used an earlier image as reference. The builder had seen the previous script. The journal counts successful renders.

## Quick start

**Run only trusted Python scenes.** A virtual environment isolates packages. Scripts can still read and write your files. Use a separate project folder and check which files and images your agent can access or send to its provider.

### Start with one sentence

Open this repository in an agent that can edit files, run commands and see images. No skill registration is required. Try this prompt.

> Follow SKILL.md from setup through review. Make a photorealistic blue ceramic teapot and cup in morning window light. Keep the clay studies, revisions and an editable Blender file.

The agent may render and revise several times. The Python tools run locally and make no AI calls. [Install as a personal skill](docs/guide.md#use-as-an-agent-skill).

### Run the example

No AI account, external models or textures required. Start with Git and uv on macOS or Linux. Skip the first two lines if you already have the repository. The pinned bpy 5.3.1 needs a compatible CPython 3.13 platform.

```bash
git clone https://github.com/Raymond8196/clay-to-frame.git
cd clay-to-frame
uv venv --python 3.13 .venv
uv pip install -r requirements.txt
uv pip check
source .venv/bin/activate
python run.py scenes/rf.py stage=look w=640 spp=8
python page.py scenes/rounds out/journal
```

Open `out/journal/index.html`. The first image is `scenes/rounds/rf/01_look_hero.png`. Now move in on the film and save the editable scene.

```bash
python run.py scenes/rf.py stage=look cam=film w=640 spp=8 blend=out/rf.blend
python page.py scenes/rounds out/journal
```

Refresh the journal to see both camera views. Use a fresh output directory for older galleries. Add `raw=keep` to keep an EXR per pass. CPU is the default. Tested on Linux CPU and Apple Silicon CPU/Metal. Windows and CUDA remain unverified.

[User guide and pip setup](docs/guide.md) · [Agent workflow](references/workflow.en.md) · [Field notes](references/pitfalls.en.md) · [Scene template](scenes/template.py)

## Six more scenes

Open an image at full size or follow the script link to build it. Daybreak and Courtyard were rendered at 2560 × 1440. The other four previews are 1600 × 900. The number beside each script is the sample limit.

| | |
|---|---|
| [![Airlock 07 · Brushed steel](docs/gallery/airlock.jpg)](docs/gallery/airlock.jpg)<br>**Airlock 07 · Brushed steel** · [`airlock.py`](scenes/airlock.py) · 48 spp | [![Dahlia · Translucent petals](docs/gallery/dahlia.jpg)](docs/gallery/dahlia.jpg)<br>**Dahlia · Translucent petals** · [`dahlia.py`](scenes/dahlia.py) · 64 spp |
| [![Daybreak · Snow and rock](docs/gallery/alpine.jpg)](docs/gallery/alpine.jpg)<br>**Daybreak · Snow and rock** · [`alpine.py`](scenes/alpine.py) · 64 spp · [27 renders](docs/gallery/studies/README.md#alpine) | [![Amber · Fluted glass](docs/gallery/amber.jpg)](docs/gallery/amber.jpg)<br>**Amber · Fluted glass** · [`amber.py`](scenes/amber.py) · 64 spp |
| [![Orbit · 292 metal fins](docs/gallery/orbit.jpg)](docs/gallery/orbit.jpg)<br>**Orbit · 292 metal fins** · [`orbit.py`](scenes/orbit.py) · 64 spp | [![Courtyard · Lime plaster and water](docs/gallery/courtyard.jpg)](docs/gallery/courtyard.jpg)<br>**Courtyard · Lime plaster and water** · [`courtyard.py`](scenes/courtyard.py) · 64 spp · [21 renders](docs/gallery/studies/README.md#courtyard) |

## Earlier studies

[Four lighting passes on a rangefinder](docs/gallery/replay/index.html) · [Ten renders of a twin-lens reflex camera](docs/gallery/twin/README.md)

| | |
|---|---|
| [![Watch movement](docs/gallery/watch.jpg)](docs/gallery/watch.jpg)<br>**Watch movement** · [`watch.py`](scenes/watch.py) · [8 renders](docs/gallery/watch/README.md) | [![Alley after rain](docs/gallery/alley.jpg)](docs/gallery/alley.jpg)<br>**Alley after rain** · [`alley.py`](scenes/alley.py) · [7 renders](docs/gallery/alley/README.md) |

An early castle experiment, from a simple blockout to a rebuilt scene.

| Blockout | Rebuilt |
|---|---|
| ![Blockout](docs/gallery/castle_before.jpg) | ![Castle](docs/gallery/castle.jpg) |

The castle in [examples/castle](examples/castle/README.md) predates the toolkit and runs separately.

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

[Report a visual problem or suggest a reshoot](https://github.com/Raymond8196/clay-to-frame/issues/new?template=visual_case.md) without writing code. Tell us what to change and what to keep. See the [contribution guide](CONTRIBUTING.md) for CPU tests, scene comparisons and pull requests.

## License and image rights

Copyright © 2026 Raymond8196.

- **Code, scene scripts, the agent skill and original documentation** are licensed under the [GNU General Public License](LICENSE), version 3 or, at your option, any later version (`GPL-3.0-or-later`). This project comes without any warranty.
- **[Gallery images and video](docs/gallery/COPYRIGHT.md)**, including those shown on this page, are excluded from the GPL grant. The [press kit](docs/gallery/PRESS.md) lists specific files you can share with credit when covering the project. All other media rights reserved.
- **Your own renders** remain subject to the terms of any assets you use. ClayToFrame claims no additional rights in your output.
