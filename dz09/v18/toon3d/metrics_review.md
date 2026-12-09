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

