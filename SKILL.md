---
name: clay-to-frame
license: GPL-3.0-or-later
description: 用无头 Blender（bpy）从零生成几何和材质，通过看图、修改和重渲染逐步做出写实场景。用户要用代码建模、渲染写实物体，或抱怨 Blender 脚本结果"一眼假"、精细度差时使用。
---

# ClayToFrame｜从灰模到成片

核心只有一句：**不要一次写完。每一步都渲染、亲自看图、只改最假的地方，再渲染。** 工具只是让这个循环更快、更不容易漏看。

## 开始前

1. 以本文件所在目录为技能根目录。优先使用该目录下的 `.venv/bin/python`。首次安装按 [README](README.zh-CN.md) 用 Python 3.13 创建虚拟环境并安装 `requirements.txt`（含 bpy 5.3.1）。
   下文命令以技能根目录为例。跨项目使用时，用技能目录中解释器、`run.py` 和 `page.py` 的绝对路径，把模板复制到用户项目的 `scenes/` 中，传入项目内的场景和存档路径。
2. 判断物体类型，看 `references/by-type.md`。**真人、动物、写实人脸不要从零写**，直接说明要用扫描或人体底模。
3. 写下真实尺寸（米）和零件清单。能找到参考照片就先看照片；找不到就写明"没有对照照片"。
4. 复制 `scenes/template.py`，填 `SIZES`、`CAMS`、`CONTACT`、`MUST_SEE`；有玻璃挡在前面时再加 `CLAY_HIDE`。特写机位只检查预期入镜的部件，例如 `MUST_SEE = {"hero": ("mug", "handle"), "macro": ("mug",)}`。
5. 可以复用别的场景里的物件：`from scenes import cafe as C`，再调用 `C.coffee()`、`C.book()`。

## 四步循环

| 步骤 | 命令 | 只看什么 |
|---|---|---|
| 灰模 | `python run.py scenes/x.py stage=clay` | 比例、轮廓、零件、姿态是否合理、有没有悬空 |
| 上材质 | `python run.py scenes/x.py stage=look` | 颜色、粗糙度变化、磨损位置、透光 |
| 近景 | `python run.py scenes/x.py stage=look cam=macro` | 近处最容易露馅，一定要看 |
| 成品 | `python run.py scenes/x.py stage=final` | 噪点、曝光 |

每次都带 `note="这轮改了什么"`。图、脚本副本、检查结果会自动存进 `scenes/rounds/<场景>/`，同一场景的任务按顺序运行，不同场景可以并行。`python page.py scenes/rounds 输出目录` 生成过程稿网页。

**每一轮必须做的事：**

1. 打开刚渲的图，和同一机位此前最好的版本对照。核对 `rounds.json` 里的 `w`、`h`、`spp`、`ev`，区分参数变化和模型变化。记录保留哪一轮及理由。
2. 写出最假的 1 到 4 处，具体到部位（"岩层像波纹"，不是"不够真实"）。
3. 对照 `references/pitfalls.md` 找原因。
4. 只改这几处，再渲染。若效果退步，先对比本轮与最佳轮的脚本副本，从最佳轮另存一份工作脚本继续，保留当前编辑和历史记录。
5. 连续两轮都是同一处结构不对，就停下来：这类物体需要现成资产，不是再调参数。

看不清的细节就裁切放大，或加一个更近的机位。怀疑悬空、穿插、被遮挡时，用数字查，不要猜。

## 自动检查（渲染前打印 LINT）

| 代码 | 含义 |
|---|---|
| sharp-edge | 大量没有倒角的硬边。藏在内部的可以忽略 |
| flat-material | 颜色或粗糙度是常数 |
| clones | 多个副本角度和大小完全相同 |
| size | 和 `SIZES` 里的真实尺寸差 20% 以上 |
| contact | `CONTACT` 里的物体悬空或陷进支撑面 |
| hidden | `MUST_SEE` 里的部件做了但镜头几乎看不到 |
| camera | 没有景深 |

检查通过不代表好看，它只排除低级错误。

## 工具箱

- `kit/geo.py`：`lathe` 车削（带圆角和滚花）、`extrude`、`rbox`、`tube`、`text`、`ring_text`、`scatter` 海量实例、`cells`/`fbm` 噪声、`cached` 缓存模拟结果。
- `kit/props/` 提供咖啡、书和眼镜，咖啡厅与雨景共用。
- `kit/mat.py`：`metal`、`painted`（棱边磨露底）、`leather`、`wood`、`glass`、`clear`（会透光的玻璃和水）、`plain`，以及写新材质用的 `NT`。
- `kit/rig.py`：相机、面光、太阳、程序化环境。有 HDRI 时优先用 HDRI。
- `kit/post.py`：辉光、暗角、颗粒、AgX。

已有的扫描模型、PBR 贴图、HDRI 能用就用，通常比多写几百行代码有效。

## 交付时要说清楚

哪些是看图确认过的，哪些没有对照真实照片，还有哪里不够真。
