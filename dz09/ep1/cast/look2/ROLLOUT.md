# Look v3 roll-out (hook, then scene 02)

`P` = `/tmp/claude-0/-home-user-github-commit-quest-v2/94b8b382-ecfe-5ec4-8832-97f03dd08322/scratchpad/dz09`

The look is still a switch: `DZ09_LOOK2=1` turns it on, unset = the film exactly as before.
The approved v4 frames in `P/v10/film/out/` and the scene 02 frames in `P/ep1/pipe/out/` are never written by anything below.

## State (started 2026-12-03 17:44 UTC)

- Hook re-render: 2 detached workers, final tier, 720x1280, look ON. Finished 2026-12-04 09:34 UTC; S11 frames
  re-rendered 10:10 (see "Order dependence" below); v5 conformed 10:18 and verified against v4.
- Frames go to `P/v10/film/out_look2/final_720x1280/<shot>/f_####.png` (1280 frames in total).
- Worker logs: `P/ep1/cast/look2/rollout_logs/hook_w0of2.log`, `hook_w1of2.log`.
- Each worker restarts its renderer if it dies and skips frames that exist, so the render is resumable.

## Hook: resume after a restart

```
cd P/ep1/cast/look2
./rollout_hook.sh 2
```

Progress (prints how many of the 1280 frames are still missing):

```
cd P/ep1/cast/look2
python3 finish_hook_v5.py missing --tier final --size 720x1280
```

## Hook: raise to 4 processes (only when the scene 03 worker has released its two cores)

```
cd P/ep1/cast/look2
./rollout_hook.sh stop
./rollout_hook.sh 4
```

A frame that was half-rendered when the workers were stopped is simply rendered again.

## Hook: conform to `DZ09_EP1_hook_916_v5.mp4`

Same finisher and same state as v4: straight cuts (no zoom at cuts), no logo, no title, Ohm captions, and the v4 audio
(`mix_ohm_v3_norm.m4a`; its stream is byte-identical to the audio inside `DZ09_EP1_hook_916_v4.mp4`).
Run only when `missing` prints `0 missing`.

```
cd P/ep1/cast/look2
python3 finish_hook_v5.py all --tier final --size 720x1280 --name comp_v5 --out DZ09_EP1_hook_916_v5.mp4 --sheet hook_v5_sheet.png
```

Result: `P/v10/film/DZ09_EP1_hook_916_v5.mp4` and `P/v10/film/hook_v5_sheet.png`.
Always pass `--sheet`; without it the finisher overwrites `draft_sheet.png`.

Phone copy (the one to send), from `P/v10/film`:

```
ffmpeg -i DZ09_EP1_hook_916_v5.mp4 -map 0:v:0 -map 0:a:0 -c:v libx264 -crf 25 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart DZ09_EP1_hook_916_v5_send.mp4
```

## Scene 02: render and conform (not started, not tested)

```
cd P/ep1/pipe
export DZ09_LOOK2=1
export DZ09_EP1_OUT=P/ep1/pipe/out_look2
setsid nohup python3 run_ep.py --scene sc02 --tier final --size 720x1280 --spawn 2 > P/ep1/cast/look2/rollout_logs/sc02_spawn.log 2>&1 < /dev/null &
python3 run_ep.py --scene sc02 --tier final --size 720x1280 --status
python3 finish_ep.py scene --scene sc02 --tier final --size 720x1280 --out P/ep1/pipe/out_look2/DZ09_EP1_sc02_916_v2.mp4
```

- Resume after a restart: the same `run_ep.py ... --spawn 2` line (use `--spawn 4` for 4 processes).
- Both variables must be set for every one of these commands, or the old output tree is used.
- Start it only after the hook render has finished, or the machine runs more than 4 render processes.

## Measured cost and expected finish

| Frame (final tier, 720x1280, 1 thread) | CPU s, look on | CPU s, look off |
|---|---|---|
| S06 g292 | 61.4 | 60.1 |
| S10 g452 | 68.3 | 61.3 |
| S21 g1058 | 57.2 | 51.1 |
| S22 g1108 | 70.4 | 59.4 |
| scene 02 S031 f297 | 75.6 | 69.3 |
| S01 g0 / g6 (first roll-out frames) | 66.6 / 66.1 | not measured |

