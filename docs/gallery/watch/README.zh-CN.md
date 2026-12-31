# 机械表机芯 · 8 轮渲染

[English](README.md) · [项目首页](../../../README.zh-CN.md) · [最终脚本](../../../scenes/watch.py)

[![机械表机芯 · 8 轮渲染](../watch.jpg)](../watch.jpg)

一块手动上链机芯的背面。齿轮、游丝、宝石轴承和蓝钢螺丝都是单独建模的零件，主板直径 29 毫米。机芯是虚构设计，不对应任何品牌。没有下载模型或贴图，也没有对照实拍图。

第 7 轮的条纹问题最值得看：第 6 轮先把拉丝改细，条纹还在，说明问题不在材质。

![从灰模到成品](evolution.zh-CN.jpg)

第 4、6 轮是特写，其余使用同一个主机位。耗时是双核 CPU 上搭建和渲染的总时间，部分轮次与其他渲染同时进行。程序自检用的小图没有收录，编号已重排。

脚本是当时的原样快照。工具库此后有改动，重放的细节可能不同。重放时，将脚本复制为 `scenes/study.py`，再按表中参数运行。

```sh
python run.py scenes/study.py stage=look cam=balance w=1100 spp=48 lang=zh-CN
```

| 画面 | 脚本与参数 | 观察与修改 |
|---|---|---|
| ![01](img/watch-01.jpg) | [01 · clay / hero](source/watch-01.py.txt) · 900 px · 12 spp · 40 s | 先核对尺寸。虚化太重，大半个机芯是糊的。摆轮夹板太宽，挡住摆轮。 |
| ![02](img/watch-02.jpg) | [02 · look / hero](source/watch-02.py.txt) · 1100 px · 48 spp · 117 s | 收小光圈，改窄夹板，加上材质。抛光金属照出过亮的环境，画面严重过曝。 |
| ![03](img/watch-03.jpg) | [03 · look / hero](source/watch-03.py.txt) · 1100 px · 48 spp · 117 s | 灯光减到约五分之一，压暗环境。铜轮的拉丝太粗，像木纹。刻字太浅，宝石偏暗。 |
| ![04](img/watch-04.jpg) | [04 · look / balance](source/watch-04.py.txt) · 1100 px · 48 spp · 153 s | 拉丝变细，刻字加深，宝石提亮。推近检查游丝、螺丝和防震器。 |
| ![05](img/watch-05.jpg) | [05 · final / hero](source/watch-05.py.txt) · 1920 px · 160 spp · 1202 s | 第一版成品。大齿轮上有一排平行条纹，刻字被弹簧压住。 |
| ![06](img/watch-06.jpg) | [06 · look / ratchet](source/watch-06.py.txt) · 1000 px · 48 spp · 76 s | 把拉丝改得更细，条纹仍在。原因不在材质：大平面被切成细长三角形，平滑着色画出了每一条。 |
| ![07](img/watch-07.jpg) | [07 · look / hero](source/watch-07.py.txt) · 1100 px · 40 spp · 104 s | 平板零件的大面改为平面着色，条纹消失。大齿轮又显得太素。 |
| ![08](img/watch-08.jpg) | [08 · final / hero](source/watch-08.py.txt) · 1920 px · 110 spp · 777 s | 补回细旋纹，刻字让开弹簧。右上角的编号处在虚化区，仍看不清。 |

[© Raymond8196 · 展示图片版权](../COPYRIGHT.md)
