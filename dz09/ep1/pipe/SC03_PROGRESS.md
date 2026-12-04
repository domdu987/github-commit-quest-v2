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

## v2 (4 Dec, the director's review) -- DONE
- all fixes are in the shot files / sc03_lib.py (lift of the night look, cab skin tint, reframes, S089 glove card, S097 dash
  helmet hidden) and in `ep1/audio/sc03/mix_sc03.py` + `sfx_synth3.py` (synthesised siren, door, engine, tyres, wipers, brakes, clicks)
- whole-scene re-render into a NEW folder: `ep1/pipe/out_sc03v2/draft_360x640/sc03/` (the v1 frames in `out/` are untouched)
- resume (each as its own tracked process, at most 2):
  `cd ep1/pipe && DZ09_LOOK2=1 DZ09_EP1_OUT=$P/ep1/pipe/out_sc03v2 python3 run_ep.py --scene sc03 --tier draft --size 360x640 --loc X1s`
  `cd ep1/pipe && DZ09_LOOK2=1 DZ09_EP1_OUT=$P/ep1/pipe/out_sc03v2 python3 run_ep.py --scene sc03 --tier draft --size 360x640 --loc CAB [--worker 0/2 | 1/2]`
  conform: `DZ09_EP1_OUT=$P/ep1/pipe/out_sc03v2 python3 finish_ep.py scene --scene sc03 --tier draft --size 720x1280 --base-size 360x640 --ass ../audio/captions_ep1.ass --out $P/ep1/pipe/out/sc03_draft_v2.mp4`
  sheet: `python3 $P/wk4/rows_sheet.py $P/ep1/pipe/cut/sc03.json $P/ep1/pipe/out/sc03_draft_v2.mp4 $P/ep1/pipe/out/sc03_draft_v2_sheet.png`

### v2 result (4 Dec 06:47)
- render DONE: 1809 / 1809 frames in `ep1/pipe/out_sc03v2/draft_360x640/sc03/`, 16402 CPU s logged (9.1 CPU s per frame)
- conform DONE: `out/sc03_draft_v2.mp4` (720x1280, 24 fps, 1809 frames, 75.375 s, -14.1 LUFS, TP -1.7 dBTP),
  sheet `out/sc03_draft_v2_sheet.png` (one row per shot, 4 frames)
- measured on the conform (wk4/luma_cmp.py, wk4/face_tint.py): night shots mean luma v1 -> v2: S067 30->43, S072 31->39,
  S073 37->60, S074 34->45, S086 46->62, S091 31->47, S093 29->38; cab faces blue cast (B-R of the brightest pixels)
  S083 +75->+3, S090 +61->+2, S092 +71->+3, S095 +61->+3
- sound: mix_sc03.wav v2 (synthesised siren, door, engine, tyres, wipers, brakes, clicks): narration 23.5 dB over the
  rest overall, worst 1 s window 14.0 dB, mix -13.6 LUFS before the conform gain

## v3 (4 Dec, independent review of sc03_draft_v2) -- DONE
Source: `out/review_sc03v2/review_result.json` (verify.confirmed = must-fix).  Rules: shot files, `ep1/audio/sc03/mix_sc03.py`
and the caption-window test in `finish_ep.py` only; NOT sc03_lib.py (in DEPS of every sc03 + sc04 shot); caption centre
y 900/1280 is locked (reframe / re-pose instead).  Re-render into `out_sc03v2/` (the signature purges only changed shots).
Must fix, picture: S064 haul pose (both hands low on a navy sleeve card, heave, gaze down) | S065 tighter 1.3x (LENS 30->39),
re-centred | S072 dismay mouth (talk 'o'), wave hand clear of the helmet | S073 look target 0.2 m lower | S076 Praew's run
clock x0.8 to hold beside Tos | S078 arms off the mouth + reframe so the mouth clears the caption band | S080 hide the
hidden hatchback's lights (amber pool) + the magenta patch source | S086 restage rows into the lanes the camera sees, hide
3 foreground cars, figures off the caption band | S088 S094 arm pose, expr 'shouting' + lean 13 held | S093 man and girl
apart (JX -15.3, hits 1.7-1.8 m apart, inner arms straight up) | S095 gesture from the line (speaker kong), eased | S097
gate + green running-man sign back in frame.
Minor if cheap: S062 3/4-back for ~4 f in the turn | S074 head cut at start | S079 view pop f39 | S084 finger blob |
S090 + S094 caption on the chin | S096 point arm jump | S094 jab toggles every 4 f.
Conform: finish_ep.py ext_lines `a - 0.5/FPS <= t0 < b - 0.5/FPS`, start = ts(max(t0, a) - a + offset) (S062 'ไม่ไกลกัน');
check sc02 keeps exactly its lines; do not re-make the approved sc02 v1 clip.
Sound (mix_sc03.py): slower duck release / shallower duck; hits < 150 ms on a bus that skips fxduck + guarantee, slams and
thuds with low-end body; S070 clanks at +0.333/+0.875/+1.417; S074 push-off a_+0.417, landing thud a_+0.667; S077 slam kept
in place but not masking 'ประตูปิดทัน'; footsteps at the gait9 cadence; wipers one continuous track S081-S097 on scene time;
carve the siren under 'หยุดวิ่ง' (0.5-4 kHz).
Deliver: out/sc03_draft_v3.mp4 + sc03_draft_v3_sheet.png, before/after stills of the must-fix shots, LUFS + true peak,
one line per item, what was not checked.

