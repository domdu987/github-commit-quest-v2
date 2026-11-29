# QA s55 (film 25, g 1636-1658)

## Render
- 35 frames g 1630-1664 (row g 1636-1658 + handles), 64.7 s wall / frame mean (min 51.6, max 117.2), 0.0 s CPU, samples 20 thr 0.02 scale 0.75, OIDN, 2 procs x 2 threads
- post: pup.post_frame (post25 background grade + sprite x luminance-only shading, faces exact)

## light_metrics
```
take.mkv (1 fr)                        luma 0.502 p1 0.074 p99 0.974 lc 0.0332 sat 0.462 chroma 20.8 a -13.5 b -7.7 p98 0.70 blue 0.77 warm 0.14 neut 0.07 M 82  MISS  (guides off: p99,lc,chroma,sat_p98,blue_frac,warm_frac)
```

## qa_jitter
```
overall median jitter px 0.14
```

## qa_auto
PASS

## Faces
- g 1636: 7008 px exactly #fef7f6
- g 1647: 14524 px exactly #fef7f6
- g 1658: 15191 px exactly #fef7f6
