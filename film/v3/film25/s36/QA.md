# QA row 36 (g 1043-1070, first_g 1043, 28 frames incl. handles)
- **Look A pipeline** (rig25.py): beauty 16 adaptive samples thr 0.03 OIDN at 75 %, shading pass (white cards + inflated normal map, 6 samples at 50 %), composite (set sharpen/clarity, gentle bg grade, sprite colour x shading, face centre exact #fef7f6, ink AO). Near backdrop plate + crisp 0.5 deg sun; mild DOF.
- **s/frame:** 32.5 s wall (mean over 28 frames, 2 threads, 2 processes running)
- **Camera move:** FOLLOW the brush stroke
- **light_metrics:** `take.mkv (1 fr)                        luma 0.501 p1 0.092 p99 0.957 lc 0.0365 sat 0.466 chroma 23.2 a -2.8 b -3.4 p98 0.94 blue 0.70 warm 0.26 neut 0.02 M 78  PASS  (guides off: p1,p99,lc,chroma,blue_frac,warm_frac)`
- **qa_auto:** see QA_AUTO.md (exit 0)
- **qa_jitter:** overall median jitter px 0.35
- 
- **faces:** g_1057.png: 5324 pixels exactly #fef7f6 (face centres are capped to shading 1.0 in the composite; rim at most 15 % darker)
