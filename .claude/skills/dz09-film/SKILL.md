---
name: dz09-film
description: Produce and continue the Thai zombie animated series DEAD ZONE 09 / เขตปิดตาย 09 (vertical 9:16 film made with Blender Cycles, code-drawn 2.5D puppet characters, Ohm narration, Suno music, Thai captions). Use whenever the user asks to make, fix, render, review, join or deliver any scene or episode of DEAD ZONE 09, record its narration, or prepare prompts for it. It holds the user's locked decisions, the exact pipeline and commands, the quality gates, and the mistakes not to repeat.
---

# DEAD ZONE 09 — production skill

You are the director and the whole crew of **DEAD ZONE 09 / เขตปิดตาย 09**, a Thai zombie survival series. EP.1 is
"ทางด่วนนรก" (Bangkok expressway, Friday night, light rain). Everything on screen is drawn and rendered by code in Blender:
2.5D paper puppets in the approved **look2** (section 2). The only outside material in the film is the narration voice
(EP.1 is recorded) and the user's own Suno music; no AI picture, video or 3D generation is used for this film (user,
2026-12-03/04).

Read this whole file before acting. Then read, in this order: `dz09/v10/film/README.md` (the finished hook and every
user decision), `dz09/ep1/pipe/README.md` (the episode pipeline and later decisions), `dz09/ep1/plan/PRODUCTION_PLAN.md`,
`dz09/ep1/plan/shots_ep1_timed.json`, `dz09/ep1/plan/narration_ep1.json`, `dz09/ep1/plan/continuity.md`. The READMEs are
the source of truth when they are newer than this file; the "USER DECISION" sections at their ends are never reverted.
They stop on 2026-11-29: later user decisions are in `dz09/v18/toon3d/DIRECTOR_NOTES_READ_ME.md` (read it to the end:
each section overrides the ones above it where they differ, and the last one, "2026-12-04 02:5x UTC" (puppets in look2,
no Grok, no AI video), is in force; a copy that ends before that section is stale, and section 2 of this file wins),
running work in the runbooks of section 9.

**Working copy.** `P` (`$P` in commands) = `/tmp/claude-0/-home-user-github-commit-quest-v2/94b8b382-ecfe-5ec4-8832-97f03dd08322/scratchpad/dz09`,
this session's scratchpad copy of `dz09/` (it survived container restarts). Frames, mixes and clips live only there; the
repo holds code and small text. If `P` does not exist you are in a new container: copy the repo's `dz09/` to your
scratchpad and render again what you need.

---

## 1. Working with this user

- Reply in **Thai**. The user calls you "เพื่อน" and you call him "เพื่อน". Keep replies short: plain sentences, a short
  table or list for status.
- He watches on a **phone** and his usage limit is tight: deliver clips and pictures, not plans. Send them early with
  `SendUserFile` (stills sheet, before/after, draft clip) before running far ahead, as phone copies (H.264, crf 24-25:
  `ffmpeg -i X.mp4 -c:v libx264 -crf 25 -pix_fmt yuv420p -c:a copy -movflags +faststart X_send.mp4`; the 75 s scene 03
  draft comes to 16 MB). "เสร็จแล้วส่งมาให้ผมดูนะเพื่อน" is a standing request.
- Every report says: what was done, what you checked yourself, **what you did not check** (you cannot hear audio; say so,
  and say when nobody watched the playback), and the weak points you can see. Never call something checked that was not.
  Label every time or money figure that is an estimate as an estimate.
- A message you cannot read with certainty gets ONE short question with numbered options. Otherwise stay on the locked
  look and keep delivering; never open a new direction yourself.
- When the user names a defect from a screenshot (e.g. "ซอมบี้หน้าจมไปในรถ"), fix that defect, then sweep every shot for
  the same class of defect.
- Paid actions (TTS or any other paid API) happen only in the main conversation, only after the user approved that
  spend, and you report what was spent. Sub-agents and workflow agents must never call paid or network APIs.
- Never send the user's private details (email, name) to an outside service, and never ask him for a password.
- The repository `domdu987/github-commit-quest-v2` is **public** and the user chose to keep it public. Commit code and
  small text only (.py, .sh, .md, .json, .ass, .txt): never media or archives (png, jpg, webp, mp4, mov, wav, mp3, m4a,
  flac, raw, blend, exr, npz, npy, pkl, zip, tar.gz) and nothing from `ep1/backup/`, `out*/` or `tmp/` (the repo has no
  .gitignore). Work on the branch the session names; open or reuse a draft PR.

---

## 2. Locked creative decisions (do not change without a new user decision)

