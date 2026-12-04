สรุป (ภาษาไทย)
1. D (เสี้ยวเงาฟ้าม่วงล่างขวา, เส้นหัวหนา-บางสีคราม, การ์ดไม่เรืองแสง, เงาวงรีใต้เท้า) อ่านออกที่จอกว้าง 360 px ทุกช็อต: เสี้ยวต่างจากผิว 6.3-10.3 dL*, เส้นด้านหนาเป็น 1.6-2.3 เท่าของด้านบาง (วัดได้ 3 ช็อต), ไฟจริงในฉากยังเรืองแสงเท่าเดิม (98-100 %), CPU ไม่เพิ่ม (-11 % ถึง +5 % อยู่ในช่วงแกว่งปกติ -12 % ถึง +8 %)
2. ข้อเสียของ D: หน้าตัวละครมืดลง 4-5 %, ผมและเสื้อผ้าสีเข้มจมไปกับฉากกลางคืนเพราะไม่มีแสงเรืองรอบตัว (ring30 ลด 5-11 ระดับในช็อตภายนอก) และไฟสีฟ้าบนตัก Kong ใน S083 ถูกตัดแสงเรืองไปด้วยเพราะอยู่ในหน้ากากของตัวละคร
3. E (เพิ่มพระจันทร์แสงแข็งมุม 45 องศา) ให้เงาที่เท้าอ่านออกชัดเฉพาะ S098 (31.6 % ของพื้นที่รอบเท้า, 12.9 % มืดเกิน 35 %); S062 และ S087 เงาจาง ส่วนในห้องโดยสาร (S090, S083) ไม่มีเงาตัวละครเลย
4. ข้อเสียของ E: หน้ามืดลงอีก (S087 -15 % จาก A) เพราะทิศแสงที่วาดบนการ์ดเปลี่ยนตามพระจันทร์, แสงไฟหน้ารถใน S062 กลายเป็นสีม่วงอ่อน, เกิดวงเทาของพระจันทร์สะท้อนกระจกบนผม Kong ใน S083 และ CPU เพิ่ม +19 % / +32 % ในช็อตห้องโดยสาร
5. ไม่มีไฟล์ production ถูกแก้ (checksum ก่อน/หลังต่างกันเฉพาะไฟล์ sc04/sc05/sc06 และเสียงของ agent อื่น); ตัวเลขเวลา render ทั้งตอนในหัวข้อ 9 เป็นการประมาณ ไม่ได้วัดจริง

# DEAD ZONE 09 EP.1 - night look test (wk5/depth_test_night)

All paths below are inside
`/tmp/claude-0/-home-user-github-commit-quest-v2/94b8b382-ecfe-5ec4-8832-97f03dd08322/scratchpad/dz09/wk5/depth_test_night/`.
Everything was drawn and rendered locally by code (Blender 5.3 Cycles CPU, Chromium SVG raster, numpy/OpenCV post).
No AI-generated pictures, no network services.

## Deliverables

| file | what |
|---|---|
| `night_sheet.png`, `night_sheet_small.jpg` | kit reference row (3 storm/night frames from the uploaded kit, labelled), then one row per shot: A, D, E, each with lens, CPU s and the key numbers |
| `heads.png` | the measured head of each shot, A, D, E at one scale (1.55 head diameters, enlarged to 300 px) |
| `blind/` | 10 pairs (`<shot>_pair1.png`, `<shot>_pair2.png`), 720 x 640, labelled only X and Y; A's side varies by shot |
| `blind_key/key.json` | which side is A, D or E (kept outside `blind/`) |
| `clip/S079_A_vs_D.mp4` | 61 frames (2.54 s at 24 fps), 720 x 640 = two 360 x 640 draft renders side by side, A left, D right, of S079 (sc03 cab, Kong turns from 3/4 front to side at frame 25 and changes expression at frame 47); `clip/S079_A/`, `clip/S079_D/` hold the rendered frames |
| `clip/S079_keyframes.png`, `clip/flicker_S079.json` | frames 1, 24, 25, 47 and 61 (round the view swap and the expression change), A and D, and the per-frame head numbers |
| `stills/` | the 15 final stills (`<shot>_k<k>_<var>.png`), the record of each (`.json`: camera, actors, lights, flat values, post keys, CPU, code hashes), the cast and contact masks, `measure.json`, `diff.json`; `stills/pair/` holds the proxy on/off pair renders (PNG only: their object-index and depth EXR passes, 311 MB with `cal/pair/`, were deleted after measuring, so re-measuring the shadows means re-rendering the pairs, about 300 CPU s) |
| `cal/` | calibration renders and `cal/measure.json` |
| `plan/` | moon azimuth scans (ray-traced, 24 azimuths at 45 deg elevation) per set |
| `checksums_before.txt`, `checksums_after.txt`, `guard.log`, `logs/` | proof that production was not touched, plus the run logs |
| scripts | `night_wrap.py` (the runtime patches and the renderer), `nw_queue.py` (CPU-limited queue), `measure_night.py`, `diff_night.py`, `table_md.py`, `diff_md.py`, `code_check.py`, `chk_compare.py`, `make_sheet.py`, `clip_sbs.py`, `jobs/` |

## 1. What was built

Every change is a runtime patch inside `night_wrap.py` (sha256 `a7390af0...62ee`, 1009 lines), installed in the render
process only. No production file was edited. The right-hand column is where the same change would go in production
(read-only line references, nothing was changed there).

