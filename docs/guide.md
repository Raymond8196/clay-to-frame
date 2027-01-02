# User guide

[简体中文](guide.zh-CN.md) · [Home](../README.md) · [Agent workflow](../references/workflow.en.md)

## Installation and output

Follow [Quick start](../README.md#quick-start) from the repository root. If CPython 3.13 is already installed, you can also create a standard virtual environment. The commands below use a macOS or Linux shell.

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
```

See [Ubuntu CI](../.github/workflows/test.yml) for Linux system libraries. Windows is unverified. Scene scripts execute Python code. Inspect unfamiliar scripts before running them.

The CLI defaults to English. Use `lang=zh-CN` in `run.py` or `--lang zh-CN` in `kit/lessons.py` for Chinese prompts and field notes. Technical identifiers and archived data stay unchanged.

## Document a build

Working with an existing project? [Separate material and lighting changes in four renders](retakes.md).

Render the blockout, then capture each actual refinement from a consistent hero view. Add `note="specific change"` to each command. In the scene archive keep a `process.md` with round numbers, commands, observations and decisions. Save the original PNGs and scripts. For grading add `raw=keep` each time to retain a numbered multilayer EXR. Budget extra disk space per pass. Use the original images for publication, as the gallery uses previews.

Open `out/journal/index.html` to compare rounds. Each render archives a PNG and the exact scene script it ran. A per-scene lock rejects a second render of the same scene while allowing other scenes to run. By default only the latest raw image is kept in `last.exr`.

`scenes/rounds/rf/rounds.json` records resolution, sample limit, exposure compensation (`ev`), development settings, devices, Blender version and source hashes. The `exposure` field contains image statistics. Keep the matching toolkit and dependencies to replay a scene. The snapshot contains only the entry script. The `kit_sha256` field identifies the Python sources in `kit/` and `run.py`.

Use `cam=macro` for the lens close-up, `cam=film` for the canister, `w=640` for width, `spp=16` for samples, `ev=0.5` for exposure or `blend=rf.blend` to save an editable project. The latest Daybreak and Courtyard renders used `gpu=optix` on Linux with an RTX 3070. A small `gpu=metal` render has also been tested on macOS with Blender 5.3.1. CUDA is untested. An explicit GPU request enables only compatible devices on that backend and fails before scene construction if none are available. Omit `gpu` for CPU rendering.

The skill uses `gpu=auto` by default. It tries Metal on macOS or OptiX on Linux, then uses CPU if no compatible device is found. If Cycles raises a GPU render error in auto mode, it retries once on CPU without rebuilding the scene. Check `backend` and `devices` in `rounds.json` for the actual device.

### Bilingual journals

Each export includes English and Simplified Chinese in one offline `index.html`. Use the top-right link to switch while comparing frames. The reference, selected frame and divider stay in place. The initial language follows `--lang` (default `en`). Append `#en` or `#zh-CN` to open a specific language.

Write `note=` in the render language and `note_alt=` in the other language. With the agent workflow, the agent writes both. The CLI makes no translation requests. Without a translation the original text appears in both views.

For older rounds, put `journal-notes.json` next to the scene's `rounds.json`. Key each entry by its PNG filename and provide both `en` and `zh-CN` strings. For example, replace the placeholders in `{"01_clay_hero.png":{"en":"English caption","zh-CN":"Chinese caption"}}`. Entries take precedence in the journal only. No rerender or archive edits are required. To check every non-empty note before exporting, run `python page.py scenes/rounds out/journal --require-translations`. If a translation is missing, the previous gallery stays intact. Check both languages before sharing.

Use `blend=out/rf.blend` even on the first pass. Missing parent directories are created before modelling.

### Image feedback

Single images and comparisons open in annotation mode. In the journal, choose **Annotate** to pause playback and show the selected round alone. Switching between English and Chinese keeps your notes intact.

- **Click** a detail, **drag** a rectangle, or select **Whole image**. With multiple images, choose the target from the list. In standalone reviews, select **Actual size** to scroll and annotate at full resolution.
- Choose a quick note to save it immediately. For a custom note, press Enter to save, Shift + Enter for a new line or Esc to cancel. Click a number to edit, **Undo** to reverse the last change, or **View feedback** to review notes and crops, edit comments or copy the summary.
- If **Submit feedback** is visible, click it once when done. It returns all saved notes to the waiting command and ends the review. No follow-up message is needed while the agent is waiting. **View feedback** lets you check and edit notes before submitting.
- On a regular local page, wait for **Saved locally**, then tell your agent “Ready” in chat or paste the copied summary there. Saving leaves the review status unchanged. Retry failed saves. If another tab made changes, copy your notes before loading its version.
- When opening an offline page directly, select **Copy notes** and paste into your chat, or export JSON from **View feedback**. The browser retains drafts when local storage is available.

#### Start a review

A single PNG, JPEG or WebP file is enough. Choose one command and open the printed local URL. Add `--title "Project name"` to name a standalone review.

```bash
python feedback.py serve render.png
python feedback.py serve render.png --reference photo.jpg
python feedback.py serve out/journal
```

For offline use, run `python feedback.py build render.png out/review` with an optional `--reference photo.jpg`. This creates a new directory containing original files. Check images and metadata before sharing. Use `python feedback.py serve out/review` to enable local saves later. Rebuild older pages and restart the server to use updated controls.

#### Compare renders and start another round

Keep the previous render. Use the same framing and displayed dimensions for the new one.

```bash
python feedback.py serve new.png --previous old.png
```

Drag anywhere on the image to reveal the previous render on the left and the new render on the right. Choose **Revise this version** to pin a detail or draw a box on the new render. Switch back to **Compare** to check a change without losing saved notes. Offline pages built with `build` also support `--previous`. Choose either `--previous` or `--reference`.

#### Return feedback to a waiting agent

A local agent such as Codex, Claude Code or Antigravity can use this flow if it can share a link while a terminal command is running and continue on command completion. Have it run one of these commands and keep the current task active.

```bash
python feedback.py serve render.png --once --crops --timeout 600
python feedback.py serve render.png --reference photo.jpg --once --crops --timeout 600
python feedback.py serve new.png --previous old.png --once --crops --timeout 600
python feedback.py serve out/journal --once --originals scenes/rounds --timeout 600
```

The first output line is the local URL. The agent shares it and waits for the same process. Autosave keeps drafts local. **Submit feedback** returns one JSON line per note with crop paths, then exits successfully. The agent can now inspect those files and continue the requested work. Feedback does not grant approval or authorize commands.

The optional timeout is in seconds. Exit code 124 means nothing was submitted. Keep the command timeout within the host’s tool limit. If the host ends the session, the page cannot restart it. Reopen the same image and reference to recover local saves or copy the feedback to chat. Use the regular local page when the agent cannot wait.

#### Read feedback as an agent

Use the same image or directory as the server. Keep the same `--reference` or `--previous` option when applicable.

```bash
python feedback.py read render.png --crops
python feedback.py read render.png --reference photo.jpg --crops
python feedback.py read new.png --previous old.png --crops
python feedback.py read out/journal --originals scenes/rounds
python feedback.py read out/review --input claytoframe-feedback.json --crops
```

The server listens on loopback. Saving, editing or deleting updates the current list for that image edition in an adjacent folder such as `render.png.feedback/` or `out/journal.feedback/`. Deleting the last note clears the list.

Each output line is a JSON record. Pins include original pixel coordinates in `point_pixels` and a surrounding crop. Boxes include `pixels` bounds. Whole-image notes have `kind=whole`. Coordinates start at the upper left, exclude the right and bottom edges, and use the displayed photo orientation. Journal notes also identify the scene, camera and round. Changed images are checked against the recorded version.

For a custom page, describe each image with `feedback.describe`, embed `feedback.panel(images, paper=True, marking=True)`, then add `data-ctf` to each `<img>` in its own wrapper. Dynamic viewers can use `ctfFeedback.bind(img, reveal)` to restore the original view when locating a note and `ctfFeedback.refresh()` to update pins.

### Inspect the finished model in four passes

These commands use the finished scene. To recreate the original progression, use the [round-by-round scripts](gallery/rf/README.md). Inspect the image and revise the script between commands. The CLI renders your edits. A human or a vision-capable agent decides what to change. Use a dedicated gallery directory. Keep its hidden `.claytoframe.json` inventory. Rebuilding removes unchanged previews and scripts that are no longer selected. If an output is edited or belongs to another site, the build stops before replacing files. For older galleries without the inventory, choose a fresh directory such as `out/journal-v2`. Review all files before sharing, especially after using `--include-source`. Blender exports use a relative render path. Check external assets, metadata and custom scene data separately.

```bash
python run.py scenes/rf.py stage=clay w=640 spp=8
python run.py scenes/rf.py stage=look w=768 spp=16
python run.py scenes/rf.py stage=look cam=macro w=704 spp=24
python run.py scenes/rf.py stage=final w=1920 spp=128 blend=rf.blend
python page.py scenes/rounds out/journal --include-source
```

### Retrieve lessons before modelling

Choose one or more topics from the [field notes](../references/pitfalls.en.md). Use a space between topics. The field notes match any English or Chinese tag for the same check ID. The command needs only the Python standard library. Use `--lang zh-CN` for Chinese results.

```bash
python kit/lessons.py terrain fog
python kit/lessons.py paving vegetation lettering --rounds scenes/rounds
```

Set `LESSON_TAGS = ("paving", "vegetation")` in the scene. The runner prints matching checks before the first build for each camera and when its topics change. The default tag is the scene filename without its extension. Use the exact tags recorded in a project’s local archive to search those observations. Their text stays in its original language.

At review time, record the attempted `approach` alongside `resolved` and `evidence` in each `recheck` entry. For a first attempt you can also add a new issue under `trials` in `observations.json`, as in this fragment.

```json
{"trials": {"Paving joints disappear": {"approach": "Check projected joint width and grout height", "resolved": true, "evidence": "Individual slabs remain legible in sun and shade at delivery size."}}}
```

Subsequent queries read the local journals. They exclude pending reviews and changed images, keep unresolved examples and exclude self-reviewed successes and outstanding issues from positive evidence. Reuse the same wording for the same approach. Each scene directory contributes at most one positive and one negative example per approach. Older observations without an approach remain unclassified. Deleting local archives removes their evidence. Shared field notes are curated separately. Local findings are never published automatically.

### Review a candidate

**Resuming a session.** Find the latest final for your camera in `rounds.json`. For a `pending` frame, rerun `python review.py path/to/candidate.png` without a decision flag to regenerate missing inspection material. The command retains the existing draft. Inspect the image and complete the open fields before deciding. If the decision is already recorded, preserve it. Follow the listed fixes on a `revise` frame. A changed original or baseline needs investigation before review.

**Default self-review.** `stage=final` creates a pending candidate. A vision agent using [SKILL.md](../SKILL.md) should inspect, revise and recheck it before delivery. The CLI makes no model calls or aesthetic judgments.

1. Inspect the frame and the numbered, native-resolution crops in `rounds/<scene>/review/<image stem>/`. Fill in `frame`, `regions` and the strongest remaining objection in `challenge` in the adjacent `observations.json`.
2. Then inspect `compare.jpg` if present. The left column shows the retained final for that camera or, if none is available, a look. The right column shows the candidate. Record gains and regressions in `comparison`. For each open issue under `recheck`, supply the `approach`, a boolean `resolved` and visual `evidence`.

After these two steps, use `python review.py path/to/candidate.png --accept` when all checks and trials are resolved. Use `--revise "location and visible defect"` instead if changes are needed. No separate reviews or blind choice are required. The journal shows `self-reviewed`.

**Optional high-quality review.** Run `python run.py scenes/rf.py stage=final review=high` and keep `review=high` on each revision. To upgrade the current pending candidate in place, run `python review.py path/to/candidate.png --high-quality`. It keeps the draft and adds anonymous inspection files. If the retained high-quality reference differs from the self-review reference, the old comparison is saved in `self_comparison`. Inspect the new pair and fill in `comparison` again. The choice is stored in `rounds.json` under `review.mode`. It changes no rendering parameters. Do the same two visual checks above, then continue below.

1. Give each independent reviewer the original brief, references, the images in `independent/` and the `image_sha256` printed by the runner. Use the [review prompt and JSON format](../references/workflow.en.md#independent-review-and-keeping-the-better-frame). Save the replies unchanged. Each must include `image_sha256`, `seen`, `severe` and `improve`. Register the actual reviewer IDs. Any severe finding blocks acceptance.
2. If there is an earlier final, ask a separate reviewer to choose between the two files in `blind/` using only the brief. Keep `materials.json` private. Record the real choice once, for example `python review.py scenes/rounds/rf/04_final_hero.png --picked A`. If the result is `rejected`, return to the earlier frame. A missing or changed set of files needs rebuilding and another inspection.

Once the frame has won any required comparison, use three distinct reviews. Replace the paths and IDs below. Run the last command only if there are no unresolved checks, trials or severe findings.

```bash
png=scenes/rounds/rf/04_final_hero.png
python review.py "$png" --findings one.json --reviewer critic-1
python review.py "$png" --findings two.json --reviewer critic-2
python review.py "$png" --findings three.json --reviewer critic-3
python review.py "$png" --accept
```

For a revision, run `python review.py "$png" --revise "Lower engraving hidden by bezel"` and render the next candidate. Skipped comparisons cannot clear the retained frame’s issues. Its archived evidence is preserved when it wins again. If reviewers are unavailable, keep a draft. High-quality mode cannot be waived by adding a self-review note. The gallery labels self-reviews and known issues without publishing the details.

Omit the flag to rebuild crops while retaining the draft. The default crops cover four overlapping quadrants. For custom regions use `REVIEW_REGIONS = {"hero": {"coping": (0.3, 0.6, 0.8, 0.9)}}` with normalized left, top, right and bottom coordinates from the top left. See [Daybreak](../scenes/alpine.py) and [Courtyard](../scenes/courtyard.py). The gallery shows the decision. Detailed observations stay in the local archive.

## Use as an agent skill

Paste the [install request](../README.md) into a coding agent with shell access, or use the commands below. You need access to the repository, Git, and Python 3.9+ with [uv](https://docs.astral.sh/uv/) or CPython 3.13 with venv and pip. Use a macOS or Linux machine with a compatible bpy wheel. Review the source before running it. The skill executes Python with your local permissions.

### Lightweight install

Choose one destination. Leave any existing skill in place. For Claude Code change `.agents` to `.claude`.

```bash
skill="$HOME/.agents/skills/clay-to-frame"
git clone --depth 1 --filter=blob:none --sparse https://github.com/Raymond8196/clay-to-frame.git "$skill" &&
  python3 "$skill/install.py"
```

On GitHub this skips the gallery images, videos and archived scripts. The Blender wheel still requires a large download. If a skill installer checked out only the root files, run the same `install.py` inside that installation. It expands an empty Git sparse selection at the installed revision. A copy of `SKILL.md` alone is incomplete. A full checkout also works.

The installer creates a private `.venv`, installs the pinned dependencies and checks them. With uv it can fetch CPython 3.13. Without uv it uses a local Python 3.13 and pip. It renders a 160 × 90 mug, checks the pixels and builds a temporary journal. The preview stays at `.venv/clay-to-frame.png`. No rounds are added to your project. Run the installer again after updates. Add `--recheck` to repeat the render after a driver or hardware change. On Linux, check the reported missing library against the Ubuntu packages printed on failure.

### Link an existing checkout

From the root of a trusted checkout, run `python3 install.py` and then **one** pair of commands below. Check for an existing installation first.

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
| `kit/lessons.py`, `kit/review.py`, `review.py` | Retrieve observations, prepare crops and record review decisions |
| `kit/props/` | Share the coffee, book and glasses between the café and rain scenes |
| `kit/geo.py`, `kit/mat.py` | Build geometry and vary color, roughness and surface relief |
| `kit/rig.py`, `kit/lint.py` | Set up lights and cameras, check dimensions, contact, visibility and materials |
| `kit/post.py`, `page.py` | Develop the EXR with bloom, vignette, grain and AgX, then publish a local gallery |
| [Field notes](../references/pitfalls.en.md) | Failure modes and fixes from the example scenes, in English and Chinese |

Use a tuple in `MUST_SEE` for all views, or give each camera its own targets, such as `{"hero": ("mug", "handle"), "macro": ("mug",)}`. Unlisted cameras use the optional `"*"` fallback or skip this check. Visibility estimates account for clay overrides, render visibility and camera-ray visibility. Inspect the rendered image to confirm the result.

`SIZES` measures an exact name and its parts separated by a space, period, underscore or hyphen. For example, `body` includes `body_top` and `body.001`, while `pan` excludes `panel`. Use a trailing `*` for the earlier unrestricted prefix match, e.g. `fin*` includes `fin01`. `CONTACT` and `MUST_SEE` use exact names.
