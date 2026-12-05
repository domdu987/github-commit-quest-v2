export const meta = {
  name: 'dz09-state-leak-fix',
  description: 'Find and fix state that leaks between shots in one render process (lamp, light override, shadow linking, hidden or moved props) behind an opt-in flag, prove it, audit every shot, then a skeptic check',
  phases: [
    { title: 'Fix', detail: 'map leaks, opt-in reset, validate, audit every shot' },
    { title: 'Verify', detail: 'independent skeptic re-checks the fix and hunts remaining leaks' },
  ],
}

const P = args.P
const K = args.K
const W = `${P}/wk5/state_leak`

const CONTEXT = `Film: DEAD ZONE 09 EP.1, a Thai vertical 9:16 zombie animation rendered with Blender 5.3 Cycles on CPU (4 cores, headless). Shots are Python modules that stage code-drawn 2.5D puppet cards in shared 3D sets; one render process renders many shots in a row (workers split a scene with --worker i/n). Skill file with the user's locked decisions and the pipeline: /home/user/github-commit-quest-v2/.claude/skills/dz09-film/SKILL.md (read it first; the look is "look2", DZ09_LOOK2=1).

The bug: state set by one shot survives into the next shot rendered by the same process, so a frame depends on render order.
Known so far:
- Stage.begin() (${P}/v10/film/stage.py:716) does not reset the set's single work lamp; Stage.lamp() is at :666. A shot that does not call F.lamp() inherits the previous shot's lamp. Only 9 of 39 sc02 shots call F.lamp().
- shade9.OVERRIDE (${P}/ep1/cast/shade9.py:63, set_light :68, clear_lights :73) is module-level and begin() never clears it.
- Shadow linking: Stage.shadows() (stage.py:680); cab shots never call F.shadows(), so proxies keep the light linking the previous shot left.
- The ep1 wrapper begin() (${P}/ep1/pipe/stage_ep.py:46) only resets pitch and the walk lock.
- Suspected, not yet checked: shots that hide or move set objects (sc03 S080 hides a billboard; S086 moves the jam cars and a box truck out of shot) may leave them hidden or moved for the next shot; also camera data, world, post/compositor values, materials, view-layer or visibility flags, other module globals.
- Evidence: hook S11 flickered at 6-frame seams because of the inherited lamp; it was fixed by re-rendering with S10 first. Tools: ${K}/seam_check.py, ${K}/s11fix_check.py.
Renderer entry points: ${P}/ep1/pipe/run_ep.py (scenes sc02-sc06, --scene, --shots, --frames, --tier, --size, --worker, --force; output root from DZ09_EP1_OUT) and the hook runner in ${P}/v10/film/ (run_hook_v5.py). Shot helpers in ${P}/ep1/pipe/epbase.py, ep2d.py, epcommon.py. Existing draft frames to compare with: ${P}/ep1/pipe/out_look2/ (hook v5 and sc02), ${P}/ep1/pipe/out_sc03v2/draft_360x640/sc03/, ${P}/ep1/pipe/out_sc04/draft_360x640/sc04/, ${P}/ep1/pipe/out_sc05/draft_360x640/sc05/ (check what actually exists; some trees hold only manifests).`

const RULES = `Hard rules:
- Other agents are rendering and editing right now (scene 04 v2 fixes, scene 06, a look test). The DEFAULT behaviour must not change at all. Put every behaviour change behind an environment flag DZ09_STATE_RESET=1 (default off). Prove default-off is unchanged: render the same 2 frames with the flag off before and after your edit and show they are bit-identical (or identical up to Cycles noise with the same seed; say which).
- Edit only shared pipeline/stage/cast code (stage.py, stage_ep.py, shade9.py, epbase.py and the like), never any shot file (sNNN.py, scNN_lib.py): those belong to the scene builders. If a shot needs an explicit F.lamp()/F.shadows() or similar to keep its approved look, write that as a recommendation, not an edit. Before editing a shared file, copy it to ${W}/backup/ and write edits atomically (write a temp file, then rename) so a process starting mid-edit never reads a half file.
- No change to render signatures; no change to any output tree. Render your tests only into ${W}/ (set DZ09_EP1_OUT and any hook output root inside it).
- CPU: at most 1 of your own render processes at a time, nice 15, and only when the machine total is below 4: count with pgrep -fc '[r]un_ep.py|[r]un_hook_v5.py|[v]test.py|[d]epth_wrap.py|[n]ight_wrap.py|wk5/depth_test_night|wk5/state_leak' and wait if needed. Draft tier 360x640 for audits. Run long renders as tracked background commands (Bash run_in_background with a timeout), never nohup/setsid (detached jobs die when the container idles). Use the [x]pattern trick so pgrep does not match itself.
- Disk is tight (about 9 GB free): keep under 1 GB, delete scratch frames you no longer need.
- No network, no paid services, no AI image or video generation. Run Python with -I where it reads files you did not write.`

