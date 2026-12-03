# toon-3D test clip: how much faster without a visible loss (measured 2026-12-03)

Machine: 4 CPU cores, no GPU, Blender 5.3 bpy headless, Cycles CPU, 1 thread per process. All times are process CPU seconds (rusage) unless marked wall. Anything marked *estimate* is not measured.

## Result

| shot | frames compared | pass | before (runB, reference logs, all frames of the shot) | before (same frames only) | after (fast path) | change |
|---|---|---|---|---|---|---|
| A | 12 | set | 37.1 | 37.2 | 29.2 | -21 % |
| A | 12 | Kong | 18.5 | 18.7 | 14.0 | -25 % |
| A | 12 | join + post | 3.3 | 3.3 | 3.6 | +8 % |
| A | 12 | **total** | 59.0 | 59.3 | 47.2 | -20 % |
| B | 12 | set | 31.8 | 31.8 | 25.0 | -21 % |
| B | 12 | Kong | 36.4 | 35.9 | 28.6 | -20 % |
| B | 12 | join + post | 3.3 | 3.3 | 3.5 | +6 % |
| B | 12 | **total** | 71.6 | 71.2 | 57.6 | -19 % |
| C | 67 | set | 39.1 | 39.1 | 30.8 | -21 % |
| C | 67 | Kong | 13.6 | 13.6 | 9.5 | -30 % |
| C | 67 | join + post | 3.1 | 3.1 | 3.3 | +8 % |
| C | 67 | **total** | 55.9 | 55.9 | 44.1 | -21 % |

The fast total also contains the Python staging (pose, camera, lights, face decal): 0.48 / 0.50 / 0.47 CPU s per frame in A / B / C; runB's logged total does not include it (it is outside its timers).

Clip mix (92 A + 81 B + 67 C frames): **62.4 -> 49.9 CPU s per frame, 1.25x faster (-20 %)**. The A and B figures come from 12 frames each, C from all 67.

**Load matters for these numbers.** The 91 fast frames above were rendered by 6 processes on the 4 cores (4 for C, 1 for A, 1 for B), the reference by 4 processes: the fast CPU seconds are inflated by the oversubscription. To get a like-for-like figure, 6 frames (2 per shot) were rendered again in 4 processes on 4 cores, two processes at the fast settings and two at the runB settings (`--reference`), at the same time:

| g | shot | runB settings: set / Kong / post / total | fast: set / Kong / post / total | fast / runB | runB-settings frame vs approved frame (MAD) |
|---|---|---|---|---|---|
| 20 | A | 43.8 / 20.8 / 3.5 / 68.8 | 29.9 / 12.9 / 3.8 / 47.3 | 0.69 | 0.000 |
| 60 | A | 44.9 / 23.1 / 3.7 / 72.3 | 30.5 / 15.3 / 4.2 / 50.9 | 0.70 | 0.000 |
| 113 | B | 38.8 / 43.8 / 3.9 / 87.4 | 27.1 / 30.1 / 3.8 / 61.9 | 0.71 | 0.000 |
| 134 | B | 37.9 / 41.3 / 4.1 / 84.2 | 27.0 / 27.1 / 4.2 / 59.2 | 0.70 | 0.000 |
| 200 | C | 44.9 / 12.8 / 3.3 / 61.9 | 30.9 / 8.8 / 4.1 / 44.6 | 0.72 | 0.000 |
| 220 | C | 45.0 / 15.8 / 3.3 / 65.1 | 32.3 / 10.3 / 3.7 / 47.3 | 0.73 | 0.000 |

Totals here include the Python staging for both columns. Per shot, fast / runB: A 0.70, B 0.71, C 0.72. Applied to the reference logs' per-shot means and the clip mix: **62.4 -> 44.1 CPU s per frame, 1.42x faster (-29 %)** (*estimate*: 2 frames per shot scaled to the shot means).

