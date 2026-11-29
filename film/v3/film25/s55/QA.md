# QA s55 (film 25, g 1636-1658)

## Render
- 35 frames g 1630-1664 (row g 1636-1658 + handles), 62.4 s wall / frame mean (min 51.2, max 122.0), 0.0 s CPU, samples 20 thr 0.02 scale 0.75, OIDN, 2 procs x 2 threads
- post: pup.post_frame (post25 background grade + sprite x luminance-only shading, faces exact)

## light_metrics
```
take.mkv (1 fr)                        luma 0.502 p1 0.074 p99 0.974 lc 0.0341 sat 0.164 chroma 8.7 a +2.0 b +4.5 p98 0.56 blue 0.09 warm 0.76 neut 0.41 M 27  MISS  (guides off: p99,lc,chroma,sat_p98,M)
```

## qa_jitter
```
overall median jitter px 0.14
```

## qa_auto
PASS

## Faces
- g 1636: 7006 px exactly #fef7f6
- g 1647: 14524 px exactly #fef7f6
- g 1658: 15187 px exactly #fef7f6
