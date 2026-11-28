# QA s41 (film 25, g 1227-1265)

## Render
- 51 frames g 1221-1271 (row g 1227-1265 + handles), 97.8 s wall / frame mean (min 75.0, max 118.3), 158.7 s CPU, samples 20 thr 0.02 scale 0.75, OIDN, 2 procs x 2 threads
- post: t2lib.post_take (set sharpen + clarity, gentle grade, exposure/WB smoothed over the take)

## light_metrics
```
take.mkv (2 fr)                        luma 0.478 p1 0.051 p99 0.858 lc 0.0230 sat 0.422 chroma 22.6 a +1.6 b +3.2 p98 1.00 blue 0.42 warm 0.42 neut 0.11 M 61  PASS  (guides off: p99,lc,chroma,M)
```

## qa_jitter
```
overall median jitter px 0.18
```

## qa_auto
PASS

## Camera
- camera: first -> last frame of the row: subject distance 19.5 -> 16.6 D (scale +17.7 %), lateral camera travel 1.4 D = 7 % of the frame width per second (frame width 16.5 D at the subject)
