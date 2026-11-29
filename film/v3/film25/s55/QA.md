# QA s55 (film 25, g 1636-1658)

## Render
- 35 frames g 1630-1664 (row g 1636-1658 + handles), 59.2 s wall / frame mean (min 52.5, max 71.3), 0.0 s CPU, samples 20 thr 0.02 scale 0.75, OIDN, 2 procs x 2 threads
- post: pup.post_frame (post25 background grade + sprite x luminance-only shading, faces exact)

## light_metrics
```
take.mkv (1 fr)                        luma 0.502 p1 0.074 p99 0.974 lc 0.0343 sat 0.172 chroma 9.5 a +1.8 b +4.3 p98 0.56 blue 0.08 warm 0.78 neut 0.40 M 28  MISS  (guides off: p99,lc,chroma,sat_p98,M)
```

## qa_jitter
```
overall median jitter px 0.13
```

## qa_auto
PASS

## Faces
- g 1636: 7004 px exactly #fef7f6
- g 1647: 14524 px exactly #fef7f6
- g 1658: 15187 px exactly #fef7f6
