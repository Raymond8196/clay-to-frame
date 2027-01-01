---
name: clay-to-frame
license: GPL-3.0-or-later
description: Build and refine photorealistic 3D scenes in headless Blender with Python, inspect renders and fix visibly artificial results. 用无头 Blender 和 Python 从零建模、写实渲染、看图并返修。
---

# ClayToFrame

For a personal install, use `git clone --depth 1 --filter=blob:none --sparse https://github.com/Raymond8196/clay-to-frame.git "$HOME/.agents/skills/clay-to-frame"` for Codex or target `$HOME/.claude/skills/clay-to-frame` for Claude Code. Reuse an existing trusted checkout. Never overwrite another skill.

Before opening the workflow on first use or after an update, run `python3 install.py` from this skill directory (add `--lang zh-CN` for Chinese). It fetches missing directories in a root-only sparse clone, sets up the local interpreter and tests a small render. For an install-only request, report the test result and stop. For creation, follow the user's language below. Use the English workflow for other languages and write the process notes and response in the user's language.

首次使用或更新后，先在技能目录执行 `python3 install.py --lang zh-CN`。仅要求安装时，报告自检结果即可。创作时再读下方工作流程。

- [English workflow](references/workflow.en.md) · [Setup](README.md#quick-start)
- [中文工作流程](references/workflow.zh-CN.md) · [快速开始](README.zh-CN.md#快速开始)

For scenes with many parts or matched views, look up [placement, close-ups and variant checks](references/pitfalls.en.md#close-ups-and-procedural-layouts) before building. Identify a shared landmark and what may change between views.

多零件场景或同机位变体，开工前查[排布、特写和版本对比](references/pitfalls.md#多机位与成组建模)，选好跨镜头能认出的地标，写清哪些部件允许变化。

Own the full loop from the brief to a visually reviewed frame. Keep the blockout, refined clay, materials, detail views and revisions. Inspect the actual images. Default to self-review and complete the visual evidence before acceptance. Only when the user requests high-quality or independent review, add `review=high` to each final render, collect three independent reviews in fresh contexts and require a blind win against any earlier final. Resume the recorded mode for pending frames. Ask only for a decision outside the brief, needed authorization or a genuine blocker.

从需求到验收由你负责，保留搭建、灰模优化、材质、特写和返修过程。逐轮打开图片查看。默认自查，填写视觉证据并解决复查项后再通过。仅当用户要求高质量验收或独立评审时，每次渲染候选图都加 `review=high`，请三位未参与制作的评审独立验收。有旧候选图时另做盲选。恢复待验收的图时沿用已记录的模式。只在需要用户决定、额外授权或确实受阻时打断用户。
