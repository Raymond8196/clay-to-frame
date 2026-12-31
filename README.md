# ClayToFrame

English · [简体中文](README.zh-CN.md) · [44-second demo](docs/gallery/demo.mp4) · [All 14 renders and scripts](docs/gallery/rf/README.md)

**Build Blender scenes in Python and refine them one render at a time.** Each pass saves the image, script and checks so you or a vision-capable agent can decide what to change. The examples need no downloaded models or texture maps.

[![RF-35 black enamel rangefinder, film and stitched strap](docs/gallery/rf/img/14.jpg)](docs/gallery/rf/README.md)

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

```bash
python run.py scenes/airlock.py stage=final w=1600 spp=48
```

## Quick start

Tested on Linux with CPython 3.13, bpy 5.3.1 and CPU rendering. The pinned bpy wheel requires a compatible Python version and platform.

```bash
git clone https://github.com/Raymond8196/clay-to-frame.git
cd clay-to-frame
python3.13 -m venv .venv && source .venv/bin/activate
python -m pip install -r requirements.txt

python run.py scenes/rf.py stage=look w=640 spp=8
python page.py scenes/rounds out
```

Open `out/index.html` to compare rounds. Each render archives a PNG and the exact scene script it ran. A per-scene lock rejects a second render of the same scene while allowing other scenes to run. Only the latest raw image is kept in `last.exr`.

`scenes/rounds/rf/rounds.json` records resolution, sample limit, exposure compensation (`ev`), development settings, devices, Blender version and source hashes. The `exposure` field contains image statistics. Keep the matching toolkit and dependencies to replay a scene. The snapshot contains only the entry script. The `kit_sha256` field identifies the Python sources in `kit/` and `run.py`.

Use `cam=macro` for the lens close-up, `cam=film` for the canister, `w=640` for width, `spp=16` for samples, `ev=0.5` for exposure or `blend=rf.blend` to save an editable project. The latest Daybreak and Courtyard renders used `gpu=optix` on Linux with an RTX 3070. A small `gpu=metal` render has also been tested on macOS with Blender 5.3.1. CUDA is untested. An explicit GPU request enables only compatible devices on that backend and fails before scene construction if none are available. Omit `gpu` for CPU rendering.

### Inspect the finished model in four passes

These commands use the finished scene. To recreate the original progression, use the [round-by-round scripts](docs/gallery/rf/README.md). Inspect the image and revise the script between commands. The CLI renders your edits. A human or a vision-capable agent decides what to change. Rebuilding a gallery removes previously linked images and scripts that are no longer exported. Use a dedicated output directory and review its contents before sharing, especially after using `--include-source`.

```bash
python run.py scenes/rf.py stage=clay w=640 spp=8
python run.py scenes/rf.py stage=look w=768 spp=16
python run.py scenes/rf.py stage=look cam=macro w=704 spp=24
python run.py scenes/rf.py stage=final w=1920 spp=128 blend=rf.blend
python page.py scenes/rounds out --include-source
```

### Retrieve lessons before modelling

Choose one or more topics from the [field notes](references/pitfalls.md). The lookup uses the Python standard library and matches any supplied tag.

```bash
python kit/lessons.py terrain fog
python kit/lessons.py paving vegetation lettering --rounds scenes/rounds
```

Set `LESSON_TAGS = ("paving", "vegetation")` in the scene. The runner prints matching checks before the first build for each camera and when its topics change. The default tag is the scene filename without its extension. Use the same tags when searching a project's local archive.

At review time, record the attempted `approach` alongside `resolved` and `evidence` in each `recheck` entry. For a first attempt you can also add a new issue under `trials` in `observations.json`, as in this fragment.

```json
{"trials": {"Paving joints disappear": {"approach": "Check projected joint width and grout height", "resolved": true, "evidence": "Individual slabs remain legible in sun and shade at delivery size."}}}
```

Subsequent queries read the local journals. They exclude pending reviews and changed images, count successes only on accepted frames and keep unresolved examples. Reuse the same wording for the same approach. Each scene directory contributes at most one positive and one negative example per approach. Older observations without an approach remain unclassified. Deleting local archives removes their evidence. Shared field notes are curated separately. Local findings are never published automatically.

### Review a candidate

`stage=final` creates a pending candidate. A vision agent using [SKILL.md](SKILL.md) should inspect, revise and recheck it before delivery. The CLI makes no model calls or aesthetic judgments.

1. Inspect the frame and the numbered, native-resolution crops in `rounds/<scene>/review/<image stem>/`. Fill in `frame`, `regions` and the strongest remaining objection in `challenge` in the adjacent `observations.json`.
2. Then inspect `compare.jpg` if present. The left column shows the latest accepted image for that camera, falling back to the previous final or look. The right column shows the candidate. Record gains and regressions in `comparison`. For each open issue under `recheck`, supply a boolean `resolved` and visual `evidence`.
3. Run **one** of the following commands with the actual PNG path. After a revision, render again. Unresolved issues carry forward to the next candidate for that camera.

```bash
python review.py scenes/rounds/rf/04_final_hero.png --revise "Lower engraving hidden by bezel"
python review.py scenes/rounds/rf/04_final_hero.png --accept
```

Omit the flag to rebuild crops while retaining the draft. The default crops cover four overlapping quadrants. For custom regions use `REVIEW_REGIONS = {"hero": {"coping": (0.3, 0.6, 0.8, 0.9)}}` with normalized left, top, right and bottom coordinates from the top left. See [Daybreak](scenes/alpine.py) and [Courtyard](scenes/courtyard.py). The gallery shows the decision. Detailed observations stay in the local archive.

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
| `run.py`, `kit/options.py`, `kit/archive.py` | Validate options, load the scene, run checks, render and archive each round |
| `kit/props/` | Share the coffee, book and glasses between the café and rain scenes |
| `kit/geo.py`, `kit/mat.py` | Build geometry and vary color, roughness and surface relief |
| `kit/rig.py`, `kit/lint.py` | Set up lights and cameras, check dimensions, contact, visibility and materials |
| `kit/post.py`, `page.py` | Develop the EXR with bloom, vignette, grain and AgX, then publish a local gallery |
| [Field notes](references/pitfalls.md) | Failure modes and fixes from the example scenes, in Chinese |

Use a tuple in `MUST_SEE` for all views, or give each camera its own targets, such as `{"hero": ("mug", "handle"), "macro": ("mug",)}`. Unlisted cameras use the optional `"*"` fallback or skip this check. Visibility estimates account for clay overrides, render visibility and camera-ray visibility. Inspect the rendered image to confirm the result.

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
