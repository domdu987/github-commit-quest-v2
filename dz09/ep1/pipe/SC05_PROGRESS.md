# Scene 05 (S121-S133) look2 puppet draft: progress

Builder: the sc05/sc06 sub-agent.  P = the scratchpad `dz09` folder.

## State

- [x] Cut table rebuilt from the recorded timing: `cut/sc05.cfg.json` + `python3 cut_timed.py --scene 05` -> `cut/sc05.json`
  (film_f0 6149, 629 frames = 26.21 s, 19 captions; the plan table is kept as `cut/sc05_plan.json`).
  First caption แล้วโทรศัพท์ก็สั่น at +0.500 s. `python3 mouth.py --scene sc05` -> `cut/mouth_sc05.json`.
- [x] Shots `ep1/shots/sc05/` (library `sc05_lib.py`, loads sc04_lib read only).
- [x] Test stills (`wk4/vtest.py`, jobs in `wk6/sc05/`).
- [x] Sound `ep1/audio/sc05/mix_sc05.py`.
- [x] Draft render into `ep1/pipe/out_sc05` (2 workers, 629/629 frames, 6259 CPU s: 12.3 CPU s per 3D frame at 360x640,
  0.07 s per C1 frame), seam check, conform, sheet (2026-12-04 13:10 UTC):
  `ep1/pipe/out/sc05_draft.mp4` (720x1280, 24 fps, 629 frames = 26.21 s, captions + mix) and `out/sc05_draft_sheet.png`.
  Loudness (ffmpeg ebur128 on the mp4): -14.0 LUFS integrated, true peak -2.3 dBFS, LRA 3.0 LU.  First caption
  แล้วโทรศัพท์ก็สั่น shows between 0.45 s and 0.60 s (checked on frames).
  Seams: `python3 wk6/seam_ep.py sc05 out/sc05_draft.mp4` (keeper/seam_check.diffs, seams f % 6 == 0 against inner steps of
  the same parity): only S127 flagged (x1.38), and its flag comes from action landing on seams 330 / 342 / 348; its still
  seams 318 / 324 / 336 step 0.20 / 0.20 / 0.33 like the inner steps (0.20-0.33): no process difference.

## Decisions (main, 2026-12-04)

- S161 end card: "plain" (the user's lock: no title text anywhere). The END_CARD switch stays, on "plain".
- Guard: the specs9 guard as written, behind bars only.  Tos: a glass cut under his right hand, never shown.
- S153: render the 7 look2 S048 frames myself into out_sc06 (run_ep.py --scene sc02 --shots S048 --frames ...).
- LOOK: look2 exactly as production renders it today (DZ09_LOOK2=1, DOF and LEVELS as approved, no extra keys,
  no lens changes). The depth recipe is NOT adopted: `sc05_lib.DEPTH_RECIPE = False` (the switch stays, off).
- Render count before each launch (machine total <= 4):
  `pgrep -fc '[r]un_ep.py|[r]un_hook_v5.py|[v]test.py|[d]epth_wrap.py|[n]ight_wrap.py|wk5/depth_test_night'`

## Blocking (world D, UND, ground z -30)

The four moved from the stair foot into the dark to the EAST face of pier 200 (its lamps are dead).  Kong KM (4.6, 199.2)
with his back to the pier, facing Praew; Praew PM (6.3, 197.6), James JM (7.8, 196.0), Tos TM (10.6, 194.6) apart.
The way out is +s (north): the wides and the travel shots look west, so +s is screen-right (S122, S129, S133).
Why not the plan's west face: with Praew and James north-west of Kong (camdefs und_s122), Kong's stride north in S129
walks into them and the S125 over-the-shoulder cannot hold Praew, James and Tos together.

## Resume commands

```
cd $P/wk4 && DZ09_LOOK2=1 python3 vtest.py --scene sc05 --jobs $P/wk6/sc05/jobs_a.json --out $P/wk6/sc05/vt_a --loc UND
cd $P/ep1/pipe && DZ09_LOOK2=1 DZ09_EP1_OUT=$P/ep1/pipe/out_sc05 python3 run_ep.py --scene sc05 --tier draft --size 360x640 --worker 0/2   (and 1/2)
cd $P/ep1/pipe && DZ09_EP1_OUT=$P/ep1/pipe/out_sc05 python3 run_ep.py --scene sc05 --tier draft --size 360x640 --status
```
