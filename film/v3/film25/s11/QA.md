# QA row 11 (g 260-284, first_g 260, 25 frames incl. handles)
- **Look A pipeline** (rig25.py): beauty 16 adaptive samples thr 0.03 OIDN at 75 %, shading pass (white cards + inflated normal map, 6 samples at 50 %), composite (set sharpen/clarity, gentle bg grade, sprite colour x shading, face centre exact #fef7f6, ink AO). Near backdrop plate + crisp 0.5 deg sun; mild DOF.
- **s/frame:** 29.5 s wall (mean over 25 frames, 2 threads, 2 processes running)
- **Camera move:** FOLLOW the helmet up (tilt)
- **light_metrics:** `take.mkv (1 fr)                        luma 0.504 p1 0.060 p99 0.962 lc 0.0435 sat 0.393 chroma 23.3 a -1.3 b -1.5 p98 0.82 blue 0.58 warm 0.39 neut 0.09 M 85  MISS  (guides off: p99,chroma,sat_p98,blue_frac,warm_frac)`
- **qa_auto:** see QA_AUTO.md (exit 0)
- **qa_jitter:** overall median jitter px 1.02
- 
