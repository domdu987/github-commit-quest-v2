# QA row 10 (g 232-259, first_g 232, 28 frames incl. handles)
- **Look A pipeline** (rig25.py): beauty 16 adaptive samples thr 0.03 OIDN at 75 %, shading pass (white cards + inflated normal map, 6 samples at 50 %), composite (set sharpen/clarity, gentle bg grade, sprite colour x shading, face centre exact #fef7f6, ink AO). Near backdrop plate + crisp 0.5 deg sun; mild DOF.
- **s/frame:** 27.8 s wall (mean over 28 frames, 2 threads, 2 processes running)
- **Camera move:** PUSH 10 %
- **light_metrics:** `take.mkv (1 fr)                        luma 0.451 p1 0.071 p99 0.974 lc 0.0512 sat 0.531 chroma 28.5 a -1.5 b -1.0 p98 1.00 blue 0.48 warm 0.44 neut 0.08 M 114  MISS  (guides off: p99,blue_frac)`
- **qa_auto:** see QA_AUTO.md (exit 0)
- **qa_jitter:** overall median jitter px 0.86
- 
