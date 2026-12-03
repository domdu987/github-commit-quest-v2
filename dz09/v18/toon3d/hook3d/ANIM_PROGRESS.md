# DEAD ZONE 09 hook, 3D version: animation progress log

Running log of the animation pass (animator worker). Another worker can continue from this file alone.
All paths are relative to this folder (`v18/toon3d/hook3d`). Film frame g = file `f_%04d.png` with number g+1.

## State (updated 2026-12-03 13:46 UTC)

- All 24 shots have a full-range performance in `anim3d.py` (S11 is the phone POV, it has no cast; its phone hand moves).
- The DRAFT RENDER of the whole hook is running: 4 workers, 360x640, cast 8 spp, set 2 spp, preview tier, in cut order from g0.
  Started 13:38 UTC. Measured 12 CPU s/frame (S01), about 15 frames per minute with 4 workers, so about 85 min for 1,280 frames.
- Order of delivery asked by the director: (1) early clip of S01-S06 as soon as g0-302 exist, (2) the full draft.
- Not done yet: early clip, full conform, sheets, per-shot comparison with the puppet film, final gate table (see "Left to do").

## Files of this pass (all new; nothing existing was edited)

| file | what |
|---|---|
| `anim3d.py` | the performance layer. Importing it replaces `cast` / `props` of the shot classes in `shots3d.py` (monkeypatch in `install()`); `shots3d.py` itself is untouched, so `run_hook3d.py` still gives the staging frames. |
| `run_anim3d.py` | renderer of the animated hook (resumable, `--worker w/n`, `--shots`, `--at`, `--pick`, `--force`, `--out`, `--size`, `--kspp`, `--set-spp`, `--tier`) |
| `gates3d.py` | quality gates on the baked bone transforms (no rendering): `gates/gates_<shot>.json` + a `GATE ...` line per shot |
| `conform3d.py` | `part1` / `full` / `strips`: mp4 conform (v4 audio stream copied, v4 captions without title) and contact sheets |
| `probe_anim.py` | scratch probe (not needed) |

Shared modules (`toon3d.py`, `t3_motion.py`, `cast3d.py`, `costume2.py`): NOT edited. `fixes3d.py`, `shots3d.py`, `stageH.py`: NOT edited.

## Exact commands

```
cd <this folder>
# draft render (resumable: a frame that exists is skipped; start the same 4 commands again after a crash)
for w in 0 1 2 3; do nohup python3 run_anim3d.py --worker $w/4 > logs/draft_w$w.log 2>&1 & done
#   frames -> out/draft_v1_360x640/f_####.png, cost log -> out/draft_v1_360x640/log_<w>.jsonl
# single frames of one shot into a scratch folder
python3 run_anim3d.py --shots S21 --at 1049,1056,1070 --out out/_t21c --force --no-extras
# gates (no render), all shots or some
python3 gates3d.py --shots S01,S06 [--no-extras]
# early clip S01-S06 and its sheet (needs f_0001..f_0303)
python3 conform3d.py part1          # -> hook3d_draft_v1_part1.mp4, draft_v1_part1_sheet.png
# full clip and sheets (needs all 1,280; --hold fills missing frames with held frames and lists them)
python3 conform3d.py full [--hold]  # -> hook3d_draft_v1.mp4, draft_v1_sheet.png (+ _a / _b larger halves)
# review strips, 8 frames per shot above the same frames of the approved puppet film
python3 conform3d.py strips         # -> rev/strip_<shot>.jpg
# final render later (same code, only the settings change)
python3 run_anim3d.py --tier final --size 720x1280 --kspp 32 --set-spp 4 --out out/final_720x1280 --worker 0/4
```

## Per shot (what the performance is)

