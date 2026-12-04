# Scene 04 (S098-S120) draft -- progress

P = /tmp/claude-0/-home-user-github-commit-quest-v2/94b8b382-ecfe-5ec4-8832-97f03dd08322/scratchpad/dz09

## State (12-04)
- Shot modules: ep1/shots/sc04/s098.py .. s120.py (23), library sc04_lib.py (loads sc03_lib.py unchanged), phone2d.py (C1 helper).
  Locations: CAB stage (S098-S110, exteriors via prep_cab ext=True), UND stage (S111-S117, S119), C1 drawn (S118, S120).
- Cut: ep1/pipe/cut/sc04.json (1284 f = 53.5 s), mouth_sc04.json, sc04.cfg.json.
- Sound: ep1/audio/sc04/mix_sc04.py (+ sfx_synth4.py) -> mix_sc04.wav, mix_sc04_report.json (narration on top: see report).
- Test stills: wk4/vt_s4a (round 1), vt_s4b (2), vt_s4c (3), vt_s4d + vt_s4e (4-5, S105 / S113 / S115).
  Fixed after round 1: S104 camera (was 0.5 D from Kong's face), S105 / S106 cameras (were inside the traffic jam: the jam
  is cleared only for x < -12 within 9.5 D of s=194), S111 crane height.  Round 2-3: S100 exposure, S102 radio framing +
  key light, S103 reframe, S104 flare light, S106 higher, UND close-ups rescaled (world unit D = 0.6 m), S113-S116 cameras.
  Round 4-5: S105 low camera from the cleared lane (truck + horde + flare arc in frame, spark trail on the flare),
  Praew's talking mouth "o" in S113 (dismay) and "e" in S115 (grave) instead of the smiling D shape.
- Full draft render DONE (12-04 06:38-08:30, two workers, logs wk4/r04_w0.log + r04_w1.log): 1284 / 1284 frames in
  ep1/pipe/out_sc04/draft_360x640/sc04/, 12228 CPU s logged (9.5 CPU s / frame; A 10.1, B 10.4, C1 0.1).
- Conform DONE (08:42): out/sc04_draft.mp4 (720x1280, 24 fps, 1284 f = 53.5 s, film f 4865-6149, -14.0 LUFS, true peak
  -2.2 dBTP encoded), out/sc04_draft_sheet.png (one row per shot).  Log wk4/finish_sc04.log.
