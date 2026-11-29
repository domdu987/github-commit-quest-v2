# QA row 35 (g 1016-1042, first_g 1016, 27 frames incl. handles)
- **Look A pipeline** (rig25.py): beauty 16 adaptive samples thr 0.03 OIDN at 75 %, shading pass (white cards + inflated normal map, 6 samples at 50 %), composite (set sharpen/clarity, gentle bg grade, sprite colour x shading, face centre exact #fef7f6, ink AO). Near backdrop plate + crisp 0.5 deg sun; mild DOF.
- **s/frame:** 31.9 s wall (mean over 27 frames, 2 threads, 2 processes running)
- **Camera move:** FOLLOW the hammer, slide right
- **light_metrics:** `take.mkv (1 fr)                        luma 0.501 p1 0.093 p99 0.974 lc 0.0436 sat 0.413 chroma 20.9 a -4.9 b -5.1 p98 1.00 blue 0.76 warm 0.16 neut 0.04 M 70  PASS  (guides off: p1,p99,chroma,blue_frac,warm_frac)`
- **qa_auto:** see QA_AUTO.md (exit 0)
- **qa_jitter:** overall median jitter px 0.3
- 
- **faces:** g_1029.png: 13598 pixels exactly #fef7f6 (face centres are capped to shading 1.0 in the composite; rim at most 15 % darker)