| patch | night_wrap.py lines | what it does at runtime | production place it stands in for |
|---|---|---|---|
| write guard | 43-119 (hook 76-116, installed 119) | audit hook: any write, rename, remove, chmod, mkdir or link under `dz09/` outside this folder raises and is logged to `guard.log` | test harness only |
| environment | 32-33, 122-129 | bytecode off, `DZ09_LOOK2=1`, `DZ09_EP1_OUT` -> `ep_out/` here (never created: nothing was written there), cwd `run/` | test harness only |
| cache overlay | 131-210 | raster cache, sprite pages and `stage.TEX` mirrored into `cache/`; production cache files are read through symlinks, new ones are made here | test harness only |
| recipe switch | 219-252 (`NW` 221-231, `set_var` 240-252) | A restores look2's LOOK values; D/E set `SH_HEAD_COL` (1,1,1) and `GRAD_HEAD` 0 (look2's key-following head shadow off, AO kept) and add the recipe to the shade cache key; E calls `beauty.set_moon(az, 45)` | `ep1/cast/shade9.py:51` (LOOK), `v11/set/beauty.py:171` (`set_moon`) |
| 1 crescent | 318-372 (`crescent` 328-354, `_shade_night` 357-369, installed 372) | after look2 shades a head layer, its RGB is multiplied by `1 - k (1 - kit ratio (0.917, 0.891, 0.955))` inside the kit band (0.07 D at 0 deg, 0.09 at 50, 0.07 at 90, 0.045 at 135, none past 180 / upper left), inner edge feathered 0.02 D; the disc comes from the layer's own alpha, so the band is fixed to the lower right in every view; k = 1.6 (section 3) | `ep1/cast/shade9.py:90` `shade_layers`, after the head shading at :172-173 |
| 2 head ink | 267-316 (`ink_w` 267, `_head_night` 299-313, installed 316) | the head drawer (`views9._S["head"]` = `draw8.head_layers`) is wrapped: the skull disc is redrawn as an indigo `#1e142e` disc with the skin path inset by the kit's 12-step angular table (0.018-0.019 D upper left, 0.068-0.070 D lower right), angle measured on screen (tilt compensated); face and hair come from the original drawer | `v8/cast/draw8.py:241` `head_layers` (or `ep1/cast/views9.py:71`) |
| 3 no card glow | 374-397 (`_tune_flat_night` 378-384 installed 387, `glow_off` 390-397), 480-509 (`_cast_mask`, `_bloom_night`, `_halo_night`), installed 589-590 | FLAT GLOW 0 and FLAT AMB x 0.85 (the skin card follows FLAT AMB); every actor glow quad hidden; post bloom and halo get the cast pixels (object index 2, dilated 2 px) masked out of their source, so lamps, signs, tail lights and screens keep their bloom | `v8/cast/stage8.py:167` `tune_flat` (wrapped by `ep1/cast/shade9.py:506`), glow quads `v8/cast/stage8.py:510-512`, `v11/set/post11.py:126` `bloom`, `:185` `halo`, called at `:281-282` |
| 4 contact ellipse | 400-429 (`contact_list`), 522-573 (`contact_mask`, `_vignette_night`), installed 591 | for every standing, visible figure (seated ones skipped): a screen-space ellipse 0.9 D wide (or the feet span + 0.5 D) x 0.16 D, Gaussian 0.03 D, colour `#252432` at 0.5, multiplied in display space after the vignette; never on the cast, never on anything more than 1 D nearer than the feet | `v11/set/post11.py:219-290` (`vignette` / `process`), with the actor list passed in `info` |
| E moon | 432-443 (`moon_key`, `moon_apply`), 451-472 (`_stage_night`) | `moon_key` SUN 2.36, colour (0.44, 0.47, 1.0), 1.5 deg, aimed with `set_moon(az, 45)` before the frame is staged (look2 paints the card key from it); every shown actor's proxy is shadow-linked to it (`stage8.shadow_link`), also in the cab shots, which never call `F.shadows()` | per-set moon in `v11/set/beauty.py:31` / `:171-202`, `v8/cast/stage8.py:611` `shadow_link` from `v10/film/stage.py:680` / `:781` |
| runner | 751-883 (`reset_keys` 757, `build` 782, `render_still` 829-859, `cmd_still` 862-883), 942-967 (`cmd_clip`) | one still per process; every card re-poses and re-shades under the recipe; the record (`.json`) carries camera, actors, lights, FLAT values, post keys, CPU, guard count and the sha256 of every loaded dz09 module | - |

Runtime versions that differ from the brief, said plainly:

- The crescent is applied to the shaded head layer, not drawn as a separate shape; at k 1.0 (the kit ratio as given) it
  did not read at 360 px under our grade, so the final uses k 1.6 (12-18 % darker than the fill instead of the kit's
  8-12 %). Section 3.
