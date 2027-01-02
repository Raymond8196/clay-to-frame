# Retaking an existing scene

[简体中文](retakes.zh-CN.md) · [Guide](guide.md) · [Four-pass check](../tools/check_passes.py)

**What should the viewer notice at delivery size? Which detail should hold up close?** Pick one wide shot and one close-up. Start with one component and one new lighting setup. Expand the scope once you can explain the difference.

## First pass

1. Record the upstream URL, revision, license, build commands and asset credits. Keep a read-only source and work in a separate directory. Render one native view, then match it in your pipeline. Check silhouettes, shadow direction and brightness for import errors.
2. Lock the camera matrix, focal length, sensor, shift, focus, framing, samples, seed, view transform and exposure. Reshoot the group if a control changes. Pick a few landmarks such as a tile end, a railing corner and the edge of a tree crown.
3. List the objects, material slots and shared meshes that may change. Match the rest by stable IDs or multisets of signatures for transforms, geometry and visibility. Preserve the tile profiles and gilding when changing glaze. Allow new foliage geometry while checking tree placement and rotation separately.
4. Start each pass from the same file. Apply exposure once across the source scene and `kit.post`. Reopen the saved project in a fresh process and check its camera, textures, output format and exposure against the delivered render. Document separate development steps for bloom, vignette or grain.

**Current scope** · `run.py` starts empty. The `blend=` argument sets the output. The temple study used a local adapter to open a trusted packed scene with `load_ui=False, use_scripts=False`. Hash the adapter and input separately. The `kit_sha256` field does not cover custom runners. The checks below work with finished images alone.

## Five questions for four renders

| Left → right | Question |
| --- | --- |
| A original → M material only | Did the surface change where intended in the original light? |
| A → L lighting only | What changes in the shading with the original materials? |
| L → B both | What does the material add under the new light? |
| M → B | What does the lighting add with the new materials? |
| A → B | At delivery size, is the combined change worth keeping? |

Place four matching RGB PNGs without alpha and this `frames.json` in `out/study/`. Paths resolve relative to the manifest. Add another key with the same four entries for each additional view.

```json
{"wide": {"A": "A.png", "M": "M.png", "L": "L.png", "B": "B.png"}}
```

Run from the repository root. The last command copies both originals into a fresh directory for an offline slider and region feedback.

```sh
python kit/lessons.py comparison glaze
python tools/check_passes.py out/study/frames.json
python feedback.py build out/study/B.png out/review-material --previous out/study/L.png
```

Add `--check-rounds` to the second command when referencing archived files directly. Each image must have one matching entry in the adjacent `rounds.json`. This checks dimensions, sample limit, exposure, development settings, backend, Blender version and toolkit digest within each view. Check camera, seed, lighting and geometry in the scene separately. A matching record cannot verify the image contents.

`mean_abs_rgb8` averages absolute differences across all matching pixels and RGB channels on a 0–255 scale. Only the upper eight bits of 16-bit RGB PNGs are used. Match the color spaces first. This measures the extent of change. It cannot score quality. A small highlight can disappear in a full-frame average, and the individual differences need not add up to the combined result.

## Hall of Prayer study

The hall came from the [public daylight scripts](https://github.com/kelaocai/tiantan/tree/48ca82cf1e3ab9810928ce2ea538c27880899c99/tools/daylight). These local self-checks used four renders per camera at +0.616 EV with AgX Medium High Contrast. The morning setup changes sky, sun and fill together.

| View | L → B, fixed morning light | M → B, fixed new glaze | Inspect |
| --- | ---: | ---: | --- |
| South steps | 0.242 | 47.838 | Skyline, terrace shadows, space under eaves |
| Long lens | 0.693 | 44.145 | Highlights across three roofs |
| Tile detail | 11.418 | 23.848 | Bright overlaps and dark channels |

Judge lighting in the wide view and inspect glaze up close. Framing, resolution and sample count differ between views. Use the values to direct attention. In the next round, S added stone finishes to B and C added foliage to S. Review B → S and S → C separately, then use A → C for the cumulative result. The sequential edits cannot stand in for four independent passes.

The checks covered 3,410 stone objects, 445 trees and 12,094 other mesh objects. The study demonstrated incremental retakes of one large scene. Stone colors and tree species lack on-site calibration. Transfer to unrelated projects and first-time user effort remain open questions.

## Development priorities

| Order | Friction observed | Acceptance check |
| --- | --- | --- |
| 1. Open existing projects | Both rounds needed custom runners. Appending the scene also brought in extra objects. | Reshoot a second project without copying the runner. Prevent input overwrites, log its digest and verify exposure after reopening. |
| 2. Bring all four passes into review | Each pair needs a manual manifest or a separate review. | Generate the manifest once. Preserve zoom and annotations as pairs change. Identify mismatched sampling, exposure or camera fields. |
| 3. Separate reproduction from asset distribution | Third-party scenes, images and code have different terms. | Reproduce the smallest change in a clean directory. List licenses and affected renders. Exclude local paths, unauthorized images and project files. |

Next, try a project with mature lighting and a surface filling more of the frame. Track time to a comparable render, manual script edits, the first point of friction and unintended changes. See if a maintainer can reproduce the result with native tools. Two examples are the [sky fix](https://github.com/kelaocai/tiantan/pull/46) and [gallery comparison](https://github.com/kelaocai/tiantan/pull/47).