Two things to read from this table. (1) The six runB-settings frames are bit-identical to the approved frames, yet they cost 12-22 %% more CPU seconds here than the approved render logged for the same frames (g20 56.4, g60 59.3, g113 72.8, g134 70.1, g200 53.3, g220 56.8). I did not find out why (machine slower at this hour, or something in my wrapper; runB itself was not re-run because it writes into film_b). (2) Because of that, the first table (today's fast frames against the earlier logs) understates the gain; the ratio measured side by side is 0.70-0.73. The two reference processes ran their last frame (C) after the fast processes had finished, with two cores idle, which if anything flatters the runB column for C.

### Wall time on 4 cores (*estimate*: frames x CPU s per frame of the clip mix / (4 cores x parallel efficiency) + start-up)

Parallel efficiency measured on this run: 0.96 (4342 CPU s of frame work + start-up in 1134 s wall on 4 cores; 6 processes ran on the 4 cores and two experiment processes were still finishing during the first minutes, so this is on the low side). cost.md measured 0.87 for the reference render; the table uses 0.87 for both columns so that they compare.

| piece | frames | before, wall h | after, wall h (from the 91-frame run, 6 processes) | after, wall h (from the like-for-like run) | saved |
|---|---|---|---|---|---|
| hook | 1280 | 6.4 | 5.1 | 4.5 | 1.3 to 1.9 h |
| scene 02 | 1776 | 8.8 | 7.1 | 6.2 | 1.8 to 2.6 h |

These assume the same shot mix and one character as this clip. Start-up (set build about 6.5 s + pose bake, about 15 s per worker process) is not in the table.

## What the fast path changes (runFast.py defaults)

1. **Set pass 4 samples instead of 6** (`--set-spp 4`). Cycles itself reports `Sample 0/6` for the set pass: the notes say 5, but `beauty.setup_render` leaves beauty6's 6 in place. Measured on single frames: C g200 43.5 -> 29.7 CPU s, B g134 35.6 -> 24.6.
2. **Kong pass 32 samples instead of 64** (`--kspp 32`, adaptive threshold 0.02 and min 8 unchanged). B g134 38.7 -> 27.4, A g60 20.9 -> 17.2.
3. **Tight border for the Kong pass** (`--tight 1`): the render border comes from his evaluated meshes (+ 3.5 % margin + shutter travel) instead of padded bone boxes. Pixel-identical (g200: MAD 0.000 against the padded border at 64 spp), border area in C 0.67 -> 0.26 of the frame, Kong pass 12.5 -> 10.7 CPU s. The join checks that no alpha touches the border's inner edge (`border_clip` in the log; maximum over all 91 frames: 0.0).
4. Nothing else: same resolution, same post18, same light, same motion blur, same denoiser.

## Profile of one frame per shot (runB settings, CPU s)

Cycles status callbacks (`bpy.app.handlers.render_stats`) were timestamped with process CPU time; the time between two callbacks is given to the earlier one.

| | C g200 set | C g200 Kong | B g134 set | B g134 Kong | A g60 set | A g60 Kong |
|---|---|---|---|---|---|---|
| whole pass | 43.48 | 12.48 | 35.62 | 38.72 | 40.61 | 20.94 |
| scene sync (depsgraph + object export) | 0.59 | 0.03 | 0.52 | 0.03 | 0.51 | 0.03 |
| texture loading | 0.25 | 0.05 | 0.26 | n/m | 0.25 | n/m |
| BVH build | 0.15 | 0.08 | 0.16 | 0.09 | 0.16 | 0.08 |
| path tracing + denoise (one status step) | 41.66 | 11.91 | 33.84 | 38.07 | 38.88 | 20.33 |
| compositor + EXR writing | 0.09 | 0.07 | n/m | n/m | n/m | n/m |
| Python staging before the pass | 0.85 | 0.28 | 0.65 | 0.36 | 0.82 | 0.32 |

Join + post18 (EXR reads, composite, grade, rain, bloom, PNG write, not split further): 3.23 / 3.48 / 3.07 CPU s. Denoiser alone: 1.7 CPU s (g200 set pass with the denoiser off: 41.78 against 43.48). From 6 / 4 / 3 samples on g134 (35.6 / 24.6 / 19.0) one set sample costs about 5.6 CPU s and everything else in the pass about 2 s.

**The suspicion is refuted.** Per-frame rebuild of static geometry (sync + BVH + textures) is about 1.0 CPU s of a 36-43 s set pass (2-3 %). The set pass is path tracing: about 96 %.

## Tried, with what each gave

| change | measured on | CPU s before -> after | MAD against the same frame at runB settings | verdict |
|---|---|---|---|---|
| Persistent data, 4 consecutive frames per process, all set passes then all Kong passes | C g200-203 | set 43.5 -> 44.2 / 44.1 / 44.3 (frames 2-4), Kong 12.5 -> 12.5 / 12.8 / 12.0 | 0.18 (g200) | REJECTED: no gain (sync 0.59 -> 0.24-0.36 s, textures 0.25 -> 0), and it changes pixels |
| same | A g60-63 | set 40.6 -> 40.0 / 42.0 / 40.8, Kong 20.9 -> 21.9 / 21.2 / 21.1 | 0.15 (g60) | REJECTED |
| Several frames per Blender process without reloading | - | runB already does this (one set build + bake per worker, then every frame) | - | nothing to gain |
| Shot C: render the set once, per frame only a crop | C | not built | - | REJECTED on evidence: the camera pans 4.9 deg (about 86 px) and moves 0.20 units over the shot (up to 3.5 px per frame at the end); between consecutive frames 10-11 % of the set pass pixels change by more than 10 % (rows 480-960: 23-35 % of pixels; top 480 rows 0-1 %): beacons (2.5 Hz), hazard lamps (1.5 Hz), fire light, rain ripples on the road (driver frame * 0.37) |
| Set pass 5 samples | C g200 | 43.5 -> 36.9 | 1.79 | works; smaller gain than 4 |
| Set pass 4 samples | C g200 / B g134 | 43.5 -> 29.7 / 35.6 -> 24.6 | 1.95 / 0.95 | **USED** |
| Set pass 3 samples | B g134 / A g60 | 35.6 -> 19.0 / 40.6 -> 22.0 | 1.12 / 2.19 | REJECTED: number-plate text and car edges smear at 1.5x zoom (exp/crop_s_60.png, exp/crop_s_134.png) |
| Set pass at 75 % size, Lanczos up | C g200 / B g134 / A g60 | 43.5 -> 25.4 / 35.6 -> 21.1 / 40.6 -> 24.3 | 2.26 / 1.05 / 1.92 | REJECTED: fastest single change (-41 %), but the set is visibly softer (plate text, car edges) next to the full-size Kong |
| Set pass denoiser off | C g200 | 43.5 -> 41.8 | - | timing only (the denoiser is 1.7 s) |
| Set pass adaptive sampling off | A g60 | 40.6 -> 42.2 | 0.05 | no gain (adaptive never stops a pixel at 6 samples) |
| Texture size limit 512 (simplify) | A g60 | 40.6 -> 42.5 | 0.16 | REJECTED: no gain |
| Kong pass 32 samples | B g134 / A g60 | 38.7 -> 27.4 / 20.9 -> 17.2 | 0.62 / 0.52 | **USED**: differences sit on the outline's anti-aliasing (exp/diff_k_134.png) |
| Kong pass 16 samples | B g134 / A g60 | 38.7 -> 20.6 / 20.9 -> 14.3 | 0.72 / 0.60 | REJECTED: outline still clean, but grain shows on the orange vest at 1.2x zoom (exp/crop_k_60.png) |
| Kong pass 16 samples, adaptive off | B g134 | 38.7 -> 21.2 | 0.72 | same picture as adaptive 16, slower |
| Kong pass 64 samples, adaptive threshold 0.05 | B g134 | 38.7 -> 28.4 | 0.16 | NOT USED but better than it looked: nearly the cost of 32 samples and four times closer to the reference. Only one frame measured. `--kspp 64 --knoise 0.05` |
| Kong pass 32 samples, threshold 0.05 | B g134 | 38.7 -> 23.8 | 0.65 | not looked at closely |
| Kong tight border (64 samples) | C g200 | 12.5 -> 10.7 | 0.000 | **USED** |
| Kong pass transparent bounces 24 -> 8 | C g200 (32 spp, tight) | 8.19 -> 8.18 | 0.00 vs 32 spp tight | no gain |
| Kong pass adaptive min samples 8 -> 4 | C g200 (32 spp, tight) | 8.19 -> 8.20 | 0.00 vs 32 spp tight | no gain |
| Camera / distance culling | - | not tried | - | BVH and sync are 1 s per frame; off-screen objects feed the wet-road reflections |

MAD = mean absolute difference of the final 8-bit frames (0..255 scale), all pixels, all channels.

## How far the fast frames are from the approved frames

Yardstick first. runB is **not** a pure function of the frame number: `dress()` deletes and rebuilds the work lamp at every shot change (`beauty.place_work_lamp`), which changes Cycles' light order and with it the noise pattern of the set pass. The approved B and C frames were rendered by workers that had rendered A (and B) first; the approved A frames by fresh workers. Measured: a fresh process at runB settings reproduces g60 bit for bit (MAD 0.000) but differs from the approved g134 by MAD 0.355 and from g200 by MAD 0.969; after dressing A and B first, g200 is bit-identical (MAD 0.000). runFast.py therefore dresses the earlier shots first (`--history 1`), and `runFast.py --reference` reproduces the approved frames exactly. So MAD 0.4-1.0 is what the SAME settings give with a different noise pattern.

| shot | frames | mean MAD | best | worst frame | its MAD | its 99th percentile pixel diff | its pixels differing by > 24 |
|---|---|---|---|---|---|---|---|
| A | 12 | 1.99 | 1.78 | g68 | 2.20 | 34 | 1.91 % |
| B | 12 | 1.48 | 1.30 | g127 | 1.83 | 33 | 1.88 % |
| C | 67 | 2.26 | 2.09 | g225 | 2.57 | 37 | 2.30 % |

Flicker, shot C, all 67 frames, mean |f(t-1) - 2 f(t) + f(t+1)| / 2 on the final frames (0..255): reference 4.273, fast 4.323 (+1.2 %); on the road and cars at the lower left (x < 250, y > 640): reference 3.314, fast 3.402 (+2.7 %). Mean frame-to-frame difference: reference 5.262, fast 5.301.

## What is visibly different (looked at, full resolution)

Looked at reference | fast | difference x8 at full resolution (nearest-neighbour zoom 1.25x-2.4x) for g174, g200, g225 (C), g60 (A), g134 (B), and at g199-g202 side by side for flicker. Crops are in `exp/v_*.png`.

- **Outline**: no difference seen on any of the five frames (g174 head and hair at 2.4x, g134 head / phone / glove at 1.4x, g60 full figure at 1.25x). The x8 difference shows a one-pixel line along every outline edge (different anti-aliasing samples), not a thicker, thinner or broken line.
- **Face** (g134 close-up, g174, g60): brows, eyes, mouth, stubble identical to the eye; difference only on their edges at x8.
- **Phone hand** (g134 at the ear; g200 and g225 hanging at the hip): same shape and tone; the blurred hand in g225 looks the same in both at 0.9x (not zoomed further).
- **Flat colour areas of Kong**: at x8 the orange vest (g60, g134) and the trousers and hair (g174, g200) show fine speckle = more sampling grain at 32 than at 64 samples. At 1.25x zoom without amplification I could not see it on g60; it was visible at 16 samples, which is why 16 was rejected.
- **Set, cars** (g174, g200, g225, g60): the soft blotches the denoiser leaves on car paint land in different places: g174 the blue pickup's tailgate (reference has a brown patch right of the plate, fast has a red glow patch around the left tail lamp); g60 the white pickup's side and wheel. Both versions have such blotches; neither is clean. Number plates stay as readable as in the reference (g174 "3ฬอ 9922", g200 "4ฉป 6272").
- **Road reflection** (g200, g225): the reflections of tail lamps and of the taxi keep their place and size; their ragged edges differ. Worst frame g225: the bright column that the taxi's hazard lamp throws down the wet road is a little dimmer and narrower in the fast frame (the largest coherent area in any difference picture).
- **Small lights**: g134 the street-lamp head at the left edge (x about 30, y about 455) differs clearly at x8 (a few pixels).
- **Flicker in C** (g199-g202 strip, `exp/v_flicker_C.png`): the white car's fender shading and the road puddles change from frame to frame in BOTH versions (the reference already shimmers at 6 samples); I could not tell the two strips apart by eye. The number: +1.2 % on the whole frame, +2.7 % on the lower-left road and cars (see above).
- Not different: sky, moon, skyline lights, signs (apart from edge pixels), rain, bloom, grade, framing.

Verdict: on stills I cannot point at a place where the fast frame is worse rather than different, except the slightly weaker hazard-lamp reflection in g225 and the Kong grain that only shows amplified. Against the approved frames the mean difference (1.5-2.3) is about twice what the SAME settings give with another noise pattern (0.4-1.0), so it is not nothing: whether the set shimmer reads the same in motion needs a look at the moving clip, which was not done.


## Commands

```
cd /tmp/claude-0/-home-user-github-commit-quest-v2/94b8b382-ecfe-5ec4-8832-97f03dd08322/scratchpad/dz09/v18/toon3d/fast
# any range, 4 workers; one invocation per shot is safest (see the yardstick paragraph); output: out/<tier>_<WxH>_H[_tag]/ or --out DIR
for w in 0 1 2 3; do python3 runFast.py --frames 173:240 --worker $w/4 --tier final --size 720x1280 --threads 1 --out out --tag C & done; wait
python3 runFast.py --at 4,12,20,28,36,44,52,60,68,76,84,91 --tier final --size 720x1280 --threads 1 --out out --tag A
python3 runFast.py --at 92,99,106,113,120,127,134,141,148,155,162,169 --tier final --size 720x1280 --threads 1 --out out --tag B
# the reference settings through the same script (bit-identical to the approved frames): add --reference
# compare / numbers / picture
python3 cmp.py out; python3 analyse.py; python3 mk_side.py; python3 mk_report.py
```

Flags: `--set-spp 4` `--kspp 32` `--tight 1` `--history 1` are the defaults. `--frames A:B` is half-open as in runB. Log: `log_<tag>_<worker>.jsonl` (cpu_set, cpu_kong, cpu_post, staging, border area, border_clip).

## Not checked

- The fast frames were not watched as moving video and no mp4 was made; flicker was judged from the number above and from neighbouring stills.
- A and B: 12 frames each, not the whole shots. No second character, no other set, no other camera distance.
- Wall hours are extrapolations from CPU s per frame; no long render was timed. 2 or 4 threads per process were not tried.
- Every single-frame experiment is ONE frame per shot at most (g200, g134, g60), run while 3 other render processes shared the 4 cores.
- The 64-sample / threshold 0.05 Kong setting was measured on g134 only and not rendered for the 91 frames.
- Hiding from the set pass the pixels Kong will cover (he fills a large part of shot B) was not tried: it needs a matte that is safe on motion-blurred edges. Light tree on/off was not re-measured.
- runB writes no f_XXXX_depth.png (it passes None to post18) and the reference folder has none; runFast.py does the same.
- Nothing under film/, film_b/out/final_720x1280_H_v2 or the mp4 was written. film_b is imported read-only; texture caches it creates on first use were already present.