- The head ink redraws only the skull disc. Hair and face keep production's own lines, so where hair overlaps the head
  edge the ink is production's, not the kit's (visible on Kong's spiky hair in `heads.png`).
- The contact ellipse is a 2D multiply after DOF and vignette, not a 3D decal: it stays sharp under defocused feet and
  does not follow slopes. A production version would need either the actor list in `post11.process` (same as here) or a
  ground decal per actor in `stage8` (blurred by DOF, more work).
- E needs the moon set per set and shadow links in every shot, including cab shots; production does neither today.

## 2. How the stills were made

- 5 shots x A / D / E = 15 final stills, 720 x 1280, 5 spp, S062 and S098 at 75 % scale as in production, DOF and every
  post LEVELS value untouched (the `post` block in each record). Each still is its own process
  (`nw_queue.py`: nice 10, at most 2 of mine, machine total at most 4 counted before every launch with the given
  pattern, counting the python / blender processes it matches; the raw `pgrep -fc` number was higher at 19 launches,
  section 6), so the work lamp, shade9's OVERRIDE and shadow links start from the stage build in every still: A, D and
  E differ only by the recipe.
- The shot files come from a frozen copy of `ep1/shots` taken at 11:47:25 UTC (`snap/`, sha256 list in
  `snap/snap_sha256.txt`), because other agents were editing shot files during the test. Checked again at 12:48 UTC, after
  the last render: all 10 snapshot files that the stills and the clip loaded (sc03 `s062`, `s079`, `s083`, `s087`,
  `s090`, `sc03_lib`; sc04 `s098`, `sc04_lib`; sc02 `s050`, `sc02_faces`) are byte-identical to production now.
  `s090.py` was last changed at 10:38:40 UTC, before the snapshot, so S090's A (and D, E) were rendered from the
  changed file. 11 other sc04 shot files changed after the snapshot (other agents' work); none of them is loaded here.
- Code: A, D and E of every shot ran the same code (`code_check.py` over the sha256 list in each record): 15 records,
  43 shared dz09 modules with no hash conflict between any two stills (shared digest `b9c47b25...6f16`), and one digest
  per shot because the shot files differ (S062 `698a37e4...`, S087 `817d3d6f...`, S090 `a42f596e...`, S098
  `73c7c889...`, S083 `aefcc1c2...`). The clip's A and D share digest `83dca27c...`.
- A and E also rendered a pair (50 %, 4 spp) with the figure proxies shown and hidden; S / N gives the figure shadows.
- Measurements (`measure_night.py`, `diff_night.py`) read only the PNGs, masks and records. Face numbers are at phone
  size (downscaled to 360 x 640).

Main face rule (stated because it decides several numbers): the largest head whose whole disc plus 0.15 D lies inside
the frame, seen from the front half (not 3/4 back or back), and at least 30 px across at 360 wide. If there is none,
face luma is reported as n/a and the crescent and ink are measured on the largest head of any view. Chosen faces:
S062 none (Kong is seen 3/4 from the back, Praew is 21 px and turned away; cues measured on Kong), S087 the middle
zombie `d_inf9` (84 px; the near one is cut by the frame edge), S090 Kong (248 px), S098 `d_inf6` (35 px), S083 Kong
(212 px).

## 3. Calibration and the settings chosen (cal/)

Calibration ran several settings in one process per shot (`cal/measure.json`); the finals were then rendered fresh.

Crescent strength k (band = skin x (1 - k (1 - kit ratio))) and ambient scale, D only:

| shot / head | A | D k 1.0, amb x 1.0 | D k 1.6, amb x 0.85 | D k 2.2, amb x 0.70 |
|---|---|---|---|---|
| S090 Kong 248 px: crescent dL* (band / fill) | -1.5 (1.02) | 4.7 (0.93) | 8.2 (0.88) | 11.9 (0.81) |
| S090 face p50 / face-to-bg | 181.1 / 4.30 | 182.0 / 4.77 | 172.5 / 4.52 | 162.5 / 4.26 |
| S087 d_inf9 84 px: crescent dL* (band / fill) | 0.8 (0.99) | 6.3 (0.89) | 10.3 (0.82) | 14.4 (0.74) |
| S087 face p50 / face-to-bg | 146.7 / 2.27 | 147.5 / 2.65 | 140.8 / 2.53 | 136.5 / 2.48 |
| S062 Kong 3/4 back 74 px: crescent dL* | -2.2 | 2.7 | 6.3 | - |

At 360 px wide (`cal/cresc_steps_S087_360px.png`, `cal/cresc_steps_S090_360px.png`: A, k 1.0, 1.6, 2.2 left to right;
judged by eye): k 1.0 is barely there on the white faces; k 1.6 reads as a cool shade on the lower right; k 2.2 reads
strongest but on Kong's white face it starts to look like a grey smudge. k 1.6 with amb x 0.85 was taken. The kit's
spec puts the crescent 8-12 % under the base; ours is 12-18 % under (S090 0.88, S098 0.85, S087 0.82) because the
night grade flattens it.

Moon azimuth (plan/, 45 deg elevation, ray-traced share of shadow sample points that land in frame):

| set | shots | azimuth taken | in-frame share at that azimuth | note |
|---|---|---|---|---|
| CAB | S087 (sc03), S098 (sc04), cab S090 / S083 | 330 | S087 18/33, S098 43/132 (best combined, 0.87; S098 alone peaks at 15 deg with 67/132, S087 alone at 330) | S090 and S083 get 0 at every azimuth: the cab roof blocks a 45 deg moon |
| X1s | S062 | 135 | 12/22 (150 deg gives 13/22) | 135 renders darker feet shadows than 150 (7.3 % vs 4.5 % of the feet window) |

Moon energy, E at the chosen azimuths (shadow share of the feet windows darkened > 10 %, median shadow / lit):

| shot | SUN 2.36 (kit key) | SUN 4.72 | SUN 7.08 |
|---|---|---|---|
| S062 | 7.3 % / 0.81 | 9.9 % / 0.75 | 10.8 % / 0.70 |
| S087 | 11.5 % / 0.84 | 16.4 % / 0.79 | - |
| S098 | 31.6 % / 0.71 | 37.9 % / 0.65 (frame luma p50 +19 %) | - |

The kit key (2.36) was kept, as briefed; doubling it darkens the shadows by only 0.05-0.06 in s/l and brightens S098's
ground by 19 %.

## 4. Per-still measurements (stills/measure.json)

How each number is taken:

- face luma p50: Rec.709 luma (0-255) at 360 px wide, median of the lit fill inside r <= 0.32 D of the main face
  (features, hair and ink dropped).
- face / bg: face p50 over the median of the non-cast ring 0.65-1.0 D round the head.
- crescent dL*: CIE L* of the fill next to the band minus L* of the band core, lower right (20-80 deg), at 360 px;
  the same place is measured on A (no crescent there).
- ink thick / thin: run of ink along rays at 720 px, lower right (40-100 deg) and upper left / left (140-250 deg), in D.
- feet shadow: pair renders, share of non-cast pixels in a window round each standing figure's feet that the proxies
  darken by more than 10 % (and 35 %), with their median S / N; A's own number is the baseline. "whole frame > 10 %"
  is the same over every non-cast pixel. D adds no light, so D has no pair render ("-").
- blue-violet / warm: share of all pixels with S >= 0.15, V >= 0.08 and hue 190-290 deg / 0-70 or 330-360 deg;
  mean sat: mean HSV saturation of the pixels with V >= 0.08.
- ring30: mean luma 3-30 px (at 1280) outside the cast, contact ellipses excluded: the glow the cast throws.
- bloom_ring (bloom on cards): luma p50 of the ring 1-6 px outside the cast minus the ring 12-20 px outside; above 0
  means the cast spills light onto what is next to it.
- contact D/A: median luma ratio D / A inside the drawn contact ellipses.

| shot | var | lens mm | CPU s still (+pair) | FLAT AMB / GLOW | main face (actor, head D in px at 360 wide) | face luma p50 | face / bg | crescent dL* (band / fill) | ink thick / thin, D (ratio) |
|---|---|---|---|---|---|---|---|---|---|
| S062 | A | 28 | 32 (+28) | 0.55 / 0.32 | none (cues on d_kong qb, 74 px) | - | - | -2.1 (1.039) | - / - (-) |
| S062 | D | 28 | 32 | 0.47 / 0.00 | none (cues on d_kong qb, 74 px) | - | - | 6.3 (0.883) | - / - (-) |
| S062 | E | 28 | 34 (+28) | 0.47 / 0.00 | none (cues on d_kong qb, 74 px) | - | - | 4.6 (0.915) | - / - (-) |
| S087 | A | 50 | 59 (+31) | 0.55 / 0.32 | d_inf9, 84 px | 146.7 | 2.27 | 0.8 (0.986) | 0.033 / 0.045 (0.72) |
| S087 | D | 50 | 54 | 0.47 / 0.00 | d_inf9, 84 px | 140.8 | 2.53 | 10.3 (0.819) | 0.070 / 0.044 (1.61) |
| S087 | E | 50 | 55 (+28) | 0.47 / 0.00 | d_inf9, 84 px | 124.4 | 2.37 | 8.4 (0.835) | 0.067 / 0.034 (1.96) |
| S090 | A | 50 | 57 (+27) | 0.40 / 0.20 | d_kong, 248 px | 181.1 | 4.30 | -1.5 (1.022) | 0.035 / 0.039 (0.90) |
| S090 | D | 50 | 55 | 0.34 / 0.00 | d_kong, 248 px | 172.5 | 4.52 | 8.2 (0.876) | 0.058 / 0.025 (2.34) |
| S090 | E | 50 | 67 (+30) | 0.34 / 0.00 | d_kong, 248 px | 166.1 | 4.21 | 7.9 (0.876) | 0.057 / 0.026 (2.23) |
| S098 | A | 30 | 48 (+37) | 0.80 / 0.40 | d_inf6, 35 px | 156.6 | 2.50 | -0.9 (1.015) | 0.032 / 0.034 (0.95) |
| S098 | D | 30 | 42 | 0.68 / 0.00 | d_inf6, 35 px | 148.6 | 10.23 | 8.5 (0.854) | - / 0.034 (-) |
| S098 | E | 30 | 45 (+34) | 0.68 / 0.00 | d_inf6, 35 px | 138.9 | 11.83 | 8.1 (0.853) | - / 0.039 (-) |
| S083 | A | 22 | 48 (+28) | 0.40 / 0.20 | d_kong, 212 px | 179.9 | 5.30 | 4.0 (0.941) | 0.037 / 0.034 (1.10) |
| S083 | D | 22 | 50 | 0.34 / 0.00 | d_kong, 212 px | 171.7 | 5.85 | 8.5 (0.873) | 0.060 / 0.028 (2.12) |
| S083 | E | 22 | 64 (+29) | 0.34 / 0.00 | d_kong, 212 px | 165.3 | 5.35 | 7.8 (0.879) | 0.060 / 0.027 (2.18) |

| shot | var | shadow at feet >10 % (median S/N) | shadow at feet >35 % (median S/N) | whole frame >10 % | blue-violet share | warm share | mean sat | luma p50 | ring30 (cast surround) | bloom_ring | contact D/A |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S062 | A | 0.0 % (0.76) | 0.0 % (0.49) | 0.0 % | 69.1 % | 20.6 % | 0.557 | 54.2 | 60.1 | 7.06 | - |
| S062 | D | - (-) | - (-) | - | 68.8 % | 20.9 % | 0.561 | 53.2 | 55.4 | -10.06 | 0.71 |
| S062 | E | 7.3 % (0.81) | 0.0 % (0.65) | 3.1 % | 70.8 % | 17.3 % | 0.541 | 59.3 | 57.2 | -13.22 | 0.72 |
| S087 | A | 0.1 % (0.89) | 0.0 % (-) | 0.0 % | 78.6 % | 4.0 % | 0.656 | 54.0 | 59.6 | 6.56 | - |
| S087 | D | - (-) | - (-) | - | 79.8 % | 2.8 % | 0.710 | 51.7 | 49.4 | -5.58 | 0.66 |
| S087 | E | 11.6 % (0.84) | 0.1 % (0.64) | 3.2 % | 80.7 % | 2.7 % | 0.705 | 51.2 | 46.7 | -5.34 | 0.65 |
| S090 | A | - (-) | - (-) | 2.2 % | 79.3 % | 7.2 % | 0.556 | 38.3 | 42.7 | -4.10 | - |
| S090 | D | - (-) | - (-) | - | 81.3 % | 7.1 % | 0.572 | 34.7 | 40.7 | -4.29 | - |
| S090 | E | - (-) | - (-) | 0.0 % | 80.7 % | 6.8 % | 0.566 | 35.8 | 40.3 | -4.31 | - |
| S098 | A | 2.2 % (0.82) | 0.1 % (0.63) | 7.0 % | 89.3 % | 4.9 % | 0.596 | 34.4 | 70.4 | 40.12 | - |
| S098 | D | - (-) | - (-) | - | 89.3 % | 5.0 % | 0.610 | 31.9 | 59.2 | -3.48 | 0.64 |
| S098 | E | 31.6 % (0.71) | 12.9 % (0.56) | 7.5 % | 88.4 % | 6.2 % | 0.630 | 31.6 | 58.3 | -4.25 | 0.63 |
| S083 | A | - (-) | - (-) | 0.1 % | 85.3 % | 3.8 % | 0.604 | 32.6 | 43.5 | -16.73 | - |
| S083 | D | - (-) | - (-) | - | 86.2 % | 3.9 % | 0.618 | 29.2 | 41.8 | -13.47 | - |
| S083 | E | - (-) | - (-) | 0.0 % | 86.1 % | 3.0 % | 0.608 | 31.1 | 40.8 | -8.59 | - |

Notes on the two tables:

- S062 has no main face (Kong is seen 3/4 from behind, Praew is 21 px and turned away). The crescent is measured on
  Kong's 74 px head from behind; the ink cannot be measured there, because that head edge is hair.
- S098 D / E: no clean skin -> ink -> other run was found on the lower right of the 35 px head, so the thick side is "-";
  the thin side is 0.034-0.039 D.
- S098 face / bg 2.50 -> 10.23: in A the cast's glow lit the ring round the small head (bloom_ring +40.1); without the
  glow that ring is dark. The face itself drops 5 %.
- S083 A already reads 4.0 dL* in the crescent place: that is look2's key-following head shadow (D turns it off with
  `GRAD_HEAD` 0 and draws the crescent instead).
- Card bloom is gone in D and E: bloom_ring +7.1 / +6.6 / +40.1 (S062 / S087 / S098, A) -> -10.1 / -5.6 / -3.5 in D.
  The cab shots had none in A either (-4.1, -16.7).
- Real emitters keep their bloom: round the set lights brighter than 235 luma and more than 20 px from the cast, the
  ring 4-20 px out keeps 98.5 % (S062), 98.0 % (S087) and 99.8 % (S098) of A's luma in D (the 1-2 % is the set's own
  small drop, next table). The cab shots have no such light away from the cast. The exception is a cyan-white light on
  Kong's lap in S083 (section 7, item 11).
