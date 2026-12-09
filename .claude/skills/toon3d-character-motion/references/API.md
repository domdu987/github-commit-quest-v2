> **Note for the skill copy.** This is the project's own API file, unchanged below this note. In the skill, `toon3d.py`,
> `t3_*.py`, `walk_studio.py`, `motions.py` and `t_gait.py` are in `scripts/`, and the take (`perf.py`, `prev.py`,
> `measure18.py`) is in `scripts/take/`. The project folders it names (`film/`, `film_b/`, `v10/`, `turnaround.py`,
> `faces.py`, `measure.py`, `review_measure.py`, `stage3.py`, `runB.py`, `post18.py`) are not bundled.

# v18/toon3d: true-3D toon cast for DEAD ZONE 09 (Kong), built by code

Folder: `dz09/v18/toon3d/`. Only this folder was written. Nothing here is imported from, or wired into, `v10`, `ep1`, `v6`,
`v8` or `v11`; the hook and the episode still use the 2.5D puppets. No network, no paid API, no generated images: every
mesh, weight, texture and face is made by `bpy` / `numpy` / `PIL` / `cv2` code. Technique after the two reference shorts
(`references/toon3d`): simple true-3D shapes, flat decal face, ink outline, bone rig moving on every frame, motion blur.
None of their characters, costumes, text or marks are used.

## Files

| file | what |
|---|---|
| `toon3d.py` | the system: palette, proportions, toon + ink materials, Geometry-Nodes outline, `Actor` (armature, pose solver, IK, secondary springs, bake), `Kong` (all meshes), props (`cutter`, `phone`) |
| `t3_geom.py` | mesh builders: superellipse rings, lofts, sweeps, superellipsoids, `MeshBuilder` (weights, colours, UVs, outline weight) |
| `t3_face.py` | the face decal drawn with PIL: 6 expressions, blink, 5 mouths, gaze; cached PNGs in `tex/faces/` (stale files from earlier layouts can be deleted) |
| `t3_motion.py` | easing, `Track`, the footstep planner `Steps` (walk, stop, turn in place), layers: `idle`, `blink`, `phone_to_ear`, `look_over_shoulder`, `talk` |
| `t3_studio.py` | the neutral proof studio (flat backdrop, key + rim sun, shadow on the floor), Cycles CPU settings, render border |
| `turnaround.py` | -> `turnaround.png` |
| `faces.py` | -> `faces.png` |
| `walk_studio.py` | -> `walk_studio.mp4` (`check`, `render --worker i --of n [--frames a,b] [--force] [--redo-before t]`, `encode`, `sheet`) |
| `motions.py` | -> `motions_studio.mp4` / `out/motions_strip.png`: idle, look over the shoulder, phone to ear |
| `measure.py` | -> `metrics.md`, `out/metrics.json` (`outline`, `cost`, `report`) |
| `t_gait.py` | planted-foot drift on Blender's evaluated bones (used by `walk_studio.py check`) |
| `review_measure.py` | the independent check (task 2): `outline`, `gait` (floor penetration and planted drift on the evaluated MESH at quarter frames, joints, pops, secondary motion), `ratio`, `cost` -> `out/review/*.json` |

## Units and axes

