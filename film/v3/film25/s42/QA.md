# QA row 42 (g 1266-1300, first_g 1266, 35 frames incl. handles)
- **Look A pipeline** (rig25.py): beauty 16 adaptive samples thr 0.03 OIDN at 75 %, shading pass (white cards + inflated normal map, 6 samples at 50 %), composite (set sharpen/clarity, gentle bg grade, sprite colour x shading, face centre exact #fef7f6, ink AO). Near backdrop plate + crisp 0.5 deg sun; mild DOF.
- **s/frame:** 31.9 s wall (mean over 35 frames, 2 threads, 2 processes running)
- **Camera move:** PULL 10 % as the crew push
- **light_metrics:** `take.mkv (1 fr)                        luma 0.496 p1 0.100 p99 0.969 lc 0.0441 sat 0.444 chroma 31.4 a -0.6 b -2.1 p98 0.81 blue 0.35 warm 0.42 neut 0.05 M 93  PASS  (guides off: p1,p99,sat_p98)`
- **qa_auto:** see QA_AUTO.md (exit 0)
- **qa_jitter:** overall median jitter px 0.19
- 
