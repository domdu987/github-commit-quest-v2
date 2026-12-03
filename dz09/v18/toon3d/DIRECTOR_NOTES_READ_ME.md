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
