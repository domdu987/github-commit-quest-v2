# QA row 1+2 (g 0-43, first_g 0, 44 frames incl. handles)
- **Look A pipeline** (rig25.py): beauty 16 adaptive samples thr 0.03 OIDN at 75 %, shading pass (white cards + inflated normal map, 6 samples at 50 %), composite (set sharpen/clarity, gentle bg grade, sprite colour x shading, face centre exact #fef7f6, ink AO). Near backdrop plate + crisp 0.5 deg sun; mild DOF.
- **s/frame:** 49.5 s wall (mean over 44 frames, 2 threads, 2 processes running)
- **Camera move:** PUSH in through the doors (wide to close), eased
- **light_metrics:** `take.mkv (1 fr)                        luma 0.498 p1 0.128 p99 0.850 lc 0.0394 sat 0.452 chroma 27.8 a -0.2 b -0.0 p98 1.00 blue 0.48 warm 0.34 neut 0.10 M 91  PASS  (guides off: p1,p99,chroma,blue_frac,warm_frac)`
- **qa_auto:** see QA_AUTO.md (exit 0)
- **qa_jitter:** overall median jitter px 1.51
- 
