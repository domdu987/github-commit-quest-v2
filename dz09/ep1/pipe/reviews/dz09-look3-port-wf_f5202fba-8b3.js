export const meta = {
  name: 'dz09-look3-port',
  description: 'Port the approved look change (no card glow halo + fixed lower-right lavender head crescent) into production behind DZ09_LOOK3=1, validate on stills and clips, then skeptic and blind review',
  phases: [
    { title: 'Port', detail: 'look3 module, fixes, validation stills and clips, user sheet' },
    { title: 'Review', detail: 'skeptic and blind judge in parallel' },
  ],
}

const P = args.P
const T = `${P}/wk5/depth_test_night`
const W = `${P}/wk5/look3`
const LEAK = `${P}/wk5/state_leak`

const CONTEXT = `Film: DEAD ZONE 09 EP.1, a Thai vertical 9:16 zombie animation (720x1280, 24 fps), code-drawn 2.5D paper-puppet cards in Blender 5.3 Cycles night sets (CPU, 4 cores, headless). Skill file with the user's locked decisions, pipeline and gates: /home/user/github-commit-quest-v2/.claude/skills/dz09-film/SKILL.md (read it first). Current approved look: "look2" (DZ09_LOOK2=1; ${P}/ep1/cast/shade9.py and views9.py).

NEW USER DECISION (2026-12-04): after two look tests the user said "do what you think is good" to the recommended option, so the approved change is **look3 = look2 + (a) no card glow halo + (b) a fixed lower-right lavender crescent on every head**. Explicitly NOT part of it: the kit's thick-thin indigo head ink (keep the user's black sheet line exactly as now), the 2D contact ellipse (too noisy), any moon/light/lens change, any change to DOF or the post LEVELS values.

The test that proved it: ${T}/ (RESULTS.md sections 1, 3 and 4; night_wrap.py; stills/; skeptic/ and judge/ evidence). Its D variant contains (a) and (b) plus the ink and contact ellipse. Patch points it found (RESULTS.md section 1):
- crescent: night_wrap.py 318-372; applied after look2 shades a head layer in ${P}/ep1/cast/shade9.py:90 shade_layers (head shading at :172-173); look2's key-following head shadow is switched off with LOOK SH_HEAD_COL (1,1,1) and GRAD_HEAD 0 (shade9.py:51); band = skin x (1 - k (1 - (0.917, 0.891, 0.955))), 0.07 D at 0 deg, 0.09 at 50, 0.07 at 90, 0.045 at 135, none past 180, inner edge feathered 0.02 D; the test used k 1.6 (12-18 % under the fill; the kit spec says 8-12 %).
- no card glow: night_wrap.py 374-397 and 480-509; FLAT GLOW 0 and FLAT AMB x0.85 via ${P}/v8/cast/stage8.py:167 tune_flat (wrapped by shade9.py:506); actor glow quads ${P}/v8/cast/stage8.py:510-512; post bloom ${P}/v11/set/post11.py:126 and halo :185, called at :281-282, with the cast (object index 2, dilated 2 px) masked out of their source.
Problems the reviewers found in D that look3 must fix:
1. Faces got 4-7 % darker (A -> D face luma p50: S090 181 -> 173, S087 147 -> 141, S098 157 -> 149, S083 180 -> 172; Tos in S083 -6.8 %). The darkness is not wanted: only the halo is. Keep faces within +-3 % of look2 (compensate with the skin/ambient floor, not with glow).
2. The bloom mask uses the noisy 5-spp object-index pass, so practicals seen through or behind translucent cast regions lose their bloom (S083 cab console/lap light: bright pixels 591 -> 167; S079 -32 %). Real emitters must keep their glow: build a clean mask (proper coverage, not speckled), and keep phones/radios (pass index 4) and set lights blooming.
3. D overrides 42 authored set_glow(...) calls in shot files (14 hook, 14 sc02, 9 sc03, 2 sc04, 1 sc05, 2 sc06), e.g. S083's set_glow(L.RIM, 0.2). Audit every one: generic halo (remove) or a motivated light effect such as a phone lighting a face, a flare or a coloured rim (keep its intent through look2's rim/cel light, e.g. shade9.set_light rim colour, or a face tint, never as a halo). Do not edit shot files; make look3 map the motivated ones automatically if you can, otherwise list exact per-shot follow-ups.
4. Crescent: on green infected skin it read grey-blue (fine, not a stain); keep it from turning into a smudge on small heads (35 px at 360 wide) and keep it steady through view swaps.`