- Blue-violet share stays 69-89 % in every variant (within 2.1 points of A). Warm share moves by at most 1.3 points,
  except in S062 E (20.9 % in D -> 17.3 %, the headlight pool, item 4). Mean saturation moves by at most 0.054 (S087 D).

What each step changes (stills/diff.json; luma blurred 2.5 px first so that render noise does not count; "set" =
everything that is not cast):

| shot | A -> D, cast: mean dL (share changed > 4) | A -> D, set | D -> E, cast | D -> E, set | painted key / rim azimuth of the measured head, A -> E (deg) |
|---|---|---|---|---|---|
| S062 | -2.4 (15 %) | -0.9 (11 %) | +1.4 (16 %) | +3.0 (35 %) | d_kong: key 17.0 -> 64.0, rim 158.0 -> 72.0 |
| S087 | -4.5 (30 %) | -2.3 (18 %) | -2.0 (50 %) | -0.1 (15 %) | d_inf9: key 27.0 -> 128.0, rim 156.0 -> 34.0 |
| S090 | -4.4 (35 %) | -3.7 (30 %) | -2.6 (48 %) | +0.0 (29 %) | d_kong: key 32.0 -> 132.0, rim 154.0 -> 30.0 |
| S098 | -10.4 (62 %) | -1.7 (7 %) | -4.7 (42 %) | +0.1 (47 %) | d_inf6: key 90.0 -> 38.0, rim 90.0 -> 50.0 |
| S083 | -4.5 (36 %) | -3.5 (24 %) | -1.6 (51 %) | +0.2 (23 %) | d_kong: key 87.0 -> 141.0, rim 98.0 -> 28.0 |