- Model space is metres. Soles at z = 0, the figure faces **-Y**, the character's **left is +X**, yaw + = turn to his left.
- `Kong(height=h)` makes the figure `h` scene units tall, soles to the top of the hair (default 1.80). The hook's stage
  (`v10/film/stage.py`) is not in metres: its puppet Kong is `KONG_H = 2.86` stage units (`v6/look/look.py`: "2.86 D =
  1.72 m, the set's Kong height", so 1 unit = 0.60 m and 1.80 m would be 3.00 units). Pass `height=2.86` to stand where the
  approved cameras expect him, or 3.00 for a true 1.80 m; that choice is the director's. The scale sits on the armature
  object; every pose number below stays in model metres.
- Film frame `g` = Blender frame `g + 1` in the hook. This module takes Blender frame numbers.

## Building an actor

```python
import toon3d as T3, t3_motion as M, t3_studio as S
k = T3.Kong("kong", height=1.80, sleeves="skin", pack=True)   # sleeves "skin" = the sheet (white stick forearm), "black" = long black sleeves
k.place((x, y, z), rot_z=0.0)        # static placement of the rig; the walking itself is in the pose `root`
k.give("cutter", "R")                # props: "cutter" | "phone", hand "L" | "R"; give(prop, hand, on=False) hides it
```

Objects: `k.arm` (armature), `k.body`, `k.hair`, `k.pack` and one `*_ink` shell per mesh (`k.hulls`); all in `k.objects`.
`k.hide(True)` hides everything. The face projector is the empty `kong_face_proj` on the head bone.

## Rig

Bones (all with identity rest orientation, pivot at the joint):

```
root
 └ hips ── thigh.L/R ── shin.L/R ── foot.L/R ── toe.L/R
    └ spine ── chest ── neck ── head ── hair.<20 spikes>
                 ├ shoulder.L/R ── upper_arm.L/R ─┬ forearm.L/R
                 │                                └ hand.L/R ─┬ prop.L/R
                 │                                             └ fing1.L/R ── fing2.L/R
                 └ pack
```

Limbs are single tube meshes with a 10-14 cm smooth weight blend at the elbow / knee and dual-quaternion skinning
(`use_deform_preserve_volume`), so they bend as tubes. Two-bone IK is solved analytically in Python (`ik2`): elbows fold
forward about a pole, knees point where the foot and the pelvis point. Feet are world-space targets, so a planted foot
cannot slide. The solver writes plain FK rotations to the bones; there are no Blender constraints.
`toe.L/R` is the boot's toe cap (the 10 cm in front of the ball of the foot, 5 cm weight blend): when the heel lifts the
cap stays flat on the floor, and after toe-off its tip rises half as fast as the ball, so no part of the boot goes under the
floor (before the review the rigid boot's tip sank 49 mm at every heel-off). Heel strike pivots on the back edge of the
sole (`HEEL_Y = 0.104`).

### Pose dict (what `Actor.solve`, `Actor.pose`, `Actor.bake` take)

| key | value | meaning |
|---|---|---|
| `root` | (x, y, z, yaw) | ground point under the pelvis and the body heading |
| `hips` | (dx, dy, dz, pitch, yaw, roll) | pelvis offset (m, root frame) and rotation (deg) |
| `spine`, `chest`, `neck`, `head` | (pitch, yaw, roll) | local rotations: pitch + = lean / nod forward, yaw + = to his left, roll + = tilt left |
| `armL`, `armR` | `dict(w=(x, y, z), pole=(x, y, z), hand=(p, y, r))` | wrist relative to the shoulder in chest space, elbow direction, extra hand rotation. `T3.arm_fk(fwd, out, elbow, twist, side)` builds one from joint angles |
| `shrugL`, `shrugR` | m | shoulder lift |
| `footL`, `footR` | (x, y, z, yaw, pitch) | the point under the ankle when the sole is flat; pitch > 0 = heel up on the ball of the foot, < 0 = toes up on the heel |
| `foot_space` | "world" / "root" | "world" = model metres independent of `root` (walking); "root" = relative to the root (standing presets) |
| `propL`, `propR` | (p, y, r) | prop rotation in the hand |
| `propoffL`, `propoffR` | (x, y, z) m | prop translation in the hand's space (the phone slid along / across the palm) |
| `fingL`, `fingR` | (curl1, curl2) deg | the four fingers' curl at the knuckles and at the middle joint. Default: `T3.FING_RELAX` (14, 20), or `T3.FING_GRIP[prop]` for a hand that `give()` put a prop in (cutter 78/88 = a fist, phone 7/11) |
| `stretchL`, `stretchR` | factor | forearm length x factor (a 2D cheat; 1.0 = off, and nothing uses it at present) |
| arm spec keys `habs`, `hw` | quaternion (chest space), 0..1 | absolute hand orientation and its weight: the hand holds something against the head or the body whatever the forearm does. `M.hold_spec` / `M.ear_phone` build such specs, `M.blend_spec(a, b, w, via)` blends them |
| `face` | `dict(expr, mouth, blink, gaze)` | see Face |

`T3.rest_pose()` is the sheet's stance. `T3.lerp(a, b, t)` blends two poses.

### Driving it

```python
k.pose(P, frame=1)                    # one still pose (no springs); keys it if frame is given
k.bake(pose_fn, f0, f1, fps=24)       # pose_fn(t) with t = (f - f0) / fps; keys every HALF frame f0-1 .. f1+1 (sub=2), linear keys
T3.sync(scene, [k])                   # after scene.frame_set(f), before each render
```

`bake` also runs the secondary motion: each hair spike's tip and the backpack's centre of mass follow their target with a
spring (4.2 Hz / 2.6 Hz) and a damper on the velocity relative to the target (0.36 / 0.33), so they do not trail at constant
speed and only answer accelerations: footfalls, starts, stops, head turns. Spikes rotate about their base by up to 17 deg
(measured in the reviewed walk clip: 6-11 deg on the steps, 11.8 deg peak), the pack swings up to 7 deg (measured 5.5) and
bounces 1.2 cm. `T3.HAIR_GAIN` / `T3.PACK_GAIN` (1.5 / 1.25) set how far they lean for a given lag. Warmed up 12 frames before `f0`. It is deterministic for a given `f0`, so frames can
be rendered in any order after the same bake. `T3.sync` sets the outline and drawn-line widths for the active camera and
calls `k.frame(f, camera)`, which swaps the face decal for frame `f` and turns the decal toward the camera (face cheat).
A shot that is a pure function of the frame number does: build, `bake`, then per frame `frame_set`, set camera, `sync`, render.
Motion blur needs the keys (Cycles samples f +- shutter / 2), which is why poses are baked and not set by hand per frame.
Keys every half frame keep a planted foot still inside the shutter (with one key per frame the linear blend of the leg
rotations let it wander by up to 3.5 mm in mid-frame).
**The camera must be keyed too** when it follows the actor: `walk_studio.cam_key` inserts the camera at f-1, f, f+1 before
each render. A camera that is only set per frame is a standing camera to the motion blur, and the whole walking body
smears instead of only the limbs.

## Look

- **Two flat tones.** Every material is `Toon BSDF(colour x (1 - shade) x gain) + Emission(colour x shade)`. A light of
  irradiance pi gives exactly the base colour in the lit tone; where no light reaches, the surface shows `colour x shade`
  (default shade (0.46, 0.44, 0.74): the blue-violet band). Any strong back or side light adds its own lit band = the rim.
  `T3.set_env(shade=, size=, smooth=, ink=)` changes it scene-wide; `size` 0.85 puts the terminator 76 deg from the light.
  `gain` undoes Cycles' cone normalisation of the Toon BSDF (without it a wider band gets dimmer).
- **Ink outline.** An inverted hull made by one shared Geometry-Nodes group (`T3_OUTLINE`): each vertex is pushed along its
  normal by `depth along the camera axis x k`, faces flipped, ink material (emission on the far faces, transparent on the
  near ones). `T3.sync` sets the width from the active camera by a size law: `T3.OUTLINE_PX` = 7.6 px of a 1280-high frame
  when the figure is `T3.OUTLINE_H0` = 900 px tall (the sheet's 0.82 % of the figure), and px ~ (figure px / 900) ^
  `T3.OUTLINE_GAMMA` (0.5) otherwise: a head close-up gets a bolder line, a wide shot a finer one, as the sheet and the
  references draw them (`OUTLINE_GAMMA = 0` gives the same px at any distance, which was the first version: 6.5 px, thin
  in full shots and hair-thin in close-ups). Clamped to 2.2 .. 22 mm in model space. The shell is a separate camera-only object, so it casts no shadow. Every part is a closed mesh with its
  own shell, which is what draws the inner lines between parts (sleeve / torso, pockets, belt, boots, straps, collar).
  Per-vertex attribute `ow` scales the line (small details 0.3-0.8). Hair that lies on the skull (the fringe and side
  locks, the rim of the hair cap) has a negative `ow`: its shell is pulled inside, because a shell round a part that rests
  on another surface dips under that surface and leaves a white hairline between the part and its ink.
- **Drawn lines** (zip, band edges, label border) are a distance field in the vest texture's alpha; the shader thresholds
  it by the same size law, `T3.INNER_PX` = 5.0 px at a 900 px figure.
- Colours are sampled from the sheet (trousers 66/63/62, gear 54, hair 30, orange 236/128/32, head 252/247/240, sRGB).
- Hair casts no shadow (otherwise the fringe puts the whole face in the shade band).

## Face

`t3_face.face_png(expr, mouth, blink, gaze)` -> PNG path (cached).

| parameter | values |
|---|---|
| `expr` | `determined` (the sheet), `neutral`, `tired`, `guilty`, `alarmed`, `shouting` |
| `mouth` | 0 = the expression's own mouth; 1..4 = lip-sync openings |
| `blink` | 0 open, 1 half, 2 shut |
| `gaze` | (gx, gy) in -1..1: the eyes shift 0.06 / 0.05 head radii per unit, the brows follow by 40 % |

The decal is projected onto the head sphere along the projector empty's -Y axis and masked to the front hemisphere, so
it is exactly the drawing from the front and is gone from behind. **Face cheat**: `Actor.frame` turns the projector from the
skull's forward axis toward the camera by `face_cheat` (0.38) x the angle between them, full up to 60 deg and fading to
zero by 140 deg; at a 60 deg head turn the face has turned 37 deg, so both eyes still read. `k.face_cheat = 0` gives a
decal fixed to the skull. Where the head surface turns away from the camera the decal fades out (N.V 0.30 -> 0.10, node
`edge_fade` in the head material), so no half feature hangs on the silhouette in side views.
`M.blink(P, t)` adds a 4-frame blink every 2-5 s; `M.talk(P, level)` sets the mouth.

## Motion library (`t3_motion.py`)

```python
st = M.Steps(center=(x, y), heading=deg, cutter=True)   # feet in the sheet's A-stance (0.145 m, toes out 15 deg)
st.wait(0.75); st.walk(4); st.wait(0.45); st.turn(180); st.wait(0.3); st.walk(4); st.wait(0.9)
def pose_fn(t):
    P = st.pose(t)                                   # feet, pelvis, twist, arm swing, head
    M.idle(P, t, amount); M.blink(P, t)
    M.look_over_shoulder(P, t, t0=..., side="L"); M.phone_to_ear(P, t, t0=..., side="L")
    return P
k.bake(pose_fn, 1, int(st.t * 24))
```

| item | what it does |
|---|---|
| `Steps.walk(n, step=0.52, T=0.50, swing=0.80, close=True, ant=0.10)` | n steps along the heading after `ant` seconds in which the weight goes onto the stance foot. Each foot: heel strike with the toes up 20 deg, roll to flat in 0.085 s, flat stance, heel-off on the ball of the foot (to 36 deg, `HEEL_OFF` = 0.70 of the full rise, toe cap flat) in the last 0.22 s, toe-off, swing with a 7.5 cm lift. The pelvis passes over the stance foot at mid-swing (Catmull-Rom track through one key per step: constant speed, 34 % sway), is capped so both legs stay within 99.65 % of their length walking and 99.85 % standing (`cap_hips`), and follows the lower envelope of that cap under a parabola (`ACC` 1.6 m/s2) so it rolls through the low point of each step instead of bouncing off the corner the cap has at toe-off; it twists 5.5 deg with the leading hip; chest and head counter-rotate; arms swing opposite the legs with elbow lag (the cutter arm at 42 %), the forward hand a little outward. `close` brings the trailing foot up and settles both back to the standing stance |
| `Steps.turn(angle, swing=0.32, gap=0.06, max_step=62, ant=0.16, sway=0.46)` | turn in place with steps after `ant` seconds of weight shift: the inside foot opens up to 62 deg past the other, the other follows, until both face the new heading (180 deg = 4 steps, 1.68 s). The body heading is the mean of the two feet; head, neck and chest lead by what the heading will be 0.26 s later |
| `Steps.wait(sec)` | stand |
| `Steps.pose(t)` | the full pose at time t; `Steps.foot(s, t)`, `Steps.planted(s, t)` ("flat" / "toe" / "heel" / "air") |
| `idle(P, t, amount)` | breathing (3.6 s), weight shift between the feet (7.4 s + 4.3 s), small head and arm drift; feet stay planted (it re-applies `cap_hips`, so the shift cannot pull a foot off its place) |
| `look_over_shoulder(P, t, t0, turn, hold, back, side, angle=118)` | eyes lead, then head (40 % of the angle), neck, chest, spine, hips with 0.07-0.13 s lags, small overshoot, hold, return |
| `hold_spec(c_ph, n, a, sg, prop, pole, space, P, shrug, off)` | arm spec that holds the PHONE at a place: `c_ph` its centre, `n` the way its back faces, `a` the way its top points (rest coordinates of the chest, or of the head of pose `P` with `space="head"`). The hand's orientation is absolute; the wrist follows from the grip (`prop` rotation + `off` = the pose's `propL` / `propoffL`) |
| `ear_phone(P, sg, az=22, el=-6, tilt=30, touch, gap, pole, prop, off, open_)` | the phone at the ear, built from the phone: its front edge against the head ball `az` deg in front of the pure side, top end at ear height, top leaning `tilt` deg back, swung `EAR_OPEN` = 30 deg off the head about that edge so a lens in front of the face sees it as a slab. Grip `PHONE_GRIP` (-45 deg in the palm) + `grip_off()` (`PHONE_HOLD`): the hand holds the LOWER END, fingers across the back (`FING_EAR`), so two thirds of the phone show above the glove. Elbow out and a little down (`pole`), phone shoulder dropped `EAR_SHRUG` = 2 cm. Measured in the film: gap 8 mm to the head ball, nothing inside it |
| `phone_to_ear(P, t, t0, up, hold, down, side)` | anticipation dip, arc in front of the chest, settle at the ear WITHOUT overshoot (it would go into the head); `hold=None` keeps it up. Sets `prop*`, `propoff*`, `fing*`, `shrug*`. The pose is `ear_phone`'s. Limits of the design, not solved: the head ball sits 7 cm above the shoulders, so the wrist is 11-14 cm from the shoulder joint and the elbow can only go OUT (the upper arm is near horizontal); an elbow that hangs down needs a stretched forearm and then the forearm lies along the sleeve |
| easing | `smooth`, `smoother`, `ease_in`, `ease_out`, `overshoot`, `bell`, `seg`, `Track` (keys with Catmull-Rom tangents) |

## Studio and render settings (`t3_studio.py`)

`S.reset(); S.setup(res, spp, blur, threads, denoise, noise, min_spp); S.studio(); S.camera(loc, look, lens);
S.render(path, [actors], frame=f, border=True)`.

Cycles CPU, 0 light bounces (direct light only), Standard view transform, adaptive sampling (`spp` is the ceiling: clips
64 / noise 0.02 / no denoiser, stills 96 / 0.01 + OIDN), motion blur shutter 0.5. `border=True` traces only the box round
the actor and its shadow and fills the rest with the backdrop colour (studio only). In the film sets the character must be
lit by the set's own lights and view transform: not done yet.

Several render processes can run side by side (`--worker i --of n`, one thread each). The vest and flag textures are
written once (atomic, never rewritten) and packed into the scene, and face decals are cached files: a first run of the
walk clip lost one worker's textures because another process rewrote the PNGs while it was loading them.

## Wiring into the hook (not done)

The route is the one `v16/block/hookcopy` used: copy `v10/film`, replace `stage.Act` for Kong with a wrapper that owns a
`T3.Kong(height=2.86)`, turns the puppet keys (`loc`, `face`, `expr`, `mouth`, `blink`, `head`, `arm_n`, `legs`, props) into
a pose dict, bakes the shot's frame range, and calls `T3.sync` per frame. `v16/block/API.md` lists what the stage, `run.py`
and the shots read from an actor. Open points are listed in the task report (set light response, post line pass, cost).

## film/ : the 10 s test clip in the expressway set (Task 3)

Nothing outside `v18/toon3d` is changed: the v11 set is imported and relit at run time.

| file | what |
|---|---|
| `film/stage3.py` | `Stage3`: builds the v11 rescue zone, applies `RELIGHT` (sky, lamps, flood split, road-only warm pools, rotating red beacon, three wordless glowing signs), builds Kong and his three-sun rig (`KONG_LOOK`), and `render(out, f)` = set pass + Kong pass + join + `post18` |
| `film/post18.py` | copy of `v11/set/post11.py` with the blue-violet grade and lens blur on foreground objects only |
| `film/perf.py` | the one continuous 10 s performance (`Take.pose(t)`, `props(t)`), the step plan, the three cameras (`camera_of`), the strap pouch and buzz glow |
| `film/run18.py` | renderer: `python3 run18.py --frames 0:240 --tier final --size 720x1280 --threads 1 --worker i/4` (resumable; `--at 40,128` for single frames, `--tier preview --size 360x640 --kspp 32` for look tests) |
| `film/prev.py` | studio contact sheet of the take through the film cameras (no set, seconds per frame) |
| `film/measure18.py`, `film/clip18.py` | mesh-level foot drift / pops / secondary motion (`out/gait18.json`) and interpenetration (`out/clip18.json`) |
| `film_b/runB.py` | look-H frame renderer (set light + grade of the hook, Kong's own suns): `python3 runB.py --frames 91:173 --worker i/4 --tier final --size 720x1280 --threads 1` -> `out/final_720x1280_H/f_####.png`; `--at 92,134 --tier preview --size 360x640 --tag x` for look tests; `--cam '{"off":[..],"look":[..],"lens":50}'` overrides camera B |
| `film_b/clipB.py` | checks on the evaluated meshes, every frame, model mm -> `out/clipB.json`: cutter / hand+fingers / phone inside body, head ball, hair; phone-to-ear gap per frame of the held pose; head yaw from the lens (skull and face decal); eyes / mouth hidden by phone or arm; phone speed across the B-C cut. NOTE: `clip18.py` tested the phone while it was hidden (`give(on=False)`): a hidden object is not evaluated, so its `phone_in_head` was always empty |
| `film_b/fx_studio.py`, `fx_pole.py`, `fx_num.py` | studio proofs: `fx_studio.py arm` (sleeve strip), `phone`, `head`; ear-pose variants as pictures (`fx_pole.py -- "[dict(az=..), ..]"`) and as numbers (`fx_num.py`) |
| `film_b/finishB.py` | conform of shot B alone -> `toon3d_shotB_fix_H.mp4` + every-6th-frame strip |
| `film/mix18.py`, `film/captions18.ass` | sound cut from the approved hook's audio (`audio/mix18.wav`, numbers in `audio/mix18.json`) and the two captions |
| `film/finish18.py`, `film/compare18.py`, `film/cost18.py` | conform + checks + 12-frame sheet, `old_vs_new.png`, `cost.md` |

Film frame `g` (0..239) is Blender frame `g + 1` and file `f_%04d.png` with number `g + 1`. A frame is a pure function of
its number. Motion blur needs the camera keyed at f-1, f, f+1 (`Stage3.key_camera`) and the half-frame pose keys of `bake(sub=2)`.

## Shot-B fix (face, phone arm) -- what changed in the character

* Head material (`mat_head` -> `_head_tree`): pure emission, no light or shadow dependence. Colour x key level (`T3.set_key(actor,
  direction, energy, color)`, called per frame by the renderer; without it the scene's sun named "key", else camera upper-left),
  plus a soft crescent on the far rim (`HEAD_RIM`: 4.5 % of the disc, smoothstep) on the side away from the key in the view
  plane. The face is ONE tone in every shot by construction; the body keeps the two-tone toon shading.
* `face_cheat` 0.38 -> 0.50 (the decal turns half as far as the skull); `HAIRLINE` comes down under the side locks (sideburn),
  so no skin shows between the locks at head turns up to 60 deg.
* Sleeve: a short straight tube (`SLV_LEN` 0.178, radii 0.057 -> 0.063, tilt 0.11; v1 was a 24 cm bell, 8.3 cm at the cuff).
* Hand: palm + four fingers on two finger bones (`fing1`, `fing2`) + thumb; `hand.*` is parented to the upper arm so a forearm
  scale never reaches it.
* Phone prop: modelled in the palm, back to the palm, screen away, running past the fingertips (`PHONE_C`, `PHONE_H`).
