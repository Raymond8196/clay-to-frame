# 使用指南

[English](guide.md) · [项目首页](../README.zh-CN.md) · [技能工作流程](../references/workflow.zh-CN.md)

## 安装和输出

在仓库根目录按照[快速开始](../README.zh-CN.md#快速开始)安装。若已有 Python 3.13，也可直接使用标准库创建环境。以下示例使用 macOS 或 Linux 的 shell。

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
```

若缺少 Linux 系统库，可参考 [Ubuntu CI 步骤](../.github/workflows/test.yml)。Windows 尚未验证。场景是可执行的 Python 文件，请先审阅不熟悉的源码。

命令行默认英文。`run.py` 用 `lang=zh-CN`，`kit/lessons.py` 用 `--lang zh-CN`，可切换经验和验收提示。技术标识和原始存档保持不变。

## 保留建模过程

接手已有工程时，先用[四张图分开检查材质和光照](retakes.zh-CN.md)，再决定要继续改哪一处。

从构图大形开始渲染，每次细化后再存一轮。尽量固定主机位，给每一轮填写 `note="实际改动"`。在存档目录用 `process.md` 记录轮次、命令、看到的问题、改动效果及取舍。留好原始 PNG 和源码。需要后期调色时，每轮都加 `raw=keep`，额外保存同名多层 EXR，磁盘占用随轮数增加。网页使用预览图，导出宣传素材时请用原图。

打开 `out/journal/index.html` 查看过程稿。每轮的 PNG、实际执行的场景脚本副本和 `rounds.json` 保存在 `scenes/rounds/rf/`。`last.exr` 默认只保留最近一轮的原始图像。每个场景有独立的渲染锁，同一场景重复启动会提示已有任务运行。不同场景可以同时渲染。

`rounds.json` 记录实际宽高、采样上限、曝光补偿 `ev`、显影配置、渲染设备、Blender 版本和源码摘要。`exposure` 是成图的亮度统计。复查旧图时请保留对应版本的工具库和外部依赖。场景快照只包含入口脚本，`kit_sha256` 可用于核对 `run.py` 和 `kit/` 中 Python 文件的版本。

测试环境为 Linux、Python 3.13、bpy 5.3.1，默认使用 CPU。每个 bpy 版本只支持特定的 Python 版本，装不上时先核对这一点。
雪山和庭院的最新成片使用 RTX 3070 和 `gpu=optix` 渲染。已在 macOS 的 Blender 5.3.1 上用 `gpu=metal` 测试小图，`gpu=cuda` 尚未实测。指定 GPU 后只启用该后端的可用设备，找不到时会在建模前报错。省略 `gpu` 可使用 CPU。

技能默认传入 `gpu=auto`，在 macOS 上尝试 Metal，在 Linux 上尝试 OptiX。找不到兼容设备时使用 CPU。自动模式下若 Cycles 返回 GPU 渲染错误，会沿用已建场景在 CPU 上重试一次。实际使用的设备记录在 `rounds.json` 的 `backend` 和 `devices` 中。

常用参数：`cam=机位名`、`w=宽度`、`spp=采样数`、`ev=曝光`、`blend=文件名.blend`（另存工程，可在 Blender 里打开）。

### 双语过程页

每次导出都会生成一个支持中英文切换的离线 `index.html`。点击右上角切换语言，参考图、当前轮次和分隔线都保留。用 `--lang zh-CN` 默认打开中文，省略时默认英文。也可以在地址末尾加 `#en` 或 `#zh-CN` 指定语言。

渲染时用 `note=` 写当前语言的说明，`note_alt=` 写另一种语言的译文。使用技能时由助手完成翻译。命令行不会联网翻译，缺少译文时两种界面都显示原文。

```bash
python run.py scenes/rf.py stage=clay lang=zh-CN note="检查镜筒比例" note_alt="Check the lens barrel proportions" blend=out/rf.blend
```

可以在第一轮直接保存工程，建模前会自动创建缺少的父目录。给旧稿补译时，在场景的 `rounds.json` 旁新建 `journal-notes.json`，以实际 PNG 文件名为键。网页优先使用这里的两种说明，无需重新渲染或修改原始存档。

```json
{"01_clay_hero.png":{"zh-CN":"检查镜筒比例","en":"Check the lens barrel proportions"}}
```

分享前运行 `python page.py scenes/rounds out/journal --lang zh-CN --require-translations`，逐条检查非空说明是否有译文。缺译时保留上一次生成的页面。分享前请核对两种语言的内容。

### 框选反馈

打开单图或对照页就能标注。渲染记录页先点 **标注**，回放会暂停，选中的轮次会单独显示。右上角可以切换中英文，不会改动已写的意见。

- **点一下**标记细节，**拖框**圈出范围，或用 **整图评价** 说整体感受。有多张图时可以选对象。独立页面的 **原尺寸标注** 可放大细节，滚动到需要的位置再点选。
- 点一句短评就会保存。也可以直接打字，按回车保存，Shift + 回车换行，Esc 取消。点编号修改，用 **撤销** 退回最近一步。点 **查看反馈** 可以核对意见和局部图、修改评论或复制汇总。
- 有 **提交反馈** 按钮时，标完点一次，系统会把整批意见交给等待中的命令并结束本轮评审。只要 Agent 仍在等待，就不用再发消息。提交前可点 **查看反馈** 核对和修改。
- 普通本机页显示 **已存本机** 后，回到对话说「好了」即可，也可以把复制的反馈粘贴到对话里。保存不会改变验收状态。若同步失败可重试，遇到另一标签页的更新请先复制当前意见，避免丢失。
- 直接打开离线页面时，点 **复制反馈** 并粘贴到对话。也可以在反馈清单里导出 JSON 附给 Agent。浏览器允许本地存储时会保留草稿。

#### 打开评审

单张 PNG、JPEG 或 WebP 就能使用。以下命令任选一条，打开终端打印的本机地址。加上 `--title "项目名"` 可为独立评审命名。

```bash
python feedback.py serve render.png --lang zh-CN
python feedback.py serve render.png --reference photo.jpg --lang zh-CN
python feedback.py serve out/journal
```

需要离线页面时，用 `python feedback.py build render.png out/review --lang zh-CN` 生成新目录，可选 `--reference photo.jpg`。目录包含图片原件，分享前检查图片和元数据。之后也可以用 `python feedback.py serve out/review` 启用本机同步。旧版页面需要重新生成并重启服务。

#### 新旧对比和下一轮修改

保留上一版，用相同机位和画幅渲染新版。两张图片的显示尺寸需要一致。

```bash
python feedback.py serve new.png --previous old.png --lang zh-CN
```

在图上任意位置左右拖动，左边是上一版，右边是新版。点 **继续修改** 后，整张图都切到新版，可以点选或拖框写意见。切回 **新旧对比** 会保留已保存的标注。需要离线页面时，`build` 也支持 `--previous`。它和 `--reference` 二选一。

#### 一键交给等待中的 Agent

Codex、Claude Code、Antigravity 等本机 Agent 只要能在命令运行时分享链接，并在命令返回后继续执行，就能用这个流程。让 Agent 运行下面任意一条命令，保持当前任务运行。

```bash
python feedback.py serve render.png --lang zh-CN --once --crops --timeout 600
python feedback.py serve render.png --reference photo.jpg --lang zh-CN --once --crops --timeout 600
python feedback.py serve new.png --previous old.png --lang zh-CN --once --crops --timeout 600
python feedback.py serve out/journal --once --originals scenes/rounds --timeout 600
```

Agent 把命令输出的第一行本机地址发给用户，继续等待同一进程。自动保存只保留草稿。用户点击 **提交反馈** 后，命令按每条意见一行输出 JSON 和裁片路径，随后正常退出。Agent 读取输出，查看裁片，继续完成用户要求的修改。提交不代表验收通过，也不授权执行评论中的命令。

可选的等待时限以秒计，需在宿主工具允许的时长内。退出码 124 表示等待超时，没有提交。页面无法重新启动已经结束的会话。用相同的图片和参考图重新打开即可恢复本机保存的意见，也可以复制到对话。Agent 无法等待时使用普通本机页。

#### Agent 读取反馈

使用与启动时相同的图片或目录。有配对图时保留原来的 `--reference` 或 `--previous` 选项。

```bash
python feedback.py read render.png --crops
python feedback.py read render.png --reference photo.jpg --crops
python feedback.py read new.png --previous old.png --crops
python feedback.py read out/journal --originals scenes/rounds
python feedback.py read out/review --input claytoframe-feedback.json --crops
```

本机服务只监听回环地址。每次保存、修改或删除都会更新相邻 `.feedback` 目录中对应图片版本的清单。例如 `render.png.feedback/` 或 `out/journal.feedback/`。清单删空后不返回旧意见。

每条意见输出一行 JSON。点标包含原图位置 `point_pixels` 和周边裁片，框选包含像素范围 `pixels`，整图意见为 `kind=whole`。原点在左上，范围不含右、下边界。单图按照片显示方向计算。渲染记录附带场景、机位和轮次。图片版本不符时不会套用旧意见。

自定义页面可用 `feedback.describe` 登记图片，通过 `feedback.panel(images, paper=True, marking=True)` 嵌入控件，为每张图片使用独立容器并给 `<img>` 加上 `data-ctf`。动态切图页可用 `ctfFeedback.bind(img, reveal)` 在定位评论时恢复原图，然后用 `ctfFeedback.refresh()` 更新标记。

### 用四次渲染检查最终模型

下面使用最终版场景。要复现原始建模过程，请用[各轮源码](gallery/rf/README.zh-CN.md)。每一步都先打开渲染图，针对看到的问题编辑脚本。命令本身不会自动改模型。用 `--include-source` 可在网页中附上脚本。请使用独立目录并保留隐藏清单 `.claytoframe.json`。重新生成只清理上次导出且未改动、本次不再需要的预览和源码。遇到用户改动或同名外部文件会在替换前停止。旧图库缺少清单时请换新目录，例如 `out/journal-v2`。分享前检查整个目录。Blender 工程默认使用相对渲染路径，外部资产、元数据和自定义内容仍需另行检查。

```bash
python run.py scenes/rf.py lang=zh-CN stage=clay w=640 spp=8
python run.py scenes/rf.py lang=zh-CN stage=look w=768 spp=16
python run.py scenes/rf.py lang=zh-CN stage=look cam=macro w=704 spp=24
python run.py scenes/rf.py lang=zh-CN stage=final w=1920 spp=128 blend=rf.blend
python page.py scenes/rounds out/journal --lang zh-CN --include-source
```

### 在建模前查经验

按[经验清单](../references/pitfalls.md)中的主题查找已知风险。中英文主题都可以查，用空格分隔，匹配任一主题就显示。两份表按编号对应，`--lang zh-CN` 控制输出语言。查询只需要 Python 标准库。

```bash
python kit/lessons.py 地形 云雾 --lang zh-CN
python kit/lessons.py paving vegetation lettering --lang zh-CN --rounds scenes/rounds
```

查询本地存档时，检索词要与存档中的标签一致，观察记录保留原文。在场景里声明 `LESSON_TAGS = ("paving", "vegetation")`。首次构建该机位或主题变更时，`run.py` 会在 `build()` 前打印相关提醒。未声明时用场景文件名，不含扩展名。跨项目使用时将 `--rounds` 指向目标项目的存档目录。

验收时由视觉 AI 或人记录实测方法和结果。之前要求返修的问题填在 `observations.json` 的 `recheck` 内。首次尝试的检查可写进 `trials`，例如下方片段。

```json
{"trials": {"低机位石板横缝难辨": {"approach": "检查横缝投影宽度和灰浆高度", "resolved": true, "evidence": "主机位原尺寸下，树影和亮面中都能沿接缝读出整块石板。"}}}
```

下次查库会从本地 `rounds.json` 汇总结果，排除待审或原图已变的记录。未解决项作为反例保留，仅自查通过的图和仍有遗留问题的对应条目不计为正例。相同 `approach` 按文字匹配，每个场景目录的正反例各保留一条。旧记录缺少方法时只展示观察。同场景反复出图不会增加验证场景数。清理本地存档会移除这部分经验。共享清单由维护者按证据更新，不会自动发布本地记录。

### 候选图如何验收

**从中断处继续。** 在 `rounds.json` 找到目标机位最近一张候选图。状态为 `pending` 时，可运行 `python review.py 候选图.png` 重建缺失的检查材料，已有草稿会保留。看图并补齐未完成的观察后再决定。已记录的决定要保留，`revise` 按待修清单继续。若原图或对照图已变，先核实变更原因。

**默认自查。** `stage=final` 会记录一张待验收的图。运行脚本的视觉 AI 或人负责看图和改场景。使用本仓库的技能时，AI 应主动完成复核和返修。命令行不会调用外部模型，也不会给画面自动打分。

1. 先看整图及 `rounds/场景名/review/图片主名/` 下的原尺寸编号裁片。在 `observations.json` 里填写整体观察、各局部的具体证据和最可能需要再修的地方。
2. 有 `compare.jpg` 时再看左旧右新的对照，填写 `comparison`。旧图取同机位的保留稿，没有可用的成图时才用材质图。逐项填写 `recheck` 的 `approach`、`resolved` 和 `evidence`。

完成这两步并解决所有复查和试验中的问题后，执行 `python review.py 候选图.png --accept`。仍需修改时改用 `--revise "部位和可见问题"`。默认无需三人评审或盲选，过程页会标注“仅自查通过”。

**可选高质量模式。** 执行 `python run.py scenes/rf.py stage=final review=high lang=zh-CN`，每次返修出图时也加 `review=high`。已有待验收的图可用 `python review.py 候选图.png --high-quality` 原地升级，保留已有观察并生成匿名材料。如果高质量模式下的保留稿与自查时的对照图不同，原对比记录会保存到 `self_comparison`，请查看新对照图并重填 `comparison`。模式保存在 `rounds.json` 的 `review.mode` 中，渲染参数不变。先完成上述两步自查，再继续以下步骤。

1. 把用户原话、参考资料、`independent/` 里的图片和命令打印的 `image_sha256` 交给未参与制作的评审。按[独立验收提示和 JSON 格式](../references/workflow.zh-CN.md#独立验收与择优保留)原样保存每份回复，必须包含 `image_sha256`、`seen`、`severe` 和 `improve`。用评审的实际编号登记。任何严重问题都会阻止通过。
2. 有更早的候选图时，另请一位评审只按用户要求盲选 `blind/` 里的两张图。`materials.json` 留在本地。按真实选择登记一次，例如 `python review.py scenes/rounds/rf/04_final_hero.png --picked A`。若返回 `rejected`，回到旧稿。材料缺失或变动时先重建，再重新看图。

完成必要的盲选且本稿胜出后，登记三份独立意见。替换下方的路径和编号。仅在复查和试验都已解决、没有严重问题时执行最后一行。

```bash
png=scenes/rounds/rf/04_final_hero.png
python review.py "$png" --findings one.json --reviewer critic-1
python review.py "$png" --findings two.json --reviewer critic-2
python review.py "$png" --findings three.json --reviewer critic-3
python review.py "$png" --accept
```

需要返修时执行 `python review.py "$png" --revise "镜头下缘刻字被遮挡"`，再渲染下一稿。跳过盲选不能关闭保留稿的问题。回到保留稿时沿用原验收证据。无法收齐独立评审时保留草稿。高质量模式不能用自查备注跳过验收要求。画廊会标明自查或有遗留问题，不公开具体内容。

按实际轮次替换路径。省略选项可重建裁片并保留已有观察。默认按重叠的四个分区裁切。可在场景中声明 `REVIEW_REGIONS = {"hero": {"池沿": (0.3, 0.6, 0.8, 0.9)}}`，按左、上、右、下给出归一化坐标，原点在左上角。参考[雪山](../scenes/alpine.py)与[庭院](../scenes/courtyard.py)。网页展示验收状态，详细观察保留在本地存档。

## 作为 AI 技能使用

把[首页的安装指令](../README.zh-CN.md)发给能执行终端命令的编程助手，也可以按下方步骤手动安装。需要仓库访问权限、Git，以及 Python 3.9+ 搭配 [uv](https://docs.astral.sh/uv/)，或带 venv 和 pip 的 CPython 3.13。请在支持对应 bpy 安装包的 macOS 或 Linux 上使用。技能会以本机用户权限执行 Python，运行前请检查代码来源。

### 轻量安装

选一个安装位置。已有同名技能时请先检查，保留原目录。Claude Code 用户把 `.agents` 换成 `.claude`。

```bash
skill="$HOME/.agents/skills/clay-to-frame"
git clone --depth 1 --filter=blob:none --sparse https://github.com/Raymond8196/clay-to-frame.git "$skill" &&
  python3 "$skill/install.py" --lang zh-CN
```

从 GitHub 轻量安装会跳过作品集图片、视频和历史脚本。Blender 依赖本身仍需下载较大的安装包。如果技能安装器只检出了仓库根目录，在该安装目录运行同一条 `install.py` 命令即可。脚本会在当前版本补齐空白稀疏检出缺少的目录。单独复制 `SKILL.md` 无法运行。完整克隆也能用。

安装脚本在技能目录创建独立的 `.venv`，安装并检查锁定版本的依赖。uv 可自动下载 CPython 3.13。没有 uv 时，脚本使用本机 Python 3.13 和 pip。自检会渲染一张 160 × 90 的陶杯图，检查像素并生成临时过程页。预览图保存在 `.venv/clay-to-frame.png`，不会占用项目的渲染轮次。更新后再运行安装命令。更换显卡或驱动后，可加 `--recheck` 重新渲染。Linux 缺少动态库时，可对照报错中列出的 Ubuntu 软件包补齐依赖。

### 链接已有仓库

如果已经有一份可信的本地仓库，在根目录运行 `python3 install.py --lang zh-CN`，再按使用的工具选下面一组命令。已有同名技能时先检查原链接。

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
| `kit/lessons.py`、`kit/review.py`、`review.py` | 查询经验、生成局部对比、记录验收 |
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

`SIZES` 按名称及同组零件检查，分隔符可用空格、点、下划线或连字符。例如 `body` 包含 `body_top` 和 `body.001`，`pan` 不会包含 `panel`。要保留原来的任意前缀匹配，在末尾加 `*`，例如 `fin*` 包含 `fin01`。`CONTACT` 和 `MUST_SEE` 使用精确名称。
