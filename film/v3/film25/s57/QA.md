# QA s57 (film 25, g 1688-1723)

## Render
- 48 frames g 1682-1729 (row g 1688-1723 + handles), 61.7 s wall / frame mean (min 54.9, max 91.4), 112.2 s CPU, samples 20 thr 0.02 scale 0.75, OIDN, 2 procs x 2 threads
- post: t2lib.post_take (set sharpen + clarity, gentle grade, exposure/WB smoothed over the take)

## light_metrics
```
take.mkv (2 fr)                        luma 0.486 p1 0.095 p99 0.821 lc 0.0368 sat 0.444 chroma 29.6 a +2.2 b +2.5 p98 1.00 blue 0.48 warm 0.39 neut 0.06 M 86  PASS  (guides off: p1,p99,lc,blue_frac,warm_frac)
```

## qa_jitter
```
overall median jitter px 0.13
```

## qa_auto
PASS

## Camera
- camera: first -> last frame of the row: subject distance 7.7 -> 6.8 D (scale +12.2 %), lateral camera travel 0.2 D = 4 % of the frame width per second (frame width 4.9 D at the subject)
