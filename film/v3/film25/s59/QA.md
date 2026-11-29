# QA row 59 (g 1746-1777, first_g 1746, 32 frames incl. handles)
- **Look A pipeline** (rig25.py): beauty 16 adaptive samples thr 0.03 OIDN at 75 %, shading pass (white cards + inflated normal map, 6 samples at 50 %), composite (set sharpen/clarity, gentle bg grade, sprite colour x shading, face centre exact #fef7f6, ink AO). Near backdrop plate + crisp 0.5 deg sun; mild DOF.
- **s/frame:** 29.4 s wall (mean over 32 frames, 2 threads, 2 processes running)
- **Camera move:** PULL 10 % (reveal the Tommies)
- **light_metrics:** `take.mkv (1 fr)                        luma 0.488 p1 0.099 p99 0.878 lc 0.0449 sat 0.429 chroma 29.9 a +0.9 b -4.2 p98 0.77 blue 0.44 warm 0.37 neut 0.05 M 85  PASS  (guides off: p1,p99,sat_p98,warm_frac)`
- **qa_auto:** see QA_AUTO.md (exit 0)
- **qa_jitter:** overall median jitter px 0.29
- 
