# RF-35 · 旁轴相机的 14 轮渲染

[English](README.md) · [中文首页](../../../README.zh-CN.md) · [交互回放](index.zh-CN.html) · [最终脚本](../../../scenes/rf.py)

从空场景开始，使用通用的 `kit` 重建机身、镜头、胶卷和肩带。建模时对照了[早期旁轴渲染图](img/00.jpg)。作者此前见过旧脚本，本次重建没有读取、导入或复制旧场景代码。模型用于外观表现，没有验证光学或机械结构。

![RF-35 最终成片](img/14.jpg)

下载仓库后，在浏览器里打开本目录的 `index.zh-CN.html`。第 6、7 轮检查胶卷，第 8、9 轮检查镜头。表中耗时来自原实验的构建和渲染，不含观察和改代码。点击轮次查看 JPEG 预览，点击脚本查看当时的源码。

| 轮次 | 修改与观察 | 参数 | 耗时 |
|---|---|---|---|
| [01 · 初始灰模](img/01.jpg) · [源码](source/01_clay_hero.py) | 从空场景搭出圆肩机身、单镜筒、顶盖与一卷胶片，先比对机身占比和镜头位置。 | `clay hero 832px 8spp` | 2 s |
| [02 · 确定机身比例](img/02.jpg) · [源码](source/02_clay_hero.py) | 首轮镜筒过长，底部偏低。缩短镜筒，微调构图，加三窗、计时拨杆、热靴、卷片拨盘、镜片和片轴。 | `clay hero 832px 8spp` | 2 s |
| [03 · 加上肩带和片头](img/03.jpg) · [源码](source/03_clay_hero.py) | 第二轮镜头略短，两侧空。向前延长 5 mm，按曲线扫出肩带和缝线，加入木板接缝及带齿孔的胶片片头。 | `clay hero 960px 8spp` | 4 s |
| [04 · 第一次上材质](img/04.jpg) · [源码](source/04_look_hero.py) | 锁定构图。让背带贴着桌面，分别上黑漆、黄铜、银色金属、皮革、玻璃和胡桃木材质。 | `look hero 960px 12spp` | 5 s |
| [05 · 镜头刻字与胶卷标签](img/05.jpg) · [源码](source/05_look_hero.py) | 前一轮胶卷像空罐，三扇窗没有区别。给片筒包上弧形标签，刻镜头与快门数字，加肋纹测光窗、红色指示点和螺丝槽。 | `look hero 1120px 16spp` | 8 s |
| [06 · 近看胶卷缺字](img/06.jpg) · [源码](source/06_look_film.py) | 推近检查 135 胶卷。主机位上标签首字缺损，片头出现横向亮纹，先确认问题再修改。 | `look film 832px 12spp` | 4 s |
| [07 · 修正曲面上的文字](img/07.jpg) · [源码](source/07_look_film.py) | 片筒上的长直笔画穿入弧面。细分字体网格后重新包覆，给胶片平面改用平直法线，去掉齿孔引起的假高光。 | `look film 832px 16spp` | 5 s |
| [08 · 检查镜片高光](img/08.jpg) · [源码](source/08_look_macro.py) | 胶卷缺字和片头假反光已消除。移到镜头前，检查玻璃反光、光圈环、刻度和对焦环边缘。 | `look macro 960px 16spp` | 8 s |
| [09 · 测试镀膜和窗光](img/09.jpg) · [源码](source/09_look_macro.py) | 主镜片只有一小块方形亮斑。加入低位窗光、淡蓝镀膜与细挡圈，缩紧镜头正面字距，给序列号留出间隔。 | `look macro 960px 16spp` | 8 s |
| [10 · 校正紫色反光](img/10.jpg) · [源码](source/10_look_hero.py) | 第九轮镀膜反光偏紫，压圈变灰。降低膜层折射率和窗光强度，压暗木桌与皮革，回到主机位验证整体。 | `look hero 1152px 16spp` | 9 s |
| [11 · 调整镜头位置](img/11.jpg) · [源码](source/11_look_hero.py) | 对照原图，镜头偏低，顶盖发灰，木桌缺乏明暗层次。抬高镜头中心 2.25 mm，前移玻璃，减弱正面补光，补上挂耳和距离刻线。 | `look hero 1280px 20spp` | 12 s |
| [12 · 测试更宽的窗光](img/12.jpg) · [源码](source/12_look_hero.py) | 把桌板接缝移到镜头前方，肩带左侧更平缓。加宽镜片映出的窗光，收窄主光以恢复桌面投影。 | `look hero 1280px 20spp` | 12 s |
| [13 · 压低顶盖反光](img/13.jpg) · [源码](source/13_look_hero.py) | 第十二轮补光让黑漆顶盖泛白。保留木板接缝和肩带弧度，调高暖光并从 0.64 W 降至 0.22 W，降低窗光和曝光。 | `look hero 1280px 20spp` | 12 s |
| [14 · 最终成片](img/14.jpg) · [源码](source/14_final_hero.py) | 保留第十三轮光线、结构和构图。同一主机位输出 1920 × 1080、128 采样上限的 PNG，另存可编辑工程。 | `final hero 1920px 128spp` | 97 s |

按照首页安装依赖后，在仓库根目录运行下面的命令，可复查第七轮并生成最终工程。

```bash
python run.py docs/gallery/rf/source/07_look_film.py stage=look cam=film w=832 spp=16 lang=zh-CN
python run.py scenes/rf.py stage=final cam=hero w=1920 spp=128 blend=rf.blend lang=zh-CN
```

[JSON](rounds.json) · [© Raymond8196](../COPYRIGHT.md)

轮次仅计成功出图的运行。第 5 轮在出图前修正了矩阵参数与文字对象选择问题。[原始检查记录](rounds.json)保留了胶片齿孔的硬边提示，以及特写机位下部分物体不在画面内的提示。计时不含失败运行。

<a id="four-shots"></a>

## 同一份工程换机位

[主视角](views/hero.jpg) · [俯拍](views/overhead.jpg) · [镜头](views/macro.jpg) · [胶卷](views/film.jpg)

[![四个机位](shots.jpg)](shots.jpg)

四张补拍使用同一份 `rf.blend`。复拍脚本只改变相机的位置、朝向、焦距、焦点和光圈。每轮都会核对其余物体的世界变换矩阵，结束后核对原工程文件的摘要。本次 629 个非相机物体的矩阵均未变化。图片为 1920 × 1080，采样上限 48，独立于原始 14 轮。

先完成[本地示例](../../../README.zh-CN.md#在本机跑示例)里的两次渲染。在仓库根目录运行下面的命令，使用可信工程和新的输出目录。默认宽 640 像素，加 `--full` 复现宣传图规格。

```bash
python -m tools.rf_views out/rf.blend out/four-shots
```

[查看复拍脚本](../../../tools/rf_views.py)
