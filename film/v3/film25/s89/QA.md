# QA row 8+9 (g 191-231, first_g 191, 41 frames incl. handles)
- **Look A pipeline** (rig25.py): beauty 16 adaptive samples thr 0.03 OIDN at 75 %, shading pass (white cards + inflated normal map, 6 samples at 50 %), composite (set sharpen/clarity, gentle bg grade, sprite colour x shading, face centre exact #fef7f6, ink AO). Near backdrop plate + crisp 0.5 deg sun; mild DOF.
- **s/frame:** 27.6 s wall (mean over 41 frames, 2 threads, 2 processes running)
- **Camera move:** FOLLOW pan from the Tommy to the German
- **light_metrics:** `take.mkv (1 fr)                        luma 0.500 p1 0.064 p99 0.974 lc 0.0521 sat 0.471 chroma 32.8 a -0.6 b -1.8 p98 0.74 blue 0.42 warm 0.36 neut 0.06 M 87  PASS  (guides off: p99,sat_p98,warm_frac)`
- **qa_auto:** see QA_AUTO.md (exit 0)
- **qa_jitter:** overall median jitter px 0.23
- 
