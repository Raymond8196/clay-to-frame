# ClayToFrame

[English](README.md) · 简体中文 · **实验版**

**让 AI 用 Blender 搭景。** 想换个角度？打开同一份工程，接着拍。模型、Python 脚本和每轮过程稿都可以留下来。

**安装** · 在 macOS 或 Linux 上，把这句话发给 Codex 或 Claude Code。

`把 https://github.com/Raymond8196/clay-to-frame 轻量安装为我的个人技能，并运行自检。`

**创作** · 在自己的项目里开一个新会话。

`$clay-to-frame 做一只放在雨天窗边的蓝釉陶杯，把 Blender 工程和每轮过程稿保存在当前项目里。`

Claude Code 用 `/clay-to-frame`。[环境要求与手动安装](docs/guide.zh-CN.md#作为-ai-技能使用)

[看 15 秒短片](docs/gallery/short.zh-CN.mp4) · [本地试跑](#在本机跑示例) · [一句话创作](#从一句话开始) · [近看四个世界](#近看四个世界) · [作品集](docs/gallery/README.zh-CN.md)

[![同一份 RF-35 工程的主视角、俯拍、镜头特写和胶卷特写](docs/gallery/rf/shots.jpg)](docs/gallery/rf/README.zh-CN.md#four-shots)

**一份工程，四个机位。** 重新打开 `rf.blend`，只调相机，其余 629 个物体的位置、旋转和缩放都没变。[自己拍这四张](docs/gallery/rf/README.zh-CN.md#four-shots) · [看 44 秒制作过程](docs/gallery/demo.zh-CN.mp4)

## 近看四个世界

这次把 RF-35 缩小，放到了代码城的屋顶。点开任意一张图，能看到特写、返修前后和可复拍的 Python 脚本。

| | |
|---|---|
| [![芯片上的城市，楼顶有一台微型旁轴相机](docs/gallery/worlds/city/hero.jpg)](docs/gallery/worlds/README.zh-CN.md#city)<br>**[代码城](docs/gallery/worlds/README.zh-CN.md#city)**<br>在 rf.py 楼顶找上一部短片里的相机 | [![烟花下的显像管电脑与红色软盘](docs/gallery/worlds/memory/hero.jpg)](docs/gallery/worlds/README.zh-CN.md#memory)<br>**[1999 年的最后一分钟](docs/gallery/worlds/README.zh-CN.md#memory)**<br>23:59，安装卡在 99%。软盘里存着什么？ |
| [![机械鲸背着亮灯的钟楼和邮局穿过云海](docs/gallery/worlds/whale/hero.jpg)](docs/gallery/worlds/README.zh-CN.md#whale)<br>**[灯城夜邮](docs/gallery/worlds/README.zh-CN.md#whale)**<br>凌晨两点二十分，谁在鲸背上守夜？ | [![陈列台上的邮轮敞开三层船舱](docs/gallery/worlds/liner/hero.jpg)](docs/gallery/worlds/README.zh-CN.md#liner)<br>**[泰坦尼克号剖面](docs/gallery/worlds/README.zh-CN.md#liner)**<br>移开右舷，从大钟看到锅炉房 |

[看 25 秒短片](docs/gallery/worlds/four-worlds.zh-CN.mp4) · [四组返修对照与复拍命令](docs/gallery/worlds/README.zh-CN.md) · [本地互动展厅](docs/gallery/worlds/index.zh-CN.html)

## 胶卷上的 1 去哪了？

[![第 06 轮缺了一笔，第 07 轮恢复完整的 135-36](docs/gallery/rf/film-fix.jpg)](docs/gallery/rf/film-fix.jpg)

长笔画穿进了弧形片筒。先细分字形网格，再贴到筒面上，数字 1 就完整了。对照[第 06 轮源码](docs/gallery/rf/source/06_look_film.py)和[第 07 轮源码](docs/gallery/rf/source/07_look_film.py)。

[RF-35 的 14 轮记录](docs/gallery/rf/README.zh-CN.md)只统计成功渲染。重建参考了早期成图，作者此前看过旧脚本。上面的四个机位是后来补拍的。

## 只改挂钟时间，保留整条街

[![同一间钟表店，挂钟从 10:10 调到 4:40，下面是表盘放大对照](docs/gallery/clock/change.jpg)](docs/gallery/clock/README.zh-CN.md)

新会话只转动了挂钟两面的指针，自行车、橱窗陈设、灯光和机位都留在原处。[对比原尺寸画面和验证记录](docs/gallery/clock/README.zh-CN.md) · [出一道改拍题](https://github.com/Raymond8196/clay-to-frame/issues/new?template=visual_case.md)

## 精选场景

[破晓](docs/gallery/alpine.jpg)（[27 轮](docs/gallery/studies/README.zh-CN.md#alpine)） · [花影庭院](docs/gallery/courtyard.jpg)（[21 轮](docs/gallery/studies/README.zh-CN.md#courtyard)） · [琥珀](docs/gallery/amber.jpg)（[源码](scenes/amber.py)） · [雨天窗边](docs/gallery/rain.jpg) · [焦点移到玻璃](docs/gallery/rain_drops.jpg) · [海上烟花](docs/gallery/fireworks.jpg)

[完整作品集与源码](docs/gallery/README.zh-CN.md) · [宣传包](docs/gallery/PRESS.zh-CN.md) · 下载仓库后可在本地打开[交互作品集](docs/index.zh-CN.html)。

## 快速开始

**只运行可信的 Python 场景脚本。** 虚拟环境隔离依赖，脚本仍能读写本机文件。请使用独立项目目录，确认助手能读取哪些文件、可能向服务商发送哪些图片和代码。

### 从一句话开始

让能编辑文件、执行命令和看图的 AI 助手打开仓库，按 [SKILL.md](SKILL.md) 工作。下面是一次真实测试的中文译文。

> 请拍一张写实产品照，清晨柔和的窗光照在浅橡木桌上，桌上有一把带弧形壶柄的红陶茶壶、一只盛着茶的配套茶杯和一块折好的蓝色亚麻餐巾。

[![红陶茶具成图和灰模过程](docs/gallery/tea/img/08.jpg)](docs/gallery/tea/README.zh-CN.md)

[查看英文原句、两版灰模和全部 8 轮记录](docs/gallery/tea/README.zh-CN.md)。测试中没有追加美术反馈，第 7 轮后由新会话接续验收。每次用时和结果会有差异。

Python 工具在本机运行，单独使用不会调用 AI。也可[安装为个人技能](docs/guide.zh-CN.md#作为-ai-技能使用)。

### 在本机跑示例

示例无需 AI 账号、外部模型或贴图。请在装有 Git 和 uv 的 macOS 或 Linux 终端运行。已有仓库时跳过前两行。需要兼容 CPython 3.13 和 bpy 5.3.1 的平台。

```bash
git clone https://github.com/Raymond8196/clay-to-frame.git
cd clay-to-frame
uv venv --python 3.13 .venv
uv pip install -r requirements.txt
uv pip check
source .venv/bin/activate
python run.py scenes/rf.py stage=look w=640 spp=8 lang=zh-CN
python page.py scenes/rounds out/journal --lang zh-CN
```

打开 `out/journal/index.html`。首张图是 `scenes/rounds/rf/01_look_hero.png`。接着换机位拍胶卷特写，并保存可编辑工程。

```bash
python run.py scenes/rf.py stage=look cam=film w=640 spp=8 blend=out/rf.blend lang=zh-CN
python page.py scenes/rounds out/journal --lang zh-CN
```

刷新过程页即可看到两个机位。点击右上角切换中英文，保留当前轮次和对比位置。每轮都可以附上[双语说明](docs/guide.zh-CN.md#双语过程页)。已有旧图库时请换新目录。逐轮保留 EXR 可加 `raw=keep`。默认使用 CPU，已测试 Linux CPU 和 Apple Silicon 的 CPU、Metal。Windows、CUDA 尚未验证。

候选图默认由制作者看图自查。在 `stage=final` 后加 `review=high` 可开启[三人独立验收和盲选](docs/guide.zh-CN.md#候选图如何验收)。该选项只改变验收流程，渲染参数和采样数保持不变。

单张图片也能[点选、框选或评价整图](docs/guide.zh-CN.md#框选反馈)。用 `python feedback.py serve render.png --lang zh-CN` 打开。希望 Agent 接着改图时，让它运行 `python feedback.py serve render.png --lang zh-CN --once --crops --timeout 600` 并等待。点 **提交反馈** 就能把意见和局部图交回当前任务。

改拍已有场景时，用[四张图对照材质和光照](docs/retakes.zh-CN.md)，看同一处材质修改在两套光照下的效果。

[完整指南与 pip 安装](docs/guide.zh-CN.md) · [中文工作流程](references/workflow.zh-CN.md) · [经验清单](references/pitfalls.md) · [场景模板](scenes/template.py)

## 能力边界

[人头实验](docs/gallery/head.jpg)的五官结构失真。写实人脸建议使用扫描或人体底模。写实动物尚未测试。样例通过看图验收，没有逐一对照实拍照片。

## 运行测试

在已激活的环境中运行 `python -m unittest discover -s tests -v`。集成测试会在临时目录里用 CPU 渲染小图。

## 贡献

无需写代码也能参与。[提交视觉问题或出一道改拍题](https://github.com/Raymond8196/clay-to-frame/issues/new?template=visual_case.md)，写清要改哪里、要保留什么。代码贡献请先阅读[贡献指南](CONTRIBUTING.zh-CN.md)。

## 许可证与图片版权

© 2026 Raymond8196。

- **代码、场景脚本、技能与原创文档**采用 [GNU GPL 第 3 版或任何后续版本](LICENSE)（`GPL-3.0-or-later`），由使用者选择版本。本项目不提供任何担保。
- **[展示图片和视频](docs/gallery/COPYRIGHT.md)** 由 Raymond8196 保留所有权利，包括本页引用的图片。上述 GPL 授权不涵盖这些图片。介绍本项目时，可按[宣传素材说明](docs/gallery/PRESS.zh-CN.md)署名转载其中列出的文件。
- **自行渲染的作品**由你按所用素材的授权条件使用。ClayToFrame 不对你的渲染成果主张额外权利。
