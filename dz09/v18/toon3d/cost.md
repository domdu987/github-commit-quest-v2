# toon-3D test: measured render cost

Machine: 4 CPU cores, no GPU, Blender 5.3 Cycles. Final tier, 720x1280, 24 fps, 4 workers x 1 thread.
Every frame is two renders plus a composite: the set (5 samples + denoiser, bounces, Kong casting shadows and
reflections but hidden from the lens), then Kong alone (toon shader, up to 64 samples, motion blur on, no bounces,
no denoiser), then the join, grade, rain, bloom and foreground-only lens blur.

CPU seconds are process CPU time measured per frame by the render script (240 of 240 frames logged).

| shot | frames | set pass | Kong pass | join + post | total CPU s / frame | min | max |
|---|---|---|---|---|---|---|---|
| A | 92 | 58.0 | 29.3 | 5.9 | **93.3** | 87.1 | 109.0 |
| B | 81 | 44.0 | 49.1 | 4.4 | **97.7** | 90.0 | 114.4 |
| C | 67 | 50.5 | 19.2 | 3.6 | **73.5** | 67.6 | 82.5 |
| all | 240 | 51.2 | 33.2 | 4.7 | **89.3** | 67.6 | 114.4 |

This clip: 21428 CPU s for 240 frames = 5.95 CPU hours, plus about 15 s of start-up per worker (set build and the pose bake).
Measured wall time of the final render: two measured runs on 4 workers: 132 frames (end of A, B, first C) in 51.2 min for 11224 CPU s of frame work (91 % of the 4 cores), and the 67 frames of shot C again in 25.9 min for 4927 CPU s (79 %). Start-up (set build and bake, about 15 s per worker) and the other small jobs that ran beside the second batch are inside the wall time. The first 108 frames were rendered before a container restart and their wall time was not kept.


## What longer pieces would take (estimate)

Extrapolated from the mean above, 4 workers on 4 cores, one character on screen. These are estimates, not measurements.

| piece | frames | CPU hours | wall hours on 4 cores |
|---|---|---|---|
| hook, 53.33 s | 1280 | 31.7 | 9.1 |
| scene 02, 74.0 s | 1776 | 44.0 | 12.6 |

Wall hours use the parallel efficiency measured on this render (0.87 of 4 cores).

For comparison the paper-puppet film costs about 65 to 68 CPU s per frame at the same size (figure from the hook and
scene 02 notes, not re-measured here), so a toon-3D frame costs about 1.34 times a puppet frame.

What changes the estimate:

- Each extra toon-3D character adds roughly one more Kong pass share (the Kong pass is 33 CPU s of the 89); a shot with four characters would be near 159 CPU s per frame.
- Close shots cost more in the Kong pass (shot B against A and C above) because he covers more pixels.
- The set pass is unchanged from the puppet film; rendering at 75 % and scaling up would cut it by about 40 %, at a cost in sharpness that was not tested here.
