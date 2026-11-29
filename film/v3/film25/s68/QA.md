# s68 row 68-70

## Scope
- g 2009-2092 (first_g 2009, 84 frames, 30 fps, 720x1280), hard cut in, Look A (client pick 28 Nov): 2D cast25 cards with an inflated normal-map shading pass, near plate backdrop with a crisp cast shadow where the shot is C / M, mild DOF on close shots only.
- Pipeline (film/v3/film25/s21): `d25.py` (rig, beauty 24 adaptive samples thr 0.02 OIDN 75 % + white-card shading pass 10 samples at 50 %), `post_d.py` (background grade, sprite colour x shading, face cap, ink occlusion), `finish.py`.
- Camera move: Low rear camera (cz 0.8 -> 1.1, azimuth 14 deg off the travel axis) dollies in 8.4 -> 3.8 D, lens 26 -> 36 mm; the general's head grows about 2x, the push passes the Tommies and ends waist-up on him (no whip, ends on g 2092).
- Render: mean 63 s wall per frame per process (2 processes x 2 threads running at the same time; min 47, max 79).

## light_metrics
```
take.mkv (3 fr)                        luma 0.505 p1 0.099 p99 0.923 lc 0.0403 sat 0.416 chroma 26.0 a +1.1 b +5.5 p98 0.95 blue 0.37 warm 0.56 neut 0.15 M 80  PASS  (guides off: p1,chroma)
```
## qa_jitter
```
overall median jitter px 0.83
```
## Framing numbers (from the per-frame meta)
- highest head top y -1510 px (rule: heads above y 880 means head bottoms; head tops far above), lowest feet y 3211 px (feet are below the frame edge when > 1280 or above y 860 when in frame).
## Notes
- Re-staged per the director: the tail wheels and axle flank the general 1.4 D behind them (the tank rolls up the street ahead of him, tracks and tail wheels turning), he marches knees-up with the flag, cheering then sheepish; four Tommies march behind and at the sides; a Tommy whose head would be cut by the top frame edge is dropped for those frames. Deviation: the hull's rear plate is still mostly out of frame (the tail frame is 8 D long); the wheels and axle are the backside you see.
## Files
shot.py, d25.py / c25.py / post_d.py / finish.py (in ../s21), meta.json, contact.jpg, QA_AUTO.md, phone_sheet.jpg, take.mkv (frames, raw and work stay out of git).
