# hook3d: the approved hook (53 s, 1,280 frames, 24 shots) re-staged with the toon-3D cast

Same set, same cameras, same cut and timing as the 2.5D puppet hook (`v10/film`), characters replaced by the true-3D toon
cast (`toon3d.py` Kong, `cast/cast3d.py` crew / driver / extras), lighting and grade = look H (`film_b`, the approved 3D test).
This folder is staging: every shot has its camera for any frame, its cast with a pose function, its props, and a render entry
point. The poses are key poses blended with the puppet shots' own timing; the performance (walks, contact, lip-sync, secondary
motion) is the next step and goes into the same `cast()` functions.

Nothing outside `hook3d/` is written. `toon3d.py`, `cast3d.py`, `costume2/costume2.py`, `film_b/`, `fast/`, `cast/`, `v10/film`,
`v11/set` are imported read-only (no shared-module edits were needed, in v1 or in the v2 fix pass). No captions, logo or title are burned in.

## Files

| file | what |
|---|---|
| `shots3d.py` | the 24 shots, one class each (`S01` .. `S24`), table `SHOTS`, `BY_ID`, `shot_of(g)` |
| `stageH.py` | `HookStage`: look-H two-pass stage for the whole cast + the puppet film's set helpers (door, hides, glass, foreground, camera) |
| `poses3d.py` | key poses (pose dicts of `toon3d.Actor.solve`) for Kong, the young worker, the driver, extras |
| `props3d.py` | toon-3D props that were 2D cards or boxes: radio handset + glove (S01), POV phone + glove with the hook's own screen PNGs (S11, S16), spark streaks (S08) |
| `run_hook3d.py` | render entry point |
| `fixes3d.py` | v2 fix pass: the hero rescue cutter of the macros (jaws that bite, gauge 3 / 2 / 1 / 0 bars), the lit screen on the phone in Kong's hand, Kong's sweat drop (`"<expr>+sweat"`) |
| `finish3d.py` | the puppet film's finish-stage flashes (lunge flash g1045, bite flash g1052-1053, red cast draining to g1087), applied to the PNG by `run_hook3d.py` (`--no-finish` to skip) |
| `mk_sheet.py` | staging sheets (puppet frame \| 3D frame at the same g); `--prefix`, `--label` name a new set of sheets |
| `mk_fix_sheet.py` | `fix_before_after.png`: per shot changed in the v2 fix pass, old 3D \| new 3D \| puppet |
| `pose_view.py` | studio proofs of the key poses without the set (seconds per pose): `out/poses/<name>.png` |
| `check_marks.py` | coarse ground-mark check: is the floor under every standing figure free of set geometry (cars, the opened door, barriers) at the first, staging and last frame of every shot; prints `marks checked: N problems` (last run: 0) |
| `cmp.py`, `probe_set.py` | scratch review tools (side-by-side strips; set anchors) |
| `staging_sheet_1.png`, `staging_sheet_2.png`, `staging_sheet.png` | S01-S12, S13-S24 (2160 px wide each), all 24 |
| `out/preview_540x960/f_####.png` | the 24 staging stills of v1 (#### = g + 1, the puppet film's numbering), `log_*.jsonl` = CPU s per pass |
| `staging_v2_sheet_1.png`, `staging_v2_sheet_2.png`, `staging_v2_sheet.png`, `fix_before_after.png` | the v2 fix pass (new costumes + staging fixes) |
| `out/v2_preview_540x960/f_####.png` | the 24 staging stills of v2 |
| `fix/` | backups of the v1 stage code (`fix/bak/`), review server and test renders of the fix pass |

## Rendering

```
cd v18/toon3d/hook3d
python3 run_hook3d.py --reps --tier preview --size 540x960 --threads 1 --worker 0/4     # the 24 staging stills (run workers 0..3)
python3 run_hook3d.py --frames 303:346 --tier final --size 720x1280 --threads 1 --worker 0/4   # film frames g in [A, B)
python3 run_hook3d.py --shots S07,S21 --tier preview --size 540x960 --worker 1/4         # whole shots
python3 run_hook3d.py --at 334,870 --tier preview --size 540x960 --threads 4             # single frames
python3 mk_sheet.py --src out/preview_540x960                                           # the v1 sheets
python3 run_hook3d.py --reps --tier preview --size 540x960 --threads 1 --worker 0/4 --out out/v2_preview_540x960   # v2 stills
python3 mk_sheet.py --src out/v2_preview_540x960 --prefix staging_v2_sheet --label "3D staging v2 (preview)"
python3 mk_fix_sheet.py                                                                 # fix_before_after.png
python3 pose_view.py kong_cutter crew_pry                                               # pose proofs
```

- A frame is a pure function of the film frame number g (Blender frame g + 1): any range, any order, resumable (existing
  frames are skipped unless `--force`). Output `out/<tier>_<WxH>[_tag]/f_####.png`.
- `--worker w/n` takes every n-th frame of the list. Use 4 workers with `--threads 1`, or one worker with `--threads 4`
  (never more than 4 cores). Each worker builds the set and the 13 figures once (about 60-80 s with 4 workers running).
- `--tier preview | final` = the set's render tiers (`stage3.Stage3`); the fast-path settings of `fast/` are the defaults
  (set pass 4 spp, cast pass 32 spp adaptive, tight border). `--kspp`, `--set-spp` change them.
- Pipeline per frame (`HookStage.render`): set pass (cast invisible to the lens but casting shadows and reflections) ->
  cast toon pass (0 bounces, motion blur, transparent film, nearby set objects as holdouts, own key / rim suns from the work
  lamp's side) -> composite -> `post18.process` (haze, lens blur, rain, bloom, grade). Look-H dressing as the approved test:
  flood split, work lamp at 30 % of the puppet shot's energy with `pool_lamp` x 4, `moon_glint` x 0.02.

## A shot (`shots3d.py`)

```
class S07(Shot):
    ID = "S07"; RANGE = (303, 346)      # [g0, g1): common.shot_range, the approved cut (not editable here)
    REP = 334                           # the staging still
    cam(F, g, t, u)                     # camera for ANY g (float g for motion-blur keys): transcribed from v10/film/shots/s07.py
    setup(F)                            # set dressing of the shot + F.set_lamp(base, aim, energy) (the puppet shot's lamp)
    cast(F, g) -> {actor: dict(loc=(x, y, z) world soles, rot=facing deg, P=pose dict[, h=height][, raw=True])}
    props(F, g, t, u)                   # door angle, radio / phone / sparks, Kong's cutter / phone / pouch; may return post options
    baked(F, ga, gb)                    # optional, after the bake: marks that depend on the solved 3D pose (S09 gauge, S18 / S20 head)
    POST = {...}                        # the puppet shot's post options (exposure, tilt, vignette ...)
    NOTE = "..."                        # what differs from the puppet shot and why
```

- Actors: `kong`, `crew` (the young worker), `driver`, `x0` .. `x9` (extras). Who is in `cast()` is rendered; the rest is hidden.
- World = the hook's stage units (Kong 2.86 tall). All rigs sit at the origin; `loc` / `rot` go into the pose's `root`
  (`HookStage._pose`). `rot` uses the puppet film's convention: `facing(v) = degrees(atan2(v.x, -v.y))`, + = to his left.
- `P` = a pose dict of `toon3d.Actor.solve` in model metres (see `../API.md`); `poses3d.py` returns them without `root`.
  `raw=True` = the pose carries its own root and planted feet (`t3_motion.Steps`, S19's walk).
- `opened(entry, ang)` turns feet and hips toward the lens while the chest stays on its work: how the 3D figures show the face
  the puppets showed by drawing a 3/4 head on a profile body.
- `kshift(F, open_)` = how far from the set's `kong_mark` Kong stands at the door so that the tips of his cutter touch the
  door seam (solved from the pose; about 0.5 stage units).
- To animate a shot: replace the blends inside `cast()` by a performance of g (the motion library `t3_motion` works as in
  `film_b/perf.py`); `HookStage.bake` keys every half frame over the frames to render, springs (hair, pack) warm up 12 frames.

## Stage (`stageH.HookStage`)

`F.begin(shot)` (neutral set, look-H dressing, `shot.setup`) -> `F.bake(shot, g_first, g_last)` -> per frame
`post = F.stage(shot, g)` (camera keyed f-1 / f / f+1, props, suns, face decals) -> `F.render(out, shot, g, post)`.

Helpers a shot can use: `F.P(base, f, r, z)` (car frame: forward, out of the driver's door, up), `F.K`, `F.PM`, `F.DM0()`,
`F.door(angle)`, `F.door_glass(clear)`, `F.hide_roots`, `F.nudge`, `F.fill`, `F.foreground`, `F.practical`,
`F.windscreen_soft`, `F.crack_window`, `F.set_lamp`, `F.camera(loc, look, lens, roll, focus, k, kmax, clip, shake)` (the puppet
film's camera call), `F.solve_point` / `F.solve_entry` (a point of a pose without baking), `F.head` / `F.chest` (baked).

The driver inside the unlit car: the toon shader's shade tone is an emission, so a figure cannot be darkened by taking light
away. `HookStage.dim(c)` does it per object: every material of the driver's meshes ends in `surface * c + cabin ambient * (1 - c)`
with c read from the OBJECT colour (white = untouched, so the shared flat material is unchanged for everybody else). `stage()`
sets c = `DIM_KEEP` (0.27) in every shot where the driver is in the cast but is not the subject (S01, S06, S07, S12, S14 ...),
1.0 otherwise; a shot can force it with `CABIN_SHADE = True / False`. (A tinted filter box round the seat was tried first and
retired: on a transparent film it writes alpha and showed as a dark slab wherever it stuck out of the car. `props3d.build_cabin_shade`
is still built but always hidden.) In the cast pass the hero car's panes are a plain transparent filter of colour `F.glass_tint`;
the driver's door has no pane, so this only matters through the windscreen: S18 uses a clear filter and `F.cast_alpha = 0.72`
so that part of the cracks stays over him.

## Measured cost (this machine, 4 cores, Cycles CPU)

Preview tier, 540x960, process CPU seconds per frame of the 24 staging stills (2 or 3 threads per process): S01 47, S02 33, S03 37,
S04 35, S05 28, S06 45, S07 40, S08 58, S09 69, S10 50, S11 54, S12 59, S13 48, S14 40, S15 28, S16 46, S17 38, S18 34, S19 31,
S20 49, S21 43, S22 51, S23 46, S24 54; mean 44. Final tier, 720x1280, same fast-path samples, three frames measured (3 threads):
S07 64, S13 81, S23 70 CPU s = 1.5-1.7 x the preview figure of the same frame. Stage build 31 s alone, 60-80 s with 4 workers.
Estimate (not measured) for all 1,280 frames at final 720x1280: per-shot preview cost x shot length = 16.0 CPU h, x 1.6 = about
26 CPU h, about 7 h wall with 4 free cores.

## v2 fix pass (costumes + staging fixes)

- Costumes (`stageH.py`, top): `COSTUMES = True` dresses the young worker in `crew2`, the driver in `driver2` and builds the ten
  extras from the seven `costume2` kits (`EXTRA_KITS`, neighbours differ). Kong is the approved default. THE ONE-LINE SWITCH:
  `KONG_KIT = "kong_plus"` dresses him in the optional upgrade (`None` = default; not test-rendered in this stage).
  `COSTUMES = False` gives the v1 cast back. No tuning of the kits was needed in look-H night light.
- Hero cutter (`fixes3d.build_cutter`, `F.props["cutter"]`): a toon version of the set's rescue cutter at the set model's own
  place and size (about 2.2 x the cutter Kong carries: the same cheat as the puppet film, whose macros used the set model).
  `c.jaw(v)` 1 open .. 0 shut, `c.bars(n)` 3 green / 2 yellow / 1 red / 0 dark, `c.grip("R" | "L")` = the two handles.
  S08 and S09 use the puppet shots' own macro cameras again; `shots3d.hero_hold` stands Kong behind the tool and solves both
  palms onto the handles (`shots3d.reach`). The cutter he carries is hidden in these two shots.
- Phone screen (`fixes3d.build_screen`, `F.kscreen`): a lit quad on the phone in Kong's left hand with the hook's own screen
  PNGs (`kong_props(F, screen="missed")`); `poses3d.kong_phone_chest` holds the phone at chest height, screen to the lens (a cheat,
  as in the puppet shot).
- Sweat drop: any Kong expression + `"+sweat"` (S12, S13, S22).
- S18: the driver is scaled about the seat and shifted so that his head ball is `S18.HEAD_W` (0.36) of the frame width, at the
  v1 head position + `S18.HEAD_AT` (0.14 forward, 0.14 down: in v1 his hair came out through the roof and the roof edge cut
  the head); the camera keeps the puppet shot's rule (it aims at his head). `S18.HEAD` tips the slack head back 12 deg so the lens
  sees his face and not the top of his hair. Only in this shot.
- S01: Kong's head is tipped `S01.NOD` deg forward and turned `S01.PAST` deg past the lens so the hair cap shows.
- S06: the young worker stands at `S06.CREW` (car frame), behind Kong on the rear-door side. S21: wider lunge arms (`S21.ARMS`).
- Flash grade: `finish3d.apply` after the render (see Files).

Measured cost of the v2 stills (preview 540x960, CPU s per frame, 4 processes x 1 thread; S08, S09, S18 re-rendered alone with
2-4 threads): S01 43, S02 30, S03 34, S04 32, S05 30, S06 46, S07 43, S08 54, S09 52, S10 52, S11 50, S12 58, S13 51, S14 43, S15 28, S16 47, S17 35, S18 32, S19 33, S20 46, S21 40, S22 43, S23 42, S24 45; mean 42 (v1: 44). Stage build 36-38 s with 4 workers.

## Known limits of this staging pass

- The cutter Kong carries is one rigid part (no jaw bite, bars always lit); the macros S08 / S09 use the hero cutter instead,
  which is 2.2 x its size. The hand-over between the two is hidden by the cuts.
- No contact solving: hands near the door edge, the tool on the seam and the bite are placed by marks, not locked.
- Foreground figures (Kong's shoulder in S17, his back in S20, the attack behind him in S22) are in the sharp cast pass;
  the puppet film lens-blurred them as set cards.
- No smear frames. The flash frames exist as a grade only (`finish3d`), not as light on the figures.
- `check_marks.py` only tests the ground under the roots. No sweep for limbs through the car, the door or each other was run;
  only the 24 staging frames were looked at.
- The phone in Kong's hand shows the missed-call screen in S10 only; in S12-S15 it keeps its plain blue screen (set `screen=` in `kong_props`).