- Final render NOT started (on purpose).  Estimate: 18-20 CPU h (A 674 f, B 517 f, C1 93 f; from the hook's final/draft ratios
  and from scene 02's measured per-class finals), about 5 h wall on 4 workers.
- Weak shots in the draft: S100 / S103 (Kong from behind, no face), S105 (the flare is small at phone size), S111 / S112
  (small figures on the stairs / under the deck).

## Resume commands
    cd $P/wk4 && DZ09_LOOK2=1 python3 vtest.py --scene sc04 --jobs jobs_s4b.json --out vt_s4b --loc CAB      # test stills
    cd $P/ep1/pipe && DZ09_LOOK2=1 DZ09_EP1_OUT=$P/ep1/pipe/out_sc04 python3 run_ep.py --scene sc04 --tier draft --size 360x640 --worker 0/2
    cd $P/ep1/pipe && DZ09_LOOK2=1 DZ09_EP1_OUT=$P/ep1/pipe/out_sc04 python3 run_ep.py --scene sc04 --tier draft --size 360x640 --worker 1/2
    cd $P/ep1/pipe && DZ09_EP1_OUT=$P/ep1/pipe/out_sc04 python3 run_ep.py --scene sc04 --tier draft --size 360x640 --status
    cd $P/ep1/audio/sc04 && python3 mix_sc04.py
    cd $P/ep1/pipe && DZ09_EP1_OUT=$P/ep1/pipe/out_sc04 python3 finish_ep.py scene --scene sc04 --tier draft --size 720x1280 --base-size 360x640 --ass ../audio/captions_ep1.ass --out $P/ep1/pipe/out/sc04_draft.mp4
    python3 $P/wk4/rows_sheet.py $P/ep1/pipe/cut/sc04.json $P/ep1/pipe/out/sc04_draft.mp4 $P/ep1/pipe/out/sc04_draft_sheet.png
(each render as a tracked background task; at most 2 render processes; renders resume where they stopped)

## v2 (12-04, from the independent review out/review_sc04/review_result.json; extract wk5/review_sc04_confirmed.txt)
Rules: shot files + mix_sc04.py only; sc03_lib.py / sc04_lib.py untouched; caption y 900 locked; at most 2 tracked render
processes of mine, machine total at most 4 (count: pgrep -fc 'run_ep.py|run_hook_v5.py|vtest.py|depth_wrap.py'); render into
out_sc04.  Re-check each review item before changing code.  Look decision PENDING (depth test): no light-dependent changes.
Must-fix now (staging / pose / caption / sound):
- [ ] S102 props stay in frame, no whip: lock camera; cutter / crowbar / pouch in frame with the gloves on them; Praew's gloves in.
      Also the per-worker accumulation bug (frame() uses += on cutter / crowbar locations).
- [ ] S103 Kong must not vanish for 16 f (the facing flip at T_WIN); show his face at least once.
- [ ] S100 staging only: Kong's face front or 3/4; no huge head flying past the lens.
- [ ] S107 wing mirror over Tos's mouth; actors show through the closed crew door at k0-k4.
- [ ] S108 snag / tear / cut readable; hand and cuff stay in frame.
- [ ] S109 one-frame triple switch (arms, face, head): ease or split.
- [ ] S111 establish the way down (stair, gate, sign).
- [ ] S113 (mix) voice cut off hard at 41.27 s: sentence-end fades.
- [ ] S114 caption over Kong's mouth: reframe or small talk mouth.
- [ ] S116 clamped hand on the red cuff under the caption: reframe.
- [ ] S117 caption on James's mouth for the whole line, helmet cut: reframe.
- [ ] S119 lit phone under the caption band; screen lights his face from below, head tilted into the chest.
- [ ] S120 thumb crosses the avatar's mouth.
- [ ] Sound (as sc03 v3): ducking pumps (40 in 53.5 s); short hits on their own bus; limiter one-sample gain steps (smooth);
      footstep cadence; S104 flare-catch sound 2 f early (review: T_CATCH 0.42 -> 0.40 so light + shake land on the pop).
Minor, if cheap: S099 crack readability, S101 tools set-up, S110, S112, S115, S118.
Light items (were deferred; coordinator 12-04: the depth recipe is NOT adopted, do them now in look2 as production renders,
keep DOF and the post LEVELS, no new hard keys): S104 flare light makes Kong's eye look infected; S105 / S106 flare
readability and decoy; S100 cab key.  A second look test (wk5/depth_test_night) may later change the cast's drawing / glow
at final render; staging stays valid.  Process count now: pgrep -fc '[r]un_ep.py|[r]un_hook_v5.py|[v]test.py|[d]epth_wrap.py|[n]ight_wrap.py|wk5/depth_test_night'.
Deliver: out/sc04_draft_v2.mp4 + sheet + v1|v2 before/after pairs + LUFS/TP; SendMessage main; then no further full
re-render until the look decision.

### v2 state (12-04, written while the re-render waits for render slots)
Checked on stills (wk5/vt_c1..c6, vt_u1; probe wk5/probe.py + wk5/pr/pick.py):
- S100: camera inside the glass right of the interior mirror (cab-local (0.60,1.75,3.28), 22 mm, crab -0.18 with the pan):
  Kong's face FRONT at k0, he turns and climbs away (head only recedes), pan to the shutter reveal.  (The first v2 camera
  (0.20,2.05,3.40) was OUTSIDE the raked windscreen (glass at y 1.83 for z 3.4) behind the mirror: rain drops + grey blob.)
  Soft cab key (0.30,1.30,3.50) 35 W r 0.45, inside the glass.  Front seat backs still frame the end (review: downgraded).
- S102: (a) 30 mm, aim z 2.20, lift 0.10: glove + strap + LEDs (above the band) in frame all insert; (b) ok; (c) glove from
  the right, fingertips at the knob's side (TIP_C / R_C), knob + white index + LED clear; (d) both blue gloves in.
- S103 SIGN -1: face at k24.  S104 flare in his LEFT hand, LIT_HAND (0.14,-0.06), angle 28: no red on the eye.
- S105 lands at (0.64,0.84) and skids, below the band.  S106 camera over the jam (cab lane), decoy reads, stayers in.
- S107 mirror hidden in S107 (and S110 for Praew); cab.exterior(True) in prep_cab restores it every other shot.
- S109 blink window = two on-twos steps around T_EXPR: arms k20->22, face k22->24 (no one-frame triple switch).
- S120 thumb at 50 deg, path 0.03-0.08 lower: tip wipes drop B on the lower left cheek, body stays below the smile.
Mix v2 (mix_sc04.py, run): take fades (50 ms raised cosine at each take's last sample, 4 ms in), duck on a 0.7 s held
envelope (40 ms / 0.3 s), HITS bus (-13 dB, mid band carved 15 dB only under words, thumps on slams), footsteps on the
gait8 contacts (S107 3 + stop, S110 Tos 4 + 2 soft each for the others, S112 23 = four walkers all through the shot),
S100 shutter sounds moved to T_GRAB 1.38, S102 knob clicks over the k4-k20 turn, radio static removed, S113 velcro ->
rustle, S103 monitor beep + S107 glass crunch (review: planned, missing), limiter min-filter + box average.
Report: voice/bed overall 23.7 dB, window min 14.0; with hits 21.2 / 6.1 (speech band 0.3-8 kHz >= 16.9 dB in the worst
windows: the hits' lows); bed rise in word gaps median -0.2 dB, p95 4.3 (a music accent at 26.35 s, the S100 shutter);
limiter max -5.6 dB (voice peaks, as v1 -5.2); mix -12.9 LUFS, TP -1.4.
Re-render: wk5/slot_run.sh waits for a free slot (machine total 4); CAB shots S103-S110 + S120 first (log wk5/r04v2_a.log),
then S100, S102, S111, S114, S116, S117, S119 after their stills.  run_ep purges a shot when its code hash changes.
