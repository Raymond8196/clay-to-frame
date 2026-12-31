# 实际踩过的坑

[English](pitfalls.en.md) · [题材指南](by-type.md)

按主题筛选建模前的检查项。每条经验都对应具体场景。数值只记录当时的做法，换尺度、材质或机位后要重新验证。

## 形体

| 主题 | 看到的现象 | 原因 | 预防与复查 |
|---|---|---|---|
| terrain rock alpine 岩石 地形 雪山 | 岩石像爆米花 | 每个噪声单元各自鼓起，再加平滑着色 | 随机点之间用平面三角连接，得到棱角 |
| terrain rock alpine 岩石 岩层 地形 雪山 | 岩层像波纹 | 层厚固定、方向一致，几何与材质重复叠加 | 先看裸岩，用不等距裂隙截断层理。对照主峰暗壁和远峰是否仍同频。[雪山 21–22](../docs/gallery/studies/README.zh-CN.md#alpine) |
| masonry paving architecture courtyard 砌体 建筑 庭院 铺装 | 石块像面包 | 圆角半径太大、灰缝太深 | 城堡样例把圆角缩到边长的 3% 以内，灰浆接近板面。按实际石材磨损和观察距离复核 |
| cloth lemons 布料 亚麻 | 布皱得像纸 | 初始褶皱太密、抗弯太小 | 初始只给大而软的起伏，抗弯约 1，再细分 |
| fruit lemons 水果 柠檬 | 果实两端太尖 | 直接拉长椭球 | 主体和端头分别建，再平滑相接 |
| fruit lemons 水果 柠檬 | 半个水果靠尖端立着 | 只摆了角度，没想重心 | 让它侧躺；用 CONTACT 检查接触 |
| mushrooms fungi 菌类 蘑菇 | 做了菌褶却看不见 | 深度不够，被伞沿挡住 | 查真实结构；用 MUST_SEE 检查 |
| baking cafe 烘焙 可颂 | 可颂像条虫子 | 层叠方向做反 | 中间那层盖住外层，向两端逐级下降 |
| ceramic cafe mug template 陶瓷 杯子 | 杯把端头从内壁冒出来 | 端点越过了杯壁 | 端点停在壁厚中间，再从杯口上方看一眼 |
| people rain 行人 雨景 | 虚化的行人像公厕标志 | 只有一个直立轮廓 | 加分开的腿、收腰的外套、倾斜的伞，并放远 |
| rain 雨景 | 雨丝像挂面 | 太宽、太不透明 | 宽 2 毫米以内，不透明度约 15%，数量加倍 |
| architecture courtyard 建筑 庭院 | 零件之间漏光 | 两个面之间留了 2 厘米缝 | 让支撑面伸进墙体里 |
| terrain fog alpine 雪山 地形 云雾 | 山腰雾连成一条灰带 | 雾层不随山体起伏、覆盖过密 | 让雾沿迎风坡抬升，留出云隙。对照去雾图看山肩和谷口是否可辨。[雪山 14、23–27](../docs/gallery/studies/README.zh-CN.md#alpine) |
| terrain snow alpine 雪山 吹雪 | 峰顶吹雪右端截断 | 体积边界内仍有明显密度 | 体积延伸至消散区，沿风向衰减。检查天光下能否看见羽流及末端。[雪山 18–20](../docs/gallery/studies/README.zh-CN.md#alpine) |
| paving masonry courtyard architecture 铺装 庭院 建筑 | 地砖只剩一排短竖线 | 低视角压缩横缝，接缝在成图里难以辨认 | 在交付机位核对横缝的投影宽度、灰浆高度与明暗。在直射光和阴影里沿横纵缝追踪整块板，另查池角有无空槽。[庭院 15–21](../docs/gallery/studies/README.zh-CN.md#courtyard) |
| vegetation courtyard plants 植被 庭院 植物 | 两侧盆栽像等比复制，叶尖过齐 | 只缩放同一原型，叶片缺少不同弯度 | 比较左右剪影，改变植株组合、叶槽和弧度，检查盆底接触影。[庭院 15–21](../docs/gallery/studies/README.zh-CN.md#courtyard) |
| vegetation courtyard plants 植被 庭院 植物 | 前景枝条遮住花丛 | 只看单片叶子，忽略整簇遮挡 | 先从主机位看花丛轮廓，留出间隙，复查投到台阶的阴影。[庭院 18–20](../docs/gallery/studies/README.zh-CN.md#courtyard) |
| lettering camera twin product 刻字 相机 产品 | 镜头刻字完全消失 | 镜筒高过压圈 | 从主机位检查文字与外圈遮挡，逐字确认，另看特写。[双反 05–06](../docs/gallery/twin/README.md) |
| lettering camera rf product 刻字 相机 产品 | 弧面标签缺笔 | 字形顶点在外，但长边穿进圆柱 | 包覆前细分长边，测整条笔画和筒面的最小间距，并在特写中读字。[胶卷 06–07](../docs/gallery/rf/README.zh-CN.md) |

## 材质

| 主题 | 看到的现象 | 原因 | 预防与复查 |
|---|---|---|---|
| paint camera rf twin 喷漆 相机 | 掉漆像迷彩 | 噪声直接决定哪里磨损 | 先算棱边，再用噪声去调制，平面永远不磨 |
| wood cafe courtyard 木头 木纹 庭院 | 木纹像运动模糊 | 沿纹理方向拉伸过头，缺少细孔 | 加一层 1 毫米级的导管孔 |
| fruit lemons 水果 柠檬 | 果皮毛孔消失 | 次表面散射半径大于毛孔 | 半径降到 2 毫米左右，毛孔加深，颜色也跟着变深 |
| fruit mushrooms 果肉 蘑菇 | 果肉、菌盖像塑料 | 清漆层太强、透射太高 | 清漆降到 0.1 以下，颜色加饱和 |
| baking cafe 烘焙 可颂 | 酥皮像打了蜡 | 清漆太强，缺细裂纹 | 清漆约 0.2，加三层凹凸，别把裂纹加过头 |
| glass cafe rain amber 玻璃 | 玻璃投下死黑的影子 | 关闭焦散后光穿不过去 | 用 `mat.clear`，让阴影光线直接通过 |
| stone architecture courtyard 石材 建筑 庭院 | 浅色石面的影子边缘发红 | 次表面散射默认半径偏红 | 石材去掉次表面散射 |
| interior rain 室内 雨景 | 橱窗像整块发光板 | 自发光是均匀的 | 用货架、暗角和局部明暗去调制亮度 |
| glass camera rf twin 镜片 相机 | 镜片中心有黑点 | 圆心处重合的顶点没有合并 | 加厚之前先加 WELD 修改器 |
| glass rain dahlia 露珠 水珠 雨景 | 水珠像金属珠 | 太高太圆、折射到底色 | 高度压到半径的 0.4，数量减半 |

## 光和镜头

| 主题 | 看到的现象 | 原因 | 预防与复查 |
|---|---|---|---|
| light lighting 光照 透光 | 体积扁平 | 只有正面光 | 尝试侧光或背光，检查轮廓和透光 |
| lighting mushrooms 逆光 蘑菇 | 逆光照不到主体 | 光路被草丛挡住 | 临时隐藏遮挡物，确认太阳能照到主体 |
| focus product 景深 产品 | 前景虚到看不清主体 | 焦点或光圈不当 | 在交付机位核对景深和主体清晰范围 |
| interior lighting 室内 灯光 | 室内背景死黑 | 远处缺光 | 给远处单独补灯，再放几盏虚化的小灯 |
| cloth lemons 布料 亚麻 | 浅色布料过曝 | 高光丢失细节 | 看检查里的 `white` 比例，放大亮面核对织纹 |

## 工程

| 主题 | 看到的现象 | 原因 | 预防与复查 |
|---|---|---|---|
| cloth lemons 布料 模拟 | 自碰撞太慢 | 高密度模拟网格 | 亚麻样例从 4 万顶点减到 1.3 万，约 40 秒出形，再细分两到三级并用 `cached` 存结果 |
| glass steam water 玻璃 水 蒸汽 | 灰模中透明物变成墙 | 全局覆盖材质 | 把玻璃、水、蒸汽写进 `CLAY_HIDE` |
| glass steam water 玻璃 水 蒸汽 | 可见性检查被透明物挡住 | 直线检测会命中表面 | 透明辅助物用 `_` 开头的名称，另看带材质的图检查折射 |
| reproducibility random 随机 复现 | 旧图无法复现 | 随机序列变化 | 固定所有随机种子 |
| fog terrain alpine 云雾 地形 雪山 | 雾中草叶边缘有锯齿 | 深度图后期加雾 | 用材质或体积实现雾，检查细小轮廓 |
