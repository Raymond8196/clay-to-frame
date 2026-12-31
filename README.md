# ClayToFrame

中文 · [English](README.en.md)

**从灰模到成片，用 Python 和 Blender 从零搭建写实场景。**

ClayToFrame 用无头 Blender（`bpy`）生成几何和材质，不依赖现成模型或外部贴图。每轮渲染后，打开图片找出最不自然的细节，修改脚本，再用同一机位对比。

它既是一套可以直接跑的 Python 工具，也是一份给 AI 助手用的技能 [`clay-to-frame`](SKILL.md)。

| 一次写完，不看图 | 按本流程看图修改 |
|---|---|
| ![对照组](docs/gallery/castle_before.jpg) | ![城堡](docs/gallery/castle.jpg) |

## 快速开始

```bash
git clone https://github.com/Raymond8196/clay-to-frame.git
cd clay-to-frame
python3.13 -m venv .venv && source .venv/bin/activate
python -m pip install -r requirements.txt

python run.py scenes/template.py stage=clay w=320 spp=4          # 快速灰模预览
python run.py scenes/template.py stage=look note="第一次上材质"   # 上材质
python run.py scenes/template.py stage=final                     # 成品
python page.py scenes/rounds out                                 # 生成过程稿网页
```

打开 `out/index.html` 查看过程稿。每轮的 PNG、脚本副本和 `rounds.json` 保存在 `scenes/rounds/template/`。同一场景请按顺序渲染，各轮共用 `last.exr`，它只保留最近一次的原始图像。

测试环境是 Linux、Python 3.13、bpy 5.3.1、纯 CPU。每个 bpy 版本只支持特定的 Python 版本，装不上时先核对这一点。
有显卡可以加 `gpu=metal`、`gpu=optix` 或 `gpu=cuda`，这个选项还没有实测过。

常用参数：`cam=机位名`、`w=宽度`、`spp=采样数`、`ev=曝光`、`blend=文件名.blend`（另存工程，可在 Blender 里打开）。

## 作为 AI 技能使用

先完成上面的克隆和依赖安装。在仓库根目录执行对应命令，将整个仓库链接到个人技能目录。已有同名技能时先检查原链接。

```bash
# Codex
mkdir -p "$HOME/.agents/skills"
ln -s "$PWD" "$HOME/.agents/skills/clay-to-frame"

# Claude Code
mkdir -p "$HOME/.claude/skills"
ln -s "$PWD" "$HOME/.claude/skills/clay-to-frame"
```

在目标项目里开启新会话。Codex 用 `$clay-to-frame`，Claude Code 用 `/clay-to-frame`。例如：

> $clay-to-frame 用纯程序化材质做一只蓝釉陶杯。先渲染灰模，再从同一机位看釉面。把场景脚本和每轮图片保存在当前项目里。

只运行 Python 脚本无需安装技能。安装路径见 [Codex 文档](https://developers.openai.com/codex/skills/) 和 [Claude Code 文档](https://code.claude.com/docs/en/skills)。

## 运行测试

在已激活的虚拟环境中运行 `python -m unittest discover -s tests -v`。测试会在临时目录里用 CPU 渲染陶杯与竖幅场景，检查存档编号、镜头可见性和过程稿网页。

## 工作原理

```
场景脚本 ──> 搭建 ──> 自动检查 ──> 渲染 ──> 显影 ──> 存档
   ^                                                │
   └──── 只改最假的 1 到 4 处 <──── 看图找问题 <─────┘
```

代码负责让每一圈跑得快、不丢记录，并拦住低级错误。判断真假靠看图，这一步由使用者或能看图的 AI 完成。

| 文件 | 作用 |
|---|---|
| `run.py` | 总入口：载入场景、检查、渲染、存档 |
| `kit/geo.py` | 形体：车削、挤出、圆角盒、扫掠、海量散布、噪声 |
| `kit/mat.py` | 材质：颜色、粗糙度、凹凸都带变化 |
| `kit/rig.py` | 相机、灯光、环境 |
| `kit/lint.py` | 渲染前检查：悬空、尺寸不对、硬边、材质太平、部件被挡住 |
| `kit/post.py` | 显影：辉光、暗角、颗粒、AgX |
| `page.py` | 把每轮存档汇总成网页 |
| `references/` | 踩过的坑，以及各类物体能不能从零做 |
| `scenes/` | 场景脚本，新场景从 `template.py` 复制 |
| `examples/castle/` | 框架成形之前写的城堡，独立运行 |

## 样例

| | |
|---|---|
| ![相机](docs/gallery/camera.jpg) `scenes/camera.py` | ![柠檬](docs/gallery/lemons.jpg) `scenes/lemons.py` |
| ![蘑菇](docs/gallery/mushrooms.jpg) `scenes/mushrooms.py` | ![咖啡厅](docs/gallery/cafe.jpg) `scenes/cafe.py` |
| ![雨天窗边](docs/gallery/rain.jpg) `scenes/rain.py` | ![水珠](docs/gallery/rain_drops.jpg) `scenes/rain.py cam=drops` |
| ![陶杯](docs/gallery/mug.jpg) `scenes/template.py` | ![人头](docs/gallery/head.jpg) `scenes/head.py`，**失败案例** |

## 做不到的

- 真人和人脸。皮肤和头发能过关，五官结构不行，要换扫描头模或人体底模。
- 动物没有测过，预计同样困难。
- 样例的真假都是看渲染图判断的，没有逐张对照真实照片。

## 许可证与图片版权

Copyright © 2026 Raymond8196.

- **代码、场景脚本、技能与原创文档**采用 [GNU GPL 第 3 版或任何后续版本](LICENSE)（`GPL-3.0-or-later`），由使用者选择版本。本项目不提供任何担保。
- **[展示图片](docs/gallery/COPYRIGHT.md)** 由 Raymond8196 保留所有权利，包括本页引用的图片。上述 GPL 授权不涵盖这些图片。
- **自行渲染的作品**由你按所用素材的授权条件使用。ClayToFrame 不对你的渲染成果主张额外权利。