### v3 work state (4 Dec)
- code DONE in 18 shot files (S064 S065 S072 S073 S074 S076 | S078 S079 S080 S084 S086 S088 S090 S093 S094 S095 S096 S097),
  `ep1/audio/sc03/mix_sc03.py` (v3 mix written: ep1/audio/sc03/mix_sc03.wav + stems incl. hits.wav) and 2 lines of
  `finish_ep.py` ext_lines (sc02 55 -> 55 lines, sc03 59 -> 60 with 'ไม่ไกลกัน', sc04 41 -> 41).  v2 copies: wk5/sc03_v2/.
- S080 cause found by ray tracing (not lamps, not light cones: a no-lights render kept both): the amber disc and the
  magenta band are the wet road's mirror image of billboard `unipole_panel_0` (magenta face, amber sun), visible where the
  hidden hatchback used to stand.  Fix: hide the panel in S080 and S086 (it is above both frames).
- S086: `hide_render` on the instanced ROWS cars did not take them out of the render; the jam cars are now moved 400 m
  down for the shot (F.nudge, restored by begin()), plus the lane-2 box truck `truck_b`; 11 freeze marks re-staggered,
  feet at y 306-389 of 640 (caption band starts at 410).
- re-render (2 tracked processes): `run_ep.py --scene sc03 --tier draft --size 360x640 --loc X1s` and `--loc CAB
  --worker 0/2 | 1/2`, DZ09_LOOK2=1 DZ09_EP1_OUT=$P/ep1/pipe/out_sc03v2 (only the changed shots are stale).
- then: `wk4/finish_sc.sh sc03 $P/ep1/pipe/out_sc03v2 $P/ep1/pipe/out/sc03_draft_v3.mp4 $P/ep1/pipe/out/sc03_draft_v3_sheet.png`
  and `python3 wk5/ba.py $P/ep1/pipe/out/sc03_v3_before_after` (v2 | v3 pairs of the must-fix frames).

### v3 result (4 Dec 11:00)
- render DONE: 955 changed frames re-rendered into out_sc03v2 (about 10 070 s, 10.5 s per frame); 1809 / 1809 frames.
- conform DONE: `out/sc03_draft_v3.mp4` (720x1280, 24 fps, 1809 f, 75.375 s, -14.0 LUFS, true peak -1.7 dBTP encoded),
  sheet `out/sc03_draft_v3_sheet.png`, before/after `out/sc03_v3_before_after_1.png` + `_2.png` (v2 | v3, same frame).
- sound (mix report + wk5/snd_cmp.py): bed rise in word gaps median 2.9 -> 0.2 dB, p95 7.3 -> 2.1 dB; 'หยุดวิ่ง'
  0.5-4 kHz margin 7.5 -> 15.8 dB; 'ประตูปิดทัน' 22.9 -> 22.3 dB (broadband 22.0 -> 16.4: the slam's new 55 Hz body);
  guarantee window min 14.0 dB (v2 14.0), with the hits bus 6.6 dB (short hits at 33.9 s and 65.7 s).
- per item: S064 partly (haul + sleeve card + heave + gaze down, no lean: the front-view lean tilts her sideways) |
  S065 S072 S073 S076 S078 S080 S086 S088 S093 S095 S097 fixed | S062 not done (no 3/4-back drawing in the cast) |
  S074 S084 S090 S094 S096 + S094 jab fixed | S079 partly (the view swap now happens under a blink) | conform fixed.
- S090 / S094 re-rendered once more (look target 0.08 m lower again): the chin now clears the caption.
- NOT checked: nobody watched v3 play or listened to it; S086 heads stay small (about 2-2.5 % of frame height: same camera).