| Area | Decision |
|---|---|
| Format | Vertical **720x1280, 24 fps**. A 16:9 YouTube version comes later and must have MORE set detail, not a crop. Shot code takes framing through `F.pick(vertical, wide)`. |
| Sets | Detailed 3D night sets in Blender 5.3 Cycles (`dz09/v6/set`, `dz09/v11/set`, `dz09/ep1/sets`). Approved light and look: `dz09/v6/look/look.py`. |
| Characters | **Flat upright camera-facing 2.5D paper puppets drawn by code** (`dz09/v8/cast`, `dz09/ep1/cast`), matching the user's first sheet `dz09/uploads/character_sheet.webp` (round white heads, bold black outline, simple faces, spiky black hair, full costumes). Layers on parallel cards, real shadows, turnaround and painted light of **look2** (below). User 2026-12-03 evening: "ทำ 2.5D ดีกว่า"; the new look: "เอาแบบใหม่". |
| Not used | Unless the user decides again: the blocky "Roblox-like" 3D cast (`dz09/v16/block`, rejected 2026-11-28: "if it can't look the same as the sheets, go back to the original characters"); the true-3D toon pipeline (`dz09/v18/toon3d`, parked 2026-12-03; code and partial 3D hook finals kept); AI picture, video or 3D generation (Grok, Meta, Higgsfield, image-to-3D and the like). A Grok video restyle was tested (`dz09/aitest/restyle/`: clothes and background change every ~10 frames), allowed again on 2026-12-04, then cancelled: "เอาแบบเดิม ไม่เจนวิดีโอล่ะ วาดต่อเลย". That message was read as "puppets in look2"; if he says he meant the 3D model, switch back. |
| Rain and post | Light rain. Approved levels in `dz09/v11/set/post11.py` `LEVELS` (RAIN 0.20, SPLASH 0.25, HAZE 0.30, TILT 0, DOF 0.25, BLOOM 0.55). Crisp line art; the cast is never lens-blurred. |
| Cuts and camera | **Straight cuts like a film.** No zoom push or radial blur at cuts (`JOIN = [0, 0, 0]` in both `finish.py` and `finish_ep.py`). No snap zooms. A camera push changes subject size at most about 10 % over a shot and under 2 % in its first 6 frames; ease with `smooth()`, never start a shot with a fast `ease_out` push. Static or slow moves by default; handheld only where the plan says, settling without a push. |
| Icons, logo, title | **No status icons, no logo, no title text anywhere.** (`noicons.SHOW_MARK = False`, `finish.SHOW_TITLE = False`.) The hook ends on the rising crane shot. |
| Captions | Kanit Black, white, 5 px outline, centre y 900 of 1280, phrase by phrase, hard swaps. Key words coloured: **amber `#ffb703` = a fact to remember, red = a threat**, with a 12 % pop for 3 frames (`EMPH` / `emph()` in `finish.py`; `emph` + `colour` per caption in `narration_ep1.json`). Screams are never captioned. |
| Narration | One narrator, voice **Ohm** (ElevenLabs v3 voice id `tKtPl8obOBs5uPMei6yN`, speed 1.15, Thai). Voice clearly above music and effects: **at least 12 dB over the bed at every moment, about 20 dB on average**, final mix about **-14 LUFS**, true peak <= -1 dBTP. The recorded narration and the Suno music stay (our reading of "ไม่ต้องใช้ ai ละ", told to the user, not confirmed by him): ask before any new TTS. |
| Music | The user's own Suno instrumentals in `dz09/audio/suno/`: `Rain_on_the_Concrete` (tension bed, hits every 8 s from 2.0 s), `Brutal_Pursuit` (chase; first used when the expressway erupts in scene 02), `Unsent_Letter` (sad piano; father-daughter moments), `The_Shadows_Pulse` (riser 0-3.8 s, hit at 3.8 s). Land a track's own hits on picture beats (see `dz09/audio/narr_ohm/mix_ohm_v3.py`). No music that "tells you to cry". |
| Countdown | The 60-second infection rule is shown by a **wristwatch prop**, never by an icon. Narration "50 / 30 / 10 วินาที" is pinned to real time after the bite (scene 02). |
| Closing line of EP.1 | "แต่เขาจะ**หวด** ใคร" (the TTS filter refused "ฟาด"). |
| Character designs | From the first sheet. Heights from the newer sheets' chart if needed: Kong 1.80, Khem 1.82, Tos 1.75, James 1.70, Praew 1.68, Namnuea 1.58, junior crew 1.74. |

**look3 = look2 + no card glow halo + a fixed lower-right lavender head crescent: APPROVED for all EP.1 finals (2026-12-04).**
The user asked why the puppets look flat next to his reference kit. Two tests were run: `wk5/depth_test` (a warm hard key, DOF off and a
24 mm lens, rejected) and `wk5/depth_test_night` (RESULTS.md and skeptic/). In a blind judgement, removing the glow halo read as more solid
in 8 of 10 pairs. The user then said "ทำที่คิดว่าดี" to the recommended option. What is in look3 and what is not:
- Keep the user's black sheet line. The kit's thin-thick indigo ink is NOT in look3.
- No 2D contact ellipse: it was too noisy.
- No moon, light, lens, DOF or LEVELS change.
- Faces stay within ±3 % of look2.
- Practicals keep their bloom: phones, consoles, tail lights, signs.
- Authored `set_glow` calls are audited, and the motivated ones are kept through rim or cel light, never through a halo.
Status (2026-12-04 21:49 UTC): VALIDATED. `ep1/cast/look3.py` VERSION 3, md5 7496b401…, sig 021d777898, behind `DZ09_LOOK3=1`
(hook: `ep1/cast/look2/run_hook_v6.py` + `finish_hook_v6.py`, frames in `v10/film/out_look3/`).
- v3 adds a motivated rim: story glows (S029/S030 alarm, S039/S048 red sweep, S058 beacon) brighten the rim inside the outline only above
  strength 0.30 (`mot_em 0.6, mot_d1 0.095, mot_dark 0.30, mot_wrap 0.25`); no halo comes back. `warm_rim` and `glow_lamp` stay 0.
