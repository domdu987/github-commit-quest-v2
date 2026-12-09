---
name: toon3d-character-motion
description: Make a code-built true-3D toon character (Kong, the rescue worker of DEAD ZONE 09) move smoothly in Blender, the way the toon3d test clip (toon3d_test_10s_v2_H.mp4) moves - footstep-planned walks with planted feet, slowing into a stop on a mark, turns with steps, idle breathing and weight shifts, blinks, look over the shoulder, phone to the ear with lip-sync, springy hair and backpack, a heavy prop that lags like a pendulum, half-frame keys with motion blur and keyed cameras. Use this skill whenever the user wants a character to walk, stop, turn, gesture, talk or act in Blender by Python code, asks for motion "like this clip" / "แบบคลิปนี้", says ทำตัวละครขยับ, ท่าเดิน, ให้ก้องเดิน/หัน/ยกโทรศัพท์, wants smoother character animation, or wants a new take or shot with the toon-3D Kong, even if they do not say "skill" or "toon3d". The scripts are the exact code that made that clip.
---

# Toon-3D character motion

This is the system that made the 10-second toon-3D test of DEAD ZONE 09: Kong walks up a lane with a cutter, slows,
stops, his phone buzzes, he takes it from the strap pouch, talks, lowers it, turns round with steps and walks away. Every
mesh, bone weight, texture and face is made by `bpy` / `numpy` / `PIL` code. There is no AI-generated image or video in
it and no paid API, and it must stay that way unless the user asks otherwise.

The bundled scripts are copies of the project's own files, with two small changes: the font path, and the take's two extra
expressions registered in `take/perf.py`. They are not a re-write. When a result looks wrong, fix the take (the plan and
the layers) before touching `toon3d.py`.

## Setup

1. Copy `scripts/` into the working project, for example `cp -r <skill>/scripts ./toon3d`, and run everything from
   there. The code writes textures (`tex/`), cached face decals (`tex/faces/`) and renders (`out/`) next to itself, and a
   skill folder can be read-only.
2. It needs Python with Blender's `bpy` module (tested with bpy 5.3, Python 3.13), numpy and Pillow, plus ffmpeg for
   mp4 files. Inside a Blender install the same scripts run with `blender -b --python script.py -- args`.
3. Smoke test: `python3 quickstart.py --size 180x320 --spp 8 --step 12` takes about 1 minute on one core and writes
   `out/quick/sheet.png`. Look at the sheet: he walks, stops, looks back, then talks on the phone.

## The shot recipe

Every shot follows the same order: build, plan, layers, bake, then for each frame a keyed camera and a render.
`scripts/quickstart.py` is the whole recipe in 80 lines. Start new work by copying it.

```python
import t3_studio as S, toon3d as T3, t3_motion as M
S.reset(); S.setup(res=(720, 1280), spp=64, blur=True, threads=1, denoise=False, noise=0.02); S.studio(); T3.set_env(size=0.85)
k = T3.Kong("kong")                      # 1.80 m, soles on z = 0, faces -Y, his left = +X; Kong(height=2.86) for the film sets
k.give("phone", "L")                     # props "cutter" | "phone"; give(prop, hand, on=False) keeps it hidden

st = M.Steps(center=(0.6, 1.2), heading=-20.0, cutter=False)   # the step plan
st.wait(0.6); st.walk(3); st.wait(0.5); T_CALL = st.t; st.wait(3.4)

def pose_fn(t):                          # a pure function of time: idle first, then the acting, blinks last
    P = st.pose(t)
    M.idle(P, t, 0.35 + 0.65 * (1.0 - st.gait(t)))
    M.phone_to_ear(P, t, t0=T_CALL, up=0.75, hold=1.8, down=0.7, side="L")
    M.blink(P, t)
    return P

k.bake(pose_fn, 1, int(st.t * 24) + 1, fps=24)   # keys every half frame, LINEAR, springs warmed up 12 frames early
for f in frames:
    cam_key(f)                           # camera keyed at f-1, f+1, f (see quickstart.py)
    S.render("out/f_%04d.png" % f, [k], frame=f, border=True)    # frame_set + T3.sync + render
```

Three rules keep this working:

- **The pose is a function of time only.** `pose_fn(t)` must return the same pose for the same `t`, with no state carried
  from the previous call. Then the bake is deterministic, frames can be rendered in any order, and several render workers
  (`--worker i --of n`, one thread each) give identical frames.
- **Bake, never set poses per frame.** Motion blur samples the keys around each frame, and the springs need the whole
  history. `k.pose(P, frame)` is for stills only.
- **Key the camera too.** A camera only moved per frame is a standing camera to the motion blur, and the whole walking
  body smears. Key it at f-1, f+1 and f before each render, as `cam_key` in `quickstart.py` and `walk_studio.py` do.

