# Depth test (wk5): results

> สรุปสั้น: ตัวละครในคิต reference ก็เป็นการ์ดแบนไม่มีแสงเงาในตัวเหมือนของเรา ที่ดูมีมิติเพราะมีแสงแข็งดวงเดียวจากมุมสูง 35-50° ที่ทำให้เงาทั้งตัวตกลงบนพื้น ใช้เลนส์กว้าง และไม่เบลอฉากหลัง
> ของเราดูแบนเพราะสามอย่าง
> - เงาของตัวละครตอนนี้แทบมองไม่เห็นเลย เพราะแสงจันทร์อยู่ต่ำแค่ 17.6° เงาจึงยาวจนหลุดเฟรม
> - DOF เบลอฉากหลังจนหายไป
> - เลนส์ 50 mm บีบระยะชั้นหน้าและชั้นหลังให้แบนลง
>
> ในเทสต์นี้ B (ปิด DOF และเพิ่มไฟถนนแข็งสีอุ่น) ทำให้เงาทั้งตัวกลับมาในฉากภายนอก ส่วน C (เลนส์ 24 mm และกล้องเข้าใกล้) ทำให้เห็นพื้นและเงามากขึ้น ในห้องโดยสารรถยังไม่ได้ผล เพราะหลังคากั้นแสงที่สูงเกิน 34° และเบาะอยู่ชิดหลังตัวละครเกินไปจนเงาไปอยู่หลังตัวเอง

Paths are relative to `dz09/wk5/depth_test/`.
- `NOTES.md` covers where today's flatness comes from, with file and line.
- `depth_sheet.png` puts the kit reference above the A | B | C rows.
- The stills are in `stills/`, the clip is in `clip/`, and the numbers are in `stills/measure.json`.

## What was rendered

- **Frames.** One mid-action frame per shot, at the production **final tier, 720x1280**: 75 % scale for S062 and S098 (class B shots), 100 % for the close shots, 5 spp.
  - Every still came in under 90 CPU s, so none fell back to draft.
  - S090 C took 96 s on its first run. That was a one-off sprite re-raster for the bigger head; its re-run took 66 s.
- **Shots and frames.**

  | Role | Shot | Frame |
  |---|---|---|
  | Exterior wide | S062 | k22, film frame 30022 |
  | Exterior medium group | S087 | k22, 31326 |
  | Cab close-up with heavy DOF | S090 | k17, 31428 |
  | My pick | S098 | sc04 k23, 40023 |
  | Extra row | S083 | k36, 31173 |

  - **Why S098.** It is the high wide crowd around the rescue truck: nine infected in frame and the highest emission floor of the test (`AMB` 0.80, `s098.py:40`). Nothing ties them to the road, so it is the flattest-looking shot in these sets. It tests whether one key can pin a crowd to the ground.
  - **Why S083.** It already uses the kit's 22 mm, so its C equals B. It shows what B alone does in the cab.
- **Clip.** S062, the whole shot (44 frames = 1.83 s; the shot is shorter than 2 s), draft 360x640, A and B. Files: `clip/S062_A_vs_B_draft_360x640.mp4` (side by side), `clip/S062_A_draft_360x640.mp4` and `clip/S062_B_draft_360x640.mp4`.

## The recipe as built (`depth_wrap.py`, `keys.json`)

**B = A + (a) + (b).**

- **(a)** `post["dof"] = False`.
- **(b)** One hard warm key per set:
  - a spot named `depth_key`, about 1° apparent size, colour (1.0, 0.60, 0.28) against the cool ambient, 150-200 kW
  - every posed actor's proxy is linked to it with `S8.shadow_link`, so the shadows are whole-figure silhouettes
  - every posed actor's `shadow_light` is `depth_key` (checked in the logs), so shade9 paints the cel side from it

Each key is placed by `depth_wrap.py plan`. It traces each actor's proxy from candidate lamp heads and counts the shadow samples the camera sees.

| Key | Used by | Lamp | Up from the action |
|---|---|---|---|
| X1s | S062 | sodium head on a new pole on the outer verge, behind the guardrail, off screen right: (-36.5, 11.45, 18.9) | Kong 46°, Praew 41° |
| X2z | S087 | new median-arm pole at y 196.7, behind camera left | 38-45° |
| X2z_04 | S098 | the set's own `sodium_5_-1` head, (-5.45, 210, 18.9); cone 45° so the pool sits on the crowd | 36-45° |
| CAB_in | S083, S090 | median head ahead of the truck at y 218.5, through the windscreen. The cab glass does not receive it: in the first S083 B its highlight sat on the windscreen over Kong's eye. The sheet shows the fixed still. | **34°**, the highest that clears the cab roof |

