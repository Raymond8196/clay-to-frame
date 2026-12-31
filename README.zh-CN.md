# ClayToFrame

[English](README.md) · 简体中文 · **实验版**

**说出你想拍的画面，让能看图的编程助手用 Blender 搭场景、看图、返修。** 每轮都留下图片、Python 源码和检查记录。下次想换光线或机位，可以打开同一个场景接着拍。

[看 14 轮过程稿](docs/gallery/rf/README.zh-CN.md) · [在本机跑示例](#在本机跑示例) · [让 AI 做自己的图](#从一句话开始)

[![RF-35 黑漆旁轴相机、胶卷与缝线肩带](docs/gallery/rf/img/14.jpg)](docs/gallery/rf/README.zh-CN.md)

### 胶卷上的 1 去哪了？

| 06 · 拉近看，标签缺了一笔 | 07 · 修复后的同一张标签 |
|---|---|
| [![胶卷上残缺的 135-36](docs/gallery/rf/img/06.jpg)](docs/gallery/rf/source/06_look_film.py) | [![完整的 135-36](docs/gallery/rf/img/07.jpg)](docs/gallery/rf/source/07_look_film.py) |

“135-36”的长笔画穿进了弧形片筒。先细分字形，再沿筒面包覆，数字就完整了。点图查看当轮源码。

[44 秒中文演示](docs/gallery/demo.zh-CN.mp4) · [完整 14 轮记录](docs/gallery/rf/README.zh-CN.md) · 下载仓库后在本地打开[交互作品集](docs/index.zh-CN.html)。RF-35 重建时参考过旧图，创作者此前见过旧脚本。14 轮只统计成功渲染。

## 快速开始

**只运行可信的 Python 场景脚本。** 虚拟环境隔离依赖，脚本仍能读写本机文件。请使用独立项目目录，确认助手能读取哪些文件、可能向服务商发送哪些图片和代码。

### 从一句话开始

用能编辑文件、执行命令和看图的 AI 助手打开仓库，无需预先注册技能。可以直接说下面这句话。

> 请按 SKILL.md 从安装到验收，做一张清晨窗光下蓝釉陶壶和茶杯的写实照片，保留每次灰模调整、返修稿和可编辑的 Blender 工程。

一次需求可能经过多轮渲染和修改。Python 工具在本机运行，单独使用不会调用 AI。也可[安装为个人技能](docs/guide.zh-CN.md#作为-ai-技能使用)。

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

刷新过程页即可看到两个机位。已有旧图库时请换新目录。逐轮保留 EXR 可加 `raw=keep`。默认使用 CPU，已测试 Linux CPU 和 Apple Silicon 的 CPU、Metal。Windows、CUDA 尚未验证。

[完整指南与 pip 安装](docs/guide.zh-CN.md) · [中文工作流程](references/workflow.zh-CN.md) · [经验清单](references/pitfalls.md) · [场景模板](scenes/template.py)

## 六个新场景

点图片看大图，点文件名看源码。雪山和庭院以 2560 × 1440 渲染，其余四张为 1600 × 900，脚本旁标注了采样上限。

| | |
|---|---|
| [![七号气闸 · 拉丝钢与冷暖灯带](docs/gallery/airlock.jpg)](docs/gallery/airlock.jpg)<br>**七号气闸 · 拉丝钢与冷暖灯带** · [`airlock.py`](scenes/airlock.py) · 48 spp | [![雨后大丽花 · 透光花瓣与露珠](docs/gallery/dahlia.jpg)](docs/gallery/dahlia.jpg)<br>**雨后大丽花 · 透光花瓣与露珠** · [`dahlia.py`](scenes/dahlia.py) · 64 spp |
| [![破晓 · 雪线与岩层](docs/gallery/alpine.jpg)](docs/gallery/alpine.jpg)<br>**破晓 · 雪线与岩层** · [`alpine.py`](scenes/alpine.py) · 64 spp · [27 轮记录](docs/gallery/studies/README.zh-CN.md#alpine) | [![琥珀 · 棱纹玻璃与香水](docs/gallery/amber.jpg)](docs/gallery/amber.jpg)<br>**琥珀 · 棱纹玻璃与香水** · [`amber.py`](scenes/amber.py) · 64 spp |
| [![轨道 · 292 片金属薄片](docs/gallery/orbit.jpg)](docs/gallery/orbit.jpg)<br>**轨道 · 292 片金属薄片** · [`orbit.py`](scenes/orbit.py) · 64 spp | [![花影庭院 · 灰泥拱廊与水波](docs/gallery/courtyard.jpg)](docs/gallery/courtyard.jpg)<br>**花影庭院 · 灰泥拱廊与水波** · [`courtyard.py`](scenes/courtyard.py) · 64 spp · [21 轮记录](docs/gallery/studies/README.zh-CN.md#courtyard) |

## 早期实验

[旁轴相机的 4 轮布光实验](docs/gallery/replay/index.zh-CN.html) · [双反相机的 10 轮建模记录](docs/gallery/twin/README.zh-CN.md)

| | |
|---|---|
| [![机械表机芯](docs/gallery/watch.jpg)](docs/gallery/watch.jpg)<br>**机械表机芯** · [`watch.py`](scenes/watch.py) · [8 轮记录](docs/gallery/watch/README.zh-CN.md) | [![雨后夜晚小巷](docs/gallery/alley.jpg)](docs/gallery/alley.jpg)<br>**雨后夜晚小巷** · [`alley.py`](scenes/alley.py) · [7 轮记录](docs/gallery/alley/README.zh-CN.md) |

[城堡实验](examples/castle/README.zh-CN.md)早于当前框架，独立运行。

| 基础形体 | 重建后 |
|---|---|
| ![城堡初稿](docs/gallery/castle_before.jpg) | ![城堡重建](docs/gallery/castle.jpg) |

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

## 运行测试

在已激活的环境中运行 `python -m unittest discover -s tests -v`。集成测试会在临时目录里用 CPU 渲染小图。

## 贡献

无需写代码也能参与。[提交视觉问题或出一道改拍题](https://github.com/Raymond8196/clay-to-frame/issues/new?template=visual_case.md)，写清要改哪里、要保留什么。代码贡献请先阅读[贡献指南](CONTRIBUTING.zh-CN.md)。

## 许可证与图片版权

© 2026 Raymond8196。

- **代码、场景脚本、技能与原创文档**采用 [GNU GPL 第 3 版或任何后续版本](LICENSE)（`GPL-3.0-or-later`），由使用者选择版本。本项目不提供任何担保。
- **[展示图片和视频](docs/gallery/COPYRIGHT.md)** 由 Raymond8196 保留所有权利，包括本页引用的图片。上述 GPL 授权不涵盖这些图片。介绍本项目时，可按[宣传素材说明](docs/gallery/PRESS.md)署名转载其中列出的文件。
- **自行渲染的作品**由你按所用素材的授权条件使用。ClayToFrame 不对你的渲染成果主张额外权利。
