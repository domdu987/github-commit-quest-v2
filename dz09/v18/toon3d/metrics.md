# v18/toon3d metrics (Kong, true-3D toon) after the independent review (task 2)

Every number here was re-measured by `review_measure.py` on the reviewed code and renders; the builder's own tables (task 1) are kept at the end for comparison. Nothing is estimated unless it says so.

## 1. Head / height ratio and ink weight

| | head diameter (outer ink) | height (hair top to sole) | ratio | 1 / ratio | ink line | ink / height |
|---|---|---|---|---|---|---|
| sheet: Kong crop of `uploads/character_sheet.webp`, 4x | 532.3 px | 2179 px | 0.244 | 1 / 4.09 | 17.9 px | 0.82 % |
| 3D front render `out/turn_front.png` | 246.5 px | 993 px | 0.248 | 1 / 4.03 | 6.9 px | 0.69 % |

Same method on both (circle fitted to the jaw line; first to last row with ink). The sheet's head is 1 / 4.1 of the height, not the 1 / 3.2 of the brief; the model follows the sheet.

## 2. Outline (inverted hull), 720x1280, Kong walks toward a fixed camera for 24 frames, motion blur off

The line now follows a size law: 7.6 px (of a 1280 frame) when the figure is 900 px tall, and px ~ (figure px / 900) ^ 0.5. In this test the figure would be 1308 -> 2083 px tall (head radius 155 -> 246 px).

| | value |
|---|---|
| law (target) over the 24 frames | 9.16 -> 11.56 px |
| measured on the head's jaw line | 8.74 -> 11.25 px |
| measured / law | mean 0.968, min 0.953, max 0.983 |
| frame-to-frame change | mean 0.109 px, max 0.217 px |
| largest deviation from a smooth trend (residual of a quadratic fit over the frames) | 0.056 px |
| spread along the contour within a frame (sd over the rays) | mean 0.32 px |

## 3. Feet (walk 4 steps, stop, turn 180 with steps, walk back: 255 frames, 10.59 s)

Read from Blender's evaluated body mesh at every quarter frame (the motion-blur shutter spans half a frame). A sole vertex is "on the floor" when it is within 1.5 mm of z = 0; the planner's own stance labels are not used.

| what | reviewed | before the review (same method) |
|---|---|---|
| lowest point of a boot below the floor | 2.6 mm | 48.8 mm (the rigid toe at every heel-off; the boot shaft's end cap also sat 25 mm under the floor at rest) |
| flat sole (80 % or more of its vertices on the floor), per quarter frame | 2.66 mm | not separable: up to 3.5 mm inside a frame |
| any vertex on the floor before, during and after the step, per quarter frame | 5.26 mm | 38 mm (the toe dragging under the floor in early swing) |
| vertices on the floor through a whole frame, frame to frame | 2.20 mm | |
| the instant of landing (first quarter frame of contact) | 3.29 mm | |
| IK reach error | 0.0000 mm | 0 |

Limit in the film rules: 10 mm while planted.

## 4. Joints, weight, pops (whole frames, from the keyed matrices)

| what | value |
|---|---|
| knee flexion | 8.6 .. 76.3 deg; standing 11.2 deg (it was 18.5 .. 76 and 21 standing: a permanent crouch) |
| knee in front of the hip-ankle line | always (27 .. 223 mm): no knee bends backwards |
| elbow flexion | 7.2 .. 33.4 deg; elbow behind the shoulder-wrist line always (15 .. 50 mm): no elbow bends the wrong way |
| pelvis height | 810 .. 857 mm (47 mm of rise and fall) |
| hips: top speed, largest second difference | 46 mm / frame, 11.7 mm / frame2 at frame 184 (95th percentile 5.9) |
| head: top speed, largest second difference | 47 mm / frame, 11.8 mm / frame2 at frame 184 (95th percentile 6.1) |
| hand.L: top speed, largest second difference | 109 mm / frame, 21.0 mm / frame2 at frame 202 (95th percentile 16.1) |
| hand.R: top speed, largest second difference | 75 mm / frame, 14.0 mm / frame2 at frame 202 (95th percentile 9.7) |
| foot.L: top speed, largest second difference | 118 mm / frame, 57.2 mm / frame2 at frame 185 (95th percentile 25.8) |
| foot.R: top speed, largest second difference | 118 mm / frame, 57.2 mm / frame2 at frame 197 (95th percentile 27.6) |
| before the review | pelvis 26 mm / frame2 (a sideways lurch of 8 cm in 4 frames at the start of the turn) and 18-22 mm / frame2 at every step (the pelvis bounced off a corner of the leg-reach limit); knee angle stepped back 3 deg and jumped 17 deg in one frame at each toe-off |
| hair spikes against the skull | up to 11.8 deg (90th percentile 8.4) |
| backpack against the chest | up to 5.5 deg |

## 5. Render cost (4 CPU cores, Cycles CPU, adaptive up to 64 spp, noise 0.02, 0 bounces, motion blur, no denoiser)

| clip | frames | mean s / frame on one thread (4 workers side by side) | min .. max | CPU minutes | wall minutes |
|---|---|---|---|---|---|
| walk_720x1280 | 255 | 57.7 | 39.8 .. 77.7 | 245 | 61 |
| motions_540x960 | 150 | 34.3 | 31.3 .. 43.5 | 86 | 21 |

The walk clip is now 720x1280 (it was 540x960) and the figure fills 59 .. 74 % of the frame height (49 % before), so a frame holds about three times the character pixels; that, not a slower shader, is why a frame costs 58 CPU s here against 27.6 before.

Builder's 720x1280 table (task 1, not re-measured): studio whole frame 56 CPU s, character only 32 CPU s, without motion blur 20 CPU s.


---

# Builder's tables (task 1, before the review; kept for comparison, superseded where the review re-measured)

## task 1 metrics

All numbers below were measured by `measure.py` / `walk_studio.py check` on the files in this folder; nothing is estimated unless it says so.

## 1. Head / height ratio

| | head diameter | total height (soles to hair top) | ratio | 1 / ratio |
|---|---|---|---|---|
| sheet: Kong cropped from `uploads/character_sheet.webp`, upscaled 4x (fit sd 0.99 px) | 532.3 px | 2179 px | 0.244 | 1 / 4.09 |
| 3D model, front render `out/turn_front.png` (fit sd 0.37 px) | 241.6 px | 994 px | 0.243 | 1 / 4.11 |
| 3D model, by construction (white sphere, no ink) | 0.426 m | 1.80 m | 0.237 | 1 / 4.23 |

Method, the same for the sheet and the render: height = first to last row with ink (hair top to sole); head diameter = outer ink edge to outer ink edge of a circle fitted to the jaw line (the top of the head is under the hair). A least-squares circle through 50 outer-edge points of the sheet's whole lower head arc gives 132.4 px of 545 = 0.243 as well.

The brief says "about 1/3.2". Measured this way the sheet's Kong is 1/4.09, and the model was built to the sheet (1/4.11), not to 1/3.2. `toon3d.HEAD_R` / `HEAD_C` are the numbers to change if a bigger head is wanted. (My first hand measurement, 121 px, read the head too small because the hair hides its widest point; the first build used it and was corrected.)

Ink weight for comparison: the sheet's outline is 4.5 px on a 544 px figure (0.82 % of the height); the turnaround render's is 5.1 px on 994 px (0.51 %).

## 2. Outline thickness (inverted hull, even screen thickness)

Test: 720x1280, 50 mm, fixed camera, Kong walks toward it for 24 frames (medium shot: the head radius grows from 155 to 247 px, depth 2.46 -> 1.55 m), motion blur off, adaptive 64 spp, no denoise. Width = integrated darkness across the head's jaw line on up to 18 radial rays per frame (`out/outline.json`, strip `out/outline_strip.png`).

| target | mean | sd over the 24 frames | min .. max | mean frame-to-frame change | max frame-to-frame change | sd along the contour within a frame |
|---|---|---|---|---|---|---|
| 6.5 px | 6.17 px | 0.08 px | 6.04 .. 6.28 px | 0.024 px | 0.054 px | 0.32 px |

Front turnaround still (1100 px frame, so the target is 5.59 px): 5.08 px.

The line is a little under the target (the hull is pushed along the vertex normal; on the silhouette that normal is not exactly in the image plane) and grows 2 % while the head grows 60 %. Motion-blurred frames smear the line; the integral stays the same but that was not measured on blurred frames.

## 3. Planted feet (walk 4 steps, stop, turn 180 with steps, walk back: 243 frames, 10.09 s)

Measured on Blender's evaluated bones (not on the solver's own numbers), every frame, both feet, 18 planted stances, 238 flat-foot frame samples.

