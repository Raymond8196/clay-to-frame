# 近看四个世界

[English](README.md) · [作品集](../README.zh-CN.md) · [25 秒短片](four-worlds.zh-CN.mp4) · [复拍命令](#reshoot)

下载完整仓库后打开[互动展厅](index.zh-CN.html)。点全景中的 **＋** 找近景，拖动分界线比较试拍与精修。代码城可以逐次回放提交，俯视图里每栋楼都能点。

这四组在精修阶段共存档 **42 轮渲染**，依次为 11、12、13 和 6 轮。轮次从各自的精修记录起算，未计入早期试拍、历史回放、单独补拍和渲染前报错。以下选取了改变建模决定的几处局部。图片为网页尺寸。

<a id="city"></a>
## 01　代码城

[![芯片上的 53 栋楼，前沿有一列轻轨](city/hero.jpg)](city/hero.jpg)

上一部短片里的相机有了地址。沿 [MAIN 站](city/extra.jpg)往上找，能看见 [rf.py 楼顶的 RF-35](city/detail.jpg)。机身、拨盘和镜头来自[原场景](../../../scenes/rf.py)。第 02 轮特写裁掉了楼名，拉远后相机和地址才同时入镜。第 04 到 06 轮把机顶的大块斑点换成细拉丝。

| 08 · RUN 楼顶的机房压住停机坪 | 09 · 同一位置，H 完整露出 |
|---|---|
| ![机房盖住了圆圈和 H](city/roof-08.jpg) | ![停机坪独占屋顶](city/roof-09.jpg) |

两套屋顶规则都挑中了 RUN。让停机坪和机房互斥后，用同机位、同采样的原图裁片复查。**生成一批零件时，要检查两套规则的交界处。**

[楼宇俯视图](city/map.jpg)对应 [`8fc8877`](https://github.com/Raymond8196/clay-to-frame/tree/8fc8877)。排除 `docs/`，53 个 Python 文件共 16,180 个物理行，含空行和注释。每 23 行一层，向上取整，空文件留一层。回放按第一父提交链的 53 个快照重建，38 种楼层配置各渲一次。只读取历史文件数据，使用同一版建筑模型。

[第 15 次提交](https://github.com/Raymond8196/clay-to-frame/commit/892192d)只是一次 Ruff 格式化，21 个文件就从 1,733 行涨到 8,903 行。楼高不能衡量工作量。按文件路径固定地块和随机序列后，仍有一栋没变的楼被误报。Blender 给同名物体自动编号时，集合顺序变了。改为按楼比较每个物体的变换、顶点、面材质索引和文字，忽略顺序，保留重复次数。

[建模脚本](../../../scenes/city.py) · [早期试拍](before/city.jpg) · [回放 53 次提交](index.zh-CN.html#city/history) · [点楼查文件](index.zh-CN.html#city/map)

<a id="memory"></a>
## 02　1999 年的最后一分钟

[![窗外烟花已经升起，安装程序停在 99%](memory/hero.jpg)](memory/hero.jpg)

[任务栏](memory/extra.jpg)显示 23:59，安装还差 1%。红软盘上写着「MY FIRST GAME / DO NOT ERASE!」。标签上的小火箭，也画在桌子另一端的游戏草稿里。

| 02 · 滑盖上有一团深色斑点 | 11 · 拉丝金属上留下一道连贯的高光 |
|---|---|
| [![软盘试拍](memory/study.jpg)](memory/study.jpg) | [![软盘标签、小火箭和记号笔](memory/detail.jpg)](memory/detail.jpg) |

第 03 轮键帽已经成形，印字却陷在里面。抬高字面后，在第 10 轮的原尺寸主图上重新读字。显像管也要从侧面检查，凸面玻璃嵌在内凹边框里。**特写看材质与接触，退回全景再查文字和线索能否读懂。**

重开工程核对了 104 颗键帽、3 台相机、2 张内嵌图像。屏幕和窗外烟花由脚本生成，远景使用针对当前机位布置的平面。换到窗外拍摄需要另建背景。

[建模脚本](../../../scenes/memory.py) · [早期试拍](before/memory.jpg) · [看软盘](index.zh-CN.html#memory/detail)

<a id="whale"></a>
## 03　灯城夜邮

[![机械鲸背着亮灯的邮局在云海中夜航](whale/hero.jpg)](whale/hero.jpg)

凌晨两点二十分，[钟楼下的邮局](whale/extra.jpg)还亮着灯。[黑猫](whale/detail.jpg)坐在包裹上。第 05 轮中景揭出了塔身上的褐色横条，原来两栋建筑占了同一块地。第 06 轮清掉重复建筑，第 11 轮保留钟楼和邮局同框的视角，让人找得到猫在哪里。

| 08 · 留意右侧压在铜箍上的亮窗 | 12 · 分舱排窗后，窗框与铜箍分开 |
|---|---|
| ![旧阵列穿过竖向分缝](whale/ribs-08.jpg) | ![调整后的同一段外壳](whale/ribs-12.jpg) |

第 08、09 轮夜景和晨光都被退回。34 扇舷窗里有 8 扇离箍条太近。**先从每段两端扣掉窗半径和箍条半宽，再排窗。** 这次所需轴向间距为 0.114 个场景单位，最小值从 0.002 增至 0.1225，窗数不变。这个数值只适用于这副外壳。

[晨光版](whale/dawn.jpg)的时钟走到 10:08。两次建场使用同一脚本，57 mm 主相机矩阵一致。排除天幕后，4,222 个网格物体中有 4,220 个的顶点和世界矩阵相同，差异是两根表针。此次比较未覆盖材质、灯光或拓扑。天幕为正面构图设计，机械鲸没有运动绑定。

[建模脚本](../../../scenes/whale.py) · [早期试拍](before/whale.jpg) · [拖动比较昼夜](index.zh-CN.html#whale/pair)

<a id="liner"></a>
## 04　泰坦尼克号剖面

[![右舷敞开，门厅下方露出锅炉房](liner/hero.jpg)](liner/hero.jpg)

从[合拢的船身](liner/closed.jpg)移开右舷，顺着双层门厅的大钟向下看，能找到成排的锅炉。[斜俯视角](liner/extra.jpg)能看到救生艇和烟囱内壁。展柜模型的舱室比例与布局经过艺术化处理，未按史料复原。

| 04 · 分针压住 II，锅炉底部出画 | 补拍 · 缩短指针、移开廊柱并拉远 |
|---|---|
| [![旧门厅和被裁切的炉身](liner/study.jpg)](liner/study.jpg) | [![刻度分开，锅炉底座入镜](liner/detail.jpg)](liner/detail.jpg) |

开合对照来自同一份工程、同一台相机。切换 `00 • Starboard cover` 集合的视口与渲染开关即可控制 558 个对象。第一次重开时，8 块隐藏外板被误判为移位。**先保存局部变换，显示整组盖板并刷新依赖图，再取世界矩阵基准。** 在相同可见状态下复核，原有 7,635 个对象的变换都保持一致。切口前端仍有两处短反光。

[建模脚本](../../../scenes/liner.py) · [早期试拍](before/liner.jpg) · [拖动开合](index.zh-CN.html#liner/pair)

<a id="reshoot"></a>
## 在本机复拍

按[快速开始](../../../README.zh-CN.md#在本机跑示例)安装依赖并激活环境，在仓库根目录运行。以下命令出小样。需要可编辑工程时，在命令末尾加 `blend=out/自己的文件名.blend`，每版使用不同文件名。

```bash
python run.py scenes/city.py stage=look cam=roof w=960 spp=8 gpu=auto lang=zh-CN
python run.py scenes/memory.py stage=look cam=disk w=960 spp=8 gpu=auto lang=zh-CN
python run.py scenes/whale.py stage=look cam=dawn w=960 spp=8 gpu=auto lang=zh-CN
python run.py scenes/liner.py stage=look cam=closed w=960 spp=8 gpu=auto lang=zh-CN
```

四组均可用 `cam=hero` 拍主图。代码城还可以拍 `platform`，电脑可拍 `screen`，鲸城可拍 `observatory` 和 `detail`，邮轮可拍 `detail`。脚本内固定了代码城的最后一帧数据。俯视索引与船首斜俯视使用单独补拍的机位。原片用 Blender 5.3.1、Cycles 和 Apple Metal 渲染，另有脚本后期。四组均未对照特定实拍照片。

[建模前的检查项](../../../references/pitfalls.md#多机位与成组建模) · [图片与视频版权](../COPYRIGHT.md)
