# QA row 37 (g 1071-1094, first_g 1071, 24 frames incl. handles)
- **Look A pipeline** (rig25.py): beauty 16 adaptive samples thr 0.03 OIDN at 75 %, shading pass (white cards + inflated normal map, 6 samples at 50 %), composite (set sharpen/clarity, gentle bg grade, sprite colour x shading, face centre exact #fef7f6, ink AO). Near backdrop plate + crisp 0.5 deg sun; mild DOF.
- **s/frame:** 17.0 s wall (mean over 24 frames, 2 threads, 2 processes running)
- **Camera move:** FOLLOW the crate swing (pan)
- **light_metrics:** `take.mkv (1 fr)                        luma 0.502 p1 0.116 p99 0.810 lc 0.0335 sat 0.472 chroma 23.4 a -1.3 b -1.6 p98 1.00 blue 0.58 warm 0.42 neut 0.07 M 99  PASS  (guides off: p1,p99,lc,chroma,blue_frac)`
- **qa_auto:** see QA_AUTO.md (exit 0)
- **qa_jitter:** overall median jitter px 6.21
- 
- **faces:** g_1083.png: 0 pixels exactly #fef7f6 (face centres are capped to shading 1.0 in the composite; rim at most 15 % darker)