Repeat floor: the same recipe rendered twice gives the same CAB picture (an S090 repeat was bit-identical; S087 and
S098 repeats stayed inside the 4-level threshold used here). X1s is not deterministic: 0.8-0.9 % of S062's set pixels differ
between identical runs (wet-road reflections and splashes), so S062 set shares near 1 % are noise. The large "share
changed" values in D -> E with a mean near 0 (S090 29 %, S098 47 % of the set) are the moon moving light and shade
around, not a general brightening.

Per shot (numbers from the tables above; "seen" = looked at, not measured):

- **S062 (X1s wide, 28 mm, 75 %).** D: Kong is seen from behind, so the cues sit on the back of his head: crescent
  6.3 dL* on a 74 px head, a cool shade on the lower right (seen). Kong's black hair and suit lose the glow edge
  (ring30 60.1 -> 55.4) and sink into the road (seen). Contact ellipses D / A 0.71. CPU +2 %.
  E (moon az 135, el 45): feet shadows are soft (7.3 % of the feet windows past 10 %, none past 35 %); the moon and its
  glint on the wet road turn the warm headlight pool lavender-white (warm 20.9 % -> 17.3 %, frame luma p50 +11 %);
  Kong's painted key turns from 17 to 64 deg and the crescent weakens to 4.6 dL*. CPU +7 %.
- **S087 (CAB exterior, medium group, 50 mm).** D: the middle zombie (84 px) has the strongest crescent of all heads, 10.3 dL*;
  ink 0.070 / 0.044 D (1.61). Face 147 -> 141, face / bg 2.27 -> 2.53. ring30 59.6 -> 49.4: the near zombie's dark hair
  and jacket merge with the night (seen). Contact D / A 0.66. CPU -8 %.
  E (az 330): feet shadows soft (11.6 % past 10 %, 0.1 % past 35 %); the painted key turns from 27 to 128 deg and the
  face drops to 124 (-15 % against A), the largest face loss in the test. CPU -8 %.
- **S090 (cab close-up, 50 mm; shot file changed at 10:38:40, so A was rendered fresh).** D: Kong at 248 px: crescent
  8.2 dL*, ink 0.058 / 0.025 D (2.34), face 181 -> 173, face / bg 4.30 -> 4.52. Seated, so no contact ellipse. CPU -3 %.
  E: no figure shadow anywhere (the roof blocks a 45 deg moon); the painted key turns from 32 to 132 deg, the cast
  drops 2.6 luma with 48 % of its pixels changing; the head-rest behind Kong darkens and the windows brighten (seen).
  CPU +19 %.