The first calibration used a median head for S062. It lit the road, but every shadow fell out of frame (`cal/`). The planner replaced it.

**C = B + (c).** A 24 mm lens, and the camera slid toward the focus point by 24/lens so the subject keeps its size. Orientation is kept. The slide stops:
- 0.12 BU outside any surface. S090 stopped outside the windscreen at **30.2 mm**.
- 1.6 BU from any other actor. S087 stopped 1.6 BU from d_inf13 at **30 mm**.

S062 (from 28 mm) and S098 (from 30 mm) reached 24 mm.

## Measurements (final stills)

How each column is measured:
- **Pair renders.** Each still has a pair: the same frame and post at 50 % scale and 4 spp, once with the shadow proxies shown and once hidden. The only difference between the two is the actors' cast shadows.
- **Shadow near feet** is the share of non-cast pixels, in a window around each actor's feet, that the proxies darken by more than 35 %.
- **Shadow / lit** is the median ratio (shadowed over unshadowed) on those pixels. The kit is 0.15-0.31.
- **Shadow, whole frame** is the same share as "Shadow near feet" over the whole frame.
- **Background Laplacian variance** is measured on the final PNG's luma. The background is non-cast pixels deeper than 1.2× the cast's median depth. A and B share the same mask; C has its own.
- **"-"** means the share was under 0.1 %, so the ratio is meaningless.

| Still | Lens mm | Scale % | CPU s (stage + render + post) | Shadow near feet | Shadow / lit | Shadow, whole frame | Background Laplacian var | Luma p5 / p50 / p95 |
|---|---|---|---|---|---|---|---|---|
| S062 A | 28.0 | 75 | 31.3 (2.3 + 25.9 + 3.1) | 0.0 % | - | 0.0 % | 2029 | 13.6 / 54.2 / 233.7 |
| S062 B | 28.0 | 75 | 31.8 (2.8 + 26.5 + 2.5) | 3.9 % | 0.47 | 1.4 % | 2704 | 15.2 / 62.5 / 237.4 |
| S062 C | 24.0 | 75 | 37.5 (7.3 + 27.6 + 2.6) | 12.8 % | 0.30 | 6.1 % | 2172 | 13.6 / 58.1 / 214.8 |
| S087 A | 50.0 | 100 | 57.5 (3.8 + 50.3 + 3.4) | 0.0 % | - | 0.0 % | 2084 | 12.8 / 54.0 / 124.4 |
| S087 B | 50.0 | 100 | 55.6 (3.1 + 49.4 + 3.1) | 2.1 % | 0.59 | 0.6 % | 3618 | 13.9 / 62.9 / 188.2 |
| S087 C | 30.0 | 100 | 78.4 (25.0 + 50.3 + 3.1) | 10.3 % | 0.51 | 3.3 % | 3240 | 14.9 / 55.6 / 182.0 |
| S090 A | 50.0 | 100 | 55.5 (9.8 + 42.0 + 3.6) | 0.0 % | - | 0.0 % | 126 | 15.5 / 40.2 / 182.5 |
| S090 B | 50.0 | 100 | 65.0 (11.7 + 49.8 + 3.4) | 0.0 % | - | 0.0 % | 210 | 15.7 / 46.7 / 197.0 |
| S090 C | 30.2 | 100 | 66.0 (13.9 + 48.9 + 3.2) | 0.0 % | - | 0.0 % | 178 | 15.9 / 54.2 / 199.0 |
| S098 A | 30.0 | 75 | 44.1 (6.2 + 35.1 + 2.8) | 0.1 % | - | 0.0 % | 7915 | 12.6 / 34.4 / 145.5 |
| S098 B | 30.0 | 75 | 45.1 (6.9 + 35.2 + 2.9) | 44.7 % | 0.32 | 10.2 % | 10546 | 13.6 / 65.3 / 233.2 |
| S098 C | 24.0 | 75 | 43.5 (5.2 + 35.8 + 2.6) | 45.0 % | 0.31 | 11.2 % | 8517 | 14.2 / 69.9 / 230.0 |
| S083 A | 22.0 | 100 | 47.1 (3.9 + 39.8 + 3.4) | 0.0 % | - | 0.0 % | 202 | 14.7 / 32.6 / 177.9 |
| S083 B | 22.0 | 100 | 55.0 (4.9 + 47.5 + 2.6) | 0.0 % | - | 0.0 % | 227 | 16.0 / 37.3 / 188.5 |

