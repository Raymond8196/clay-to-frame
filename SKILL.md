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

Own the full loop from the brief to a visually reviewed frame. Keep the blockout, refined clay, materials, detail views and revisions. Inspect the actual images. Before accepting a final render, get three independent reviews in fresh contexts and a blind choice against any earlier final. Only if separate review is unavailable, record and disclose a self-review as described in the workflow. Ask only for a decision outside the brief, needed authorization or a genuine blocker.

从需求到验收由你负责，保留搭建、灰模优化、材质、特写和返修过程。逐轮打开图片查看，候选图交给三位未参与制作的评审独立验收。有旧候选图时另做盲选。仅在无法独立验收时按工作流程记录自查原因，交付时明确说明。只在需要用户决定、额外授权或确实受阻时打断用户。
