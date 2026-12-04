# SCENE 03 draft -- state and how to resume

P = the dz09 scratchpad folder (the parent of ep1/). Scene 03 = film frames 3056..4865 (scene 0..1809, 75.375 s), 36 shots S062..S097.

## Files (all new, scene 02 / hook untouched)
- shots: `ep1/shots/sc03/s062.py .. s097.py` + library `ep1/shots/sc03/sc03_lib.py` (the shot files are the source of truth;
  the generators in `wk3/` are stale, do not re-run them)
- cut: `ep1/pipe/cut/sc03.json`, `sc03.cfg.json`, `mouth_sc03.json` (plan table kept as `cut/sc03_plan.json`)
- sound: `ep1/audio/sc03/mix_sc03.py` -> `mix_sc03.wav`, `mix_sc03_report.json` (lists the missing sounds)

## Commands (run in ep1/pipe)
1. draft render, resumable, 2 processes (frames already on disk are skipped), with the approved puppet look switched on:
   `DZ09_LOOK2=1 python3 run_ep.py --scene sc03 --tier draft --size 360x640 --spawn 2`
   The switch is NOT part of a frame's signature: never mix frames rendered with and without it in one folder.
   (196 frames rendered before the switch were moved to `wk3/old_look_frames/`; they are not used.)
   state: `python3 run_ep.py --scene sc03 --tier draft --size 360x640 --status`
2. sound (about 1 minute): `python3 ../audio/sc03/mix_sc03.py`
3. conform + sheet:
   `python3 finish_ep.py scene --scene sc03 --tier draft --size 720x1280 --base-size 360x640 --ass ../audio/captions_ep1.ass --out out/sc03_draft.mp4 --sheet out/sc03_draft_sheet.png`
4. stills of single shots: `DZ09_LOOK2=1 python3 run_ep.py --scene sc03 --tier draft --size 360x640 --shots S084,S089 --at 0.3,0.8 --tag look`
   -> `out/draft_360x640/sc03/stills_look/`

## State (3 Dec, end of the draft pass)
- staging of all 36 shots done and checked on stills (5 review rounds)
- full draft render DONE with DZ09_LOOK2=1: 1809 / 1809 frames, 16617 CPU s logged (9.2 CPU s per frame, 360x640, draft tier)
- sound mix DONE: `ep1/audio/sc03/mix_sc03.wav` (missing sounds are listed in `mix_sc03_report.json`)
- conform DONE: `out/sc03_draft.mp4` (720x1280, 24 fps, 1809 frames, 75.375 s), `out/sc03_draft_sheet.png` (3 shots per row),
  `out/sc03_draft_sheet_rows.png` (the same pictures, one row per shot)
- a change to `sc03_lib.py` re-renders every shot, a change to one shot file only that shot
- NOT started, on purpose: the final 720x1280 render

## v2 (4 Dec, the director's review) -- IN PROGRESS
- all fixes are in the shot files / sc03_lib.py (lift of the night look, cab skin tint, reframes, S089 glove card, S097 dash
  helmet hidden) and in `ep1/audio/sc03/mix_sc03.py` + `sfx_synth3.py` (synthesised siren, door, engine, tyres, wipers, brakes, clicks)
- whole-scene re-render into a NEW folder: `ep1/pipe/out_sc03v2/draft_360x640/sc03/` (the v1 frames in `out/` are untouched)
- resume (each as its own tracked process, at most 2):
  `cd ep1/pipe && DZ09_LOOK2=1 DZ09_EP1_OUT=$P/ep1/pipe/out_sc03v2 python3 run_ep.py --scene sc03 --tier draft --size 360x640 --loc X1s`
  `cd ep1/pipe && DZ09_LOOK2=1 DZ09_EP1_OUT=$P/ep1/pipe/out_sc03v2 python3 run_ep.py --scene sc03 --tier draft --size 360x640 --loc CAB [--worker 0/2 | 1/2]`
  conform: `DZ09_EP1_OUT=$P/ep1/pipe/out_sc03v2 python3 finish_ep.py scene --scene sc03 --tier draft --size 720x1280 --base-size 360x640 --ass ../audio/captions_ep1.ass --out $P/ep1/pipe/out/sc03_draft_v2.mp4`
  sheet: `python3 $P/wk4/rows_sheet.py $P/ep1/pipe/cut/sc03.json $P/ep1/pipe/out/sc03_draft_v2.mp4 $P/ep1/pipe/out/sc03_draft_v2_sheet.png`
