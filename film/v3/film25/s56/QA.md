# QA s56 (film 25, g 1659-1687)

## Render
- 41 frames g 1653-1693 (row g 1659-1687 + handles), 52.5 s wall / frame mean (min 48.5, max 58.9), 0.0 s CPU, samples 20 thr 0.02 scale 0.75, OIDN, 2 procs x 2 threads
- post: pup.post_frame (post25 background grade + sprite x luminance-only shading, faces exact)

## light_metrics
```
take.mkv (1 fr)                        luma 0.501 p1 0.141 p99 0.777 lc 0.0252 sat 0.375 chroma 24.8 a +1.9 b +4.6 p98 0.81 blue 0.43 warm 0.49 neut 0.01 M 61  MISS  (guides off: p1,p99,lc,chroma,sat_p98,M)
```

## qa_jitter
```
overall median jitter px 0.92
```

## qa_auto
PASS

## Faces
- g 1659: 1138 px exactly #fef7f6
- g 1673: 1190 px exactly #fef7f6
- g 1687: 1218 px exactly #fef7f6
