export const meta = {
  name: 'dz09-sc05-review',
  description: 'Independent review of the DEAD ZONE 09 scene 05 draft clip: picture, sound + timing + motion, then a skeptic check of every must-fix finding',
  phases: [
    { title: 'Review', detail: 'picture S121-S133; sound, captions, timing and motion pops' },
    { title: 'Verify', detail: 'skeptic re-checks every must-fix finding' },
  ],
}

const P = args.P
const OUT = `${P}/ep1/pipe/out`
const RV = `${OUT}/review_sc05`

const CONTEXT = `
Film: DEAD ZONE 09 EP.1 (Thai vertical 9:16 zombie animation; 2.5D paper-puppet characters drawn by code, rendered in Blender; approved puppet look "look2": cel shading, rim light, front/3-4/side/back drawings that switch as the angle changes). The user's locked decisions and quality gates are in /home/user/github-commit-quest-v2/.claude/skills/dz09-film/SKILL.md (read the locked-decision table first).
Scene 05 = 13 shots S121..S133, 629 frames at 24 fps (26.21 s), film frames 6149-6777, sets UND (underpass) and 2D phone inserts. Story: the phone vibrates in the dark; Kong's daughter calls ("พ่อ!"), the signal breaks up and drops; the group argues about going back for her; they walk on. Shot table with scene-relative frame ranges and narration per shot: ${P}/ep1/pipe/cut/sc05.json (read it first; the original plan rows are in ${P}/ep1/pipe/cut/sc05_plan.json and ${P}/ep1/plan/shots_ep1_timed.json). Shot code: ${P}/ep1/shots/sc05/sNNN.py (+ sc05_lib.py, call2d.py for the phone inserts S123/S126/S128, mouth5.py). Notes: ${P}/ep1/pipe/SC05_PROGRESS.md.
Clip under review (captions and sound burned in): ${OUT}/sc05_draft.mp4 (720x1280, upscaled from the 360x640 draft). Raw frames: ${P}/ep1/pipe/out_sc05/draft_360x640/sc05/<Sxxx>/f_####.png (ignore f_####_depth.png). Overview: ${OUT}/sc05_draft_sheet.png. Mix: ${P}/ep1/audio/sc05/mix_sc05.wav, made by mix_sc05.py with sfx_synth5.py; report mix_sc05_report.json; stems/ and captions_timing.json in the same folder. Narration master: ${P}/ep1/audio/narr_ep1.wav with ${P}/ep1/audio/narr_ep1_timing.json; captions ${P}/ep1/audio/captions_ep1.ass.
The builder admits: S122 is a side lineup and the plan's throw was dropped; the phone crosses the caption band in S124 k0-8; S127 and S131 are extreme close-ups of the flat face and read flat; S131 has no tear drawing and its centring was not verified; the hand on the phone in S132 moves mechanically; S133 is wide-ish so the four are small; the bed pumps about 7 dB (p95) from music onsets; the music dips at the join with scene 04; the daughter's phone voice is the filtered narration, not her own voice; nobody has watched it play or listened to it; lip-sync not reviewed; the joins with scene 04 and 06 not seen.
The look itself (how flat the puppets read) is being tested separately -- do not review the look recipe; review this scene's staging, acting, readability, continuity, sound and timing.
Lessons from the scene 03 and 04 reviews (look for the same here): plan actions missing from the picture, a hand or phone covering the mouth during a line, the caption band (centre y 900/1280, about y 0.64-0.76 -- a LOCKED user decision, never propose moving it) covering mouths or key action, expression/arm poses snapping with the mouth level, one-frame view pops on large figures, stray light pools, small dark unreadable figures at phone size, ducking that pumps the bed up in every pause, short hits buried under narration, sound events off the picture by more than 2 frames, hard voice cut-offs.
HARD RULES: renders are running on this 4-core machine. Do NOT start, stop or renice any render process; do NOT run Blender or anything that imports bpy; do NOT modify anything in ${P} except new files inside your own review folder given below. Run your own ffmpeg/python work with "nice -n 15" and keep it light (360x640 or smaller frames, no full re-encodes). Run Python with -I. No network, no paid services, no AI image or video generation.
Judge like a director preparing the final render (about 8.5 CPU hours for this scene, so problems must be caught now). Be concrete: shot id, scene frame number or time, what is wrong, and a specific fix the shot code could take (camera, light, pose, timing, sound level). Never propose editing sc03_lib.py or other shared libs used by other scenes. Do not pad: a shot that is fine is "ok". Do not invent problems you cannot see; say what you could not check.`

