# s67 row 67

## Scope
- g 1961-2008 (first_g 1961, 48 frames, 30 fps, 720x1280), hard cut in, Look A (client pick 28 Nov): 2D cast25 cards with an inflated normal-map shading pass, near plate backdrop with a crisp cast shadow where the shot is C / M, mild DOF on close shots only.
- Pipeline (film/v3/film25/s21): `d25.py` (rig, beauty 24 adaptive samples thr 0.02 OIDN 75 % + white-card shading pass 10 samples at 50 %), `post_d.py` (background grade, sprite colour x shading, face cap, ink occlusion), `finish.py`.
- Camera move: FOLLOW: the camera backs away at 0.045 D/frame while the tank closes at 0.08 D/frame, lateral drift 3.2 -> 0.2 D, lens 24 mm; the tank fills about 45-60 % of the width, drifting slightly left.
- Render: mean 30 s wall per frame per process (2 processes x 2 threads running at the same time; min 29, max 31).

## light_metrics
```
take.mkv (2 fr)                        luma 0.483 p1 0.054 p99 0.697 lc 0.0378 sat 0.414 chroma 23.3 a +1.2 b +1.3 p98 1.00 blue 0.42 warm 0.51 neut 0.07 M 69  PASS  (guides off: p99,lc,chroma)
```
## qa_jitter
```
overall median jitter px 0.27
```
## Framing numbers (from the per-frame meta)
- highest head top y 0 px (rule: heads above y 880 means head bottoms; head tops far above), lowest feet y 0 px (feet are below the frame edge when > 1280 or above y 860 when in frame).
## Notes
- Wide (W) street: the Mark I rolls toward the camera up the cobbled street of Flers (pose_on_ground yaw 270, set_drive every frame), now closer (tank front 23 D from the street end, camera 4 D) so it is the subject. Brick houses, church tower, blue sky; sky-hue clamp; vibrance 2.4, wb a* -1 b* +5, gamma 0.9. Re-rendered.
## Files
shot.py, d25.py / c25.py / post_d.py / finish.py (in ../s21), meta.json, contact.jpg, QA_AUTO.md, phone_sheet.jpg, take.mkv (frames, raw and work stay out of git).