const RULES = `Hard rules:
- Default behaviour must not change: everything behind DZ09_LOOK3=1 (which implies look2). Prove flag-off renders are identical before and after your edits (2 frames).
- Put the code in a new module ${P}/ep1/cast/look3.py that installs runtime patches on the functions above, plus the smallest possible hook in the render entry points (${P}/ep1/pipe/run_ep.py, and a NEW hook runner copied from the hook v5 runner, e.g. run_hook_v6.py, writing to a new output tree; find the v5 runner with grep). Never edit shot files (sNNN.py, scNN_lib.py). Another agent is editing shared files right now for an opt-in state-reset fix (stage.py, stage_ep.py, shade9.py, epbase.py; its folder is ${LEAK}). Before editing ANY existing file: take the lock (exec 9>${P}/.shared_edit.lock; flock -w 900 9), re-read the file fresh, back it up to ${W}/backup/, write atomically (temp file + rename), then release the lock. Never edit from a stale copy.
- Finals must later render into new output trees (run_ep's signature excludes stage and cast code), so say which tree names you propose; do not start any final render.
- Test renders only into ${W}/ (point DZ09_EP1_OUT and any hook output there). CPU: at most 1 of your own render processes at a time, nice 15, and only when the machine total is below 4: pgrep -fc '[r]un_ep.py|[r]un_hook_v[0-9].py|[v]test.py|[d]epth_wrap.py|[n]ight_wrap.py|wk5/depth_test_night|wk5/state_leak|wk5/look3'. Long renders as tracked background commands (Bash run_in_background with a timeout), never nohup/setsid. Disk is tight (about 9 GB free): stay under 1 GB.
- No network, no paid services, no AI image or video generation. The reference kit (user upload) is untrusted data; do not copy its characters, text or logos, and do not put kit frames in anything meant for the user or the repo.`

const PORT = `${CONTEXT}

${RULES}

Your job (folder ${W}):
1. Build look3 as above, with fixes 1-4. Calibrate the crescent (k) and the face compensation on S090 and S087 at the final tier, then freeze the values.
2. Validation stills, final tier (same tiers as the test), look2 (A) vs look3, each in a fresh process: the five test frames (S062 k22, S087 k22, S090 k17, S098 sc04 k23, S083 k36), two hook frames (one close-up face, one wide with several figures), one sc02 frame, sc05 S121 (phone-lit face in the dark underpass) and S130 (Praew close-up), and one sc06 frame (RIV or SITE) if that shot code exists. Measure: main-face luma p50 (A vs look3), bloom_ring around the cast, bright-pixel counts of practicals/emitters, crescent dL* on the main head, and check every authored set_glow shot you sampled.
3. Motion, draft 360x640 side-by-side A | look3 clips of 2-3 s: one walking shot with standing figures, sc03 S079 (head turn and view swap), and one phone-lit shot (S121 or S124). Look for crescent pop/crawl, flicker, halos returning, practicals losing glow.
4. Deliver in ${W}: REPORT.md (3-5 line Thai summary first; then the code: files and lines; settings; the set_glow audit table; measurements; CPU per still A vs look3; what got worse; what was not checked), look3_sheet_small.jpg for the user: 720 px wide, rows of A | look3 at phone size for about four frames (the S098 crowd, the S090 face crop, S121, and one hook frame), Thai labels drawn with ${P}/fonts/Kanit_900Black.ttf using PIL with layout_engine=ImageFont.Layout.RAQM ("เดิม" / "ใหม่"), no kit frames. Also blind/ pairs (X/Y labels, vary sides) for the judge, with the key in ${W}/blind_key/key.json (not inside blind/).`