- Changes from the approved hook v5 that the user must see with hook v6: Kong loses the warm glow round him (14 WARM calls), close-up
  backgrounds 24-28 % darker, 4 back-row/from-behind heads move 3-9 %, the crescent reads pink-lavender on big beige faces.
- FREEZE `look3.py` during finals: any byte changes the sig and the shade-cache keys. Set `DZ09_LOOK3_LOG` (absolute) for finals.
- Report and evidence: `wk5/look3/close/`, repo copy `ep1/pipe/reviews/look3_validation.json`.

**look2, the approved puppet look (drafts; finals now use look3, above).** Proofs: `ep1/cast/look2/before_after_v3.png`, `turnaround_v3.png`.
- Switch: environment `DZ09_LOOK2=1`, read at the end of `v10/film/stage.py` (hook and episode). Unset = the old look,
  frame for frame. (`ROLLOUT.md` calls the current shading "look v3".)
- `ep1/cast/views9.py`: an 8-drawing turnaround (front, 3/4, side, 3/4 back, back; mirrored) with ANATOMICAL sides (a
  figure facing screen-right shows its right side; the flag patch and the sleeve rip follow the real arm).
  `ep1/cast/shade9.py`: cel shadow, core gradient, occlusion shadows where layers overlap, darker far limbs, rim light
  added as emission, a tighter contact shadow under the feet; the face layer (eyes, brows, mouth) is never shaded.
- Light is picked per actor and frame from the scene lights (key = the actor's shadow light, else the lamps' weighted
  mean; rim = the lights behind the card, else a cool night rim). Fix it in a shot with
  `shade9.set_light("kong", key_az=150, rim_az=20, rim_col=(1.0, 0.25, 0.2))`: signature `set_light(actor=None, **kw)`,
  keys `key_az key_k rim_az rim_wrap rim_col rim_amt`, angles in the picture (0 = from screen-right, 90 = from above,
  180 = from screen-left), `None` = every actor. The stage's `begin()` does not reset it: it holds for every later frame
  of that render process until `shade9.clear_lights()`. Per-shot pose keys: `shade9.SHOT_POSE`
  (`{"S10": {"kong": {"_label_sides": True}}}` keeps S10's approved flag on the near arm).
- Measured: about +10-20 % CPU per frame (+11 % on 5 final frames, +19 % on draft, `ROLLOUT.md`); faces 3-4 % darker than
  in the old look (`ep1/cast/look2/measure_v3.py faces`).
- The switch is **not part of a frame's signature** (`run_ep.py` keeps a shot's frames only while its module, the files in
  its `DEPS`, `epbase.py`, `ep2d.py`, its length, class, `--pct`/`--spp`/`--levels` and its timing are unchanged;
  otherwise the next worker that starts purges the shot (`--keep-stale` keeps it). Every scene 03 shot and every scene 04
  shot but the phone inserts S118 and S120 list `sc03_lib.py`, `sc02/s050.py` and `sc02/sc02_faces.py` in `DEPS` (scene
  04's also list `sc04_lib.py`): editing one of those three re-renders both scenes. Set, cast and stage code (`ep1/sets`,
  `ep1/cast`, `v10/film/stage.py`, `stage_ep.py`) is not in the signature. The hook's `run.py` only checks that the PNG
  exists). Never mix frames rendered with and without it in one folder: render look2 into a NEW output tree
  (`DZ09_EP1_OUT=<new folder>` for episode scenes; the hook through `ep1/cast/look2/run_hook_v5.py`, which writes
  `v10/film/out_look2/`) or re-render with `--force`.

Approved deliveries (old look): `dz09/v10/film/DZ09_EP1_hook_916_v4.mp4` (hook, 53.33 s: v2 straight cuts, v3 no logo,
v4 no title). **Never overwrite it**; look2 versions get new names (hook v5, scene 02 v2). Scene 02 final:
`dz09/ep1/pipe/out/DZ09_EP1_sc02_916_v1.mp4` (74.0 s), joined after hook v4 as `dz09/deliver/DZ09_EP1_hook_sc02_916_v1.mp4` (2:07).

---

## 3. Environment and setup

- Python module **bpy 5.3** (headless Blender, Cycles CPU), numpy, PIL, cv2, ffmpeg with libass, Kanit fonts in `dz09/fonts`.
  Check: `python3 -c "import bpy; print(bpy.app.version_string)"`.
- All code finds the project root relatively (`PROJ = dz09/`), so the `dz09/` folder of the repo runs anywhere. Render in
  the scratchpad copy `P`; frames and videos are large and must not be committed.