const LENS = [
  { key: 'picture', dir: `${RV}/pic`,
    task: `Review the PICTURE of all 13 shots. For each shot extract 6 evenly spaced frames from ${OUT}/sc05_draft.mp4 (captions burned in) at 240x427 and tile them into one strip per shot (save in your folder); look at every strip and zoom into raw 360x640 frames where needed. Check: does each shot show what its plan line says (read the plan rows); readability on a phone (dark, tiny figures -- S122, S129, S133 -- clutter, unclear inserts); whether the phone inserts S123/S126/S128 are legible at phone size and tell the story (incoming call from the daughter, signal breaking, call dropped) consistently with the dialogue; faces cut by the frame edge or hidden by the caption, a hand or the phone; the ECUs S127/S131 (centring, what they add, whether a different framing would read better); colour casts on skin; broken hands/props; floating or sinking figures; wrong view (back view while facing camera, mirrored sides); continuity between consecutive shots (who holds the phone, which hand, bags, positions, screen direction) and from scene 04's last shot S120 into S121 (look at the last second of ${OUT}/sc04_draft.mp4).` },
  { key: 'sound-timing', dir: `${RV}/snd`,
    task: `Review SOUND, CAPTIONS, TIMING and MOTION for the whole scene. (1) For every sound event placed by mix_sc05.py / listed in mix_sc05_report.json (vibration buzz, ring, call connect, signal break-up, call drop tone, footsteps, etc.), find its time and check the picture at that moment (extract a frame or two at 240x427 and look) shows the matching action -- list mismatches with the offset in frames. Check narration clarity over effects in the 0.5-4 kHz band at the loudest effect moments, ducking pumping in pauses (the builder admits ~7 dB p95 from music onsets), clicks, hard cut-offs or silence gaps at cuts, the join with scene 04 (music dip) and footstep cadence against the gait cycle. Check that the daughter's filtered phone voice is intelligible and distinct from the narrator. Check the clip audio equals the mix (lag, level). (2) Captions: compare the burned captions with the narration timing: any missing line (the first line แล้วโทรศัพท์ก็สั่น must show), early or lingering captions, captions over the phone inserts' own text. (3) Motion pops: per shot, mean absolute difference between consecutive raw frames (360x640, numpy, nice); poses move on twos, so compare like with like; flag spikes far above that shot's median (excluding the first frame), look at frames around each spike and say whether it is a real pop (one-frame view switch on a big figure, arm or expression snapping with the mouth level, prop popping in, flicker) or intended motion. Also scan for black, frozen or flash frames. Check lip-sync roughly: mouth open frames vs voiced audio for the on-screen speaker in S124, S127, S130, S131.` },
]

const LENS_SCHEMA = {
  type: 'object',
  properties: {
    shots: { type: 'array', items: { type: 'object', properties: {
      shot: { type: 'string' }, verdict: { type: 'string', enum: ['ok', 'minor', 'must_fix'] },
      problem: { type: 'string' }, when: { type: 'string' }, fix: { type: 'string' }, evidence: { type: 'string' } },
      required: ['shot', 'verdict', 'problem', 'when', 'fix', 'evidence'] } },
    global_notes: { type: 'array', items: { type: 'string' } },
    not_checked: { type: 'array', items: { type: 'string' } },
  },
  required: ['shots', 'global_notes', 'not_checked'],
}
const VERIFY_SCHEMA = {
  type: 'object',
  properties: {
    confirmed: { type: 'array', items: { type: 'object', properties: { shot: { type: 'string' }, problem: { type: 'string' }, fix: { type: 'string' } }, required: ['shot', 'problem', 'fix'] } },
    downgraded: { type: 'array', items: { type: 'object', properties: { shot: { type: 'string' }, problem: { type: 'string' }, reason: { type: 'string' } }, required: ['shot', 'problem', 'reason'] } },
  },
  required: ['confirmed', 'downgraded'],
}

phase('Review')
const results = await pipeline(
  LENS,
  (l) => agent(`${CONTEXT}\nYour review folder (create it; write only there): ${l.dir}\nTASK: ${l.task}`, { label: `review:${l.key}`, phase: 'Review', schema: LENS_SCHEMA }),
  (r, l) => {
    if (!r) return null
    const must = r.shots.filter(s => s.verdict === 'must_fix')
    if (!must.length) return { lens: l.key, review: r, verify: { confirmed: [], downgraded: [] } }
    return agent(`${CONTEXT}\nYour folder (write only there): ${l.dir}/verify\nTASK: you are a skeptic. Another reviewer marked these findings MUST FIX before the final render. For each one, look at the evidence yourself (extract the frames or measure the sound again) and try to show it is NOT a real problem, or only minor (not worth re-rendering), or that the proposed fix is wrong. Keep only findings you can confirm with your own eyes or measurements; for each confirmed one give the best concrete fix.\nFindings: ${JSON.stringify(must)}`,
      { label: `verify:${l.key}`, phase: 'Verify', schema: VERIFY_SCHEMA })
      .then(v => ({ lens: l.key, review: r, verify: v }))
  },
)
return results.filter(Boolean)