| what stays on the ground | max drift |
|---|---|
| flat sole (heel and ball points), frame to frame | 0.0008 mm |
| ball of the foot during heel-off, frame to frame | 0.0006 mm |
| heel during heel strike, frame to frame | 0.0008 mm |
| heel point over a whole stance (strike to flat) | 0.0002 mm |
| ball point over a whole stance (flat to toe-off) | 0.0001 mm |
| solver vs Blender's evaluated foot bone | 0.0006 mm |
| IK reach error (leg too short for the target) | 0.0000 mm |

Limit in the film rules: 10 mm. The drift is float rounding because the feet are world-space IK targets that do not move while planted. Between frames (motion-blur sub-steps) bone rotations are interpolated linearly, so a planted foot can move by a fraction of a millimetre inside a frame; not measured separately.

## 4. Render cost (4 CPU cores, Cycles CPU, no GPU)

720x1280, the walk clip's camera (full figure, about half the frame height), adaptive sampling up to 64 spp (noise 0.02, min 8), 0 light bounces (direct light only), motion blur shutter 0.5, no denoiser, 4 threads; mean of 3 frames after a first warm-up frame.

| setup | s / frame (wall, 4 threads) | CPU s / frame | first frame |
|---|---|---|---|
| studio, whole frame traced (floor + shadow) | 14.1 | 56 | 13.2 |
| studio, render border round the figure and its shadow (how the clips were rendered) | 12.3 | 49 | 10.7 |
| studio, whole frame + OIDN denoise | 18.1 | 73 | 18.9 |
| character only (floor hidden): the cost the character itself adds | 8.0 | 32 | 8.5 |
| character only, motion blur off | 5.0 | 20 | 4.8 |

The 540x960 walk clip itself: 313 frame renders logged for its 243 frames (the 70 frames of the turn were rendered a second time after the face-decal edge fade was added), mean 27.6 s per frame on one thread each (4 workers in parallel) = 27.6 CPU s per frame; 243 frames take about 28 minutes wall on the 4 cores.


The cost table and the outline frames were rendered before three late model changes (sleeve 2.2 cm shorter, hair / pack springs retuned, face decal edge fade); none of them changes the jaw line that the outline test reads, and their effect on cost was not re-measured. The turnaround, the faces sheet and both clips are from the final code (three frames of the walk clip re-rendered at the end were bit-identical to the clip's).


Not measured: the cost inside the expressway set (the set's own 68 CPU s per final frame comes on top; the character adds its hull transparency and deformation blur to every ray that crosses it).

