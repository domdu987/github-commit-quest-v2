# QA row 7 (g 154-190, first_g 154, 37 frames incl. handles)
- **Look A pipeline** (rig25.py): beauty 16 adaptive samples thr 0.03 OIDN at 75 %, shading pass (white cards + inflated normal map, 6 samples at 50 %), composite (set sharpen/clarity, gentle bg grade, sprite colour x shading, face centre exact #fef7f6, ink AO). Near backdrop plate + crisp 0.5 deg sun; mild DOF.
- **s/frame:** 29.7 s wall (mean over 37 frames, 2 threads, 2 processes running)
- **Camera move:** crane-down tilt + PUSH 10 %
- **light_metrics:** `take.mkv (1 fr)                        luma 0.499 p1 0.028 p99 0.913 lc 0.0643 sat 0.356 chroma 22.8 a -1.2 b +12.8 p98 0.83 blue 0.15 warm 0.62 neut 0.06 M 61  MISS  (guides off: chroma,sat_p98,M)`
- **qa_auto:** see QA_AUTO.md (exit 0)
- **qa_jitter:** overall median jitter px 0.11
- 
