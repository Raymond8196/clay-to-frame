# ClayToFrame

[English](README.md) · 简体中文 · [44 秒中文演示](docs/gallery/demo.zh-CN.mp4) · [14 轮图文记录与源码](docs/gallery/rf/README.zh-CN.md)

**用 Python 搭建 Blender 场景，逐轮看图修改。** 每次渲染都会留下图片、源码和检查记录，人或能看图的 AI 可以据此决定下一轮改什么。示例无需下载模型或贴图。

[![RF-35 黑漆旁轴相机、胶卷与缝线肩带](docs/gallery/rf/img/14.jpg)](docs/gallery/rf/README.zh-CN.md)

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

```bash
python run.py scenes/airlock.py stage=final w=1600 spp=48
```

## 快速开始

```bash
git clone https://github.com/Raymond8196/clay-to-frame.git
cd clay-to-frame
python3.13 -m venv .venv && source .venv/bin/activate
python -m pip install -r requirements.txt

python run.py scenes/rf.py stage=look w=640 spp=8
python page.py scenes/rounds out                                 # 生成过程稿网页
```

打开 `out/index.html` 查看过程稿。每轮的 PNG、实际执行的场景脚本副本和 `rounds.json` 保存在 `scenes/rounds/rf/`。`last.exr` 只保留最近一轮的原始图像。每个场景有独立的渲染锁，同一场景重复启动会提示已有任务运行。不同场景可以同时渲染。

`rounds.json` 记录实际宽高、采样上限、曝光补偿 `ev`、显影配置、渲染设备、Blender 版本和源码摘要。`exposure` 是成图的亮度统计。复查旧图时请保留对应版本的工具库和外部依赖。场景快照只包含入口脚本，`kit_sha256` 可用于核对 `run.py` 和 `kit/` 中 Python 文件的版本。

测试环境为 Linux、Python 3.13、bpy 5.3.1，默认使用 CPU。每个 bpy 版本只支持特定的 Python 版本，装不上时先核对这一点。
雪山和庭院的最新成片使用 RTX 3070 和 `gpu=optix` 渲染。已在 macOS 的 Blender 5.3.1 上用 `gpu=metal` 测试小图，`gpu=cuda` 尚未实测。指定 GPU 后只启用该后端的可用设备，找不到时会在建模前报错。省略 `gpu` 可使用 CPU。

常用参数：`cam=机位名`、`w=宽度`、`spp=采样数`、`ev=曝光`、`blend=文件名.blend`（另存工程，可在 Blender 里打开）。

### 用四次渲染检查最终模型

下面使用最终版场景。要复现原始建模过程，请用[各轮源码](docs/gallery/rf/README.zh-CN.md)。每一步都先打开渲染图，针对看到的问题编辑脚本。命令本身不会自动改模型。用 `--include-source` 可在网页中附上脚本。重新生成会清理上次网页引用、本次未导出的图片和源码。建议使用单独的输出目录，分享前检查目录内的所有文件。

```bash
python run.py scenes/rf.py stage=clay w=640 spp=8
python run.py scenes/rf.py stage=look w=768 spp=16
python run.py scenes/rf.py stage=look cam=macro w=704 spp=24
python run.py scenes/rf.py stage=final w=1920 spp=128 blend=rf.blend
python page.py scenes/rounds out --include-source
```

### 在建模前查经验

按[经验清单](references/pitfalls.md)中的主题查找已知风险。可同时查多个主题，匹配任一主题就显示。查询只需要 Python 标准库。

```bash
python kit/lessons.py terrain fog
python kit/lessons.py paving vegetation lettering --rounds scenes/rounds
```

在场景里声明 `LESSON_TAGS = ("paving", "vegetation")`。首次构建该机位或主题变更时，`run.py` 会在 `build()` 前打印相关提醒。未声明时用场景文件名，不含扩展名。跨项目使用时将 `--rounds` 指向目标项目的存档目录。

验收时由视觉 AI 或人记录实测方法和结果。之前要求返修的问题填在 `observations.json` 的 `recheck` 内。首次尝试的检查可写进 `trials`，例如下方片段。

```json
{"trials": {"低机位石板横缝难辨": {"approach": "检查横缝投影宽度和灰浆高度", "resolved": true, "evidence": "主机位原尺寸下，树影和亮面中都能沿接缝读出整块石板。"}}}
```

