# Choosing a modelling approach

[简体中文](by-type.md) · [Field notes](pitfalls.en.md)

Use procedural geometry when the shape can be described by construction rules. Judge the result at its intended viewing distance. Try `python kit/lessons.py terrain fog` or `python kit/lessons.py paving vegetation` before writing a scene.

| Subject | Approach and limits | Study |
|---|---|---|
| Architecture and masonry | Model the construction sequence. Check joints and contact shadows before adding plants. | Castle, [Courtyard](../docs/gallery/studies/README.md#courtyard) |
| Products | Revolve profiles, extrude outlines and bevel edges. Check lettering on both flat and curved surfaces. | [Rangefinder](../docs/gallery/rf/README.md), [Twin](../docs/gallery/twin/README.md) |
| Fruit | Build anatomical sections, use scattering and displace the pores. | Lemons |
| Pastry, drinks and vessels | Model the actual layers. Use `mat.clear` for glass. | Café |
| Raindrops, candles and steam | Make closed lenses in several sizes and clear drops along trails. | Rain |
| Fabric | Simulate folds at low resolution and shade the weave. | Linen napkin |
| Moss, grass and fungi | Instance a few prototypes with backlit transmission. | Mushrooms |
| Terrain | Check bare rock before fog. Close shots may need scanned rock. | Castle, [Daybreak](../docs/gallery/studies/README.md#alpine) |
| Trees | Distant conifers and a courtyard olive have been tried. Consider a specialist generator for close-ups. | Courtyard |
| Faces | Use scans or a human base mesh. Procedural facial anatomy failed in the included study. | Head |
| Distant people and vehicles | Restrict these to defocused backgrounds. Vary stride and umbrella angles. | Rain |
| Data-driven miniatures | Use stable plots and random streams per ID. Check competing rooftop rules. | [City of Code](../docs/gallery/worlds/README.md#city) |
| Period desks and lettering | Ground the date in the props. Inspect screen curvature, bezel depth and key legends. | [The Last Minute of 1999](../docs/gallery/worlds/README.md#memory) |
| Mechanical miniatures and cutaways | For static models, space windows per bay and isolate removable shells. Match the camera for comparisons. | [Night Mail](../docs/gallery/worlds/README.md#whale), [Titanic](../docs/gallery/worlds/README.md#liner) |
| Realistic animals | Untested. Prefer a suitable existing model. | The mechanical whale and cat figurine are stylized. |
