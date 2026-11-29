# QA row 12 (g 285-315, first_g 285, 31 frames incl. handles)
- **Look A pipeline** (rig25.py): beauty 16 adaptive samples thr 0.03 OIDN at 75 %, shading pass (white cards + inflated normal map, 6 samples at 50 %), composite (set sharpen/clarity, gentle bg grade, sprite colour x shading, face centre exact #fef7f6, ink AO). Near backdrop plate + crisp 0.5 deg sun; mild DOF.
- **s/frame:** 27.6 s wall (mean over 31 frames, 2 threads, 2 processes running)
- **Camera move:** PUNCH 20 % on the ping
- **light_metrics:** `take.mkv (1 fr)                        luma 0.501 p1 0.097 p99 0.973 lc 0.0459 sat 0.455 chroma 28.5 a -0.9 b -2.0 p98 0.70 blue 0.50 warm 0.38 neut 0.05 M 80  PASS  (guides off: p1,p99,sat_p98,blue_frac,warm_frac)`
- **qa_auto:** see QA_AUTO.md (exit 0)
- **qa_jitter:** overall median jitter px 0.13
- 