## What B changes

1. **Whole-figure shadows appear in the exteriors.** The share near the feet goes from A to B:
   - S062: 0.0 → 3.9 %
   - S087: 0.0 → 2.1 %
   - S098: 0.1 → 44.7 %

   In A they are invisible in all five shots. The 17.6° moon throws them long and out of frame, and the moon is only one of many sources (NOTES 3 and 8b). S098 B is the clearest case: the crowd and the truck stand on their own shadows on a dry road.
2. **How dark the shadows get depends on the ground.**
   - On S098's dry, cracked road the shadow is **0.32 of lit**, at the edge of the kit's 0.15-0.31.
   - On S062's wet road it is 0.47, and on S087's road and barrier 0.59. The wet road keeps the sodium and hazard reflections inside the shadow, and the grade lift, haze and bloom raise it further.
   - At 40-60 kW the shadows were about 0.6 of lit and hard to see (`cal/`, `cal2/`). The final 150-200 kW key is about 20-70× the irradiance of the set's own sodium heads at the action.
3. **DOF off sharpens the background.** The background Laplacian variance goes from A to B:
   - S062 +33 %
   - S087 +74 %
   - S090 +67 %
   - S098 +33 %
   - S083 +12 %

   In the exteriors, part of the rise is the key's added light and contrast, not only the blur removal. This test does not separate the two. The cast was never blurred (`sharp_idx` 2). DOF off sharpens the set and the foreground: the S083 wheel and hand, the S090 cab rear.
4. **It is brighter and warmer.**
   - Luma p50 rises +4.7 to +8.9 levels in S062, S083, S087 and S090, and **+30.9 in S098**.
   - p95 reaches 233-237 in S062 and S098, and 188-197 in the close shots.
   - Inside the pool the cool night is diluted.
5. **The cab gets no cast shadow from any lamp.** The planner found 0 visible shadow samples for every lamp position in S083 and S090:
   - The roof, header, visor and top rail block anything above 34°.
   - The dash shades the lower body.
   - The seat back is 0.2-0.3 BU behind the head, so the shadow lands behind the actor's own card.

   In the cab, B gives warm light on the wheel, dash and seats, and a sharper background. The face cards do not change, because cab skin takes real light at ×0.3 over a ×2.4 emission floor (NOTES 5).
