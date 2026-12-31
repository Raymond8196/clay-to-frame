# Watch movement · Eight renders

[简体中文](README.zh-CN.md) · [Project](../../../README.md) · [Final script](../../../scenes/watch.py)

[![Watch movement · Eight renders](../watch.jpg)](../watch.jpg)

The back of a hand-wound watch. The wheels, hairspring, jewels and blued screws are separate parts on a 29 mm main plate. The calibre is fictional and matches no brand. The scene uses no downloaded models or textures and was not matched to a reference photograph.

The straight lines on the large wheel are the most useful part of this record. Finer brushing in round 6 did not remove them, which ruled out the material.

![From clay to final](evolution.jpg)

Rounds 4 and 6 are close-ups. The rest use the main camera. Times are wall-clock seconds on a two-core CPU, including scene construction. Some rounds shared the machine with other renders. Small self-check renders are left out and the remaining rounds are renumbered.

The scripts are exact snapshots. The toolkit has changed since then, so a repeated round may differ in detail. To repeat one, copy it to `scenes/study.py` and use the settings in its row.

```sh
python run.py scenes/study.py stage=look cam=balance w=1100 spp=48
```

| Render | Script and settings | Observation or edit |
|---|---|---|
| ![01](img/watch-01.jpg) | [01 · clay / hero](source/watch-01.py.txt) · 900 px · 12 spp · 40 s | Check the dimensions first. Most of the movement is out of focus and the wide balance bridge hides the wheel. |
| ![02](img/watch-02.jpg) | [02 · look / hero](source/watch-02.py.txt) · 1100 px · 48 spp · 117 s | Stop down the lens, narrow the bridge and add materials. The polished metal reflects a room that is far too bright. |
| ![03](img/watch-03.jpg) | [03 · look / hero](source/watch-03.py.txt) · 1100 px · 48 spp · 117 s | Cut the lights to about a fifth and darken the room. The brushing on the brass looks like wood grain. The lettering is faint and the jewels are dark. |
| ![04](img/watch-04.jpg) | [04 · look / balance](source/watch-04.py.txt) · 1100 px · 48 spp · 153 s | Refine the brushing, deepen the lettering and brighten the jewels. Move in on the hairspring, screws and shock setting. |
| ![05](img/watch-05.jpg) | [05 · final / hero](source/watch-05.py.txt) · 1920 px · 160 spp · 1202 s | First final. Parallel lines cross the large wheel and a spring covers the lettering. |
| ![06](img/watch-06.jpg) | [06 · look / ratchet](source/watch-06.py.txt) · 1000 px · 48 spp · 76 s | Finer brushing leaves the lines in place. The flat face is cut into thin triangles and smooth shading draws an edge along each one. |
| ![07](img/watch-07.jpg) | [07 · look / hero](source/watch-07.py.txt) · 1100 px · 40 spp · 104 s | Shade the large faces of flat parts flat. The lines disappear, but the large wheel now looks plain. |
| ![08](img/watch-08.jpg) | [08 · final / hero](source/watch-08.py.txt) · 1920 px · 110 spp · 777 s | Restore a fine spiral finish and move the lettering clear of the spring. The number at upper right is still out of focus. |

[© Raymond8196 · Gallery image rights](../COPYRIGHT.md)
