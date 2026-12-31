# Contributing to ClayToFrame

[简体中文](CONTRIBUTING.zh-CN.md)

## Visual feedback and reshoot challenges

[Send a visual case](https://github.com/Raymond8196/clay-to-frame/issues/new?template=visual_case.md) without writing code. Include the brief, what to change and what should stay the same. Cropped, sanitized screenshots are optional. Keep private projects local. Reporting an issue does not opt you into publicity.

## Bugs

For a rendering bug, include your OS, Python and bpy versions, the smallest scene that reproduces it, and the exact command. Describe what you expected to see. Remove private file paths, credentials and client assets before sharing scripts or screenshots.

## Local checks

Use CPython 3.13 and follow the [setup instructions](README.md#quick-start). Run the following command from the repository root.

```sh
python -m unittest discover -s tests -v
```

The tests render small scenes on CPU in a temporary directory. Add a regression test for a bug fix. Format changed Python files with Ruff and keep unrelated reformatting separate.

Keep the English and Chinese workflows, field notes and guides in sync. Give a new field note the same unused ID in both tables. Use English topics in the English edition and Chinese topics in the Chinese edition. The lookup matches either set of tags by ID. Keep IDs stable when moving rows. Test a change to the review process on a fresh brief with isolated contexts. Record intervention counts and visible regressions, including ties and negative results. See [Independent validation](references/workflow.en.md#independent-validation).

## Scene changes

1. Copy `scenes/template.py` and declare dimensions in metres, contact points and camera views.
2. Render the same view before and after changing the scene. Keep the lighting, exposure and sampling fixed unless they are the subject of the change.
3. Include the command, what you noticed and the reason for the edit in your pull request. Note whether you compared with a reference photograph.
4. Keep raw EXRs, caches, local round archives and Blender project files out of Git.

Only contribute work you can license under [GPL-3.0-or-later](LICENSE). Identify the source and license of third-party content. The [gallery media notice](docs/gallery/COPYRIGHT.md) applies separately. Get permission before adding any third-party artwork.

## Check the first run and prepare a demo

- Preview [the site](docs/index.html) locally. Its static root is `docs/`. Test it at the project subpath `/clay-to-frame/` before publishing. Keep the preview local until the owner approves publication.
- Ask a first-time tester to start from the README in their own language. Let them locate a render, change the camera and find the editable project. If using an agent, let them supply their own brief and a follow-up edit. Record the first obstacle, any setup help, art direction, whether they could use the first delivery and whether the edit preserved unrelated details. Report automated checks separately.
- Run `python tools/press.py out/ClayToFrame-press.zip` to package the [approved media](docs/gallery/PRESS.md) with attribution and rights notices. Choose a new filename for each export. Keep local logs, projects and raw renders separate.