6. **The cel side.** In B and C every posed actor's `shadow_light` is `depth_key`, so shade9 paints the cel side from it. The painted `key_az` is measured in each card's own plane (0 = from the card's right, 90 = from above, 180 = from its left; `shade9.py:26`, `:343-355`). From the logs, A → B:
   - S062: 17-20° → 33-35°
   - S098: 20-115° → 25-44°
   - S087: 24-39° → 141-148°
   - S083: 34-87° → 141-149°
   - S090: 15-32° → 136-139° for Kong and Tos, 80° for James (48° in C)

   I did not check the painted cel side frame by frame.

## What C changes

- **More ground near the feet is in frame**, so the shadow share rises again:
  - S062: 3.9 → 12.8 %, and its shadow reaches **0.30 of lit**, inside the kit's range
  - S087: 2.1 → 10.3 %
- **Near and far figures differ more in size.** Foreground figures grow while the focus subject keeps its size.
- **The cost is in staging.** Bigger heads re-raster the sprites once per shot: S087 C stage 25 s against 3 s. Cycles time is the same as B.

## Worse

- **S062 C.** At this frame (k22, right on Kong's side → back drawing switch), the slide changes the camera-relative yaw by about 7°. That flips Kong from the back drawing to the side drawing, so he now faces the lens against the action, and he is cut by the right edge. A camera move needs every shot's drawing choice re-checked.
- **S090 C.** The camera ends at the windscreen (30.2 mm, stopped outside the glass). The glass reflects red points from lights behind the camera over Kong's face and chest.
- **S098 B and C.** The 200 kW pool lights most of the frame (p50 34 → 65 and 70), so the night reads as a lit work area. The 45° cone keeps only the bottom-left corner dark. A lower energy or a tighter pool is the next thing to try. The kit's layering is a dark foreground and a lit band.
- **S087 B.** It is brighter and warmer (p95 124 → 188), and the green and magenta night palette is weaker. Most shadows land below the frame because the 50 mm frame cuts the feet. Only C shows them.
- **S083 B, first render.** The lamp's highlight on the windscreen covered Kong's eye. Fixed by light-linking the cab glass out of the key; the sheet shows the fixed still.
- **Cab (S083, S090).** B costs +19 % render time for little visible depth.

## CPU per still

**Final tier (75 or 100 % scale, 5 spp), stage + Cycles + post:**

| Variant | CPU s per still | Notes |
|---|---|---|
| A | 31-58 | |
| B | 32-65 | |
| C | 38-78 | S090 C was 96 on its first run because of the one-off sprite re-raster |

B's render-only overhead over A:

| Shot | Overhead |
|---|---|
| S062 | +2 % |
| S087 | -2 % |
| S098 | 0 % |
| S090 | +19 % |
| S083 | +19 % |

**Other costs:**
- Draft 360x640, 2 spp (calibrations and the clip): 8-14 s per frame. The S062 clip averaged 8.0 s (A) and 8.6 s (B) per frame.
- Each process also spends 31-50 CPU s building its stage. That is not in the per-still numbers.

## Whole-episode cost (estimate)

**Code: about 2-3 working days (estimate).**

| Work | Time |
|---|---|
| Move the recipe from this wrapper into the pipeline as a look module, the way look2 is: DOF off, the KEYS table, key placement and shadow linking after `late()`, glass exclusion | 0.5 day |
| Place and check a key per set and scene with the planner, plus draft stills (see below) | about 1 day |
| Decide C per shot and review it (see below) | 1 day, or apply C to exteriors only |

- **Key placements:** X1 for the hook and sc02, X1s for sc02 and sc03, the CAB zone-2 exterior for sc03 and sc04, UND, and the cab interior. That is about 8-10 placements, plus the sc05 and sc06 sets when they exist.
- **C review:** 96 shot files plus the hook. Each needs checking for drawing flips, foreground actors and glass.

**Re-render: about 113 CPU hours (estimate).**
- EP.1 is 8,157 frames. At the B stills' mean of about 50 CPU s per final frame: 8,157 × 50 ≈ 408,000 CPU s ≈ **113 CPU hours**.
- In wall time that is about **28 h on all 4 cores**, 38 h with 3 processes, or 57 h with 2. These are estimates.
- Add one draft review pass: 8,157 × about 9.5 s ≈ 21.5 CPU h, about 5.4 h wall on 4 cores.
- The 8,157 frames include the hook (1,280), so the hook v5 final now finishing would be re-rendered too.
- `run_ep`'s signature excludes stage and cast code, so the rollout needs `--force` or new output trees.
- Disk: 11 GB free at 10:50.

## Not checked

- **Motion.** One frame per shot. Shadows in motion were seen only in the S062 clip: 44 draft frames, Kong turning in place.
- **Painted cel side.** Not compared frame by frame.
- **Other sets and scenes.** No keys placed or stills made for sc02, sc05, sc06, the hook, UND or X1.
- **Energies and cones.** Calibrated at draft on S062, S087 and S090 only. S098's cone change (70° → 45°) was checked on the final still only.
- **C's drawing flips and actor clearance.** Checked only on these four frames.
- **The rest of the kit's list was not changed in B or C:**
  - shade colour `SH` (0.5-0.8 of lit, against the kit's 0.15-0.31)
  - grade lift and emission floors
  - bloom on non-emitters
  - haze
  - head crescent and ink

  These are the next levers, and none of them was tested.
- **Measurement tools.** The 35 % threshold, the feet windows and the background mask are this test's own. The kit frames were not measured with them (no Z or index passes).
- **Production files.** Checked by `checksums_before.txt` and `checksums_after.txt` (every `.py` under `ep1/` and `v10/film/`). There are two kinds of difference, both from other agents:
  - `ep1/shots/sc03/s090.py` and `s094.py`, changed at 10:38:40 by the agent editing sc03 shot files. Both of this test's cab runs loaded `s090.py` before that time: the wrapper loads every shot module when the process starts, and the runs started at about 10:23 and 10:38:20. The logged S090 camera and actor positions also match across A, B and C (C differs only by its own camera move and a 0.005 BU head anchor), so all three were staged from the same shot code, the version before the 10:38:40 edit.
  - Five new review scripts under `ep1/pipe/out/review_sc04/`, created 09:25-09:36.
- **Write guard.** `guard.log` has 19 entries. All are the expected `os.link(src)` refusal for the radio card from the v8 cache, one per process. No production process was started, stopped or reniced. All of this test's renders ran at nice 10, at most two at a time.
