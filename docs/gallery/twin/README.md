# VELA 66 · Ten renders

[简体中文](README.zh-CN.md) · [Project](../../../README.md)

This is a new twin-lens reflex design, modeled from an empty scene using the ClayToFrame toolkit. The authoring agent had seen the older rangefinder script before this experiment and did not reopen or import it during the study. Only the shared toolkit and runner were brought into the experiment directory. No existing camera geometry, downloaded asset or matched reference photograph was used.

Open [index.html](index.html) **locally** to drag the divider and replay each camera view. Click a frame to inspect it, or choose another left reference to compare two rounds. Rounds 8–9 are close-ups. The remaining eight use the same camera. Times below are wall-clock seconds from the original CPU runs, including scene construction. The scripts and notes were archived at render time. The pictures here are JPEG previews of the PNGs.

To repeat a round, copy the linked script to `scenes/study.py` in the checkout. Use the stage, camera, width and samples shown in that row. To replay round 9, use the following command.

```sh
python run.py scenes/study.py stage=look cam=detail w=704 spp=24
```

| Render | Script and settings | Observation or edit |
|---|---|---|
| ![01](img/twin-01.jpg) | [01 · clay / hero](source/twin-01.py.txt) · 640 px · 8 spp · 2 s | The lens cylinders point up. The placement helper expects degrees, but the scene passed radians. |
| ![02](img/twin-02.jpg) | [02 · clay / hero](source/twin-02.py.txt) · 640 px · 8 spp · 2 s | Turn the lenses and side control 90°. Open the finder hood. The lenses still look like solid caps. |
| ![03](img/twin-03.jpg) | [03 · clay / hero](source/twin-03.py.txt) · 640 px · 8 spp · 2 s | Build stepped barrels, baffles, convex elements, a knurled wheel and separate panels. |
| ![04](img/twin-04.jpg) | [04 · look / hero](source/twin-04.py.txt) · 640 px · 12 spp · 4 s | Add nickel, green leather, dark enamel and glass. The nameplate is blank and the lens barrels need markings. |
| ![05](img/twin-05.jpg) | [05 · look / hero](source/twin-05.py.txt) · 768 px · 16 spp · 7 s | Add lettering, screws and a shutter release. The script contains the lens labels, but the barrel hides them. |
| ![06](img/twin-06.jpg) | [06 · look / hero](source/twin-06.py.txt) · 768 px · 16 spp · 7 s | Shorten the barrel behind the retaining ring, coat the glass and add strip lights. The hood is now too reflective. |
| ![07](img/twin-07.jpg) | [07 · look / hero](source/twin-07.py.txt) · 800 px · 24 spp · 10 s | Move and dim the lights. Add a winding crank, counter and folding seams. |
| ![08](img/twin-08.jpg) | [08 · look / detail](source/twin-08.py.txt) · 640 px · 16 spp · 6 s | Check a closer view. The adjustment tab has no aperture scale. The side dial is outside this deliberate crop. |
| ![09](img/twin-09.jpg) | [09 · look / detail](source/twin-09.py.txt) · 704 px · 24 spp · 10 s | Add aperture marks, a red index and fine rings. Check the index against f/8. |
| ![10](img/twin-10.jpg) | [10 · final / hero](source/twin-10.py.txt) · 1280 px · 80 spp · 60 s | Return to the first viewpoint. Remove the obscured serial number, reduce bloom and raise exposure slightly. |
