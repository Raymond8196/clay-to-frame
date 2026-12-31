# 晨光茶具 · 一句话到第 8 轮

[English](README.md) · [作品集](../README.zh-CN.md) · [项目首页](../../../README.zh-CN.md)

以下是实际测试使用的英文原句。中文首页提供了译文。

> Create a photorealistic product shot of a terracotta teapot with a curved handle, a matching cup of tea and a folded blue linen napkin on a pale oak table in soft morning window light.

[![第 8 轮的红陶茶具与灰模、杯沿特写](brief.zh-CN.jpg)](img/08.jpg)

从干净的源码副本开始，新会话按文档安装依赖，可复用本机下载缓存。测试约定了设备、轮次上限和留档要求。没有参考照片，需求方没有给出中途的美术反馈。第 7 轮渲染后验收中断，新会话在同一目录接手并完成第 8 轮。这个案例包含一次执行交接。

## 八轮实录

每轮链接到预览图和当时的入口脚本。表中列的是原始尺寸和采样上限。使用 Blender 5.3.1 和 Metal。

| 轮次 | 原始设置 | 观察与取舍 |
|---|---|---|
| [01 · 灰模](img/01.jpg) · [脚本](source/01_clay_hero.py) | 810 × 540 · 10 spp | 定下取景。壶柄悬空，壶嘴封死，餐巾像一块板。 |
| [02 · 灰模](img/02.jpg) · [脚本](source/02_clay_hero.py) | 810 × 540 · 10 spp | 接好壶柄，打开壶嘴，把餐巾折成四层。画面里壶嘴几乎挨到杯子。 |
| [03 · 主图](img/03.jpg) · [脚本](source/03_look_hero.py) | 990 × 660 · 14 spp | 抬高壶嘴，加上红陶、茶水、亚麻和橡木。茶杯里的窗光太抢眼。 |
| [04 · 特写](img/04.jpg) · [脚本](source/04_look_macro.py) | 870 × 580 · 18 spp | 拉近看杯沿和杯底，硬边反光盖住一半茶面。 |
| [05 · 主图](img/05.jpg) · [脚本](source/05_look_hero.py) | 990 × 660 · 14 spp | 移动窗光，加气泡和缝线，曝光提高 0.26 EV。条纹在每一折都重复。 |
| [06 · 特写](img/06.jpg) · [脚本](source/06_look_macro.py) | 870 × 580 · 18 spp | 收窄反光，只在顶层留条纹。气泡仍不明显。 |
| [07 · 候选](img/07.jpg) · [脚本](source/07_final_hero.py) | 1200 × 800 · 32 spp | 加深壶嘴，提高泡沫对比度。茶面后沿出现像砂砾的黑点，退回返修。 |
| [08 · 候选](img/08.jpg) · [脚本](source/08_final_hero.py) | 1200 × 800 · 32 spp | 移除泡沫几何体，保留琥珀色水线和窗光。选用此稿。 |

第 07、08 轮的构图、曝光和采样上限一致。壶嘴接缝偏硬，餐巾折痕过于均匀。这个模型只验证过产品照，未测试真实倒水。
