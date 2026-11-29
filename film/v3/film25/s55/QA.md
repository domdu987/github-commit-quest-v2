# QA s55 (film 25, g 1636-1658)

## Render
- 35 frames g 1630-1664 (row g 1636-1658 + handles), 55.9 s wall / frame mean (min 47.0, max 72.7), 0.0 s CPU, samples 20 thr 0.02 scale 0.75, OIDN, 2 procs x 2 threads
- post: pup.post_frame (post25 background grade + sprite x luminance-only shading, faces exact)

## light_metrics
```
take.mkv (1 fr)                        luma 0.464 p1 0.074 p99 0.974 lc 0.0374 sat 0.432 chroma 24.9 a +5.8 b +4.9 p98 0.75 blue 0.32 warm 0.59 neut 0.08 M 82  PASS  (guides off: p99,lc,chroma,sat_p98)
```

## qa_jitter
```
overall median jitter px 0.15
```

## qa_auto
PASS

## Faces
- g 1636: 7003 px exactly #fef7f6
- g 1647: 14536 px exactly #fef7f6
- g 1658: 15182 px exactly #fef7f6
