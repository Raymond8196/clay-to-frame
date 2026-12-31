# Contributing to ClayToFrame

[简体中文](CONTRIBUTING.zh-CN.md)

For a rendering bug, include your OS, Python and bpy versions, the smallest scene that reproduces it, and the exact command. Describe what you expected to see. Remove private file paths, credentials and client assets before sharing scripts or screenshots.

## Local checks

Use CPython 3.13 and follow the [setup instructions](README.md#quick-start). Run the following command from the repository root.

```sh
python -m unittest discover -s tests -v
```

The tests render small scenes on CPU in a temporary directory. Add a regression test for a bug fix. Format changed Python files with Ruff and keep unrelated reformatting separate.

Keep the English and Chinese workflows, field notes and guides in sync. Preserve topic tags in both field-note tables. Test a change to the review process on a fresh brief with isolated contexts. Record intervention counts and visible regressions, including ties and negative results. See [Independent validation](references/workflow.en.md#independent-validation).

## Scene changes

1. Copy `scenes/template.py` and declare dimensions in metres, contact points and camera views.
2. Render the same view before and after changing the scene. Keep the lighting, exposure and sampling fixed unless they are the subject of the change.
3. Include the command, what you noticed and the reason for the edit in your pull request. Note whether you compared with a reference photograph.
4. Keep raw EXRs, caches, local round archives and Blender project files out of Git.

Only contribute work you can license under [GPL-3.0-or-later](LICENSE). Identify the source and license of third-party content. The [gallery media notice](docs/gallery/COPYRIGHT.md) applies separately. Get permission before adding any third-party artwork.
