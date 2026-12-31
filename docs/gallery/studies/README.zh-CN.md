# 雪山与庭院 · 逐轮渲染手记

[English](README.md) · [项目首页](../../../README.zh-CN.md)

在本地打开 `index.html`，点右上角切换语言。默认左边是上一版作品集的图，右边是新成片。菜单可换左图，缩略图可换右图。部分轮次调整过构图。下表中的轮次可打开 JPEG，文件名可查看当时的完整脚本。计时不含看图和改代码。

雪山使用压缩尺度的三维地形，天空由程序生成，山谷雾气由分布在不同深度的半透明噪声层模拟。庭院水面用起伏网格折射池底砖，焦散亮纹由砖面着色器近似。两个地点都是虚构场景。

按照[首页](../../../README.zh-CN.md)安装依赖，在仓库根目录运行下面的命令即可重渲染。各轮的画面宽度和采样上限见下表。

```bash
python run.py docs/gallery/studies/alpine/07_look_hero.py stage=look w=960 spp=18
python run.py docs/gallery/studies/courtyard/12_look_hero.py stage=look w=1088 spp=16
```

<a name="alpine"></a>

## 雪山破晓

[本地对比](index.html#alpine-zh) · [最终脚本](../../../scenes/alpine.py)

| 上版 | 新版 |
|---|---|
| ![4](alpine/04_final_hero.jpg) | ![13](../alpine.jpg) |

| 轮次 | 修改与观察 | 源码 | 宽度 / 采样上限 / 耗时 |
|---|---|---|---|
| [01 · 山体初稿](alpine/01_look_hero.jpg) | 第一版山脚出现断层，天空偏橙，前后山体难以分辨。 | [`01_look_hero.py`](alpine/01_look_hero.py) | 640 / 8 / 6 s |
| [02 · 修补山脚](alpine/02_look_hero.jpg) | 封住地形边界，分开远近山脊，抬高雪线明暗对比。 | [`02_look_hero.py`](alpine/02_look_hero.py) | 640 / 8 / 6 s |
| [03 · 延展坡面](alpine/03_final_hero.jpg) | 延长朝向相机的坡面，消除山脚竖直的切口。 | [`03_final_hero.py`](alpine/03_final_hero.py) | 960 / 12 / 12 s |
| [04 · 上一版成片](alpine/04_final_hero.jpg) | 加入细碎地形和侧光，保留上版作品集使用的画面。 | [`04_final_hero.py`](alpine/04_final_hero.py) | 1600 / 40 / 85 s |
| [05 · 重建山脊](alpine/05_look_hero.jpg) | 用不对称岩面搭起群峰，沿坡向刻沟。雪量由坡度、海拔和积雪洼地控制。 | [`05_look_hero.py`](alpine/05_look_hero.py) | 832 / 10 / 6 s |
| [06 · 加厚积雪](alpine/06_look_hero.jpg) | 第 5 轮岩面占比过高。扩大雪面，扭转主脊，旋转日出侧光，山顶开始有受光面。 | [`06_look_hero.py`](alpine/06_look_hero.py) | 896 / 12 / 6 s |
| [07 · 山腰云带](alpine/07_look_hero.jpg) | 用画外山体遮住低处的阳光，试加五层程序雾。雾过于均匀，遮住了山腰。 | [`07_look_hero.py`](alpine/07_look_hero.py) | 960 / 18 / 9 s |
| [08 · 打开中景](alpine/08_look_hero.jpg) | 压低云带，减弱不透明度，增加岩壁细节，试冷色天空。 | [`08_look_hero.py`](alpine/08_look_hero.py) | 1024 / 18 / 12 s |
| [09 · 风蚀与碎岩](alpine/09_look_hero.jpg) | 将局部法线、风蚀纹理和岩层裂隙纳入积雪分布，用前景暗山衬托主峰。 | [`09_look_hero.py`](alpine/09_look_hero.py) | 1152 / 24 / 19 s |
| [10 · 调整取景](alpine/10_look_hero.jpg) | 提高网格密度，增加高层云，把焦距从 39 毫米调到 41 毫米。 | [`10_look_hero.py`](alpine/10_look_hero.py) | 1280 / 24 / 25 s |
| [11 · 冷暖分层](alpine/11_look_hero.jpg) | 减少雪面碎点，给远山增加空气透视。天顶出现一条太整齐的深色带。 | [`11_look_hero.py`](alpine/11_look_hero.py) | 1120 / 16 / 26 s |
| [12 · 调整云缘](alpine/12_look_hero.jpg) | 弱化深色带，让云隙透出暖光，比较峰顶受光面和谷底的明暗差。 | [`12_look_hero.py`](alpine/12_look_hero.py) | 1152 / 16 / 36 s |
| [13 · 最终成片](../alpine.jpg) | 沿用第 12 轮的 41 毫米视角、山体和天光，按 2560 × 1440、64 采样上限渲染。 | [`13_final_hero.py`](alpine/13_final_hero.py) | 2560 / 64 / 275 s |

<a name="courtyard"></a>

## 花影庭院

[本地对比](index.html#courtyard-zh) · [最终脚本](../../../scenes/courtyard.py)

| 上版 | 新版 |
|---|---|
| ![8](courtyard/08_final_hero.jpg) | ![15](../courtyard.jpg) |

| 轮次 | 修改与观察 | 源码 | 宽度 / 采样上限 / 耗时 |
|---|---|---|---|
| [01 · 初始布局](courtyard/01_look_hero.jpg) | 以赤陶色拱墙、楼梯和水池确定比例。龙舌兰缺少叶片材质。 | [`01_look_hero.py`](courtyard/01_look_hero.py) | 640 / 8 / 1 s |
| [02 · 叶片着色](courtyard/02_look_hero.jpg) | 补上叶片材质，检查花盆和楼梯间距。 | [`02_look_hero.py`](courtyard/02_look_hero.py) | 640 / 8 / 1 s |
| [03 · 修正楼梯](courtyard/03_look_hero.jpg) | 处理右侧楼梯与拱门重叠的问题，整理楼梯平台。 | [`03_look_hero.py`](courtyard/03_look_hero.py) | 640 / 8 / 4 s |
| [04 · 棕榈投影](courtyard/04_look_hero.jpg) | 在画面外搭建棕榈叶，试验墙面和水面的碎影。 | [`04_look_hero.py`](courtyard/04_look_hero.py) | 640 / 8 / 2 s |
| [05 · 陶罐和灰泥](courtyard/05_final_hero.jpg) | 调整陶罐轮廓、口沿和灰泥颗粒。 | [`05_final_hero.py`](courtyard/05_final_hero.py) | 960 / 12 / 4 s |
| [06 · 检查大图](courtyard/06_final_hero.jpg) | 大图暴露了楼梯根部的黑缝。 | [`06_final_hero.py`](courtyard/06_final_hero.py) | 1600 / 40 / 35 s |
| [07 · 补齐池沿](courtyard/07_look_hero.jpg) | 补齐池边压顶，重排石块和接缝，修正树影位置。 | [`07_look_hero.py`](courtyard/07_look_hero.py) | 832 / 12 / 3 s |
| [08 · 上一版成片](courtyard/08_final_hero.jpg) | 保存上版作品集画面。拱廊后方缺少空间层次。 | [`08_final_hero.py`](courtyard/08_final_hero.py) | 1600 / 40 / 21 s |
| [09 · 雪松木门](courtyard/09_look_hero.jpg) | 加深门廊，加入木门、门钉、叩环、吊灯、檐木和石质踏面。 | [`09_look_hero.py`](courtyard/09_look_hero.py) | 896 / 12 / 5 s |
| [10 · 水面折射](courtyard/10_look_hero.jpg) | 改用有起伏的网格折射青瓷马赛克，在砖面材质中模拟焦散，补木门反射光。 | [`10_look_hero.py`](courtyard/10_look_hero.py) | 960 / 16 / 7 s |
| [11 · 三角梅试种](courtyard/11_look_hero.jpg) | 测试花冠、透光苞片和影子。有些叶片没有连到枝条上。 | [`11_look_hero.py`](courtyard/11_look_hero.py) | 1024 / 16 / 9 s |
| [12 · 枝条与釉砖](courtyard/12_look_hero.jpg) | 将叶柄接回枝条，补种植穴和落花，在楼梯立面嵌入釉砖。 | [`12_look_hero.py`](courtyard/12_look_hero.py) | 1088 / 16 / 11 s |
| [13 · 近景棕榈](courtyard/13_look_hero.jpg) | 细化龙舌兰叶缘和叶柄，降低釉砖饱和度，试加三片近景棕榈叶。 | [`13_look_hero.py`](courtyard/13_look_hero.py) | 1152 / 20 / 14 s |
| [14 · 水痕和斜阳](courtyard/14_look_hero.jpg) | 保留一片近景棕榈叶，修正树脚接地。给墙脚加潮痕，补阶灯、水面反光和石板缝。 | [`14_look_hero.py`](courtyard/14_look_hero.py) | 1152 / 20 / 19 s |
| [15 · 最终成片](../courtyard.jpg) | 保留上一轮机位，轻调釉砖粗糙度、环境补光和暗角，按 2560 × 1440、64 采样上限出图。 | [`15_final_hero.py`](courtyard/15_final_hero.py) | 2560 / 64 / 250 s |

[© Raymond8196 · 展示图片版权](../COPYRIGHT.md)
