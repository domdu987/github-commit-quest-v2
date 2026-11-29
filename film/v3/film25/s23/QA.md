# s23 row 23

## Scope
- g 676-711 (first_g 676, 36 frames, 30 fps, 720x1280), hard cut in, Look A (client pick 28 Nov): 2D cast25 cards with an inflated normal-map shading pass, near plate backdrop with a crisp cast shadow where the shot is C / M, mild DOF on close shots only.
- Pipeline (film/v3/film25/s21): `d25.py` (rig, beauty 24 adaptive samples thr 0.02 OIDN 75 % + white-card shading pass 10 samples at 50 %), `post_d.py` (background grade, sprite colour x shading, face cap, ink occlusion), `finish.py`.
- Camera move: FOLLOW: the camera travels with the pair (V 0.10 D/frame), low behind-right (azimuth 14 deg off the travel axis), slow push 5.0 -> 4.3 D at 30 mm; the pair keeps the frame centre while the background scrolls.
- Render: mean 58 s wall per frame per process (2 processes x 2 threads running at the same time; min 51, max 76).

## light_metrics
```
take.mkv (1 fr)                        luma 0.506 p1 0.079 p99 0.914 lc 0.0312 sat 0.418 chroma 26.7 a -1.8 b +5.6 p98 0.90 blue 0.39 warm 0.39 neut 0.09 M 73  PASS  (guides off: lc,chroma,warm_frac)
```
## qa_jitter
```
overall median jitter px 1.23
```
## Framing numbers (from the per-frame meta)
- highest head top y 418 px (rule: heads above y 880 means head bottoms; head tops far above), lowest feet y 1270 px (feet are below the frame edge when > 1280 or above y 860 when in frame).
## Notes
- Re-staged per the director: the tank's tail wheels and axle flank the general 1.3 D behind them, he marches knees-up behind its backside waving the flag with the bum-wiggle (heading sways +-2.2 deg every 12 frames), mouth open cheer, no lip-sync. M framing, head about 0.2 of the width, he fills about 40 % of the frame height. Plain plate wall 5 D left catches the shadows; neutral clear blue sky (hue clamp). Deviation: 40 % rather than 45-55 % of the frame height.
## Files
shot.py, d25.py / c25.py / post_d.py / finish.py (in ../s21), meta.json, contact.jpg, QA_AUTO.md, phone_sheet.jpg, take.mkv (frames, raw and work stay out of git).
