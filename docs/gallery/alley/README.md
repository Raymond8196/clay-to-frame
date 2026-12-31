# Alley after rain · Seven renders

[简体中文](README.zh-CN.md) · [Project](../../../README.md) · [Final script](../../../scenes/alley.py)

[![Alley after rain · Seven renders](../alley.jpg)](../alley.jpg)

A back street just after the rain. Walls, shutters, air conditioners, cables, a bicycle and signs are all built from code. Every shop name is invented. The scene uses no downloaded models or textures and was not matched to a reference photograph.

Round 4 was a finished frame, but the street looked too clean. The curtains, bills, menus and leaves added in rounds 6 and 7 make it look used.

![From clay to final](evolution.jpg)

Round 5 is a close-up of the noodle shop. The rest use the main camera. The signs need a font with Chinese glyphs. The script looks in common Linux, macOS and Windows locations and has only been tested on Linux. Times are wall-clock seconds on a two-core CPU, including scene construction. Some rounds shared the machine with other renders. Small self-check renders are left out and the remaining rounds are renumbered.

The scripts are exact snapshots. The toolkit has changed since then, so a repeated round may differ in detail. To repeat one, copy it to `scenes/study.py` and use the settings in its row.

```sh
python run.py scenes/study.py stage=look cam=shop w=900 spp=32
```

| Render | Script and settings | Observation or edit |
|---|---|---|
| ![01](img/alley-01.jpg) | [01 · clay / hero](source/alley-01.py.txt) · 900 px · 12 spp · 33 s | Set the camera and the shop bays. The pavement sign blocks the noodle shop entrance. |
| ![02](img/alley-02.jpg) | [02 · look / hero](source/alley-02.py.txt) · 1100 px · 64 spp · 326 s | Add materials, lit signs and wet asphalt. The lettering is small and washed out. The far shops are a single block of teal. |
| ![03](img/alley-03.jpg) | [03 · look / hero](source/alley-03.py.txt) · 1100 px · 48 spp · 241 s | Enlarge the lettering, halve the light boxes, split up the far shops and add puddles. The neon covers the yellow sign and its letters merge. |
| ![04](img/alley-04.jpg) | [04 · final / hero](source/alley-04.py.txt) · 1600 px · 96 spp · 1227 s | First final. It looks like a game: the lanterns and windows are even blocks of light and a black board sits behind the neon. |
| ![05](img/alley-05.jpg) | [05 · look / shop](source/alley-05.py.txt) · 900 px · 32 spp · 115 s | Move in on the noodle shop. The interior holds up, but the main camera shows very little of it. |
| ![06](img/alley-06.jpg) | [06 · look / hero](source/alley-06.py.txt) · 1100 px · 40 spp · 219 s | Remove the board, dim and letter the lanterns, hang curtains, paste up bills and menus, then add steam and leaves. The frame is a little dark and the neon overlaps a sign. |
| ![07](img/alley-07.jpg) | [07 · final / hero](source/alley-07.py.txt) · 1600 px · 96 spp · 1052 s | Raise the exposure and move the sign behind the neon. The lower right is still dark and the bills cannot be read. |

[© Raymond8196 · Gallery image rights](../COPYRIGHT.md)
