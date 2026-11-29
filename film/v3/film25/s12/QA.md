# QA row 12 (g 285-315, first_g 285, 31 frames incl. handles)
- **Look A pipeline** (rig25.py): beauty 16 adaptive samples thr 0.03 OIDN at 75 %, shading pass (white cards + inflated normal map, 6 samples at 50 %), composite (set sharpen/clarity, gentle bg grade, sprite colour x shading, face centre exact #fef7f6, ink AO). Near backdrop plate + crisp 0.5 deg sun; mild DOF.
- **s/frame:** 28.4 s wall (mean over 31 frames, 2 threads, 2 processes running)
- **Camera move:** PUNCH 20 % on the ping
- **light_metrics:** `take.mkv (1 fr)                        luma 0.500 p1 0.092 p99 0.974 lc 0.0494 sat 0.454 chroma 30.3 a -0.4 b -1.6 p98 0.69 blue 0.41 warm 0.44 neut 0.07 M 86  PASS  (guides off: p1,p99,sat_p98)`
- **qa_auto:** see QA_AUTO.md (exit 0)
- **qa_jitter:** overall median jitter px 0.09
- 