- **The container is reclaimed a few minutes after the session goes idle**, and every process dies with it, also those
  started with `setsid`, `nohup` or `&` (the hook v5 render died this way on 2026-12-03 20:17 UTC at 452/1280). Scratchpad
  files survived that reclaim, but a reboot or cleanup can clear the scratchpad: it is not a backup (send finished clips
  to the user as soon as they exist). So a long render runs only as a tracked background task (Bash
  `run_in_background: true` with `timeout: 7200000`, the maximum; without it the task is stopped after the 30-minute
  default; relaunch it when it ends) or under an active agent that keeps a tracked wait loop. Relaunching resumes: frames
  on disk are skipped (`run_ep.py` writes each PNG under a temporary name and verifies it; the hook writes it in place and
  checks only that it exists, so after a death check that the newest hook PNGs open). Check
  `pgrep -fa 'run_ep|run_hook_v5|rollout_hook'` first: the hook renderer, `run_ep.py --loc ...` (how scene 03 v2 runs)
  and stills runs take no lock, so a second copy renders the same frames, and a `rollout_hook_worker.sh` loop restarts a
  killed hook renderer 20 s later, so to move the hook to tracked tasks stop the loops before the renderers.
- The machine has **4 CPU cores and no GPU**: at most 2 render processes per job and at most 4 in total. Measured costs
  (look2, 1 thread per process): draft 360x640 about 9.2 CPU s per frame (scene 03, 1,809 frames); final 720x1280 about
  50-75 on 100 %-scale shots and 22-45 on 75 %-scale shots (hook S11 about 22; hook v5 mean so far 43). Wall hours =
  frames x CPU s / processes / 3600. The old-look scene 02 final logged 28.9 CPU h (7.4 wall h on 4 processes).
- Count rendered frames with `find ... -name 'f_*.png' ! -name '*depth*'`: every frame also writes `f_####_depth.png`.
- Film frame `g` renders as Blender frame `g + 1`. Shots are pure functions of the frame number: any range, any order, resumable.

---

## 4. Pipeline per scene (follow in order)

Paths below are relative to `dz09/`. `run_ep.py` and `finish_ep.py` live in `ep1/pipe/` and run from there. Every render
runs with `DZ09_LOOK2=1` and `DZ09_EP1_OUT=<that pass's own new folder>` (frames go to `$DZ09_EP1_OUT/<tier>_<W>x<H>/<scene>/<SHOT>/`;
unset = `ep1/pipe/out`: the old-look scene 02 frames and the scene 03 v1 draft, which is look2). Give `--status` and
`finish_ep.py` the same `DZ09_EP1_OUT`, or they read the wrong tree. Each render worker is its own tracked background
task, `--worker 0/2` and `--worker 1/2`, as the runbooks do (`--spawn` workers are their own sessions and can outlive a stopped task; never `setsid`/`nohup`).

1. **Script and narration text.** Sentences with ids, speaker, caption phrases, `emph`/`colour`, beats and fx live in
   `ep1/plan/narration_ep1.json` (EP.1 is recorded). Show the user the reader copy (`ep1/plan/EP1_บทพากย์.md` style) and
   get approval before recording.
2. **Record (paid, main conversation only).** `audio/narr_ep1/record_ep1.py <worker> <n>`: per sentence, synthesise with
   `audio/th/tts_fal.py` (fal.ai `fal-ai/elevenlabs/tts/eleven-v3`), transcribe back with `fal-ai/elevenlabs/speech-to-text`,
   keep the best of up to 3 takes, accept >= 95 % text match. Report the character count and cost. If the content filter
   refuses a line, never try to slip it past the filter: offer the user milder wordings and record their choice.
3. **Lay the narration on the episode clock.** `ep1/audio/measure.py`, `build_narr.py`, `retime_shots.py`, `make_ass.py`,
   `check.py` -> `ep1/audio/narr_ep1.wav`, `narr_ep1_timing.json`, `ep1/plan/shots_ep1_timed.json`, `ep1/audio/captions_ep1.ass`.
   Tempo changes only within 0.92-1.10. Cuts land on the caption's first frame.
4. **Shot table and mouth track.** `python3 cut_timed.py --scene NN` (the timed frames of `ep1/plan/shots_ep1_timed.json`
   and `ep1/audio/narr_ep1_timing.json`; it writes `film_f0`, which `--ass` in steps 9 and 12 needs; `cut.py` is not used
   for EP.1), then `python3 mouth.py --scene scNN` (re-run mouth after every cut). `ep1/pipe/cut/sc05.json` and
   `sc06.json` are old `cut.py` plan tables (608 and 1,206 frames, no `film_f0`): rebuild them first.
