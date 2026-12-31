# 雪山与庭院 · 逐轮渲染手记

[English](README.md) · [项目首页](../../../README.zh-CN.md)

在本地打开[雪山](index.html#alpine-zh)或[庭院](index.html#courtyard-zh)的中文回放。默认左边是上一版作品集的图，右边是新成片。在「局部」菜单选取岩层、云雾、地砖或盆栽可同步放大两侧。用下拉菜单选左图，点缩略图换右图。部分轮次调整过构图。下表中的轮次可打开 JPEG，文件名可查看当时的完整脚本。计时不含看图和改代码。

## 从这五组对比看起

两组共 48 轮，每轮都有对应的场景脚本和 JPEG。下表每行只看一个部位。前两列打开对比图，最后一列打开修改后的源码。

| 较早版本 | 较晚版本 | 观察位置 | 源码 |
|---|---|---|---|
| [雪山 21](alpine/21_final_hero.jpg) | [雪山 22](alpine/22_look_hero.jpg) | 主峰暗面上，长而平行的岩纹在哪里被截断？ | [`22_look_hero.py`](alpine/22_look_hero.py) |
| [雪山 23](alpine/23_look_hero.jpg) | [雪山 27](../alpine.jpg) | 沿右侧山肩看云雾的高度，以及云隙中露出的山谷。 | [`27_final_hero.py`](alpine/27_final_hero.py) |
| [庭院 15](courtyard/15_final_hero.jpg) | [庭院 16](courtyard/16_look_hero.jpg) | 看池边洞石的板长、分缝和右下方露出的空槽。 | [`16_look_hero.py`](courtyard/16_look_hero.py) |
| [庭院 15](courtyard/15_final_hero.jpg) | [庭院 18](courtyard/18_look_hero.jpg) | 看画面左上角的枝叶轮廓和它们遮住的花丛。 | [`18_look_hero.py`](courtyard/18_look_hero.py) |
| [庭院 20](courtyard/20_final_hero.jpg) | [庭院 21](../courtyard.jpg) | 放大右侧芦荟叶尖、陶盆底部水痕和地面横缝。 | [`21_final_hero.py`](courtyard/21_final_hero.py) |

## 场景与重渲染

雪山使用压缩尺度的三维地形。第 14 轮移去雾片检查裸岩，第 15 轮开始让光穿过山谷中的三维云体，第 18 轮另加一团从峰顶吹散的雪。第 22 轮开始用不等距的断裂切开岩壁，第 23 轮加入坡面汇流。从第 24 轮起，云雾的抬升由山体高度场控制。庭院逐块铺设洞石，枝叶由网格构成。水面用起伏网格折射池底砖，焦散亮纹由砖面着色器近似。两个地点都是虚构场景。

雪山从第 14 轮、庭院从第 16 轮起在 Linux 和 RTX 3070 上使用 `gpu=optix` 渲染。早期轮次使用 CPU。省略该参数可以用 CPU 重渲染，耗时和细微噪点因设备而异。

按照[首页](../../../README.zh-CN.md)安装依赖，在仓库根目录运行下面的命令即可重渲染。各轮的画面宽度和采样上限见下表。

```bash
python run.py docs/gallery/studies/alpine/07_look_hero.py stage=look w=960 spp=18 lang=zh-CN
python run.py docs/gallery/studies/courtyard/12_look_hero.py stage=look w=1088 spp=16 lang=zh-CN
```

<a name="alpine"></a>

## 雪山破晓

[本地对比](index.html#alpine-zh) · [最终脚本](../../../scenes/alpine.py)

| 上版 | 新版 |
|---|---|
| ![21](alpine/21_final_hero.jpg) | ![27](../alpine.jpg) |

| 轮次 | 修改与观察 | 源码 | 宽度 / 采样上限 / 耗时 |
|---|---|---|---|
| [01 · 山体初稿](alpine/01_look_hero.jpg) | 第一版山脚出现断层，天空偏橙，前后山体难以分辨。 | [`01_look_hero.py`](alpine/01_look_hero.py) | 640 / 8 / 6 s |
| [02 · 修补山脚](alpine/02_look_hero.jpg) | 封住地形边界，分开远近山脊，抬高雪线明暗对比。 | [`02_look_hero.py`](alpine/02_look_hero.py) | 640 / 8 / 6 s |
| [03 · 延展坡面](alpine/03_final_hero.jpg) | 延长朝向相机的坡面，消除山脚竖直的切口。 | [`03_final_hero.py`](alpine/03_final_hero.py) | 960 / 12 / 12 s |
| [04 · 首版成片](alpine/04_final_hero.jpg) | 加入细碎地形和侧光，保留首版作品集使用的画面。 | [`04_final_hero.py`](alpine/04_final_hero.py) | 1600 / 40 / 85 s |
| [05 · 重建山脊](alpine/05_look_hero.jpg) | 用不对称岩面搭起群峰，沿坡向刻沟。雪量由坡度、海拔和积雪洼地控制。 | [`05_look_hero.py`](alpine/05_look_hero.py) | 832 / 10 / 6 s |
| [06 · 加厚积雪](alpine/06_look_hero.jpg) | 第 5 轮岩面占比过高。扩大雪面，扭转主脊，旋转日出侧光，山顶开始有受光面。 | [`06_look_hero.py`](alpine/06_look_hero.py) | 896 / 12 / 6 s |
| [07 · 山腰云带](alpine/07_look_hero.jpg) | 用画外山体遮住低处的阳光，试加五层程序雾。雾过于均匀，遮住了山腰。 | [`07_look_hero.py`](alpine/07_look_hero.py) | 960 / 18 / 9 s |
| [08 · 打开中景](alpine/08_look_hero.jpg) | 压低云带，减弱不透明度，增加岩壁细节，试冷色天空。 | [`08_look_hero.py`](alpine/08_look_hero.py) | 1024 / 18 / 12 s |
| [09 · 风蚀与碎岩](alpine/09_look_hero.jpg) | 将局部法线、风蚀纹理和岩层裂隙纳入积雪分布，用前景暗山衬托主峰。 | [`09_look_hero.py`](alpine/09_look_hero.py) | 1152 / 24 / 19 s |
| [10 · 调整取景](alpine/10_look_hero.jpg) | 提高网格密度，增加高层云，把焦距从 39 毫米调到 41 毫米。 | [`10_look_hero.py`](alpine/10_look_hero.py) | 1280 / 24 / 25 s |
| [11 · 冷暖分层](alpine/11_look_hero.jpg) | 减少雪面碎点，给远山增加空气透视。天顶出现一条太整齐的深色带。 | [`11_look_hero.py`](alpine/11_look_hero.py) | 1120 / 16 / 26 s |
| [12 · 调整云缘](alpine/12_look_hero.jpg) | 弱化深色带，让云隙透出暖光，比较峰顶受光面和谷底的明暗差。 | [`12_look_hero.py`](alpine/12_look_hero.py) | 1152 / 16 / 36 s |
| [13 · 第一次精修](alpine/13_final_hero.jpg) | 沿用第 12 轮的 41 毫米视角、山体和天光，按 2560 × 1440、64 采样上限渲染。 | [`13_final_hero.py`](alpine/13_final_hero.py) | 2560 / 64 / 275 s |
| [14 · 裸岩检查](alpine/14_look_hero.jpg) | 撤下雾片，在地形上切出倾斜层理和交错裂缝。暗壁层纹太齐，峰顶留雪不足。 | [`14_look_hero.py`](alpine/14_look_hero.py) | 1152 / 24 / 8 s |
| [15 · 谷地积云](alpine/15_look_hero.jpg) | 给沟槽补雪，改用三维体积散射。云体太厚，西侧遮光物在云上留下笔直的分界。 | [`15_look_hero.py`](alpine/15_look_hero.py) | 1152 / 24 / 11 s |
| [16 · 云隙与山口](alpine/16_look_hero.jpg) | 降低云的覆盖率，在下方加入冷雾，让阳光穿过画面外起伏的山口。 | [`16_look_hero.py`](alpine/16_look_hero.py) | 1280 / 32 / 12 s |
| [17 · 侵蚀支沟](alpine/17_look_hero.jpg) | 细分主峰地形，沿山体刻出次级沟槽。缩短体积步长后云顶更清楚，云带仍过平。 | [`17_look_hero.py`](alpine/17_look_hero.py) | 1280 / 40 / 24 s |
| [18 · 峰顶风雪](alpine/18_look_hero.jpg) | 从地形最高点生成顺风的冰晶体积，错开云底高度。吹雪在亮天前几乎看不见。 | [`18_look_hero.py`](alpine/18_look_hero.py) | 1440 / 48 / 33 s |
| [19 · 冷天光与碎冰](alpine/19_look_hero.jpg) | 提亮暗壁小岩架上的碎冰，加入风切云丝，压冷天顶。吹雪过浓，右端出现截断感。 | [`19_look_hero.py`](alpine/19_look_hero.py) | 1600 / 48 / 46 s |
| [20 · 吹雪消散](alpine/20_look_hero.jpg) | 让吹雪沿背风坡逐渐消散，增加三维云团边缘的孔隙和起伏，保留山脚的冷雾。 | [`20_look_hero.py`](alpine/20_look_hero.py) | 1408 / 40 / 49 s |
| [21 · 上版成片](alpine/21_final_hero.jpg) | 主峰网格增至 3280 × 1712，略提高吹雪的可见度。以 64 采样为上限检查岩壁、积雪和云隙。 | [`21_final_hero.py`](alpine/21_final_hero.py) | 2560 / 64 / 133 s |
| [22 · 错动断裂](alpine/22_look_hero.jpg) | 移去网格和材质中重复的等距层纹，用两组不连续裂隙分割岩面。保留第 21 轮的云雾，观察暗壁变化。 | [`22_look_hero.py`](alpine/22_look_hero.py) | 1408 / 24 / 26 s |
| [23 · 汇流冲沟](alpine/23_look_hero.jpg) | 按坡面高差分配融水，刻出汇流冲沟。沟中留雪过多，在暗壁上形成过长的白线。 | [`23_look_hero.py`](alpine/23_look_hero.py) | 1440 / 28 / 29 s |
| [24 · 依地形抬升](alpine/24_look_hero.jpg) | 减浅雪沟，用地形网格生成高度图，让雾在迎风坡抬升。右侧云层连成了一条厚灰带。 | [`24_look_hero.py`](alpine/24_look_hero.py) | 1440 / 28 / 33 s |
| [25 · 云缘与云隙](alpine/25_look_hero.jpg) | 让不同高度的气流卷起云缘，在云团之间留出空隙。山腰暖雾遮住部分岩壁。 | [`25_look_hero.py`](alpine/25_look_hero.py) | 1440 / 32 / 46 s |
| [26 · 侧向岩架](alpine/26_look_hero.jpg) | 用逐渐变薄的斜向岩架截断长岩壁，增加矿物色差，减淡贴坡雾。左侧几处岩架落差过大。 | [`26_look_hero.py`](alpine/26_look_hero.py) | 1600 / 32 / 47 s |
| [27 · 破晓成片](../alpine.jpg) | 收小岩架落差，增加远山细分。主峰使用 3392 × 1760 网格，保留从迎风坡抬升的薄雾和下方冷云。 | [`27_final_hero.py`](alpine/27_final_hero.py) | 2560 / 64 / 168 s |

<a name="courtyard"></a>

## 花影庭院

[本地对比](index.html#courtyard-zh) · [最终脚本](../../../scenes/courtyard.py)

| 上版 | 新版 |
|---|---|
| ![15](courtyard/15_final_hero.jpg) | ![21](../courtyard.jpg) |

| 轮次 | 修改与观察 | 源码 | 宽度 / 采样上限 / 耗时 |
|---|---|---|---|
| [01 · 初始布局](courtyard/01_look_hero.jpg) | 以赤陶色拱墙、楼梯和水池确定比例。龙舌兰缺少叶片材质。 | [`01_look_hero.py`](courtyard/01_look_hero.py) | 640 / 8 / 1 s |
| [02 · 叶片着色](courtyard/02_look_hero.jpg) | 补上叶片材质，检查花盆和楼梯间距。 | [`02_look_hero.py`](courtyard/02_look_hero.py) | 640 / 8 / 1 s |
| [03 · 修正楼梯](courtyard/03_look_hero.jpg) | 处理右侧楼梯与拱门重叠的问题，整理楼梯平台。 | [`03_look_hero.py`](courtyard/03_look_hero.py) | 640 / 8 / 4 s |
| [04 · 棕榈投影](courtyard/04_look_hero.jpg) | 在画面外搭建棕榈叶，试验墙面和水面的碎影。 | [`04_look_hero.py`](courtyard/04_look_hero.py) | 640 / 8 / 2 s |
| [05 · 陶罐和灰泥](courtyard/05_final_hero.jpg) | 调整陶罐轮廓、口沿和灰泥颗粒。 | [`05_final_hero.py`](courtyard/05_final_hero.py) | 960 / 12 / 4 s |
| [06 · 检查大图](courtyard/06_final_hero.jpg) | 大图暴露了楼梯根部的黑缝。 | [`06_final_hero.py`](courtyard/06_final_hero.py) | 1600 / 40 / 35 s |
| [07 · 补齐池沿](courtyard/07_look_hero.jpg) | 补齐池边压顶，重排石块和接缝，修正树影位置。 | [`07_look_hero.py`](courtyard/07_look_hero.py) | 832 / 12 / 3 s |
| [08 · 首版成片](courtyard/08_final_hero.jpg) | 保存首版作品集画面。拱廊后方缺少空间层次。 | [`08_final_hero.py`](courtyard/08_final_hero.py) | 1600 / 40 / 21 s |
| [09 · 雪松木门](courtyard/09_look_hero.jpg) | 加深门廊，加入木门、门钉、叩环、吊灯、檐木和石质踏面。 | [`09_look_hero.py`](courtyard/09_look_hero.py) | 896 / 12 / 5 s |
| [10 · 水面折射](courtyard/10_look_hero.jpg) | 改用有起伏的网格折射青瓷马赛克，在砖面材质中模拟焦散，补木门反射光。 | [`10_look_hero.py`](courtyard/10_look_hero.py) | 960 / 16 / 7 s |
| [11 · 三角梅试种](courtyard/11_look_hero.jpg) | 测试花冠、透光苞片和影子。有些叶片没有连到枝条上。 | [`11_look_hero.py`](courtyard/11_look_hero.py) | 1024 / 16 / 9 s |
| [12 · 枝条与釉砖](courtyard/12_look_hero.jpg) | 将叶柄接回枝条，补种植穴和落花，在楼梯立面嵌入釉砖。 | [`12_look_hero.py`](courtyard/12_look_hero.py) | 1088 / 16 / 11 s |
| [13 · 近景棕榈](courtyard/13_look_hero.jpg) | 细化龙舌兰叶缘和叶柄，降低釉砖饱和度，试加三片近景棕榈叶。 | [`13_look_hero.py`](courtyard/13_look_hero.py) | 1152 / 20 / 14 s |
| [14 · 水痕和斜阳](courtyard/14_look_hero.jpg) | 保留一片近景棕榈叶，修正树脚接地。给墙脚加潮痕，补阶灯、水面反光和石板缝。 | [`14_look_hero.py`](courtyard/14_look_hero.py) | 1152 / 20 / 19 s |
| [15 · 上版成片](courtyard/15_final_hero.jpg) | 保留上一轮机位，轻调釉砖粗糙度、环境补光和暗角，按 2560 × 1440、64 采样上限出图。 | [`15_final_hero.py`](courtyard/15_final_hero.py) | 2560 / 64 / 250 s |
| [16 · 洞石铺装](courtyard/16_look_hero.jpg) | 按不同板长重铺地面，加孔隙、灰浆和窄倒角，减弱池底砖缝。右下角露出一条空槽。 | [`16_look_hero.py`](courtyard/16_look_hero.py) | 1280 / 24 / 8 s |
| [17 · 陶盆与植株](courtyard/17_look_hero.jpg) | 封住池沿空槽。左边种橄榄，右边组合高低不同的芦荟，重做陶盆翻边、土面和盐渍。 | [`17_look_hero.py`](courtyard/17_look_hero.py) | 1440 / 32 / 11 s |
| [18 · 前景枝条](courtyard/18_look_hero.jpg) | 用三维橄榄枝替换棕榈叶，改变叶片朝向和焦外虚化。近景枝条遮住了部分花丛。 | [`18_look_hero.py`](courtyard/18_look_hero.py) | 1280 / 32 / 10 s |
| [19 · 斑驳树影](courtyard/19_look_hero.jpg) | 把枝叶移向画框外，给洞石加吸水痕。树影打散了地面亮斑，但台阶下方的阴影过重。 | [`19_look_hero.py`](courtyard/19_look_hero.py) | 1536 / 40 / 18 s |
| [20 · 全幅检查](courtyard/20_final_hero.jpg) | 疏开树影，清除残余棕榈叶，减淡盆身盐渍。放大看横缝仍不清晰，芦荟叶尖过于整齐。 | [`20_final_hero.py`](courtyard/20_final_hero.py) | 2560 / 64 / 49 s |
| [21 · 庭院成片](../courtyard.jpg) | 抬高灰浆，校正横缝，加上盆底浇水痕、老藤树皮与弯曲的芦荟叶槽。按 2560 × 1440 检查地面接触。 | [`21_final_hero.py`](courtyard/21_final_hero.py) | 2560 / 64 / 92 s |

[© Raymond8196 · 展示图片版权](../COPYRIGHT.md)
