# VELA 66 · 双反相机的 10 轮渲染

[English](README.md) · [项目首页](../../../README.zh-CN.md) · [交互回放](index.zh-CN.html)

从空场景开始，为 VELA 66 设计双镜头反光相机。创作者此前看过旧版旁轴脚本，本次实验只带入共用工具库和渲染入口，没有重新打开或导入旧脚本，也没有复用现成相机模型、下载素材或对照实拍图。

下载仓库后在本地打开[中文回放](index.zh-CN.html)。拖动分隔线对照两张图，也可以切换左图或点缩略图查看一整张。第 8、9 轮是特写，另外 8 轮使用同一个主机位。耗时包含 CPU 建模和渲染时间。每轮都保留了脚本和观察，页面展示 JPEG 预览。

重放第 9 轮时，将表中对应的脚本复制到仓库里的 `scenes/study.py`，再从仓库根目录运行以下命令。其他轮次请按表中参数替换。

```sh
python run.py scenes/study.py stage=look cam=detail w=704 spp=24 lang=zh-CN
```

| 画面 | 脚本与参数 | 观察与修改 |
|---|---|---|
| ![01](img/twin-01.jpg) | [01 · clay / hero](source/twin-01.py.txt) · 640 px · 8 spp · 2 s | 从空场景搭建机身、上下镜筒、对焦轮和取景罩，先检查比例及落地情况。 |
| ![02](img/twin-02.jpg) | [02 · clay / hero](source/twin-02.py.txt) · 640 px · 8 spp · 2 s | 首轮把弧度传给了使用角度的 geo.put，三个圆柱全朝上。改成 90 度，并把顶部实心块拆成四片取景罩。 |
| ![03](img/twin-03.jpg) | [03 · clay / hero](source/twin-03.py.txt) · 640 px · 8 spp · 2 s | 第二轮的实心镜筒像两个瓶盖。加入阶梯镜筒、压圈、挡光环、凸透镜、滚花对焦轮和独立蒙皮。 |
| ![04](img/twin-04.jpg) | [04 · look / hero](source/twin-04.py.txt) · 640 px · 12 spp · 4 s | 锁定第三轮结构与机位，分别使用镍色金属、墨绿皮革、炭黑漆面和透射玻璃，检查暗部与反光。 |
| ![05](img/twin-05.jpg) | [05 · look / hero](source/twin-05.py.txt) · 768 px · 16 spp · 7 s | 铭牌和压圈空白，前板缺少操作件。加入原创 VELA 字标、镜头铭文、红色快门、同步插口及螺丝，延长背景消除地面边缘。 |
| ![06](img/twin-06.jpg) | [06 · look / hero](source/twin-06.py.txt) · 768 px · 16 spp · 7 s | 第五轮镜头铭文字被镜筒遮住。后退筒壁，磨圆玻璃边缘，加两条窄反光并降低背光强度。 |
| ![07](img/twin-07.jpg) | [07 · look / hero](source/twin-07.py.txt) · 800 px · 24 spp · 10 s | 镜头铭文已可见，但两条灯带在取景罩上形成了整块白反光。移动并调暗灯带，增加折叠铰链、卷片摇柄、计数窗和调节拨片。 |
| ![08](img/twin-08.jpg) | [08 · look / detail](source/twin-08.py.txt) · 640 px · 16 spp · 6 s | 主视角能读清铭牌。单独推近检查上下镜头的铭文、玻璃边缘与快门装配，暂不改变几何。 |
| ![09](img/twin-09.jpg) | [09 · look / detail](source/twin-09.py.txt) · 704 px · 24 spp · 10 s | 近景发现下镜头的调节拨片没有刻度。为压圈加光圈值、红色指示线和内圈细线，复查拨片与铭牌。 |
| ![10](img/twin-10.jpg) | [10 · final / hero](source/twin-10.py.txt) · 1280 px · 80 spp · 60 s | 近景确认红色指示位对准 f/8，去掉被镜筒挡住的序列号。回到原主机位，轻提曝光并减少辉光，输出 1280 × 1600 成片。 |
