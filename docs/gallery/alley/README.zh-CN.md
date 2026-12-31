# 雨后夜晚小巷 · 7 轮渲染

[English](README.md) · [项目首页](../../../README.zh-CN.md) · [最终脚本](../../../scenes/alley.py)

[![雨后夜晚小巷 · 7 轮渲染](../alley.jpg)](../alley.jpg)

一条刚下过雨的后街。墙面、卷帘门、空调、电线、自行车和招牌都由代码搭建，店名全部虚构。没有下载模型或贴图，也没有对照实拍图。

第 4 轮已经是一版成品，但太干净。第 6、7 轮加入的窗帘、小广告、菜单和落叶，让街道有了使用过的痕迹。

![从灰模到成品](evolution.zh-CN.jpg)

第 5 轮是面馆近景，其余使用同一个主机位。招牌需要系统里有中文字体，脚本会查找 Linux、macOS 和 Windows 的常见位置，目前只在 Linux 上测过。耗时是双核 CPU 上搭建和渲染的总时间，部分轮次与其他渲染同时进行。程序自检用的小图没有收录，编号已重排。

脚本是当时的原样快照。工具库此后有改动，重放的细节可能不同。重放时，将脚本复制为 `scenes/study.py`，再按表中参数运行。

```sh
python run.py scenes/study.py stage=look cam=shop w=900 spp=32 lang=zh-CN
```

| 画面 | 脚本与参数 | 观察与修改 |
|---|---|---|
| ![01](img/alley-01.jpg) | [01 · clay / hero](source/alley-01.py.txt) · 900 px · 12 spp · 33 s | 先定机位和两侧店铺的分段。立牌挡住了面馆门口。 |
| ![02](img/alley-02.jpg) | [02 · look / hero](source/alley-02.py.txt) · 1100 px · 64 spp · 326 s | 加上材质、灯牌和湿地面。招牌字太小，又被灯光冲掉。远处店面是一整块青色。 |
| ![03](img/alley-03.jpg) | [03 · look / hero](source/alley-03.py.txt) · 1100 px · 48 spp · 241 s | 字放大，灯箱减半，拆细远处店面，增加积水。霓虹牌挡住黄色招牌，霓虹字糊成一团。 |
| ![04](img/alley-04.jpg) | [04 · final / hero](source/alley-04.py.txt) · 1600 px · 96 spp · 1227 s | 第一版成品。画面太干净，像游戏。灯笼和窗户是均匀的亮块，霓虹字背后有块黑板。 |
| ![05](img/alley-05.jpg) | [05 · look / shop](source/alley-05.py.txt) · 900 px · 32 spp · 115 s | 推近看面馆。店内细节近看成立，但主机位几乎看不到。 |
| ![06](img/alley-06.jpg) | [06 · look / hero](source/alley-06.py.txt) · 1100 px · 40 spp · 219 s | 撤掉黑板，灯笼调暗并写字，窗户加窗帘，贴广告和菜单，加汤锅蒸汽和落叶。画面略暗，霓虹字与后面的招牌重叠。 |
| ![07](img/alley-07.jpg) | [07 · final / hero](source/alley-07.py.txt) · 1600 px · 96 spp · 1052 s | 提亮，移开后面的招牌。右下角仍偏暗，小广告上的字看不清。 |

[© Raymond8196 · 展示图片版权](../COPYRIGHT.md)
