# s23 row 23

## Scope
- g 676-711 (first_g 676, 36 frames, 30 fps, 720x1280), hard cut in, Look A (client pick 28 Nov): 2D cast25 cards with an inflated normal-map shading pass, near plate backdrop with a crisp cast shadow where the shot is C / M, mild DOF on close shots only.
- Pipeline (film/v3/film25/s21): `d25.py` (rig, beauty 24 adaptive samples thr 0.02 OIDN 75 % + white-card shading pass 10 samples at 50 %), `post_d.py` (background grade, sprite colour x shading, face cap, ink occlusion), `finish.py`.
- Camera move: FOLLOW: the camera travels with the pair (V 0.10 D/frame), low behind (azimuth 6 deg off the travel axis), slow push 5.0 -> 4.3 D, lens 23 mm.
- Render: mean 57 s wall per frame per process (2 processes x 2 threads running at the same time; min 53, max 62).

## light_metrics
```
take.mkv (1 fr)                        luma 0.512 p1 0.085 p99 0.872 lc 0.0264 sat 0.434 chroma 27.9 a -3.5 b +6.6 p98 0.95 blue 0.40 warm 0.27 neut 0.17 M 73  MISS  (guides off: p1,p99,lc,chroma,warm_frac)
```
## qa_jitter
```
overall median jitter px 0.86
```
## Framing numbers (from the per-frame meta)
- highest head top y 443 px (rule: heads above y 880 means head bottoms; head tops far above), lowest feet y 1086 px (feet are below the frame edge when > 1280 or above y 860 when in frame).
## Notes
- Fix after director review: the camera is wider and straight behind, so BOTH tail wheels and the axle between them are in frame with the general standing between them (no floating disc at the edge); the tank's rear and hull show beyond. Knees-up march with the flag, bum-wiggle (tank heading sways +-2.2 deg), mouth open cheer. Plate wall left; neutral blue sky (hue clamp). The general is about 30 % of the frame height.
## Files
shot.py, d25.py / c25.py / post_d.py / finish.py (in ../s21), meta.json, contact.jpg, QA_AUTO.md, phone_sheet.jpg, take.mkv (frames, raw and work stay out of git).