## Why the clip looks smooth

Keep all of these. Each one was added because its absence was visible in a test.

| technique | where | what it prevents |
|---|---|---|
| Real rig with analytic two-bone IK; feet are world-space targets | `toon3d.Actor.solve` | a planted foot sliding (the clip's planted drift is 0.15 mm per frame) |
| Footstep planner: heel strike with toes up, roll to flat, heel-off at `HEEL_OFF` 0.70, toe-off, 7.5 cm swing lift | `t3_motion.Steps.walk` | the gliding "moonwalk" of a lerped walk |
| Pelvis on a Catmull-Rom track over the stance foot, capped so the legs stay under 99.65 % of their length, rolled under a parabola | `Steps.pose`, `cap_hips` | knees snapping straight and the hips bouncing off the cap at toe-off |
| Overlap: eyes lead, then head, neck, chest, spine and hips follow 0.07-0.13 s later with a small overshoot; in turns the upper body leads by the heading 0.26 s ahead | `look_over_shoulder`, `Steps.turn` | a body that turns as one block |
| Easing on every change (`smooth`, `smoother`, `ease_in`, `ease_out`, `overshoot`, `bell`) and anticipation dips before big moves | `t3_motion` | mechanical starts and stops |
| Idle never switches off: breathing (3.6 s), weight shifts (7.4 s and 4.3 s), small head and arm drift, damped while walking | `idle` | frozen frames (the clip has 0 frames without pose change) |
| Springs on the hair spikes and the backpack (4.2 / 2.6 Hz), driven by acceleration, warmed up before `f0` | `Actor.bake`, `Spring` | stiff hair and a pack glued to the back |
| A heavy prop as a damped pendulum driven by the pelvis acceleration: it lags at a start, swings on at a stop, swings out in a turn | `take/perf.py` `Pendulum` | a cutter that moves like part of the arm |
| Keys every half frame (`sub=2`), linear, motion blur shutter 0.5, camera keyed | `Actor.bake`, `t3_studio.setup` | strobing at 24 fps, and a planted foot wandering 3.5 mm inside the shutter |
| Blinks every 2-5 s and also on story beats (the buzz, each expression change, before a glance); mouths change on twos | `blink`, `take/perf.py` `BLINKS`, `talk` | a dead face |
| Face decal turned partly toward the camera (`face_cheat`), faded at the silhouette | `Actor.frame` | half a face hanging on the edge in side views |

## Acting recipes (from the clip's take)

`scripts/take/perf.py` is the clip's whole performance and the best example of real acting with this system. Read it
before writing a new take.

- **Slow into a stop on an exact mark.** `Plan.walk_seq` takes one `(step length, period, amplitude)` per step, so the last
  steps can get shorter and slower: `WALK_A` ends with `(0.50, 0.52, 1.0), (0.42, 0.58, 0.85)`. `make_plan` lays the plan
  once from the origin, measures where it ends, then lays it again shifted so that the stop lands on `P_STOP`.
- **Turn with steps.** `st.turn(-90.0)` or `st.turn(-180.0)` steps the feet round (180 degrees is 4 steps, 1.68 s). A
  smaller `soft` hold after a turn (`st.soft = 0.06`) chains two moves without a dead stop between them.
- **Story times come from the plan.** Read `st.t` after each plan call and keep the event times (`ev` in `make_plan`), so
  the layers fire on the steps that actually happen.
- **Phone call.** `phone_to_ear` does the dip, the arc in front of the chest and a settle at the ear without overshoot
  (an overshoot would go into the head). For a custom hand path use `hold_spec`, `ear_phone` and
  `blend_spec(a, b, w, via)`: it slerps the hand and arcs the wrist through a `via` point. `left_hand` in `perf.py` takes the
  phone out of the strap pouch, reads it and raises it this way.
- **Heavy prop.** Copy `Pendulum` from `perf.py` and feed its two angles into the carrying arm.
- **Expressions.** `t3_face` has `determined`, `neutral`, `tired`, `guilty`, `alarmed` and `shouting`; `perf.py` adds
  `serious` and `soft`. Set `P["face"]["expr"]` per time range, and put a blink on each change.
- **Fast head moves.** If hair or pack springs sit on their clamps, lower the gains first: the take uses
  `T3.HAIR_GAIN, T3.PACK_GAIN = 0.85, 0.80` (the defaults are 1.5 and 1.25).

## Check before a final render

1. **Contact sheet first.** `python3 quickstart.py --step 6` or `python3 take/prev.py --step 4 --size 270x480 --spp 16
   --threads 1` renders in seconds per frame. Look at poses, arcs and framing before you spend hours of render time.
2. **Numbers on the evaluated mesh.** `python3 walk_studio.py check` (planted drift on the evaluated bones, writes
   `out/gait_check.json`) and `python3 take/measure18.py` (planted drift, floor penetration, joint ranges, pops and secondary
   motion at quarter frames, writes `take/out/gait18.json`). The clip measured:

   | measure | clip value | what to compare with |
   |---|---|---|
   | planted foot drift, whole frames | 0.15 mm | the project's limit is 10 mm |
   | planted foot drift, quarter frames | 3.5 mm | the project's limit is 10 mm |
   | lowest sole point | -2.5 mm | the clip; a growing value means a foot sinks |
   | frames with no pose change | 0 | 0 (a held body looks dead) |
   | hips and head peak acceleration | 14 mm per frame² | the clip; a spike far above the rest is a pop |
   | hair / pack swing | 17.2 / 5.0 degrees | the design maxima, about 17 and 7 degrees |

   `take/measure18.py` reports millimetres at film scale (1 set unit = 0.60 m). The skill copy reproduces the clip's
   numbers exactly, in about 30 seconds.
3. **What to look for in the pictures:** a foot that slides or sinks, a knee that snaps straight, a hand or phone inside
   the head or the body, a face hidden by the arm, a frozen hold.

## Render settings and cost

- `t3_studio.setup`: Cycles on the CPU, 0 light bounces, Standard view transform, adaptive sampling (clips 64 spp at noise
  0.02 with no denoiser; stills 96 spp at 0.01 with OIDN), motion blur shutter 0.5. `S.render(..., border=True)` traces only
  the box round the actor and his shadow.
- Run one process per core with `threads=1` (`--worker i --of n` in `walk_studio.py`, `motions.py`). Frames are a pure
  function of their number, so a stopped render resumes where it stopped.
- Measured on 4 CPU cores at 720x1280: the Kong pass alone costs 19-49 CPU seconds per frame (mean 33). The clip in the
  expressway set cost 89 CPU s per frame in total, about 1.34 times a frame of the 2.5D paper puppets. Each extra toon-3D
  character adds roughly one more Kong pass. The tiny smoke test (180x320, 8 spp) runs at about 1-3 s per frame. Details
  are in `references/cost.md`.

## Limits

Tell the user about these plainly instead of hiding them.

- The bundled character is Kong only. Other cast members need their own joints, colours and faces: `T3.Actor` accepts
  `joints=`, `mat_head(color=, face_path=)` and `face_fn`, but the project's cast builders are not part of this skill.
- The clip's expressway set, its lights and its "look H" grade are project code and are not bundled. This skill renders in
  the neutral studio. In a set, the character must be lit by the set's lights, and the camera must be keyed.
- At the ear the elbow can only go outward, because the head ball sits 7 cm above the shoulders. An elbow that hangs down
  needs a stretched forearm.
- Behind about 140 degrees from the camera the face decal is gone by design.
- DEAD ZONE 09 EP.1 stays on the 2.5D puppets (the user's decision). Use this system for tests and new work only when the
  user asks for it.

## Files

| file | what |
|---|---|
| `scripts/toon3d.py` | the system: palette, toon and ink materials, Geometry-Nodes outline, `Actor` (rig, IK, springs, bake), `Kong`, props |
| `scripts/t3_motion.py` | easing, `Track`, the footstep planner `Steps`, `idle`, `blink`, `look_over_shoulder`, `phone_to_ear`, `hold_spec`, `blend_spec`, `talk` |
| `scripts/t3_geom.py`, `scripts/t3_face.py` | mesh builders; the face decal (expressions, blinks, mouths, gaze) |
| `scripts/t3_studio.py` | neutral studio, Cycles settings, camera, render with border |
| `scripts/quickstart.py` | the shot recipe end to end: walk, stop, look back, phone call |
| `scripts/walk_studio.py` | walk 4 steps, stop, turn 180 with steps, walk back; `check` = planted drift (uses `t_gait.py`) |
| `scripts/motions.py` | idle, look over the shoulder, phone to the ear with lip-sync |
| `scripts/take/perf.py` | the clip's 10 s performance: `Plan.walk_seq`, `make_plan`, `Pendulum`, `Take`, `left_hand`, three cameras, pouch and buzz glow |
| `scripts/take/prev.py` | the take in the studio through the clip's cameras (contact sheet) |
| `scripts/take/measure18.py` | the take's QA on the evaluated mesh |
| `scripts/take/audio/mouth.json` | the take's lip-sync levels |
| `scripts/fonts/WorkSans-Black.ttf` | the vest label font (SIL Open Font License, copyright 2019 The Work Sans Project Authors) |
| `references/API.md` | the full API: units and axes, rig and bone list, every pose-dict key, look, face, motion tables. Read it before writing a new layer |
| `references/cost.md` | the measured render cost of the clip |