| shot | g | state | what happens |
|---|---|---|---|
| S01 | 0-81 | animated | radio handset in the foreground (LED, sway, kick on the shout); behind it Kong works the cutter at the car with his back to the lens (work rhythm), starts on "hey", comes round head first to the lens, alarmed, then stares as the radio dies; driver breathes in his seat. His face is NOT visible before g62 (staging: he faces the car); the puppet shows it from g0 |
| S02, S03, S05 | 81-181, 223-266 | animated | wide: Kong and the worker at the door, onlookers shift weight, look, point, one films; driver slack |
| S04 | 181-223 | animated | insert of the same beat (shared performance) |
| S06 | 266-303 | animated | Kong brings the cutter up, left hand finds the tool, the worker makes room |
| S07 | 303-346 | animated | both braced on the cutter, breathing with effort |
| S08 | 346-389 | animated | close on the jaws: they open, bite, sparks, the tool kicks |
| S09 | 389-421 | animated | gauge insert, gloves on the tool, the kick settles |
| S10 | 421-457 | animated | phone buzz in the pouch, Kong's hand goes for it |
| S11 | 457-532 | animated (prop only) | POV phone: the hand breathes, tilts on her name |
| S12-S15 | 532-728 | animated | the call: phone to ear, listening, turning away, shoulders drop; faces carry it |
| S16 | 728-802 | animated | the door rattles and opens, the worker stumbles back on real steps, hands leave the door edge |
| S17 | 802-831 | animated | call / wave to the others (exaggerated) |
| S18 | 831-903 | animated | driver slack behind the cracked glass, breath, small twitch; staging was brightened (key gain, crack window) |
| S19 | 903-967 | animated | library walk to the car, a look over the shoulder |
| S20 | 967-1043 | animated | the head lifts in three stages with an overshoot, the eyes open |
| S21 | 1043-1087 | animated | lunge out of the door, bite on the flash, the worker goes back on steps. Re-staged 13:45: his arms no longer cover the faces |
| S22 | 1087-1114 | animated | Kong puts the phone away, hears it, snaps round; the pair struggles behind |
| S23 | 1114-1147 | animated | the scare: the driver's head comes up at the lens |
| S24 | 1147-1280 | animated | crane up: the pair staggers on steps, the worker weakens, Kong backs off, onlookers react |

## Gate numbers so far (no extras unless noted; re-run needed after the last edits)

S01 drift 0 mm, floor 0, face 1.0; S02 / S04 (with extras) drift 0, floor 0, pop 6-7 mm; S06 drift 0; S07 left hand on the tool 2.2 mm;
S08 gloves 2.3 / 2.5 mm; S09 gloves 2.5 / 0.0 mm; S10 pop 36 mm; S12-S15 phone-to-head spread 0.0 mm, faces 1.0;
S16 hands on the door edge 2.3 / 2.4 mm, pop 125 mm (arm fling on release, 4 spikes); S19 drift 2.98 mm, floor 1.0 mm;
S21 drift 3.81 mm, cast overlap 150 mm (driver arms round the worker, capsule test), pop 1359 mm at g1044 = the seat-to-lunge
jump on the flash frame (intended, as in the staging and the puppet film); S22 cast 109 mm; S23 cast 123 mm; S24 cast 125 mm, 7 spikes
(step accelerations). All "limb through the set" counts 0. Longest frozen character 0.50 s (driver, between breaths).
NOT gated yet: S03, S05, S17, S18, S20 after the last timing fix.

## Known problems / weak points

- S08: the cutter jaws are still the slim hook shape of `fixes3d.py`; only their motion was widened. Reads weaker than the puppet's.
- S21: the driver is behind the worker's shoulder, smaller than in the puppet frame where he fills the centre.
- The pair's orientation in S21 is cheated to the lens and differs from S22-S24 across the cut.
- Capsule overlap 110-150 mm driver x worker in S21-S24 is the hug; checked by eye in S21 test frames only.
- Nobody has watched playback. Motion was judged from gate numbers and still frames only.

## Left to do

1. When `out/draft_v1_360x640/f_0001..f_0303.png` exist: `python3 conform3d.py part1`, look at the sheet, report to the coordinator.
2. Restart the 4 workers once (they loaded `anim3d.py` before the S21 arm fix of 13:45; they must reload it before g1043).
3. When all 1,280 frames exist: `python3 conform3d.py full`, `python3 conform3d.py strips`, compare each strip with the puppet row.
4. `python3 gates3d.py` on all shots (with extras) for the final table.
