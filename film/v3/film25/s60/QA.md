# QA row 60+61 (g 1778-1812, first_g 1778, 35 frames incl. handles)
- **Look A pipeline** (rig25.py): beauty 16 adaptive samples thr 0.03 OIDN at 75 %, shading pass (white cards + inflated normal map, 6 samples at 50 %), composite (set sharpen/clarity, gentle bg grade, sprite colour x shading, face centre exact #fef7f6, ink AO). Near backdrop plate + crisp 0.5 deg sun; mild DOF.
- **s/frame:** 25.6 s wall (mean over 35 frames, 2 threads, 2 processes running)
- **Camera move:** PUSH 10 %, PUNCH 15 % on the lid open (g 1801)
- **light_metrics:** `take.mkv (1 fr)                        luma 0.500 p1 0.111 p99 0.955 lc 0.0311 sat 0.450 chroma 23.0 a -0.1 b +0.9 p98 0.86 blue 0.47 warm 0.50 neut 0.20 M 92  PASS  (guides off: p1,p99,lc,chroma,blue_frac)`
- **qa_auto:** see QA_AUTO.md (exit 0)
- **qa_jitter:** overall median jitter px 0.21
- 
- **faces:** g_1795.png: 0 pixels exactly #fef7f6 (face centres are capped to shading 1.0 in the composite; rim at most 15 % darker)