- The look-off column was measured earlier in the day under a different machine load.
- The old film's own log gives a mean of 57.7 CPU s per frame over the 647 hook frames it recorded.
- Draft tier 360x640 (S19, 23 frames): 8.8 CPU s per frame with the look on, 7.4 with it off.
- Hook estimate: 1280 frames x about 66 CPU s = about 23.5 CPU hours. With 2 processes that is about 12 hours, so
  roughly 05:00 to 06:30 UTC on 2026-12-04 if both cores stay free; about half that from the moment 4 processes run.
- Scene 02 estimate: 1776 frames x about 75 CPU s = about 37 CPU hours: about 18 hours on 2 processes, about 9.5 on 4.

## Not verified

- The conform commands have not been run on look-v3 frames (only `missing` was run).
- The scene 02 commands have not been run with `DZ09_EP1_OUT` set.
- `out/backup_pre_repair` shows the approved hook had a repair pass. Whether every repair lives in the shot code
  (and so survives a re-render) was not checked; compare v5 with v4 shot by shot before sending.
- Checked 2026-12-04: the hook conform ran (v5 verified against v4). `backup_pre_repair` holds the ORIGINAL renders: the
  "repair" was a reviewer's unapproved re-render of S09/S11/S17/S20/S21 (11-26), reverted on 11-28 (those shot files are
  byte-identical to `v10/film/tmp/rev/shots_before/`). v4 shows the original renders, so nothing of it is lost.
  Scene 02: only `--status` was run with both variables set.

## Order dependence between shots (found in the hook v5 render, 2026-12-04)

- Symptom: S11 of v5 alternated every 6 frames. 34 frames (g463-467, 475-479, 486-491, 498-503, 510-515, 522-527) came
  from a worker that started directly in S11 after a container restart; the other S11 frames came from processes that
  had rendered S10 first, as every v4 frame did. Measured per shot as the mean frame-to-frame difference at 6-frame
  worker-block seams against inside blocks: S11 1.64x in v5, 1.05x in v4; every other shot matched v4.
- What leaks (most likely): the set's single work lamp. `F.lamp()` rebuilds it (S10's `late()`: 9000 W aimed at Kong),
  and `Stage.begin()` in `v10/film/stage.py` never puts it back, so a shot that places no lamp of its own (S11) is lit by
  whatever lamp the previous shot of the same process left: S10's in v4, the set's default lamp in a fresh process.
  S11 has no puppets, so the difference is in the set lighting (green box, gloves, wet road), not in the puppet look.
  Same class of state: `shade9.OVERRIDE` (`shade9.set_light()`) is module-level and only `clear_lights()` empties it,
  `begin()` does not; no shot calls `set_light()` today, so it does not bite yet.
- Episode pipeline: `stage_ep`'s `begin()` wrapper resets only pitch and walk lock, then calls the hook's `begin()`, so
  the lamp carries over there too. 9 of the 39 scene 02 modules call `F.lamp()`; the others inherit the previous shot's
  lamp in that process, which depends on the worker split, the class order and any resume. A scene 02 v2 render can
  therefore differ from v1 in shots without their own lamp, and show 6-frame seams inside them.
- Fix used for v5 (no code change): re-render the odd frames in ONE process that first renders a frame of the shot
  that preceded them in the approved render, then conform as usual:
  `python3 run_hook_v5.py --frames 456,463:468,475:480,486:492,498:504,510:516,522:528 --force --tier final --size 720x1280 --threads 1`
  (g456 is S10, re-rendered only to set the state).
  Result: every S11 seam is now within 0.05 of v4's (S11 ratio 1.07x, v4 1.05x, before the fix 1.64x). The S10 frame
  rendered in the fresh process came out identical to the original (max 1 level), so S10, which places its own lamp,
  does not depend on what came before it; S11, which places none, did. That rules out render noise and fits the lamp
  explanation (not proven line by line: nothing was instrumented).
- For later finals: run the seam check on every new render before conforming (hook: `P/../keeper/seam_check.py hook
  <approved.mp4> <new.mp4>`; for an episode scene the seams sit at scene-local frames that are multiples of `--block`).
  The real fix is in code and is the owner's call: `begin()` should put the work lamp back to the set's default and call
  `shade9.clear_lights()`. Renders made after such a change will differ from the approved ones in every shot that
  inherited a lamp (e.g. hook S11).
- Scene 02 conform: v1 was made with `--ass ../audio/captions_ep1.ass` (ep1/pipe/README.md); the command above leaves it out.
