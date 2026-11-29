# s14 row 14

## Scope
- g 353-395 (first_g 353, 43 frames, 30 fps, 720x1280), hard cut in, Look A (client pick 28 Nov): 2D cast25 cards with an inflated normal-map shading pass, near plate backdrop with a crisp cast shadow where the shot is C / M, mild DOF on close shots only.
- Pipeline (film/v3/film25/s21): `d25.py` (rig, beauty 24 adaptive samples thr 0.02 OIDN 75 % + white-card shading pass 10 samples at 50 %), `post_d.py` (background grade, sprite colour x shading, face cap, ink occlusion), `finish.py`.
- Camera move: Top-down-ish FOLLOW of the model (camera 4.2 D above the table, 1.9 D toward the viewer, lens 30 mm) tracking it with a small lead; the follow eases in as the model lands on the far side; no pull to a face.
- Render: mean 77 s wall per frame per process (2 processes x 2 threads running at the same time; min 73, max 79).

## light_metrics
```
take.mkv (1 fr)                        luma 0.491 p1 0.149 p99 0.838 lc 0.0275 sat 0.360 chroma 24.3 a +2.7 b +1.6 p98 0.98 blue 0.33 warm 0.64 neut 0.20 M 88  MISS  (guides off: p1,p99,lc,chroma)
```
## qa_jitter
```
overall median jitter px 0.62
```
## Framing numbers (from the per-frame meta)
- highest head top y 0 px (rule: heads above y 880 means head bottoms; head tops far above), lowest feet y 0 px (feet are below the frame edge when > 1280 or above y 860 when in frame).
## Notes
- Close INSERT, no face: warm oak table (warm area lamp + the set's lamp), blueprint-blue paper plan sheet (replaces the green baize), model trench groove; the model Mark I (set_model_tank u 0.04 -> 0.96, eased) climbs the near lip, bridges the groove and comes down the far side, tracks scrolling; the hook solves the pose on the table/groove profile so the tracks touch at all times. The engineer's hand: a simple 3D forearm with rolled cuff and palm from the bottom edge, fingers on the hull, moving with the model (stylised, not the cast25 hand). Vibrance 1.65 (1.95 for g 361-372 over the groove, where the wood tiles dominate).
## Files
shot.py, d25.py / c25.py / post_d.py / finish.py (in ../s21), meta.json, contact.jpg, QA_AUTO.md, phone_sheet.jpg, take.mkv (frames, raw and work stay out of git).
