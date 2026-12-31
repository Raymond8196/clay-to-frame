# Field notes

[简体中文](pitfalls.md) · [Subject guide](by-type.en.md)

Use these checks before modelling. Values are examples from specific scenes. Reassess them for the actual scale, material and camera.

## Shape

| Topics | Symptom | Cause | Prevention and review |
|---|---|---|---|
| terrain rock alpine 岩石 地形 雪山 | Puffy rocks | Smooth shading rounds every noise cell | Connect scattered points with flat triangles for angular facets. |
| terrain rock alpine 岩石 岩层 地形 雪山 | Repeating rock strata | Even spacing and matching direction in mesh and shader | Inspect bare rock first. Interrupt beds with irregular fractures and compare the dark wall with distant peaks. [Daybreak 21–22](../docs/gallery/studies/README.md#alpine) |
| masonry paving architecture courtyard 砌体 建筑 庭院 铺装 | Pillowy blocks | Large bevels and deep joints | The castle used bevels under 3% of edge length with near-flush mortar. Check wear and viewing distance for your stone. |
| cloth lemons 布料 亚麻 | Paper-like fabric | Too many small initial folds and little bending resistance | Begin with broad folds, test bending stiffness near 1, then subdivide. |
| fruit lemons 水果 柠檬 | Pointed fruit ends | A single stretched ellipsoid | Model the body and ends separately, then blend them. |
| fruit lemons 水果 柠檬 | A cut fruit balances on its tip | Pose ignores centre of mass | Lay it on its side and verify the support with `CONTACT`. |
| mushrooms fungi 菌类 蘑菇 | Invisible gills | A shallow underside hides behind the cap | Check the cross-section and use `MUST_SEE` on the gills. |
| baking cafe 烘焙 可颂 | Worm-like croissant | Layers overlap backwards | Wrap the middle over the outer layers and taper both ends. |
| ceramic cafe mug template 陶瓷 杯子 | A handle pokes through a mug | Endpoints cross the wall | End each attachment halfway into the wall. Inspect through the rim. |
| people rain 行人 雨景 | Pedestrians resemble signs | Upright silhouettes share one pose | Offset legs and umbrellas, vary the waistline and keep them distant. |
| rain 雨景 | Heavy strands of rain | Streaks are broad and opaque | Try widths below 2 mm, opacity near 15% and more streaks. |
| architecture courtyard 建筑 庭院 | Light leaks between parts | A gap remains at the joint | Extend supports into the wall and check the seam in silhouette. |
| terrain fog alpine 雪山 地形 云雾 | Grey band of cloud | Dense mist ignores terrain | Lift it over windward slopes and leave gaps. Compare with bare ridges and passes. [Daybreak 14, 23–27](../docs/gallery/studies/README.md#alpine) |
| terrain snow alpine 雪山 吹雪 | Abrupt end to blowing snow | Density persists at the volume boundary | Extend the volume beyond the plume, fade downwind and inspect against the sky. [Daybreak 18–20](../docs/gallery/studies/README.md#alpine) |
| paving masonry courtyard architecture 铺装 庭院 建筑 | Short dashes across paving | A low viewpoint compresses transverse joints | Check projected width, mortar height and contrast at output size. Trace complete slabs in sun and shade. Inspect coping corners for gaps. [Courtyard 15–21](../docs/gallery/studies/README.md#courtyard) |
| vegetation courtyard plants 植被 庭院 植物 | Identical potted plants | Uniformly scaled copies with aligned tips | Compare silhouettes. Vary species, grooves and curvature. Inspect contact shadows. [Courtyard 15–21](../docs/gallery/studies/README.md#courtyard) |
| vegetation courtyard plants 植被 庭院 植物 | Branches obscure flowers | Individual leaves distract from the whole cluster | Check gaps around the flowers and the cast shadow on steps from the main view. [Courtyard 18–20](../docs/gallery/studies/README.md#courtyard) |
| lettering camera twin product 刻字 相机 产品 | Engraving disappears | The barrel rises above its retaining ring | Check rim occlusion character by character from the main view and close up. [Twin 05–06](../docs/gallery/twin/README.md) |
| lettering camera rf product 刻字 相机 产品 | Broken text on a cylinder | Long edges cut into the surface even with all vertices outside | Subdivide before wrapping, measure clearance along each stroke and read the result close up. [Film 06–07](../docs/gallery/rf/README.md) |

## Surfaces

| Topics | Symptom | Cause | Prevention and review |
|---|---|---|---|
| paint camera rf twin 喷漆 相机 | Camouflage-like chips | Noise alone drives wear | Mask edges first, then vary wear with noise. |
| wood cafe courtyard 木头 木纹 庭院 | Blurred wood | Stretched grain lacks fine pores | Layer small vessels over the directional grain. |
| fruit lemons 水果 柠檬 | Fruit pores disappear | Scattering exceeds pore scale | Try a radius near 2 mm with deeper, darker pores. |
| fruit mushrooms 果肉 蘑菇 | Plastic flesh or caps | Strong coat or transmission | Try a coat below 0.1 and a more saturated colour. |
| baking cafe 烘焙 可颂 | Waxed pastry | Uniform glaze and no hairline cracks | Test a coat around 0.2 with three scales of bump and restrained cracks. |
| glass cafe rain amber 玻璃 | Black shadows under glass | Disabled caustics block transmitted light | Use `mat.clear` to pass shadow rays. |
| stone architecture courtyard 石材 建筑 庭院 | Red edges on pale stone | Default subsurface radii favour red | Disable subsurface scattering on the stone. |
| interior rain 室内 雨景 | Uniformly bright shop windows | Flat emission | Break up the light with shelves, dark corners and local contrast. |
| glass camera rf twin 镜片 相机 | Black dot in a lens | Coincident vertices at the centre | Weld before adding thickness. |
| glass rain dahlia 露珠 水珠 雨景 | Metallic droplets | Tall, rounded drops refract the base colour | Try a height of 0.4 times the radius and fewer drops. |

## Light and camera

| Topics | Symptom | Cause | Prevention and review |
|---|---|---|---|
| light lighting 光照 透光 | Flat silhouette | Only frontal light | Test side or back light and examine transmission. |
| lighting mushrooms 逆光 蘑菇 | Backlight misses the subject | Grass blocks the light path | Hide suspected occluders temporarily and check the sun direction. |
| focus product 景深 产品 | Indistinct subject | Focus distance or aperture | Check depth of field at the delivery size. |
| interior lighting 室内 灯光 | Black interior background | Distant areas have no illumination | Light the background separately and place a few defocused practical lights. |
| cloth lemons 布料 亚麻 | Clipped pale fabric | Highlights lose weave detail | Check the `white` fraction and inspect the bright weave. |

## Pipeline

| Topics | Symptom | Cause | Prevention and review |
|---|---|---|---|
| cloth lemons 布料 模拟 | Slow cloth self-collision | Excessive simulation density | The linen example used 13k vertices instead of 40k before adding two or three subdivision levels. Use `cached` to reuse results. |
| glass steam water 玻璃 水 蒸汽 | Glass becomes a wall in clay | A single material overrides transmission | Include glass, water and steam in `CLAY_HIDE`. |
| glass steam water 玻璃 水 蒸汽 | Transparent objects block visibility checks | Straight test rays hit the surface | Prefix transparent helpers with `_` and inspect refraction with materials enabled. |
| reproducibility random 随机 复现 | Irreproducible rounds | Random sequences change | Fix every random seed. |
| fog terrain alpine 云雾 地形 雪山 | Jagged vegetation in mist | Fog added from a depth map | Use materials or volumes and inspect fine silhouettes. |
