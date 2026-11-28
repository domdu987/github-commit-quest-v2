# s26 row 26

## Scope
- g 785-816 (first_g 785, 32 frames, 30 fps, 720x1280), hard cut in, Look A (client pick 28 Nov): 2D cast25 cards with an inflated normal-map shading pass, near plate backdrop with a crisp cast shadow where the shot is C / M, mild DOF on close shots only.
- Pipeline (film/v3/film25/s21): `d25.py` (rig, beauty 24 adaptive samples thr 0.02 OIDN 75 % + white-card shading pass 10 samples at 50 %), `post_d.py` (background grade, sprite colour x shading, face cap, ink occlusion), `finish.py`.
- Camera move: PUSH 10 % (4.5 -> 4.1 D at 40 mm) with a 5 deg arc and a 0.2 D slide.
- Render: mean 74 s wall per frame per process (2 processes x 2 threads running at the same time; min 70, max 86).

## light_metrics
```
take.mkv (1 fr)                        luma 0.475 p1 0.085 p99 0.974 lc 0.0549 sat 0.430 chroma 27.9 a -3.8 b +3.4 p98 1.00 blue 0.40 warm 0.25 neut 0.06 M 79  PASS  (guides off: p1,p99,chroma,warm_frac)
```
## qa_jitter
```
overall median jitter px 0.4
```
## Framing numbers (from the per-frame meta)
- highest head top y 340 px (rule: heads above y 880 means head bottoms; head tops far above), lowest feet y 1302 px (feet are below the frame edge when > 1280 or above y 860 when in frame).
## Notes
- tommy_c25_ladle_tap: the ladle swings back and strikes the hull every 8 frames, squash on each strike, laughing tears loop, blinks. Colour fix: hull is one calm olive riveted plate (no cyan), grade vibrance 2.0, sat x1.5. Re-rendered.
## Files
shot.py, d25.py / c25.py / post_d.py / finish.py (in ../s21), meta.json, contact.jpg, QA_AUTO.md, phone_sheet.jpg, take.mkv (frames, raw and work stay out of git).
