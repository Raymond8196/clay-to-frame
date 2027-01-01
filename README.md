# ClayToFrame

English · [简体中文](README.zh-CN.md) · **Experimental**

**An AI agent builds your scene in Blender.** Want another angle? Open the same file and shoot again. Keep the models, Python scripts and a visual record of every pass.

**Install** · Paste this into Codex or Claude Code on macOS or Linux.

`Install https://github.com/Raymond8196/clay-to-frame as a personal skill. Use the lightweight setup and run its self-test.`

**Create** · Open your project in a new session.

`$clay-to-frame Build a blue glazed mug by a rainy window. Keep the Blender file and every pass in this project.`

Use `/clay-to-frame` in Claude Code. [Setup, requirements and manual install](docs/guide.md#use-as-an-agent-skill)

[Watch 15 seconds](docs/gallery/short.mp4) · [Run the example](#run-the-example) · [Try one sentence](#start-with-one-sentence) · [Gallery](docs/gallery/README.md)

[![Four renders from one RF-35 project. Main view, overhead, lens and film.](docs/gallery/rf/shots.jpg)](docs/gallery/rf/README.md#four-shots)

**One scene, four shots.** We reopened one `rf.blend` and moved the camera. All 629 other objects kept their transforms. [Reproduce the shoot](docs/gallery/rf/README.md#four-shots) · [Watch the 44-second build](docs/gallery/demo.mp4)

### Where did the 1 go?

[![Pass 06 has a broken 1. Pass 07 shows the complete 135-36 label.](docs/gallery/rf/film-fix.jpg)](docs/gallery/rf/film-fix.jpg)

A long stroke cut through the curved film canister. Subdividing the lettering before wrapping it restored the missing 1. Compare [script 06](docs/gallery/rf/source/06_look_film.py) with [07](docs/gallery/rf/source/07_look_film.py).

The [14-pass rebuild](docs/gallery/rf/README.md) used a previous render as reference. The builder had seen the old script. The journal counts successful renders. The four shots above came later.

### Change the time. Keep the street.

[![The same clock shop at 10:10 and 4:40 with enlarged views of the hands](docs/gallery/clock/change.jpg)](docs/gallery/clock/README.md)

A fresh agent session rotated the hands on both faces of the street clock. The bicycle, window display, lights and camera stayed put. [Compare the full frames and checks](docs/gallery/clock/README.md) · [Suggest a reshoot](https://github.com/Raymond8196/clay-to-frame/issues/new?template=visual_case.md)

## Selected scenes

| | |
|---|---|
| [![Daybreak over a snow ridge](docs/gallery/alpine.jpg)](docs/gallery/alpine.jpg)<br>**Daybreak** · [27 renders](docs/gallery/studies/README.md#alpine) | [![Sunlight on lime plaster and water](docs/gallery/courtyard.jpg)](docs/gallery/courtyard.jpg)<br>**Courtyard** · [21 renders](docs/gallery/studies/README.md#courtyard) |
| [![Amber perfume in fluted glass](docs/gallery/amber.jpg)](docs/gallery/amber.jpg)<br>**Amber** · [Product scene](scenes/amber.py) | [![A cup and book beside a rainy café window](docs/gallery/rain.jpg)](docs/gallery/rain.jpg)<br>**Rain** · [Refocus on the glass](docs/gallery/rain_drops.jpg) |

[All studies and scripts](docs/gallery/README.md) · [Fireworks over the bay](docs/gallery/fireworks.jpg) · [Press kit](docs/gallery/PRESS.md) · After cloning, open [the interactive gallery](docs/index.html) locally.

## Quick start

**Run only trusted Python scenes.** A virtual environment isolates packages. Scripts can still read and write your files. Use a separate project folder and check which files and images your agent can access or send to its provider.

### Start with one sentence

Open a checkout in a coding agent that can edit files, run commands and see images. Ask it to follow [SKILL.md](SKILL.md). Here is the exact creative brief from a clean setup test.

> Create a photorealistic product shot of a terracotta teapot with a curved handle, a matching cup of tea and a folded blue linen napkin on a pale oak table in soft morning window light.

[![Terracotta pot, a matching cup of tea and folded blue linen](docs/gallery/tea/img/08.jpg)](docs/gallery/tea/README.md)

[See the two clay studies and all eight passes](docs/gallery/tea/README.md). No additional art direction was supplied. A new session took over review after pass 07. Results and run times vary.

The Python tools run locally and make no AI calls. [Install as a personal skill](docs/guide.md#use-as-an-agent-skill).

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

Refresh the journal to see both camera views. Switch languages at the top of the page without losing your place. [Add translated notes](docs/guide.md#bilingual-journals) for each pass. Use a fresh output directory for older galleries. Add `raw=keep` to keep an EXR per pass. CPU is the default. Tested on Linux CPU and Apple Silicon CPU/Metal. Windows and CUDA remain unverified.

[User guide and pip setup](docs/guide.md) · [Agent workflow](references/workflow.en.md) · [Field notes](references/pitfalls.en.md) · [Scene template](scenes/template.py)

## Limits

The [head study](docs/gallery/head.jpg) struggled with facial anatomy. Use a scan or a human base mesh for realistic faces. Animals remain untested. The examples were reviewed visually without a matched reference photo for every scene.

## Tests

Run `python -m unittest discover -s tests -v` in the activated environment. The suite uses temporary directories and small CPU renders to check numbering, portrait framing, scene loading, snapshots and HTML output.

## Contributing

[Report a visual problem or suggest a reshoot](https://github.com/Raymond8196/clay-to-frame/issues/new?template=visual_case.md) without writing code. Tell us what to change and what to keep. See the [contribution guide](CONTRIBUTING.md) for CPU tests, scene comparisons and pull requests.

## License and image rights

Copyright © 2026 Raymond8196.

- **Code, scene scripts, the agent skill and original documentation** are licensed under the [GNU General Public License](LICENSE), version 3 or, at your option, any later version (`GPL-3.0-or-later`). This project comes without any warranty.
- **[Gallery images and video](docs/gallery/COPYRIGHT.md)**, including those shown on this page, are excluded from the GPL grant. The [press kit](docs/gallery/PRESS.md) lists specific files you can share with credit when covering the project. All other media rights reserved.
- **Your own renders** remain subject to the terms of any assets you use. ClayToFrame claims no additional rights in your output.
