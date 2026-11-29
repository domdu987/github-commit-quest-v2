# s59 row 59

## Scope
- g 1746-1777 (first_g 1746, 32 frames, 30 fps, 720x1280), hard cut in, Look A (client pick 28 Nov): 2D cast25 cards with an inflated normal-map shading pass, near plate backdrop with a crisp cast shadow where the shot is C / M, mild DOF on close shots only.
- Pipeline (film/v3/film25/s21): `d25.py` (rig, beauty 24 adaptive samples thr 0.02 OIDN 75 % + white-card shading pass 10 samples at 50 %), `post_d.py` (background grade, sprite colour x shading, face cap, ink occlusion), `finish.py`.
- Camera move: PULL 10 % (camera moves back from (4,-11,1.4) toward 10 % farther along the view axis, lens 21 mm) revealing the three walking Tommies behind the tank.
- Render: mean 40 s wall per frame per process (2 processes x 2 threads running at the same time; min 36, max 46).

## light_metrics
```
take.mkv (1 fr)                        luma 0.503 p1 0.063 p99 0.854 lc 0.0403 sat 0.486 chroma 31.1 a +1.3 b +5.0 p98 0.97 blue 0.41 warm 0.50 neut 0.07 M 88  PASS  (guides off: p99)
```
## qa_jitter
```
overall median jitter px 0.14
```
## Framing numbers (from the per-frame meta)
- highest head top y 570 px (rule: heads above y 880 means head bottoms; head tops far above), lowest feet y 917 px (feet are below the frame edge when > 1280 or above y 860 when in frame).
## Notes
- Wide (W): the Mark I bridges the trench side-on (cross hook u 0.40 pose: nose up, tracks on the lips), the stencil silhouette on the hull; three Tommies (tommy_a25 / c25 / d25, scales 1.55-1.8 because they are 8-10 D behind it) walk left-to-right across the far lip with walk cycles (feet stepping, speed matched to the card), sky and sandy ground. 70 % scale, 14 samples, no DOF/backdrop. Deviation: the Tommies cross the far lip behind the tank, not over a filled lane.
## Files
shot.py, d25.py / c25.py / post_d.py / finish.py (in ../s21), meta.json, contact.jpg, QA_AUTO.md, phone_sheet.jpg, take.mkv (frames, raw and work stay out of git).
