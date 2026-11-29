# QA s23 (film 25, g 676-711)

## Render
- 48 frames g 670-717 (row g 676-711 + handles), 64.0 s wall / frame mean (min 58.3, max 69.0), 0.0 s CPU, samples 20 thr 0.03 scale 0.75, OIDN, 2 procs x 2 threads
- post: pup.post_frame (post25 background grade + sprite x luminance-only shading, faces exact)

## light_metrics
```
take.mkv (2 fr)                        luma 0.513 p1 0.074 p99 0.768 lc 0.0306 sat 0.422 chroma 27.6 a -4.6 b +6.9 p98 0.98 blue 0.45 warm 0.19 neut 0.05 M 71  MISS  (guides off: p99,lc,chroma,blue_frac,warm_frac)
```

## qa_jitter
```
overall median jitter px 0.61
```

## qa_auto
PASS

## Faces
- g 676: 23 px exactly #fef7f6
- g 694: 67 px exactly #fef7f6
- g 711: 61 px exactly #fef7f6