const FIX = `${CONTEXT}

${RULES}

Your job (work folder ${W}, create it):
1. Map every piece of state that can leak between shots in one process. Read the code; then prove the main ones by rendering: a known leaker followed by a victim in one process versus the victim alone in a fresh process. Candidates to try: hook S10 -> S11; sc03 S080 -> S081 (billboard); sc03 S086 -> S087 (moved cars/truck); an exterior shot -> a cab shot (shadow linking); a shot that calls shade9.set_light -> one that does not.
2. Implement the opt-in reset (DZ09_STATE_RESET=1). Prefer a generic, robust approach: snapshot the set's state once after the set is built (object transforms, hide_render/hide_viewport, light data, light/shadow linking collections, world, camera data, the post/compositor values the shots change, module globals like shade9.OVERRIDE) and restore it at every begin(), rather than resetting a hand-picked list. Keep it cheap per shot.
3. Validate: with the flag on, each victim rendered after its leaker in one process must match the victim rendered alone in a fresh process; with the flag off the bug must still reproduce (so the test really tests something). Default-off must be unchanged (see rules).
4. Audit: with the flag on, render the middle frame of every shot of the hook and scenes 02-06 that has frames to compare with (one process per scene is fine, since the reset makes shots independent), and compare with the existing draft frame of the same film frame. List every shot that differs beyond noise, with a side-by-side PNG (existing | reset-on) and what changed (lamp, shadow, prop, override...). For each, recommend: keep the reset-on look, or add an explicit call in that shot so it keeps its approved look (name the call and value).
5. Write ${W}/REPORT.md: leaks found (file and line), the change (file and line), validation table, audit table, CPU used, what was not checked.`

const FIX_SCHEMA = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    flag: { type: 'string' },
    files_changed: { type: 'array', items: { type: 'object', properties: { path: { type: 'string' }, change: { type: 'string' }, backup: { type: 'string' } }, required: ['path', 'change'] } },
    leaks_found: { type: 'array', items: { type: 'object', properties: { state: { type: 'string' }, where: { type: 'string' }, proven: { type: 'boolean' } }, required: ['state', 'where', 'proven'] } },
    validation: { type: 'array', items: { type: 'object', properties: { case: { type: 'string' }, reset_on_matches_isolated: { type: 'string' }, reset_off_reproduces: { type: 'string' } }, required: ['case', 'reset_on_matches_isolated', 'reset_off_reproduces'] } },
    default_off_unchanged: { type: 'string' },
    audit_checked: { type: 'number' },
    audit_differs: { type: 'array', items: { type: 'object', properties: { shot: { type: 'string' }, what: { type: 'string' }, evidence: { type: 'string' }, recommendation: { type: 'string' } }, required: ['shot', 'what', 'recommendation'] } },
    report: { type: 'string' },
    cpu_s: { type: 'number' },
    not_checked: { type: 'array', items: { type: 'string' } },
  },
  required: ['summary', 'flag', 'files_changed', 'leaks_found', 'validation', 'default_off_unchanged', 'audit_checked', 'audit_differs', 'report', 'not_checked'],
}

const VERIFY_SCHEMA = {
  type: 'object',
  properties: {
    fix_correct: { type: 'boolean' },
    default_off_unchanged: { type: 'boolean' },
    validation_reproduced: { type: 'string' },
    remaining_leaks: { type: 'array', items: { type: 'string' } },
    audit_disagreements: { type: 'array', items: { type: 'string' } },
    risks: { type: 'array', items: { type: 'string' } },
    verdict: { type: 'string' },
  },
  required: ['fix_correct', 'default_off_unchanged', 'validation_reproduced', 'remaining_leaks', 'risks', 'verdict'],
}

phase('Fix')
const fix = await agent(FIX, { label: 'leak-fix', phase: 'Fix', schema: FIX_SCHEMA })
if (!fix) return { error: 'fix agent returned nothing' }

phase('Verify')
const verify = await agent(`${CONTEXT}

${RULES}
Extra rule for you: do not edit any production file at all; write only inside ${W}/skeptic/. You may render at most 6 stills yourself (same CPU rules).

You are an adversarial skeptic. Another agent claims to have fixed the state leak. Its report: ${JSON.stringify(fix).slice(0, 14000)}
Read its diff (compare the changed files with the backups it lists) and REPORT.md. Try to refute it:
1. Is the default (flag off) really unchanged? Read the code paths; check the before/after evidence; re-render one frame yourself if the evidence is weak.
2. Does the reset really cover everything a shot can change? Hunt for state it misses: object transforms and parenting, hide flags, materials and node values, light linking and shadow linking collections, world and film settings, camera data (lens, DOF, sensor), compositor/post values, view layer flags, Python module globals (shade9, raster caches, any dict/list at module level that shots write to), random seeds, frame-change handlers. For each candidate, say whether a shot actually writes it (grep the shot files) and whether the reset restores it.
3. Re-run at least two of its validation cases yourself (leaker then victim in one process with the flag on, versus the victim alone) and compare pixels.
4. Check the audit: pick 3 shots it says are unchanged and 2 it says differ, and confirm with the frames.
5. Performance: what does the reset cost per shot?
Give a verdict the director can act on: is it safe to switch DZ09_STATE_RESET=1 on for all finals, and what must happen first.`, { label: 'leak-fix-skeptic', phase: 'Verify', schema: VERIFY_SCHEMA })

return { fix, verify }
