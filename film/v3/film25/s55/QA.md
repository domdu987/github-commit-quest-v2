# QA s55 (film 25, g 1636-1658)

## Render
- 35 frames g 1630-1664 (row g 1636-1658 + handles), 57.0 s wall / frame mean (min 52.0, max 66.7), 0.0 s CPU, samples 20 thr 0.02 scale 0.75, OIDN, 2 procs x 2 threads
- post: pup.post_frame (post25 background grade + sprite x luminance-only shading, faces exact)

## light_metrics
```
take.mkv (1 fr)                        luma 0.408 p1 0.074 p99 0.974 lc 0.0319 sat 0.514 chroma 24.4 a -0.2 b -18.7 p98 0.85 blue 0.76 warm 0.15 neut 0.07 M 75  MISS  (guides off: p99,lc,chroma,sat_p98,blue_frac,warm_frac)
```

## qa_jitter
```
overall median jitter px 0.11
```

## qa_auto
PASS

## Faces
- g 1636: 7014 px exactly #fef7f6
- g 1647: 14530 px exactly #fef7f6
- g 1658: 15205 px exactly #fef7f6
