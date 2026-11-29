# QA row 38 (g 1095-1134, first_g 1095, 40 frames incl. handles)
- **Look A pipeline** (rig25.py): beauty 16 adaptive samples thr 0.03 OIDN at 75 %, shading pass (white cards + inflated normal map, 6 samples at 50 %), composite (set sharpen/clarity, gentle bg grade, sprite colour x shading, face centre exact #fef7f6, ink AO). Near backdrop plate + crisp 0.5 deg sun; mild DOF.
- **s/frame:** 16.2 s wall (mean over 40 frames, 2 threads, 2 processes running)
- **Camera move:** slow ARC 6 deg round the crate
- **light_metrics:** `take.mkv (1 fr)                        luma 0.500 p1 0.112 p99 0.849 lc 0.0261 sat 0.433 chroma 23.5 a +1.7 b +4.4 p98 0.84 blue 0.46 warm 0.53 neut 0.18 M 84  PASS  (guides off: p1,p99,lc,chroma,sat_p98,blue_frac)`
- **qa_auto:** see QA_AUTO.md (exit 0)
- **qa_jitter:** overall median jitter px 0.26
- 
- **faces:** g_1115.png: 0 pixels exactly #fef7f6 (face centres are capped to shading 1.0 in the composite; rim at most 15 % darker)
