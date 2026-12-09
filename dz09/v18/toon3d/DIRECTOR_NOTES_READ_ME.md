# Director notes on the 17:18 work-in-progress stills (read before checking or rendering the clip)
Seen beside the sheet's Kong (ref/kong_sheet_2x.png). Must be fixed before the 10 s clip:
1. HEAD TOO SMALL. Sheet: head (without hair) is about 1/3.2 of total height and wider than the torso. WIP: about 1/5.5.
   The big round head IS the design; scale head, hair and face up and shorten the legs/torso accordingly.
2. FACE TOO SMALL on the head: brows, eyes and smile should span about 60 % of the head width; brows thick and angled.
   Stubble as a dotted band along the jaw.
3. HAIR: sheet has big chunky spikes rising well above the head with an asymmetric fringe; WIP is a low cap with tiny bumps.
4. OUTLINE: the sheet's ink line is bold (about 5-6 px at 1280 px frame height for a full figure filling 70 % of the frame);
   WIP is thin. Inner lines on the vest (collar, placket, pockets, band edges, belt, thigh pockets) are missing.
5. SIDE AND BACK-45 VIEWS: the face decal shows as a dark smear at the side of the head and the eye sits on the edge; the face
   must fade out cleanly toward the side so no partial features hang on the silhouette.
6. COSTUME: RESCUE chest plate much larger and readable; radio on the shoulder strap with antenna; backpack straps visible
   from the front; belt with buckle; cargo pockets and a holster on the thigh; boots chunkier. Trousers are dark grey on the
   sheet, not pure black, so their inner lines show.
7. Figure fills only about 45 % of the frame in the stills: frame proofs so the figure fills about 80 % of the height.

## USER DECISIONS 2026-12-03
- Set look: the user chose the ORIGINAL hook lighting ("เอาแสงเดิม"): blue rainy night, city skyline, street lamps, green exit signs, jammed traffic with tail lights. The violet/neon relight with big billboards ($T/film) is REJECTED (he asked "did the set get worse?"). Work in look H ($T/film_b).
- Character: "ตัวละครดี" (the 3D toon Kong is good), but in the phone shot the FACE (hard shadow splitting the face, features sliding on the head turn) and the ARM (phone not at ear, ballooning sleeve, arm vanishing) are wrong: fix before anything else.
- Still open: whether the whole film switches from paper puppets to this 3D style (not decided by the user yet).

## USER DECISION 2026-12-03 (later the same day)
- After testing Grok video restyle (result in dz09/aitest/restyle/: clothes and background change every ~10 frames) the user said
  "วาดแบบเดิมแหละ" = go back to the ORIGINAL way: our own render with the 2.5D paper puppets (hook v4 + scene 02 stay as they are).
- The true-3D toon Kong (this folder) and the Grok restyle route are PARKED, not deleted. Do not continue them unless the user asks.
- User is short on usage limit: no sub-agent teams unless asked, short replies, long unattended renders are fine.
- User then said "ไม่ต้องใช้ ai ละ": no AI generation for picture/video (Grok, Meta, GPT, Gemini, image-to-3D). The planned browser test of
  those tools is CANCELLED. My reading (told to the user, not yet confirmed by him): the existing narration voice and music stay as they are.

## 2026-12-03 (later) — CORRECTION, supersedes the "3D parked / puppets resumed" sections above
- The user chose the TRUE-3D TOON STYLE (look H, "NEW 3D v2" column of hook3d/fix_before_after.png) for the film:
  "เอาแบบภาพที่คุณส่งมาล่าสุด ไม่ต้องแก้ตัวละครแล้ว ทำ ep1 ให้จบ". Characters and costumes are LOCKED as they are
  (default Kong, costume2 for cast/extras). Do not redesign. Finish EP.1 (5:39.88, 8,157 frames) in this style.
- Still in force: NO AI generation of picture/video; no paid/network calls by workers; the user's usage limit is tight —
  one worker per step, short reports, no side tracks; show a rendered clip, not plans.
- Order: hook (g0-1279) draft -> final 720x1280 -> scene 02 in 3D -> scenes 03-06.

## 2026-12-03 (evening) — FINAL DECISION: EP.1 is made in 2.5D PAPER PUPPETS. 3D IS PARKED.
- User, after seeing the 3D hook draft and the time comparison: "ทำ 2.5D ดีกว่า". Reason: hook v4 + scene 02 v1 (2:07 of
  5:40) are already finished as puppets; 3D would redo them and need new 3D characters for scenes 03-06.
- The 3D final render of the hook was stopped (partial frames in hook3d/out/final_720x1280). Keep the 3D code; do not
  continue it unless the user asks.
- Still in force: no AI generation of picture/video; no paid/network calls by workers; usage limit is tight.
- Next: scenes 03-06 with the puppet pipeline (skill dz09-film), one scene at a time, show a clip after each.

## 2026-12-04 — user: "ผมว่าเจนวิดีโอ ai ผ่าน grok ดีกว่า" (AI video through Grok is better)
- AI video IS allowed again, through the USER'S OWN Grok app (his subscription). We have no Grok access; fal costs money
  (balance was empty) -> no paid calls without his explicit go-ahead.
- Plan: our renders (puppet hook v4 finals; drafts for later scenes) are the motion guide; he restyles per shot in Grok
  (video-to-video), we conform: trim to shot length, our narration/music/captions, paste back in-picture Thai text if garbled.
- First test: hook S01-S06 (12.6 s) from aitest/restyle/hook_shots + PROMPT. Judge before doing the rest.
- Puppet hook v5 render (look2) kept running as the fallback.

## 2026-12-04 02:5x UTC — user: "เอาแบบเดิม ไม่เจนวิดีโอล่ะ วาดต่อเลย" -> NO Grok / NO AI video. Back to drawing.
- Read as: the 2.5D paper-puppet film with the approved NEW LOOK (look2: shade9 + views9, DZ09_LOOK2=1), as chosen on
  2026-12-03 ("ทำ 2.5D ดีกว่า", "เอาแบบใหม่"). 3D (v18/toon3d) and Grok are parked again. (If the user says he meant
  the 3D model, switch back; 3D hook finals exist for S01 81/81, S02 ~19/57.)
- ENVIRONMENT FACT: the container is reclaimed a few minutes after the session goes idle; detached (setsid/nohup)
  renders die then (hook v5 died 2026-12-03 20:17 at 452/1280). Long renders must sit under a tracked background task
  (run_in_background, <= 2 h, relaunched) or an active agent.
