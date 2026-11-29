# QA s56 (film 25, g 1659-1687)

## Render
- 41 frames g 1653-1693 (row g 1659-1687 + handles), 52.5 s wall / frame mean (min 48.5, max 58.9), 0.0 s CPU, samples 20 thr 0.02 scale 0.75, OIDN, 2 procs x 2 threads
- post: pup.post_frame (post25 background grade + sprite x luminance-only shading, faces exact)

## light_metrics
```
take.mkv (1 fr)                        luma 0.497 p1 0.133 p99 0.792 lc 0.0259 sat 0.485 chroma 34.0 a +2.6 b +3.7 p98 1.00 blue 0.43 warm 0.48 neut 0.01 M 83  PASS  (guides off: p1,p99,lc)
```

## qa_jitter
```
overall median jitter px 0.82
```

## qa_auto
PASS

## Faces
- g 1659: 1136 px exactly #fef7f6
- g 1673: 1187 px exactly #fef7f6
- g 1687: 1214 px exactly #fef7f6
