# Field notes

[简体中文](pitfalls.md) · [Subject guide](by-type.en.md)

Use these checks before modelling. Values are examples from specific scenes. Reassess them for the actual scale, material and camera.

Search with `python kit/lessons.py rock fog`. Separate topics with spaces. You can also search in Chinese. Matching IDs identify the same check in both editions.

## Shape

| ID | Topics | Symptom | Cause | Prevention and review |
|---|---|---|---|---|
| 01 | terrain, rock, alpine | Puffy rocks | Smooth shading rounds every noise cell | Connect scattered points with flat triangles for angular facets. |
| 02 | terrain, rock, alpine | Repeating rock strata | Even spacing and matching direction in mesh and shader | Inspect bare rock first. Interrupt beds with irregular fractures and compare the dark wall with distant peaks. [Daybreak 21–22](../docs/gallery/studies/README.md#alpine) |
| 03 | masonry, paving, architecture, courtyard | Pillowy blocks | Large bevels and deep joints | The castle used bevels under 3% of edge length with near-flush mortar. Check wear and viewing distance for your stone. |
| 04 | cloth, lemons | Paper-like fabric | Too many small initial folds and little bending resistance | Begin with broad folds, test bending stiffness near 1, then subdivide. |
| 05 | fruit, lemons | Pointed fruit ends | A single stretched ellipsoid | Model the body and ends separately, then blend them. |
| 06 | fruit, lemons | A cut fruit balances on its tip | Pose ignores centre of mass | Lay it on its side and verify the support with `CONTACT`. |
| 07 | mushrooms, fungi | Invisible gills | A shallow underside hides behind the cap | Check the cross-section and use `MUST_SEE` on the gills. |
| 08 | baking, cafe | Worm-like croissant | Layers overlap backwards | Wrap the middle over the outer layers and taper both ends. |
| 09 | ceramic, cafe, mug, template | A handle pokes through a mug | Endpoints cross the wall | End each attachment halfway into the wall. Inspect through the rim. |
| 10 | people, rain | Pedestrians resemble signs | Upright silhouettes share one pose | Offset legs and umbrellas, vary the waistline and keep them distant. |
| 11 | rain | Heavy strands of rain | Streaks are broad and opaque | Try widths below 2 mm, opacity near 15% and more streaks. |
| 12 | architecture, courtyard | Light leaks between parts | A gap remains at the joint | Extend supports into the wall and check the seam in silhouette. |
| 13 | terrain, fog, alpine | Grey band of cloud | Dense mist ignores terrain | Lift it over windward slopes and leave gaps. Compare with bare ridges and passes. [Daybreak 14, 23–27](../docs/gallery/studies/README.md#alpine) |
| 14 | terrain, snow, alpine | Abrupt end to blowing snow | Density persists at the volume boundary | Extend the volume beyond the plume, fade downwind and inspect against the sky. [Daybreak 18–20](../docs/gallery/studies/README.md#alpine) |
| 15 | paving, masonry, courtyard, architecture | Short dashes across paving | A low viewpoint compresses transverse joints | Check projected width, mortar height and contrast at output size. Trace complete slabs in sun and shade. Inspect coping corners for gaps. [Courtyard 15–21](../docs/gallery/studies/README.md#courtyard) |
| 16 | vegetation, courtyard, plants | Identical potted plants | Uniformly scaled copies with aligned tips | Compare silhouettes. Vary species, grooves and curvature. Inspect contact shadows. [Courtyard 15–21](../docs/gallery/studies/README.md#courtyard) |
| 17 | vegetation, courtyard, plants | Branches obscure flowers | Individual leaves distract from the whole cluster | Check gaps around the flowers and the cast shadow on steps from the main view. [Courtyard 18–20](../docs/gallery/studies/README.md#courtyard) |
| 18 | lettering, camera, twin, product | Engraving disappears | The barrel rises above its retaining ring | Check rim occlusion character by character from the main view and close up. [Twin 05–06](../docs/gallery/twin/README.md) |
| 19 | lettering, camera, rf, product | Broken text on a cylinder | Long edges cut into the surface even with all vertices outside | Subdivide before wrapping, measure clearance along each stroke and read the result close up. [Film 06–07](../docs/gallery/rf/README.md) |

## Surfaces

| ID | Topics | Symptom | Cause | Prevention and review |
|---|---|---|---|---|
| 20 | paint, camera, rf, twin | Camouflage-like chips | Noise alone drives wear | Mask edges first, then vary wear with noise. |
| 21 | wood, cafe, courtyard | Blurred wood | Stretched grain lacks fine pores | Layer small vessels over the directional grain. |
| 22 | fruit, lemons | Fruit pores disappear | Scattering exceeds pore scale | Try a radius near 2 mm with deeper, darker pores. |
| 23 | fruit, mushrooms | Plastic flesh or caps | Strong coat or transmission | Try a coat below 0.1 and a more saturated colour. |
| 24 | baking, cafe | Waxed pastry | Uniform glaze and no hairline cracks | Test a coat around 0.2 with three scales of bump and restrained cracks. |
| 25 | glass, cafe, rain, amber | Black shadows under glass | Disabled caustics block transmitted light | Use `mat.clear` to pass shadow rays. |
| 26 | stone, architecture, courtyard | Red edges on pale stone | Default subsurface radii favour red | Disable subsurface scattering on the stone. |
| 27 | interior, rain | Uniformly bright shop windows | Flat emission | Break up the light with shelves, dark corners and local contrast. |
| 28 | glass, camera, rf, twin | Black dot in a lens | Coincident vertices at the centre | Weld before adding thickness. |
| 29 | glass, rain, dahlia | Metallic droplets | Tall, rounded drops refract the base colour | Try a height of 0.4 times the radius and fewer drops. |

## Light and camera

| ID | Topics | Symptom | Cause | Prevention and review |
|---|---|---|---|---|
| 30 | light, lighting | Flat silhouette | Only frontal light | Test side or back light and examine transmission. |
| 31 | lighting, mushrooms | Backlight misses the subject | Grass blocks the light path | Hide suspected occluders temporarily and check the sun direction. |
| 32 | focus, product | Indistinct subject | Focus distance or aperture | Check depth of field at the delivery size. |
| 33 | interior, lighting | Black interior background | Distant areas have no illumination | Light the background separately and place a few defocused practical lights. |
| 34 | cloth, lemons | Clipped pale fabric | Highlights lose weave detail | Check the `white` fraction and inspect the bright weave. |

## Pipeline

| ID | Topics | Symptom | Cause | Prevention and review |
|---|---|---|---|---|
| 35 | cloth, lemons | Slow cloth self-collision | Excessive simulation density | The linen example used 13k vertices instead of 40k before adding two or three subdivision levels. Use `cached` to reuse results. |
| 36 | glass, steam, water | Glass becomes a wall in clay | A single material overrides transmission | Include glass, water and steam in `CLAY_HIDE`. |
| 37 | glass, steam, water | Transparent objects block visibility checks | Straight test rays hit the surface | Prefix transparent helpers with `_` and inspect refraction with materials enabled. |
| 38 | reproducibility, random | Irreproducible rounds | Random sequences change | Fix every random seed. |
| 39 | fog, terrain, alpine | Jagged vegetation in mist | Fog added from a depth map | Use materials or volumes and inspect fine silhouettes. |

## Close-ups and procedural layouts

| ID | Topics | Symptom | Cause | Prevention and review |
|---|---|---|---|---|
| 40 | miniature, closeup, composition, whale, city | The close-up could belong to a different scene | The crop loses the only landmark | Keep a shared street sign or clock tower in frame. If the scale jump is large, frame both the landmark and detail in a middle shot. [Roof 02→10](../docs/gallery/worlds/README.md#city) · [Tower 11](../docs/gallery/worlds/README.md#whale) |
| 41 | metal, brushed, macro, floppy, memory | The shutter and camera top look greasy up close | Broad roughness variation dominates the machining marks | Follow the highlight in the macro view. Reduce large patches and add fine directional brushing. Check the wide shot for glare over lettering. [Disk 02→11](../docs/gallery/worlds/README.md#memory) · [Camera 04→06](../docs/gallery/worlds/README.md#city) |
| 42 | keyboard, lettering, dial, memory, liner | Key legends disappear or a hand covers a numeral | The text sinks into the key or a foreground part masks it | Inspect surface clearance from the side, then read each glyph from the delivery camera. For occlusion in projection, adjust hand length or angle. [Keyboard 03→10](../docs/gallery/worlds/README.md#memory) · [Lobby 04](../docs/gallery/worlds/README.md#liner) |
| 43 | procedural, roof, overlap, city, whale | A rooftop plant room buries a helipad or a stripe crosses a tower | Independent placement rules claim the same space | Reserve landmark footprints before placing generic props. Make incompatible options exclusive. Check footprints from above and inspect adjacent silhouettes. Distinct centres can still overlap. [Roof 08→09](../docs/gallery/worlds/README.md#city) · [Tower 05→06](../docs/gallery/worlds/README.md#whale) |
| 44 | array, portholes, clearance, whale | Some window rims intersect ribs | A uniform array crosses bays of unequal width | Within each bay reserve the rib half-width, window radius and margin at both ends. Measure the nearest clearance for every window. Check the actual meshes on curves and revisit the narrowest bay. [Hull 08–09→12–13](../docs/gallery/worlds/README.md#whale) |

## Variants and visibility

| ID | Topics | Symptom | Cause | Prevention and review |
|---|---|---|---|---|
| 45 | city, random, history, dataviz | Adding a tower can change every later building | One seeded stream still depends on traversal order | Fix plots across frames and seed a separate stream per stable identifier. Compare the position, outline and sign of an unchanged building across revisions. [City replay](../docs/gallery/worlds/README.md#city) |
| 46 | city, reproducibility, collections, comparison | An unchanged tower fails the comparison | Auto-numbering duplicate names changes collection order | Pair by stable ID where possible. Otherwise compare object signatures such as transforms and vertices within each lot as multisets. Preserve duplicate counts and check omitted properties separately. [City 08](../docs/gallery/worlds/README.md#city) |
| 47 | cutaway, cover, hidden, depsgraph, liner | Revealing a panel after reopening reports movement | Hidden world matrices can be stale | Save local transforms first. Show the full collection and update the dependency graph before recording world matrices. Restore that visibility and update again for comparison. Check locals and both renders separately. [Starboard reshoot](../docs/gallery/worlds/README.md#liner) |
| 48 | day-night, reshoot, comparison, whale, cutaway | Changed light makes geometry drift hard to judge | Lighting, visibility and movement are mixed | Match camera matrix, lens, shift and format. List intended changes, then compare vertices and world matrices per object. Materials, topology and pixel equality need separate checks. [Night and dawn](../docs/gallery/worlds/README.md#whale) · [Hull reveal](../docs/gallery/worlds/README.md#liner) |
| 49 | dataviz, history, city | A skyline jumps in height | Reformatting also increases physical line counts | State the snapshot, scope, rounding and empty-file rule. Inspect the data on both sides of the jump and cross-check file counts. Avoid inferring effort from lines. [Commit 15](../docs/gallery/worlds/README.md#city) |