下次查库会从本地 `rounds.json` 汇总结果，排除待审或原图已变的记录。已通过的图可提供正例，未解决项作为反例保留。相同 `approach` 按文字匹配，每个场景目录的正反例各保留一条。旧记录缺少方法时只展示观察。同场景反复出图不会增加验证场景数。清理本地存档会移除这部分经验。共享清单由维护者按证据更新，不会自动发布本地记录。

### 候选图如何验收

`stage=final` 会记录一张待验收的图。运行脚本的视觉 AI 或人负责看图和改场景。使用本仓库的技能时，AI 应主动完成复核和返修。命令行不会调用外部模型，也不会给画面自动打分。

1. 先看整图及 `rounds/场景名/review/图片主名/` 下的原尺寸编号裁片。在 `observations.json` 里填写整体观察、各局部的具体证据和最可能需要再修的地方。
2. 有 `compare.jpg` 时再看左旧右新的对照，填写 `comparison`。优先对照同机位最近通过的图，其次为上一张候选图或材质图。逐项填写 `recheck` 的 `resolved` 和 `evidence`。
3. 对这张图执行下列命令之一。返修后继续渲染，未解决的问题会带到同机位下一张候选图。完整流程见 [SKILL.md](SKILL.md#交付前由你完成的验收)。

```bash
python review.py scenes/rounds/rf/04_final_hero.png --revise "镜头下缘刻字被遮挡"
python review.py scenes/rounds/rf/04_final_hero.png --accept
```

按实际轮次替换路径。省略选项可重建裁片并保留已有观察。默认按重叠的四个分区裁切。可在场景中声明 `REVIEW_REGIONS = {"hero": {"池沿": (0.3, 0.6, 0.8, 0.9)}}`，按左、上、右、下给出归一化坐标，原点在左上角。参考[雪山](scenes/alpine.py)与[庭院](scenes/courtyard.py)。网页展示验收状态，详细观察保留在本地存档。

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

在已激活的虚拟环境中运行 `python -m unittest discover -s tests -v`。测试覆盖挤出法线、模拟缓存、设备选择、场景锁、源码快照、分机位可见性和图库重建。集成测试在临时目录里用 CPU 渲染小图。

## 工作原理

```
场景脚本 ──> 搭建 ──> 自动检查 ──> 渲染 ──> 显影 ──> 存档
   ^                                                │
   └──── 只改最假的 1 到 4 处 <──── 看图找问题 <─────┘
```

代码负责让每一圈跑得快、不丢记录，并拦住低级错误。判断真假靠看图，这一步由使用者或能看图的 AI 完成。

| 文件 | 作用 |
|---|---|
| `run.py`、`kit/options.py`、`kit/archive.py` | 校验参数、载入场景、检查、渲染、存档 |
| `kit/props/` | 咖啡厅和雨景共用的咖啡、书和眼镜 |
| `kit/geo.py` | 形体：车削、挤出、圆角盒、扫掠、海量散布、噪声 |
| `kit/mat.py` | 材质：颜色、粗糙度、凹凸都带变化 |
| `kit/rig.py` | 相机、灯光、环境 |
| `kit/lint.py` | 渲染前检查：悬空、尺寸不对、硬边、材质太平、部件被挡住 |
| `kit/post.py` | 显影：辉光、暗角、颗粒、AgX |
| `page.py` | 把每轮存档汇总成网页 |
| `references/` | 踩过的坑，以及各类物体能不能从零做 |
| `scenes/` | 场景脚本，新场景从 `template.py` 复制 |
| `examples/castle/` | 框架成形之前写的城堡，独立运行 |

`MUST_SEE` 可按机位指定需要检查的部件，例如 `{"hero": ("mug", "handle"), "macro": ("mug",)}`。未列出的机位采用 `"*"` 的配置，未设默认值时跳过这项检查。旧式元组仍适用于所有机位。可见性检查会考虑灰模隐藏、渲染开关和相机可见性，依靠几何采样估算，仍需打开成图确认。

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

## 贡献

请先阅读[贡献指南](CONTRIBUTING.md)。

## 许可证与图片版权

Copyright © 2026 Raymond8196.

- **代码、场景脚本、技能与原创文档**采用 [GNU GPL 第 3 版或任何后续版本](LICENSE)（`GPL-3.0-or-later`），由使用者选择版本。本项目不提供任何担保。
- **[展示图片和视频](docs/gallery/COPYRIGHT.md)** 由 Raymond8196 保留所有权利，包括本页引用的图片。上述 GPL 授权不涵盖这些图片。
- **自行渲染的作品**由你按所用素材的授权条件使用。ClayToFrame 不对你的渲染成果主张额外权利。
