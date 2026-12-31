# ClayToFrame

English · [简体中文](README.zh-CN.md) · [30-second demo](docs/gallery/demo.mp4) · [Render journal](docs/gallery/twin/README.md)

**Build a scene in Python, then let a vision-capable agent inspect and refine each Blender render.** The examples generate geometry and materials in code without downloaded models or texture maps.

![The same rangefinder in clay and with finished materials](docs/gallery/social-preview.jpg)

## A twin-lens camera from scratch

The first render pointed both lenses upward. By round five the lens lettering was in the script but invisible in the image. [Follow all ten rounds](docs/gallery/twin/README.md) to see the fixes, including the exact scripts.

| 01 · Wrong axis | 03 · Lens barrels | 06 · Coated glass | 10 · Final |
|---|---|---|---|
| ![1](docs/gallery/twin/img/twin-01.jpg) | ![3](docs/gallery/twin/img/twin-03.jpg) | ![6](docs/gallery/twin/img/twin-06.jpg) | ![10](docs/gallery/twin/img/twin-10.jpg) |

Open [docs/index.html](docs/index.html) locally for the portfolio, comparison slider and replay. The rangefinder in the video is a separate lighting study.

## Quick start

Tested on Linux with CPython 3.13, bpy 5.3.1 and CPU rendering. The pinned bpy wheel requires a compatible Python version and platform.

```bash
git clone https://github.com/Raymond8196/clay-to-frame.git
cd clay-to-frame
python3.13 -m venv .venv && source .venv/bin/activate
python -m pip install -r requirements.txt

python run.py scenes/template.py stage=look w=640 spp=8
python page.py scenes/rounds out
```

Open `out/index.html` to compare rounds. Each render adds a PNG, a script snapshot and a record in `scenes/rounds/template/rounds.json`. Run one render at a time per scene. Only the latest raw image is kept in `last.exr`.

Use `cam=macro` for the mug close-up, `w=640` for width, `spp=16` for samples, `ev=0.5` for exposure or `blend=mug.blend` to save an editable project. GPU options (`gpu=metal`, `gpu=optix`, `gpu=cuda`) are untested.

### Render a full sequence

Inspect the image and revise the script between commands. The CLI renders your edits. A human or a vision-capable agent decides what to change. Review the archived scripts for private data before sharing a gallery built with `--include-source`.

```bash
python run.py scenes/twin.py stage=clay w=640 spp=8
python run.py scenes/twin.py stage=look w=768 spp=16
python run.py scenes/twin.py stage=look cam=detail w=704 spp=24
python run.py scenes/twin.py stage=final w=1280 spp=80 blend=twin.blend
python page.py scenes/rounds out --include-source
```

## Use as an agent skill

After installing the dependencies, run the relevant pair of commands from the repository root. Link the entire checkout so the agent can find the scripts and references. Check for an existing installation first.

```bash
# Codex
mkdir -p "$HOME/.agents/skills"
ln -s "$PWD" "$HOME/.agents/skills/clay-to-frame"

# Claude Code
mkdir -p "$HOME/.claude/skills"
ln -s "$PWD" "$HOME/.claude/skills/clay-to-frame"
```

Start a new session in your project. Invoke `$clay-to-frame` in [Codex](https://developers.openai.com/codex/skills/) or `/clay-to-frame` in [Claude Code](https://code.claude.com/docs/en/skills). For example:

> $clay-to-frame Build a blue glazed mug with procedural materials. Render the clay form first, then inspect the glaze from the same angle. Keep the scene and all rounds in this project.

## How it works

Copy `scenes/template.py` for a new scene. Define real dimensions, contact points, required visible parts and cameras. Run a clay pass for shape, a material pass for surfaces, then check a close-up before the final render. Inspect each image and change the one to four least convincing details. A person or vision-capable agent makes that judgment.

| Module | Purpose |
|---|---|
| `run.py`, `kit/archive.py` | Load the scene, run checks, render and number each round |
| `kit/geo.py`, `kit/mat.py` | Build geometry and vary color, roughness and surface relief |
| `kit/rig.py`, `kit/lint.py` | Set up lights and cameras, check dimensions, contact, visibility and materials |
| `kit/post.py`, `page.py` | Develop the EXR with bloom, vignette, grain and AgX, then publish a local gallery |
| [Field notes](references/pitfalls.md) | Failure modes and fixes from the example scenes, in Chinese |

## Examples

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