- **S098 (sc04 high wide crowd, 30 mm, 75 %).** D: the biggest change of the test, because A's crowd glowed (bloom_ring
  +40.1): the cast drops 10.4 luma with 62 % of its pixels changing, ring30 70.4 -> 59.2. The 35 px face 157 -> 149
  stands out more against its now dark surround (face / bg 2.50 -> 10.23); crescent 8.5 dL*. Trousers merge with the
  road (seen). Contact D / A 0.64. CPU -11 %.
  E (az 330): the only shot where moon shadows read at phone size (31.6 % of the feet windows past 10 %, 12.9 % past
  35 %, s / l 0.71); the moon also lights a patch of street (the largest area brightened by more than 25 levels:
  493 x 191 px, luma p50 51 -> 113). Face 139. CPU -7 %.
- **S083 (cab MCU, 22 mm).** D: Kong at 212 px: crescent 8.5 dL*, ink 0.060 / 0.028 D (2.12), face 180 -> 172, face /
  bg 5.30 -> 5.85. A cyan-white light on Kong's lap loses its bloom (item 11). CPU +5 %.
  E: no figure shadow; a soft grey disc appears over Kong's hair (66 x 69 px past +25 levels, centre (373, 330),
  peak +88, luma p50 21 -> 95; not in A or D). The moved moon is behind the lens (cosine -0.70 to the view axis), so
  this is a reflection of it in the cab glass, softened by DOF and bloom; most likely the world's moon disc and halo
  (`v11/set/beauty.py:78-80`, `:142-156`), since the glossy-only `moon_glint` sun is light-linked to the road only
  (`beauty.py:201-212`). Which surface reflects it was not isolated. CPU +32 %.

## 5. Clip: does the cue pop, crawl or flicker? (clip/)

S079 (sc03 cab, Kong at the wheel), A and D, 61 frames at the draft tier, 360 x 640 each, Kong's head 186-188 px
across. Frames are numbered from 1, as in the key-frame strip. Kong is in 3/4 front view for frames 1-24, in side
view from frame 25, and changes expression (guilty -> serious) at frame 47. Measured inside his head disc
(r <= 0.62 D), frame to frame (`clip/flicker_S079.json`, which counts from 0):

| measure | away from the two events (58 frame steps) | at the view swap (24 -> 25) | at the expression change (46 -> 47) |
|---|---|---|---|
| motion A: mean abs luma change of A itself | median 1.56, p95 2.81, max 5.64 | 30.68 | 9.94 |
| motion D | median 1.49, p95 2.47, max 5.03 | 26.22 | 8.37 |
| cue jump: change of the cue (D - A) itself | median 1.37, p95 1.92, max 2.23 | 12.37 | 5.10 |

