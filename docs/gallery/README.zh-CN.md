# ClayToFrame 作品集

[English](README.md) · [项目首页](../../README.zh-CN.md) · [离线交互版](../index.zh-CN.html) · [宣传素材](PRESS.zh-CN.md)

## 近看四个世界

点击作品看近景、返修对照和对应的 Blender 建模脚本。

| | |
|---|---|
| [![芯片上的城市，楼顶有一台微型旁轴相机](worlds/city/hero.jpg)](worlds/README.zh-CN.md#city)<br>**[代码城](worlds/README.zh-CN.md#city)**<br>在 rf.py 楼顶找上一部短片里的相机 | [![烟花下的显像管电脑与红色软盘](worlds/memory/hero.jpg)](worlds/README.zh-CN.md#memory)<br>**[1999 年的最后一分钟](worlds/README.zh-CN.md#memory)**<br>23:59，安装卡在 99%。软盘里存着什么？ |
| [![机械鲸背着亮灯的钟楼和邮局穿过云海](worlds/whale/hero.jpg)](worlds/README.zh-CN.md#whale)<br>**[灯城夜邮](worlds/README.zh-CN.md#whale)**<br>凌晨两点二十分，谁在鲸背上守夜？ | [![陈列台上的邮轮敞开三层船舱](worlds/liner/hero.jpg)](worlds/README.zh-CN.md#liner)<br>**[泰坦尼克号剖面](worlds/README.zh-CN.md#liner)**<br>移开右舷，从大钟看到锅炉房 |

[看 25 秒短片](worlds/four-worlds.zh-CN.mp4) · [四组返修对照与复拍命令](worlds/README.zh-CN.md) · [本地互动展厅](worlds/index.zh-CN.html)

## 可以复查的改拍

- [一份 RF-35 工程，四个机位](rf/README.zh-CN.md#four-shots) · [灰模到成片](rf/build.jpg) · [胶卷返修](rf/film-fix.jpg)
- [钟表店从 10:10 到 4:40](clock/README.zh-CN.md) · 12 轮搭建、双面挂钟和重渲对照
- [红陶茶具的一句话需求](tea/README.zh-CN.md) · 两版灰模、杯沿特写和两张候选图
- [雨天窗边](rain.jpg) · [玻璃上的雨滴](rain_drops.jpg) · [同一场景的四个机位设置](../../scenes/rain.py)

## 潮汐花火

[![海上烟花与沙滩上的彩色水光](fireworks.jpg)](fireworks.jpg)

[场景脚本](../../scenes/fireworks.py) · 2560 × 1600 · 56 spp。11 轮渲染含两版灰模。第 09 轮退回后，调整了火星边缘、花心亮度和碎贝与沙面的接触。烟雾和近似反光为当前机位设计。参考[海上烟花照片](https://commons.wikimedia.org/wiki/File:DSC_6222_Dazzling_fireworks_explode_over_the_water_casting_colorful_reflections_across_the_night_sea.jpg)观察光色，未用作贴图。

## 六项场景研究

点图片看大图，点文件名看源码。雪山和庭院以 2560 × 1440 渲染，其余四张为 1600 × 900，脚本旁标注了采样上限。

| | |
|---|---|
| [![七号气闸 · 拉丝钢与冷暖灯带](airlock.jpg)](airlock.jpg)<br>**七号气闸 · 拉丝钢与冷暖灯带** · [`airlock.py`](../../scenes/airlock.py) · 48 spp | [![雨后大丽花 · 透光花瓣与露珠](dahlia.jpg)](dahlia.jpg)<br>**雨后大丽花 · 透光花瓣与露珠** · [`dahlia.py`](../../scenes/dahlia.py) · 64 spp |
| [![破晓 · 雪线与岩层](alpine.jpg)](alpine.jpg)<br>**破晓 · 雪线与岩层** · [`alpine.py`](../../scenes/alpine.py) · 64 spp · [27 轮记录](studies/README.zh-CN.md#alpine) | [![琥珀 · 棱纹玻璃与香水](amber.jpg)](amber.jpg)<br>**琥珀 · 棱纹玻璃与香水** · [`amber.py`](../../scenes/amber.py) · 64 spp |
| [![轨道 · 292 片金属薄片](orbit.jpg)](orbit.jpg)<br>**轨道 · 292 片金属薄片** · [`orbit.py`](../../scenes/orbit.py) · 64 spp | [![花影庭院 · 灰泥拱廊与水波](courtyard.jpg)](courtyard.jpg)<br>**花影庭院 · 灰泥拱廊与水波** · [`courtyard.py`](../../scenes/courtyard.py) · 64 spp · [21 轮记录](studies/README.zh-CN.md#courtyard) |

## 早期实验

[旁轴相机的 4 轮布光实验](replay/index.zh-CN.html) · [双反相机的 10 轮建模记录](twin/README.zh-CN.md)

[城堡实验](../../examples/castle/README.zh-CN.md)早于当前框架，独立运行。

| 基础形体 | 重建后 |
|---|---|
| ![城堡初稿](castle_before.jpg) | ![城堡重建](castle.jpg) |

| | |
|---|---|
| ![相机](camera.jpg) [`scenes/camera.py`](../../scenes/camera.py) | ![柠檬](lemons.jpg) [`scenes/lemons.py`](../../scenes/lemons.py) |
| ![蘑菇](mushrooms.jpg) [`scenes/mushrooms.py`](../../scenes/mushrooms.py) | ![咖啡厅](cafe.jpg) [`scenes/cafe.py`](../../scenes/cafe.py) |
| ![雨天窗边](rain.jpg) [`scenes/rain.py`](../../scenes/rain.py) | ![水珠](rain_drops.jpg) [`scenes/rain.py cam=drops`](../../scenes/rain.py) |
| ![陶杯](mug.jpg) [`scenes/template.py`](../../scenes/template.py) | ![人头](head.jpg) [`scenes/head.py`](../../scenes/head.py)，**失败案例** |
