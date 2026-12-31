# ClayToFrame

[English](README.md) · 简体中文 · [44 秒中文演示](docs/gallery/demo.zh-CN.mp4) · [14 轮图文记录与源码](docs/gallery/rf/README.zh-CN.md)

**用 Python 搭建 Blender 场景，逐轮看图修改。** 每次渲染都会留下图片、源码和检查记录，人或能看图的 AI 可以据此决定下一轮改什么。示例无需下载模型或贴图。

[![RF-35 黑漆旁轴相机、胶卷与缝线肩带](docs/gallery/rf/img/14.jpg)](docs/gallery/rf/README.zh-CN.md)

## 快速开始

**从一句话创作**　用能执行命令、编辑文件和看图的 AI 打开仓库，告诉它你想要的画面。例如：

> 请按 SKILL.md 从安装到验收，做一张清晨窗光下的蓝釉陶壶和茶杯的写实照片，保留各轮过程稿。

无需预先注册技能。AI 负责建模、看图和返修。Python 工具负责渲染和存档，单独运行时不会调用模型。也可[安装为个人技能](docs/guide.zh-CN.md#作为-ai-技能使用)。

**先跑一个示例**　在安装了 Git 和 uv 的 macOS 或 Linux 终端中运行以下命令。已有仓库时跳过前两行。需要兼容 CPython 3.13 和 bpy 5.3.1 的平台。

```bash
git clone https://github.com/Raymond8196/clay-to-frame.git
cd clay-to-frame
uv venv --python 3.13 .venv
uv pip install -r requirements.txt
uv pip check
source .venv/bin/activate
python run.py scenes/rf.py stage=look w=640 spp=8 lang=zh-CN
python page.py scenes/rounds out --lang zh-CN
```

首次运行会生成 `scenes/rounds/rf/01_look_hero.png`，打开 `out/index.html` 看过程稿。每轮保存 PNG、入口脚本、参数和检查结果。需要逐轮留存 EXR 时加 `raw=keep`。默认用 CPU，支持的 Mac 可加 `gpu=metal`。

[完整指南与 pip 安装](docs/guide.zh-CN.md) · [中文工作流程](references/workflow.zh-CN.md) · [经验清单](references/pitfalls.md) · [场景模板](scenes/template.py)

## RF-35 旁轴相机的 14 轮渲染

第 6 轮拉近看，胶卷标签缺了一笔。原来，笔画穿进了弧形片筒。第 7 轮先细分字形再包覆，数字就完整了。镜片偏紫、顶盖泛白也都留在[实验记录](docs/gallery/rf/README.zh-CN.md)里。

| 01 · 灰模 | 04 · 材质 | 07 · 修复缺字 | 09 · 镀膜 |
|---|---|---|---|
| [![01](docs/gallery/rf/img/01.jpg)](docs/gallery/rf/img/01.jpg) | [![04](docs/gallery/rf/img/04.jpg)](docs/gallery/rf/img/04.jpg) | [![07](docs/gallery/rf/img/07.jpg)](docs/gallery/rf/img/07.jpg) | [![09](docs/gallery/rf/img/09.jpg)](docs/gallery/rf/img/09.jpg) |

下载仓库后，在本地打开 [docs/index.zh-CN.html](docs/index.zh-CN.html) 查看作品集和[交互回放](docs/gallery/rf/index.zh-CN.html)，拖动分隔线对比任意两轮。

## 六个新场景

点图片看大图，点文件名看源码。雪山和庭院以 2560 × 1440 渲染，其余四张为 1600 × 900，脚本旁标注了采样上限。

| | |
|---|---|
| [![七号气闸 · 拉丝钢与冷暖灯带](docs/gallery/airlock.jpg)](docs/gallery/airlock.jpg)<br>**七号气闸 · 拉丝钢与冷暖灯带** · [`airlock.py`](scenes/airlock.py) · 48 spp | [![雨后大丽花 · 透光花瓣与露珠](docs/gallery/dahlia.jpg)](docs/gallery/dahlia.jpg)<br>**雨后大丽花 · 透光花瓣与露珠** · [`dahlia.py`](scenes/dahlia.py) · 64 spp |
| [![破晓 · 雪线与岩层](docs/gallery/alpine.jpg)](docs/gallery/alpine.jpg)<br>**破晓 · 雪线与岩层** · [`alpine.py`](scenes/alpine.py) · 64 spp · [27 轮记录](docs/gallery/studies/README.zh-CN.md#alpine) | [![琥珀 · 棱纹玻璃与香水](docs/gallery/amber.jpg)](docs/gallery/amber.jpg)<br>**琥珀 · 棱纹玻璃与香水** · [`amber.py`](scenes/amber.py) · 64 spp |
| [![轨道 · 292 片金属薄片](docs/gallery/orbit.jpg)](docs/gallery/orbit.jpg)<br>**轨道 · 292 片金属薄片** · [`orbit.py`](scenes/orbit.py) · 64 spp | [![花影庭院 · 灰泥拱廊与水波](docs/gallery/courtyard.jpg)](docs/gallery/courtyard.jpg)<br>**花影庭院 · 灰泥拱廊与水波** · [`courtyard.py`](scenes/courtyard.py) · 64 spp · [21 轮记录](docs/gallery/studies/README.zh-CN.md#courtyard) |

## 早期实验

旧版城堡实验，左为基础形体，右为后续重建。

| Blockout | Rebuilt |
|---|---|
| ![Blockout](docs/gallery/castle_before.jpg) | ![Castle](docs/gallery/castle.jpg) |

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

请先阅读[贡献指南](CONTRIBUTING.zh-CN.md)。

## 许可证与图片版权

Copyright © 2026 Raymond8196.

- **代码、场景脚本、技能与原创文档**采用 [GNU GPL 第 3 版或任何后续版本](LICENSE)（`GPL-3.0-or-later`），由使用者选择版本。本项目不提供任何担保。
- **[展示图片和视频](docs/gallery/COPYRIGHT.md)** 由 Raymond8196 保留所有权利，包括本页引用的图片。上述 GPL 授权不涵盖这些图片。
- **自行渲染的作品**由你按所用素材的授权条件使用。ClayToFrame 不对你的渲染成果主张额外权利。
