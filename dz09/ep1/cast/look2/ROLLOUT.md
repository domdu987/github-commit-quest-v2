# Look v3 roll-out (hook, then scene 02)

`P` = `/tmp/claude-0/-home-user-github-commit-quest-v2/94b8b382-ecfe-5ec4-8832-97f03dd08322/scratchpad/dz09`

The look is still a switch: `DZ09_LOOK2=1` turns it on, unset = the film exactly as before.
The approved v4 frames in `P/v10/film/out/` and the scene 02 frames in `P/ep1/pipe/out/` are never written by anything below.

## State (started 2026-12-03 17:44 UTC)

- Hook re-render is running: 2 detached workers, final tier, 720x1280, look ON.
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
