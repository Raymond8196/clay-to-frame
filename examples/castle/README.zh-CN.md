# 无头 Blender 城堡

[English](README.md) · [项目首页](../../README.zh-CN.md)

这个早期示例使用独立的构建和显影脚本。按[快速开始](../../README.zh-CN.md#快速开始)安装并激活 Python 3.13 环境，再从仓库根目录执行 `cd examples/castle`。原始测试使用 bpy 5.3.1 和 CPU。

## 渲染

    ./r.sh wide  wide  960 16 az=-77 el=13.5 sun=9 sky=.075 cb=.52 haze=.65 -- ev=.6     # 快速预览
    ./r.sh final wide 1920 64 az=-77 el=13.5 sun=9 sky=.075 cb=.52 haze=.65 -- ev=.6     # 成品
    ./r.sh close close 1920 48 az=-77 el=13.5 sun=9 sky=.075 cb=.52 haze=.65 -- ev=.95   # 近景

参数依次为输出名、机位（wide / close / keep）、宽度、采样数。加 `clay=1` 出灰模，加 `blend=文件名.blend` 另存工程。

| 文件 | 作用 |
|---|---|
| lib.py | 噪声、逐块砌石、圆角石块 |
| mats.py | 石墙、岩石、水面等程序材质，以及空气透视 |
| build.py | 塔楼、城墙、窗、城垛、瓦屋顶等构件 |
| castle.py | 城堡布局、岩岛、植被、远山、灯光、相机 |
| post.py | 辉光、暗角、颗粒、AgX 输出 |
| before.py | 用于对照的基础几何体版本 |
