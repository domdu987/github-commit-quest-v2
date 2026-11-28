# QA s52 (film 25, g 1558-1591)

## Render
- 42 frames g 1552-1593 (row g 1558-1591 + handles), 87.7 s wall / frame mean (min 68.0, max 131.2), 150.8 s CPU, samples 20 thr 0.02 scale 0.75, OIDN, 2 procs x 2 threads
- post: t2lib.post_take (set sharpen + clarity, gentle grade, exposure/WB smoothed over the take)

## light_metrics
```
take.mkv (1 fr)                        luma 0.441 p1 0.067 p99 0.805 lc 0.0341 sat 0.366 chroma 23.6 a +4.2 b -2.7 p98 0.87 blue 0.47 warm 0.30 neut 0.03 M 65  MISS  (guides off: p99,lc,chroma,blue_frac,warm_frac)
```

## qa_jitter
```
0s shake   2.6px
overall median jitter px 2.77
```

## qa_auto
PASS

## Camera
- camera: first -> last frame of the row: subject distance 5.9 -> 4.3 D (scale +38.0 %), lateral camera travel 10.3 D = 186 % of the frame width per second (frame width 5.0 D at the subject)