- No flicker: away from the two events the cue changes less from frame to frame than the figure's own render noise
  (cue jump p95 1.92 against A's own 2.81). The mean darkening of the cue in the head disc is -8.18 luma with a
  standard deviation of 0.51 over all 61 frames (range -8.86 to -7.30): it does not pump.
- No crawl: the centroid of the cue's darkening sits at (0.139, 0.190) D from the head centre with a standard
  deviation of 0.011 / 0.014 D (2-3 px at this size) over the clip.
- It pops only where the drawing pops: the cue changes at frame 25 (the head drawing swaps from 3/4 to side) and at
  frame 47 (the face swap), and nowhere else. At the swap it jumps less than the figure itself (12.4 against 30.7).
- Seen in `clip/S079_keyframes.png` (frames 1, 24, 25, 47 and 61, A | D each): the cool lower-right shade and the
  heavier lower-right line stay on the lower right in both views and swap in one frame together with the drawing.
  At this size the cue is subtle.
- Draft CPU per frame: A 9.9 s, D 9.5 s (means; the first frame of each run 15.9 / 21.4 s while the caches fill),
  plus 35.3 / 36.3 s of stage build per run.

## 6. CPU (process CPU seconds, from the records)

| shot | var | staging | Cycles | post | still total | vs A | pair (A, E only) | stage build (per process) |
|---|---|---|---|---|---|---|---|---|
| S062 | A | 2.8 | 26.1 | 2.7 | 31.6 | - | 28.1 | 31.2 |
| S062 | D | 3.1 | 26.1 | 2.9 | 32.1 | +2 % | - | 31.1 |
| S062 | E | 4.7 | 26.0 | 3.0 | 33.7 | +7 % | 27.5 | 33.5 |
| S087 | A | 3.2 | 52.9 | 3.1 | 59.2 | - | 30.7 | 35.0 |
| S087 | D | 3.4 | 47.9 | 3.1 | 54.4 | -8 % | - | 33.5 |
| S087 | E | 6.1 | 45.8 | 2.9 | 54.7 | -8 % | 28.3 | 31.1 |
| S090 | A | 9.6 | 43.4 | 3.7 | 56.7 | - | 27.5 | 39.4 |
| S090 | D | 10.0 | 41.3 | 3.6 | 55.0 | -3 % | - | 34.3 |
| S090 | E | 15.5 | 48.5 | 3.4 | 67.4 | +19 % | 30.0 | 37.1 |
| S098 | A | 6.8 | 38.2 | 2.8 | 47.8 | - | 37.1 | 47.1 |
| S098 | D | 6.0 | 34.1 | 2.3 | 42.4 | -11 % | - | 39.4 |
| S098 | E | 6.7 | 34.9 | 3.0 | 44.7 | -7 % | 34.3 | 39.8 |
| S083 | A | 4.2 | 41.3 | 2.7 | 48.2 | - | 28.1 | 33.3 |
| S083 | D | 6.7 | 40.5 | 3.2 | 50.4 | +5 % | - | 34.2 |
| S083 | E | 11.2 | 49.1 | 3.2 | 63.6 | +32 % | 28.8 | 34.7 |

- Run-to-run spread first: the same recipe rendered in two different processes (11 calibration / final pairs) differs
  by -12.3 % to +8.3 % in still total (mean |difference| 4.5 %). Anything inside that band is not a measured cost.
- D: still totals -11 % to +5 % against A, inside the spread. Cycles alone is -11 % to 0 % against A (fewer emissive
  glow quads to trace through is the likely reason; not isolated). Staging moves by -0.8 to +2.5 s, because the recipe
  is part of the shade cache key and the first frame of every pose re-rasters and re-shades once.
- E: the exteriors are -8 % to +7 % against A, inside the spread. The cab shots are not: S090 +19 % and S083 +32 %,
  made of Cycles +17 % / +21 % over D and staging +5.5 s / +4.5 s over D while the moon-painted cards are made.
- Pair renders (A and E only, two 50 % / 4 spp renders each) cost 27-37 s per still; the stage build costs 31-47 s
  per process, paid once per still here because every still is its own process.
- Whole test (process CPU seconds from the records and logs): finals 1,577 s (stills 742 + pairs 300 + builds 535);
  calibration 1,618 s (renders 1,437 + 5 builds 181); clip 1,253 s (2 x 61 draft frames 1,181 + 2 builds 72);
  moon planning 118 s of 3 builds plus the ray casts (not timed separately); one early smoke run that failed in
  staging, about 41 s. Total about 4,600 CPU s (77 CPU-minutes) over 26 render processes, 5,560 s of summed wall time.
- Process limit, said plainly: the queue (`nw_queue.py`) counted before each of the 26 launches with the given
  pattern, nice 10, at most 2 of mine. Counting the matching python / blender processes, the machine had 0-3 before
  every launch, so at most 4 while mine ran. The raw `pgrep -fc` number was higher before 19 of the 26 launches (5,
  and 9 before 3 of them), because the pattern also matches shell command lines that only contain those script names
  (my own background shell wrappers and another agent's `slot_run.sh` lines). If the raw count is the rule, it was
  exceeded at those 19 launches.

## 7. What got worse

Measured unless marked "seen" (looked at on the sheet, the heads sheet or 1:1 crops).

1. Faces get darker, not lighter. Face luma p50 A -> D -> E: S090 Kong 181 -> 173 -> 166, S087 middle zombie
   147 -> 141 -> 124, S098 157 -> 149 -> 139, S083 Kong 180 -> 172 -> 165. D's drop (4-5 %) is the ambient x 0.85
   and the missing glow; E's further drop (8-15 % against A) is the moon repainting the card key. Every face stays well
   above its background (face / bg 2.4-11.8; only S090 E falls below A's, 4.21 against 4.30), but the faces move away
   from the kit's night heads (fill luma about 190 in the kit's night storm frame, measured on the kit sheet), not
   towards them.
2. Without the card glow, dark hair and dark clothes sink into the night set (seen: S087's near zombie's hair and
   jacket, S062 Kong's black hair and suit from behind, the S098 crowd's trousers against the road). ring30, the light
   just outside the cast, drops 5-11 levels in the exteriors (S087 59.6 -> 49.4, S098 70.4 -> 59.2, S062 60.1 ->
   55.4) and 2 levels in the cab. D has nothing that replaces that separation (an edge light or a brighter set behind
   the heads was not tried).
3. E repaints every card's key from the moon (look2 paints from the dominant light): Kong's painted key goes from 32 to
   132 deg in S090, the S087 zombie from 27 to 128 deg, Kong in S062 from 17 to 64 deg. That darkens faces (item 1) and
   weakens the crescent where the new key fills it: S062 6.3 -> 4.6 dL*, S087 10.3 -> 8.4, S090 8.2 -> 7.9.
4. E on X1s (S062): the moon key and its glint sun on the wet road turn the warm headlight pool lavender-white. Warm
   share 20.9 % -> 17.3 %, blue-violet 68.8 % -> 70.8 %, frame luma p50 53.2 -> 59.3 (+11 %), the set (non-cast) +3.0
   luma on average.
5. E in the cab (S090, S083): no figure shadow lands anywhere (the roof blocks a 45 deg moon; the planner found 0 in-frame
   shadow points at all 24 azimuths), yet the look changes: in S090 the head-rest behind Kong darkens, the windows
   brighten, the cast drops 2.6 luma on average and 48 % of its pixels change by more than 4 levels. In S083 the
   moved moon's reflection in the cab glass puts a soft grey disc on Kong's hair (66 x 69 px, peak +88 luma; section 4,
   S083): `set_moon` moves the sky's moon disc and halo with the key, so a per-set moon direction needs a reflection
   check per shot. Cost +19 % CPU for S090's still and +32 % for S083's.
6. E's shadows are soft in S062 and S087: they show as a 10-20 % darkening (7.3 % and 11.6 % of the feet windows) and
   almost none passes 35 % (0.0 % and 0.1 %). Only S098 gets shadows that read at phone size (31.6 % of the feet
   windows, 12.9 % past 35 %, s/l 0.71). Doubling the moon (4.72) adds only 0.05 in s/l (section 3).
7. The contact ellipse is a flat 2D multiply after DOF: under defocused feet it stays sharp, and it does not follow the
   ground's slope or kerbs. By construction its core multiplies display values by 0.57 (0.5 of `#252432`); measured
   D / A inside the ellipses is 0.63-0.71 (this also contains the removed glow). At 360 px it is subtle (seen), and
   seated figures get none by design, so S090 and S083 have none.
8. The crescent at k 1.6 is 12-18 % under the fill, darker than the kit's 8-12 %; on the infected's green skin it reads
   as grey-blue rather than lavender (seen, S087 / S098).
9. The thick-thin ink is drawn on the skull disc only. Where hair crosses the head edge (Kong's spikes, the S087 bob)
   the line weight switches back to production's hair outline (seen in `heads.png`).
10. The guard refused 1 hard link per process (`os.link` whose source is `v8/cast/tmp/_cache/0f8ce4a4....png`, see
    `guard.log`); `raster8.py:47` catches it and copies the file into this test's cache instead. Harmless here, but a
    port must not hard-link production cache files either.
11. The no-glow mask also takes the bloom off a light that renders under cast pixels. In S083 a cyan-white light on
    Kong's lap (87-90 % of its core pixels carry the cast index) keeps its core but loses its bloom in D and E: pixels
    above 120 luma round it 591 -> 167 (D) / 172 (E); the darker pixels of the 70 x 60 px window round it 58 -> 25
    luma. Whether it is a console lamp seen through the card's stochastic alpha or part of Kong's card was not
    isolated. If it is meant as a real emitter, D broke "real emitters keep their glow" here, and the mask needs an
    exception (for example its own pass index).

## 8. Not checked

- Only 5 frames at the final tier and one 61-frame draft clip (360 x 640, A vs D only). No full shot or scene at the
  final tier, no E in motion (moving shadows, the moon glint on moving cars).
- Crescent and ink crawl at the final tier and on views not in the clip (front, back, 3/4 back in motion).
- Other sets and lights: the sc02 office storm, sc05 / sc06 locations, lamp-lit interiors, day shots.
- Thai captions over the darker D / E frames.
- A real phone screen (all numbers are sRGB values; the eye checks were on PNGs on a monitor).
- The crescent's colour against the kit's lilac target on non-white skin (only luma and blue share were measured).
- Production's per-shot `F.shadows()` combined with the moon's shadow links over a run of shots in one process (every
  still here is a fresh process, so no leak could happen, and none was tested).
- The blind pairs were made but nobody has judged them yet.
- The rest of the kit spec (set colour, black point, surface detail) is out of scope and was not compared.
- What the S083 grey disc reflects from and in (no render with the world moon or the glint switched off), and what the
  S083 lap light is (no render with the cast hidden).
- The sky moon itself: projected into every camera here it is out of frame (behind the lens, or outside the frame in
  S062 E and S098 A / E), but one moon direction per set could put it, or its reflections, into other shots of that set.
- Whether the lower Cycles time in D comes from the hidden glow quads (only the totals were timed).
- Contact ellipses on stairs, kerbs or slopes, and on figures that walk in or out of frame.

## 9. Rollout estimate (ESTIMATES, not measured)

All numbers in this section are estimates built on the measurements above, not measured rollouts.

- CPU per frame. D: no measurable cost (still totals -11 % to +5 % against A, inside the -12 % to +8 % spread of
  identical recipes; the first frame of every new pose re-rasters and re-shades once because the recipe is part of the
  shade cache key). E: exteriors inside the spread (-8 % to +7 %); cab +19 % and +32 % (Cycles +17-21 % over D, plus
  4.5-5.5 s of staging while the moon-painted cards are cold). Estimate per frame: D +0-5 %; E +0-10 % in exteriors
  and +20-30 % in the cab.
- Re-render if adopted. sc03 + sc04 = 3093 frames. At the cost of these final stills (A 32-59 CPU s, mean 49), D costs
  what a normal final pass costs: about 42 CPU-hours (27-51 by the range; about 10-13 h of wall time at the 4-process
  ceiling, one process using about one core here). E: about 42-55 CPU-hours (exteriors as D, cab shots +20-30 %).
  Plus 31-47 CPU s of stage build per process. The full night cut sc02-sc06 (6877 frames) would be about 94 CPU-hours
  for D and 94-122 for E (estimate; assumes those scenes cost what these stills cost).
- Porting into production code (estimate, about 3-3.5 working days with re-check renders): crescent in
  `shade9.shade_layers` 0.5 d; head ink in `draw8.head_layers` / `views9` 0.5 d; no-glow (FLAT, glow quads, cast mask
  for bloom and halo in `post11`, plus an exception for emissive props such as the S083 lap light) 0.5-1 d; contact
  ellipse in `post11.process` with the actor list in `info` 0.5 d; E (moon per set, shadow links in every shot
  including the cab, the glint decision for X1s, a moon-reflection check per shot) 1 d.
- If only part is taken: D alone is the cheap part (no light change, no new per-set data); E only pays off in high
  exterior wides like S098.

## 10. Production untouched

- `checksums_before.txt` (405 files, written before the first render) and `checksums_after.txt` (426 files, written
  at 12:48 UTC after the last render) hold the sha256 of every .py under `dz09/ep1` and `dz09/v10/film`.
  `chk_compare.py`: 18 changed, 21 added, 0 removed. All of them are the other agents' parallel sc04 / sc05 / sc06
  work: changed `ep1/shots/sc04/` (16 shot files), `ep1/audio/sc04/mix_sc04.py`, `ep1/shots/sc05/sc05_lib.py`; added
  `ep1/shots/sc05/` (15 files), `ep1/shots/sc06/sc06_lib.py`, `ep1/sets/riv.py`, `ep1/sets/sets6.py`,
  `ep1/sets/site.py`, `ep1/audio/sc05/` (2 files). Nothing under `v10/film` or `ep1/cast` changed, and no module
  this test loaded changed.
- Every render process ran under the audit-hook write guard (`night_wrap.py:43-119`), which refuses any write, rename,
  remove, chmod, mkdir or link under `dz09/` outside this folder. `guard.log` holds 26 lines, one per process, all
  the same refused hard link (`os.link` with source `v8/cast/tmp/_cache/0f8ce4a4fe9827b3d21a1a6b.png`), which
  `raster8.py:47` answers by copying the file into this test's cache. No other refusal was logged.
- `DZ09_EP1_OUT` pointed at `ep_out/` inside this folder; it was never created (nothing was written there). Bytecode
  writing was off, the sprite cache and `stage.TEX` were mirrored into `cache/`, and the shot files came from `snap/`.
- The test wrote nothing under `dz09/` outside `wk5/depth_test_night/` and did not touch the repo. The guard only
  watches `dz09/`: the tools' own temporary files elsewhere (Blender, Chromium) were not tracked.
- Disk: the folder is 176 MB after clean-up (limit 1.5 GB). Deleted: the pair EXR passes (311 MB), the side-by-side
  clip frames and the check crops. Kept: `cache/` (72 MB, the mirrored sprite cache; safe to delete, it only speeds up
  a re-run; its 1,349 symlinks point at production cache files, which deleting the links would not touch) and the
  clip's rendered frames (23 MB).