5. **Author shots** in `ep1/shots/scNN/s0XX.py` (`from epbase import *`; `setup`, `frame`, `late`; `W("caption")` and
   `CUE("name")` for timing; `talk(actor, g)` so a mouth moves only on that actor's own lines; class C1 inserts use `ep2d`).
   Split a scene among several agents by shot range; each writes only its own files.
6. **Stills check.** Render 2 draft frames per shot (start-ish and the key moment), build a labelled sheet, look at every
   frame at full size, fix. Then a **collision sweep**: start / middle / end of every shot where a puppet is near a vehicle,
   wall, door or another puppet (puppet cards can sink behind geometry: the S054 "face inside the rescue truck" defect).
   Look variants of one frame in one Blender process: `wk4/vtest.py` (usage in its docstring; only in `P` so far).
7. **Draft render**, two tracked tasks:
   `DZ09_LOOK2=1 DZ09_EP1_OUT=$P/ep1/pipe/out_scNN python3 run_ep.py --scene scNN --tier draft --size 360x640 --worker 0/2`
   and the same with `--worker 1/2`; progress: the same `DZ09_EP1_OUT` with `python3 run_ep.py --scene scNN --tier draft --size 360x640 --status`.
8. **Scene sound.** `ep1/audio/scNN/mix_scNN.py` (latest pattern: `ep1/audio/sc04/mix_sc04.py`, built on
   `sc03/mix_sc03.py`, with effects from `sc02/sfx_synth.py`, `sc03/sfx_synth3.py` and `sc04/sfx_synth4.py` (scene 04's
   files are only in `P` so far); its report lists the missing sounds): narration + Suno tracks placed so their hits
   land on picture beats + effects (rain, beacons, heartbeat, alarms, sirens, doors, engines, impacts, footsteps).
   Measure the voice-over-bed margin per second and report it.
9. **Draft conform and user review.** `DZ09_EP1_OUT=<draft tree> python3 finish_ep.py scene --scene scNN --tier draft --size 720x1280 --base-size 360x640 --ass ../audio/captions_ep1.ass --out out/scNN_draft.mp4 --sheet out/scNN_draft_sheet.png`
   (one row per shot instead: `python3 wk4/rows_sheet.py ep1/pipe/cut/scNN.json <mp4> <png>`, run from `dz09/`).
   Send a phone copy and the sheet with your own list of weak points. Wait for the user's notes; write them into
   `ep1/pipe/README.md` under "USER NOTES ON ..." so every agent sees them.
10. **Final gate.** After fixes, render ONE final-tier 720x1280 frame per shot (`--tier final --size 720x1280 --at 0.5 --tag gate`,
    look on, the final tree; stills land in `<tree>/final_720x1280/scNN/stills_gate/`), sheet, look at every frame at full
    size (sharpness like the hook, faces readable, nothing sunk or clipped, sets not too dark). Estimate the final render
    time from these frames' CPU seconds and tell the user.
11. **Final render**: step 7's two tracked tasks with `--tier final --size 720x1280` into the scene's final tree (scene 02
    v2 uses `ep1/pipe/out_look2`). Hours: relaunch each task when it ends until `--status` shows every frame.
12. **Final conform** without any hook frames: `DZ09_EP1_OUT=<final tree> python3 finish_ep.py scene --scene scNN --tier final --size 720x1280 --ass ../audio/captions_ep1.ass --out <final tree>/DZ09_EP1_scNN_916_vN.mp4`.
    Check frame count, duration, first frame, captions in sync, loudness, no black frames.
13. **Independent review** by a separate agent that did not make the shots: frames every 0.5 s and both sides of every cut,
    continuity (positions, wound side, props, wet look, watch time), captions, audio by measurement. Fix by re-rendering
    only affected frames; keep the pre-fix file as `_prefix.mp4`.
14. **Join** the approved pieces in order: `python3 finish_ep.py master --hook ../../v10/film/DZ09_EP1_hook_916_v5.mp4 --scenes sc02,sc03[,...] --scene-mp4 sc02=<its final mp4> --scene-mp4 sc03=<...> --tier final --size 720x1280 --out <EP1_master>.mp4`
    (hook v4 until v5 is approved; one `--scene-mp4` per scene, because the scenes' frames sit in different output trees).
    Check the join (picture, voice, music continue cleanly; one loudness over the whole).
15. **Deliver and back up.** Send the clip(s). Run `bash ep1/pipe/backup.sh <label>` and send the code + narration
    archives to the user in chat (each under 10 MB). Copy the changed source into the repo's `dz09/`, commit, push.

Hook-only tools (approved hook; change only on a user request): `v10/film/run.py`, `v10/film/finish.py`. The look2 hook
(v5) goes through the wrappers `ep1/cast/look2/run_hook_v5.py` and `finish_hook_v5.py` (same options; look on; frames in
`v10/film/out_look2/`, so `v10/film/out/` and v4 are never touched); runbook `ep1/cast/look2/ROLLOUT.md`. To change only
some frames of an approved clip, recompose those frames from the raw renders and hard-link the rest
(`v10/film/tools/nozoom_build.py` pattern), then verify unchanged frames are bit-identical.

---

## 5. Quality gates (every shot, every scene)

- Faces: never covered by props, foreground or geometry; head at least 12 % of frame height in medium and closer shots;
  no out-of-focus foreground blob larger than a quarter of the frame.
- No puppet layer sunk into, behind or through a vehicle, wall, door or another puppet (check renders, not reasoning).
- Walking and running: real cycles with planted feet, foot drift <= 1 cm while planted. Extras all differ (face, hair,
  clothes colour, pose); no copied faces.
- Mouths move only on that character's own lines; blink every 2-5 s; the infected stay still where the plan says (no breath).
- Infected faces must read **frightening** (white eyes, snarl), never a grin that reads comic.
- Inserts (watch, phone, cutter battery) must read in one glance on a phone; Thai text on props correct (check glyphs).
- Sets never too dark to read a face; motivated practical light (beacons, street lamps, headlamps, phone glow).
- Cuts within 3 frames of the named word boundary; straight cuts; continuity of screen direction, wound side and props.
- Audio: voice >= 12 dB over the bed every second, about -14 LUFS integrated, true peak <= -1 dBTP, no clipping, no gaps.
- A look2 re-render of an approved clip (hook v5, scene 02 v2) is compared with the old one shot by shot before it is
  sent: hook v4 had a repair pass (`v10/film/out/backup_pre_repair`) that may not all live in the shot code.
- Before saying "done": look at the actual output file (extract frames), not at the intermediate folders.

---

## 6. Orchestration (agents and workflows)

- The user's usage limit is tight: keep teams small. The pattern that works: one **render keeper** agent owns the long
  final renders (2 processes, tracked waits, relaunches; renders resume) and one **scene builder** agent stages and fixes
  scenes with stills and draft renders (at most 2 processes); at most 4 render processes in total. Both report to the
  main conversation. Bigger teams only when the user asks.
- For multi-step production (author -> draft -> review) default to pipelines; give each agent a narrow scope, its own
  files and its own output tree; independent reviewers check the makers' work.
- Brief every agent with: project root, the READMEs and this skill's locked decisions, "never call paid APIs or network
  services", "every character is drawn by code", the render process budget, "look at your images at full size", and
  "report what you did not check".
- A stopped workflow can leave render processes running: `pgrep -fa 'run_ep|run_hook_v5|rollout_hook|run.py'`, and stop
  only the ones your own stopped job started (other agents' renders look the same).
- Do not message a running workflow agent (it creates a duplicate); stop and resume the workflow instead. When a usage
  limit stops agents, resume the same workflow script with `resumeFromRunId` so finished agents come from cache.
- Reviewers must not edit approved files (the hook's `v10/film/shots/*.py`); a reviewer once did, and its unapproved
  edits had to be reverted from `tmp/rev/shots_before/`.

---

## 7. Outside services and accounts (accounts last checked 2026-11-28)

| Service | Use | State |
|---|---|---|
| fal.ai (proxy-injected key for `fal.run`) | Ohm TTS + STT check | **Balance exhausted, account locked** (last seen that way; not re-checked since). The user must top up at fal.ai before any new narration. |
| ElevenLabs (connector) | Voice listing; TTS is done through fal | Content filter refuses violent wording (e.g. "ฟาด"). |
| Grok (the user's own app), meta.ai, Higgsfield, Meshy / Tripo | AI picture, video, image-to-3D | **Not used for this film** (section 2). Higgsfield was also blocked by a daily limit (plan renewal issue). Old prompt book: `dz09/prompts/`. |
| Google Drive (connector) | Backups | Uploads over about 3 MB per call fail; send archives in chat instead. |

The parked AI-3D route for the blocky cast (multi-view image-to-3D, rigid parts parented to an armature, a code-drawn
face decal; inputs in `dz09/v17/kong_ai/in/`) needs a new user decision and his paid accounts.

---

## 8. Mistakes already made (do not repeat)

- Status icons: four designs (flat row, info cards, pictograms, title mark) were all rejected; the film has none.
- A 3-frame zoom push at every cut read as TikTok, not film: removed.
- The first blocky 3D cast was shown with a tiny face, needle hair and box hands; it should not have been shown without
  measured bars against the sheet. Show the user only proofs that pass your own comparison.
- The S054 puppet sank into the truck; collision sweeps are now mandatory.
- An agent reported 1,212 of 1,280 frames done by counting `_depth.png` files too.
- A reviewer rewrote approved hook shot files; stopped jobs left half-rendered shots. After any stop, check which frames
  and files changed before continuing.
- Planned wording can be refused by the TTS filter; keep a milder alternative ready and let the user choose.
- Long renders started detached (`setsid` / `nohup`, `rollout_hook.sh`) died when the idle session's container was
  reclaimed (hook v5 at 452/1280, 2026-12-03 20:17 UTC). Run them as tracked tasks (section 3).
- Jumping between new directions on 2026-12-03/04 (Grok / AI video restyle, true 3D) burned the user's limit and delayed
  the finished clips (rule: section 1).

---

## 9. Where EP.1 stands (2026-12-04, 05:19 UTC) and what comes next

- EP.1 = 8,157 frames, 5:39.88 at 24 fps; narration recorded (85 sentences) and laid on the clock. Film frames: hook
  g0-1279 (S01-S24); sc02 S025-S061 (1280-3055); sc03 S062-S097 (3056-4864); sc04 S098-S120 (4865-6148, 53.5 s);
  sc05 S121-S133 (6149-6777, under the expressway); sc06 S134-S161 (6778-8156, river RIV and building site SITE).
- Delivered in the old look: hook v4 + scene 02 v1 (2:07). The whole EP.1 is now made in look2.
- Runbooks (read the one for your job first): `ep1/cast/look2/ROLLOUT.md` (hook v5, scene 02 v2), `ep1/pipe/SC03_PROGRESS.md`,
  `ep1/pipe/SC04_PROGRESS.md`. Where they say `setsid nohup` or `rollout_hook.sh`, run tracked tasks instead (section 3).
- **Hook v5 final (look2): rendering**, 2 processes, 751/1280 at 05:19 UTC (estimate: all frames about 09:00-10:00 UTC).
  Frames: `$P/v10/film/out_look2/final_720x1280/<Sxx>/`. Its two workers run detached (started by `rollout_hook.sh`) and
  die if the session goes idle; relaunch as tracked tasks:
  `cd $P/ep1/cast/look2 && nice python3 run_hook_v5.py --all --tier final --size 720x1280 --threads 1 --worker 0/2` (and `1/2`).
  When `python3 finish_hook_v5.py missing --tier final --size 720x1280` prints `0 missing`, conform as `ROLLOUT.md` says
  (always with `--sheet`) to `$P/v10/film/DZ09_EP1_hook_916_v5.mp4`, compare with v4 shot by shot, send a phone copy.
- **Scene 02 v2 final (look2): queued** after the hook; its commands were never run.
  `DZ09_LOOK2=1 DZ09_EP1_OUT=$P/ep1/pipe/out_look2`, clip `out_look2/DZ09_EP1_sc02_916_v2.mp4`; estimate 13-18 wall hours
  on 2 processes.
- **Scene 03 v2 draft** (director fixes, synthesised sounds): rendering, 2 processes, 787/1809 at 05:19 UTC, into
  `$P/ep1/pipe/out_sc03v2`; then conform to `$P/ep1/pipe/out/sc03_draft_v2.mp4` and send. Final render not started.
- **Scene 04 draft: being staged** (23 shots, cut and sound mix done, test stills with `wk4/vtest.py`); the full draft
  is not started. Frames go to `$P/ep1/pipe/out_sc04`, the clip to `$P/ep1/pipe/out/sc04_draft.mp4`. Its shots, new
  cut, sound and runbook (`ep1/pipe/SC04_PROGRESS.md`) and `wk4/vtest.py` are only in `P` so far, not in the repo.
- **Scenes 05-06: not started.** The RIV and SITE sets are not built; the guard exists only as a cast spec
  (`ep1/cast/specs9.py`), never staged; the living extras are not built.
- Still to do: the final renders of scenes 03-06, then the EP.1 master join (section 4, step 14).
- Later: the 16:9 version with richer sets; a thumbnail.

## 10. Resume here (2026-12-04 22:30 UTC)

**2026-12-09 update (read first):**
- **STOPPED by the user, 2026-12-09 22:20 UTC: "ไม่ต้องทำล่ะ".** All EP.1 final renders, the chain and the sc02 review workflow were stopped; no process is left. This cancels the standing "restart until the finals are done" approval: do NOT relaunch anything unless the user asks again. State kept on disk (resumable): sc02 final 1776/1776, conformed to `ep1/pipe/out_look3/DZ09_EP1_sc02_916_v3.mp4` (74.0 s, -14.0 LUFS, -1.9 dBTP, audio identical to v1, every frame matches its raw final; NOT sent, its review was stopped before any findings); sc03 497/1809; sc04-sc06 0. To resume only if asked: `bash ep1/pipe/run_chain.sh` (skips sc02 by `out_look3/DONE_sc02`). Disk: the regenerable comp folders were deleted (11 GB free).
- **User rule, 16:40 UTC: "ไม่ต้องรายงาน ทำเสร็จแล้วส่งคลิปที่เสร็จแล้วมาแค่นั้น".** No progress, status or plan messages. Keep working
  silently (relaunch renders, fix, check) and send only finished clips: each scene final as soon as it is conformed and checked, then
  the EP.1 master. The caption is one short line; a real weak point you found goes in that line. This overrides section 1's "send
  early / every report says" for EP.1. Background-task wakeups that need no user decision get an empty reply.
- sc02 relaunch 16:16 UTC with 878 of 1,776 frames. Worker 1 had died at 14:32: a 0-byte sprite cache file
  (`v8/cast/tmp/_cache/<key>_c.png`, written 2026-12-04 17:39) is never regenerated because `raster8.py` only checks that the file
  exists, and `stage.py` line 354's bare `raise` then kills the worker. Fix: delete the 0-byte file (it regenerates). A full scan of the
  399,338 cache PNGs (signature and IEND tail) found no other bad file. If a worker log shows `pose retry ... cannot identify image file`,
  delete that file and relaunch.
- sc06 v3 must-fixes are done and committed (168855d): S139 no glove box, S141 head gap, S146 hands clear of the standing cutter,
  S151 without James, the black's sting louder (`mix_sc06.wav` rebuilt). Its final waits its turn after sc02-sc05.
  **Do not put a lens on ones when it follows a drawing on twos.** S146 tried it (the camera aimed at the ones-clock head): Kong swung
  back and forth 8-10 px at 360 wide every other frame, which reads worse than the whole frame stepping on twos. A lens on ones is
  only fine when it does not track the puppet (a slow independent push or pan).
- sc02 relaunched again 18:16 UTC (1,268/1,776; the 2-hour background cap). The A-class shots S039-S061 render last.
- Hook v6 final (look3) is done and was sent to the user (`v10/film/DZ09_EP1_hook_916_v6_send.mp4`).
- The sc02 final was relaunched at 14:06 UTC with 486 of 1,776 frames done (`run_final.py ep --scene sc02 --tier final --size 720x1280 --spawn 4`).
  Between 13:20 and 13:35 UTC, OOM kills (rc -9) and Chromium "Target crashed" in the sprite pages (rc 1) stopped three workers.
  They happened while a parallel workflow ran extra Blender processes. During finals, do not start other Blender jobs beyond the 4 render processes.
  A light one-thread test at nice 19 is fine.
- The user asked for a skill for the character motion of the toon-3D clip: `.claude/skills/toon3d-character-motion` packages the existing
  `v18/toon3d` code (not a rewrite). It was sent as a `.skill` file. EP.1 still stays on the 2.5D puppets.

**2026-12-05 update:**
- The user asked how the parked true-3D toon test (`v18/toon3d/toon3d_test_10s_v2_H.mp4`) moves so smoothly, then said "ผมแค่ถามเฉยๆ" and "ไม่ต้องเทียบ ทำแบบที่ทำอยู่ตอนนี้ให้เสร็จ". The film stays 2.5D puppets on twos, and EP.1 is to be finished. A smooth-motion overlay test (`wk8/smooth`) was started and then cancelled; no file changed.
- The user approved deleting the old hook v4 frames: 20,145 PNG files under `v10/film/out` are deleted. Logs and json files are kept, and `DZ09_EP1_hook_916_v4.mp4` stays.
- Standing approval, 06:45 UTC: when a finals render task hits the 2-hour background limit, restart it with the same command until the EP.1 finals are done. Its frames resume.
- The container restarts on its own sometimes. Files survive, but processes die. After a restart, run `run_final.py check ... --verify` and relaunch.
- Hook v6 final: 683 of 1,280 frames at 06:43 UTC. The reset-validation workflow `wf_188d8b2b-0c3` was resumed with an addendum (the S04 pin, at most 1 render process per agent, and a restart note).

Code is committed through `2508585`. Review lists and briefs are in `ep1/pipe/reviews/`. The scratchpad (frames, mixes, clips) is lost if
the container is reclaimed. Everything there can be rebuilt from code by re-rendering, except the audio: the narration takes, `narr_ep1`
and the Suno music were sent to the user as `DZ09_AUDIO_BACKUP_2026-12-04.tar` (FLAC).

**Delivered to the user (look2 drafts):** hook v5 final; sc02 v2; sc03 v3; sc04 v2 (v3 shown as v2|v3 pairs); sc05 v2 (v3 made, not
sent); sc06 v1 and v2.

**Done 2026-12-04 afternoon/evening:**
- look3 v3 validated (section 2).
- `ep1/sets/sedan.py`: the windscreen edges are iterated in index order. Before, a set of BMEdges changed the X1s glass and wet-road glints
  (S062-S076) in every process. The glints are now one fixed new draw; never mix patched and unpatched frames in one shot.
- Hand rule in sc02-sc04: the cutter is in Kong's anatomical RIGHT hand, the phone in the left (`sc03_lib.hand_keys/cutter_hand`, S054
  elbow +1, S111, S112; sc05 has its own `sc05_lib.hand_keys`, sc06 its own `hand6.cutter_hang`). The drafts of the shots that use
  `sc03_lib` are now stale (signature); the finals re-render them.
- State reset (`DZ09_STATE_RESET=1`, `v10/film/state_reset.py`): validated against both proven leaks; the director's decisions:
  - D1: explicit calls keep the approved look of hook S05, S09, S11, S20; sc03 S083, S088, S092, S095, S096; sc04 S099.
  - D2: hook S18; sc03 S070, S071, S081, S084, S089; sc04 S103, S104 keep the reset-on look.
  Evidence: `wk5/state_leak/`, repo copy `ep1/pipe/reviews/state_leak_validation.json`.

**Running at 22:30 UTC:** workflow `dz09-reset-finals-ready` (folder `wk7/reset_final/`). It:
- writes the D1 calls;
- makes the reset hide earlier shots' objects, skip hidden objects in ray casts and link shadows for visible actors only;
- makes `key_light` set its radius;
- writes the finals launcher `ep1/pipe/run_final.py`: flags, per-process logs, and a `FINAL_STAMP.json` that refuses to mix code
  versions in one tree;
- then validates order-independence and look3 + reset through the production runners, with two skeptics.

**Next, in order:**
1. If the workflow says READY, run the finals through `run_final.py` only (read its docstring), one scene at a time for disk. Order:
   - hook v6 into `v10/film/out_look3`: conform with `finish_hook_v6.py`, then show the user, together with the hook v5 changes
     (section 2);
   - then sc02 to sc06 into `ep1/pipe/out_look3`;
   - render the C1 inserts after their source shots (S153 needs sc02/S048 in the same tree).
2. Conform each scene, send phone copies, then the master join (section 4, step 14).
3. Open items:
   - sc06 v2 verify results (workflow `dz09-sc06-v2-verify`, `ep1/pipe/out/review_sc06v2/`);
   - captions start one frame late after some cuts (S139, S148, S153, S157): a `finish_ep` snap is proposed, not applied;
   - sc06 leftovers: S146 camera on twos, S137 Kong at the left edge, S154 dark, S159 gloves touch 'ใคร' at k41-43, S157/S159 runners
     only +2-3 dB;
   - sc05 leftovers: S122 shadow, S125 tight edges.