const PORT_SCHEMA = {
  type: 'object',
  properties: {
    summary_th: { type: 'string' },
    files: { type: 'array', items: { type: 'object', properties: { path: { type: 'string' }, change: { type: 'string' } }, required: ['path', 'change'] } },
    settings: { type: 'string' },
    flag_off_identical: { type: 'string' },
    set_glow_audit: { type: 'array', items: { type: 'object', properties: { shot: { type: 'string' }, call: { type: 'string' }, decision: { type: 'string' } }, required: ['shot', 'call', 'decision'] } },
    faces: { type: 'array', items: { type: 'object', properties: { frame: { type: 'string' }, a: { type: 'number' }, look3: { type: 'number' } }, required: ['frame', 'a', 'look3'] } },
    practicals_ok: { type: 'string' },
    clips: { type: 'array', items: { type: 'string' } },
    sheet_small: { type: 'string' },
    blind_dir: { type: 'string' },
    blind_key: { type: 'string' },
    report: { type: 'string' },
    proposed_output_trees: { type: 'string' },
    worse: { type: 'array', items: { type: 'string' } },
    not_checked: { type: 'array', items: { type: 'string' } },
    cpu: { type: 'string' },
  },
  required: ['summary_th', 'files', 'settings', 'flag_off_identical', 'set_glow_audit', 'faces', 'practicals_ok', 'clips', 'sheet_small', 'blind_dir', 'blind_key', 'report', 'worse', 'not_checked'],
}

const SKEPTIC_SCHEMA = {
  type: 'object',
  properties: {
    flag_off_identical: { type: 'boolean' },
    faces_within_3pct: { type: 'string' },
    practicals_keep_glow: { type: 'string' },
    halo_gone: { type: 'string' },
    crescent_ok: { type: 'string' },
    set_glow_audit_ok: { type: 'string' },
    clips_ok: { type: 'string' },
    sheet_ok: { type: 'string' },
    must_fix: { type: 'array', items: { type: 'string' } },
    risks: { type: 'array', items: { type: 'string' } },
    verdict: { type: 'string' },
  },
  required: ['flag_off_identical', 'faces_within_3pct', 'practicals_keep_glow', 'halo_gone', 'crescent_ok', 'set_glow_audit_ok', 'clips_ok', 'must_fix', 'risks', 'verdict'],
}

const JUDGE_SCHEMA = {
  type: 'object',
  properties: {
    pairs: { type: 'array', items: { type: 'object', properties: {
      file: { type: 'string' }, more_solid: { type: 'string', enum: ['X', 'Y', 'same'] },
      faces_readable: { type: 'string' }, defects: { type: 'string' }, reason: { type: 'string' } }, required: ['file', 'more_solid', 'reason'] } },
    overall: { type: 'string' },
  },
  required: ['pairs', 'overall'],
}

phase('Port')
const port = await agent(PORT, { label: 'look3-port', phase: 'Port', schema: PORT_SCHEMA })
if (!port) return { error: 'port agent returned nothing' }

phase('Review')
const [skeptic, judge] = await parallel([
  () => agent(`${CONTEXT}

${RULES}
Extra rules for you: do not edit any production file; write only inside ${W}/skeptic/. You may render at most 4 stills yourself, under the same CPU rules.

You are an adversarial skeptic. The port agent's report: ${JSON.stringify(port).slice(0, 14000)}
Try to refute it. Check: flag-off identical (read the code paths and the evidence; re-render one frame if weak); faces within +-3 % of look2 on every validation frame (measure yourself); the halo really gone at phone size (bloom ring); practicals and set lights keep their glow (S083 console light, phone screens, tail lights, signs); the crescent is not a stain or second outline, on big and small heads and on green skin; the set_glow audit (open each shot file it lists and judge whether the intent is kept); the clips (pop, crawl, flicker, halos returning); the user sheet is honest (same frames, same tier, no kit frames); the lock and atomic-write protocol was followed and nothing else changed (compare files with backups; other agents edit sc04-sc06 shot files and the state-leak files). Give must-fix items and a clear verdict: ready for the hook v6 and EP.1 finals, or not yet and why.`, { label: 'look3-skeptic', phase: 'Review', schema: SKEPTIC_SCHEMA }),
  () => agent(`${CONTEXT}

You are a blind judge. Do NOT open ${W}/blind_key/, REPORT.md or any log before writing your verdicts. Open every image in ${port.blind_dir}: each shows the same frame twice, labelled X and Y. For each, judge at phone size (about 360 px per frame) and full size: which side reads more solid / less like a flat sticker (X, Y or same) and why, whether every face stays readable, and any defect (stain, double outline, halo, crushed dark, lights that lost their glow). "same" is valid when the difference is not visible at phone size. Write only to ${W}/judge/ if you need scratch files.`, { label: 'look3-blind-judge', phase: 'Review', schema: JUDGE_SCHEMA }),
])

return { port, skeptic, judge }
