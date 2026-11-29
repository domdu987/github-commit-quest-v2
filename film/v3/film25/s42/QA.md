# s42 row 42

## Scope
- g 1266-1300 (first_g 1266, 35 frames, 30 fps, 720x1280), hard cut in, Look A (client pick 28 Nov): 2D cast25 cards with an inflated normal-map shading pass, near plate backdrop with a crisp cast shadow where the shot is C / M, mild DOF on close shots only.
- Pipeline (film/v3/film25/s21): `d25.py` (rig, beauty 24 adaptive samples thr 0.02 OIDN 75 % + white-card shading pass 10 samples at 50 %), `post_d.py` (background grade, sprite colour x shading, face cap, ink occlusion), `finish.py`.
- Camera move: PULL 10 % (camera 7.9 -> 8.7 D from the crew, lens 24 mm, ease) while the crew heave against the hull.
- Render: mean 65 s wall per frame per process (2 processes x 2 threads running at the same time; min 56, max 69).

## light_metrics
```
take.mkv (1 fr)                        luma 0.501 p1 0.098 p99 0.881 lc 0.0423 sat 0.490 chroma 31.3 a +1.5 b +4.7 p98 1.00 blue 0.42 warm 0.47 neut 0.05 M 89  PASS  (guides off: p1,p99)
```
## qa_jitter
```
overall median jitter px 1.09
```
## Framing numbers (from the per-frame meta)
- highest head top y 491 px (rule: heads above y 880 means head bottoms; head tops far above), lowest feet y 916 px (feet are below the frame edge when > 1280 or above y 860 when in frame).
## Notes
- M: the Mark I sunk to its sponsons in mud (state 'stuck'), three Tommies (tommy_a25 / c25 / d25 push poses, mirrored) heave in a 7-frame rhythm with squash accents and a nudge toward the hull; mud splat blobs fly from the tracks (6 staggered parabolas). The hull is dressed as one calm olive plate (camo swapped). DOF f/2.4 on the crew.
## Files
shot.py, d25.py / c25.py / post_d.py / finish.py (in ../s21), meta.json, contact.jpg, QA_AUTO.md, phone_sheet.jpg, take.mkv (frames, raw and work stay out of git).
