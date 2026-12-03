# costume2: richer costumes for the toon-3D cast (additive layer)

Folder `v18/toon3d/costume2/`. Nothing outside this folder is changed: `toon3d.py`, `cast/cast3d.py` and everything else are
only imported. No network, no generated images: meshes by `t3_geom`, textures and decals drawn with PIL.

## The one call

```python
import sys; sys.path.insert(0, ".../v18/toon3d/costume2")
import costume2 as C2

crew = C3.Figure("crew", "crew");     C2.dress(crew, "crew2")       # young rescue worker
drv  = C3.Figure("driver", "driver"); C2.dress(drv, "driver2")      # zombie driver
kong = T3.Kong("kong", height=...);   C2.dress(kong, "kong_plus")   # OPTIONAL. Not dressed = the approved Kong, unchanged
ext  = C2.make("rider_a", "rider")    # extras: builds the stock cast3d extra (KITS[kit]["base"]) and dresses it
P    = C2.pose(ext, P)                # only needed for the umbrella kit ("salaryman"): puts that hand on the handle
```

`dress(fig, kit)` returns the figure. Call it once, right after building the figure and before `pose` / `bake`.
`make(name, kit, height=None, collection=None)` = build + dress. A figure that is not dressed is exactly what it was.

| kit | base figure | what it is |
|---|---|---|
| `crew2` | `C3.Figure(.., "crew")` | the unit's kit on the rookie |
| `driver2` | `C3.Figure(.., "driver")` | the salaryman who turned |
| `kong_plus` | `T3.Kong(..)` | optional upgrade of Kong (the default Kong stays as approved) |
| `rider` | `extra_rider` | delivery rider: helmet, visor, box with lid + reflective strip |
| `office_woman` | `extra_office_woman` | blazer, skirt, lanyard, handbag |
| `salaryman` | `extra_salaryman` | suit, glasses, umbrella, briefcase |
| `poncho` | `extra_yellow` | hooded rain poncho, rubber boots, shopping bag |
| `worker` | `extra_worker` | hard hat, hi-vis vest, tool pouch, lunch carrier |
| `student` | `extra_student` | school uniform: pleated skirt, socks, backpack, ribbon |
| `teen` | `extra_hoodie` | cap, hoodie, headphones, backpack |

## What `dress` does to the figure

* adds ONE skinned mesh `<name>_kit` and its ink shell (`fig.kit`; in `fig.objects` / `fig.hulls`, so `hide()`, `T3.sync`
  and the outline law treat it like the body). Parts are weighted like the surface they sit on (torso parts by
  `T3.w_torso`, limb parts by the limb's own elbow / knee blend, belt items on `hips` blended towards the thigh below the belt
  (`w_hang`, so the swinging thigh pushes them instead of passing through), hand-held bags on `hand.L/R`, the pack
  plate on Kong's `pack` bone), so every pose and every `t3_motion` motion works unchanged. `fig.kit_tags` lists
  `(part tag, first vertex, last vertex)`.
* swaps the top-garment texture image inside `fig.mat_top` (same UV layout as cast3d; new PNGs in `costume2/tex/`,
  never rewritten once written, packed into the scene). Kong's vest texture is not touched.
* figure-local edits of the figure it is given (never of the modules): vertex colours (zombie skin, bare legs under skirts,
  gloves, boots), a few rest positions (the driver's tie pulled down and twisted, his right forearm bared and thinned, the
  extras' puffed shoulder caps pulled in), the hair object (`crew2`: the crest rebuilt on the same 20 spike bones with a
  shorter fringe; helmets, hard hat, cap and hood replace the hair object, `fig.hair` still exists).
* `driver2` and `salaryman` replace `fig.face_fn` (decals cached in `costume2/tex/faces/`): speckled, veined #c4cdb2 skin
  with dark sockets and the bite; glasses drawn in the decal so they follow the face cheat.
* hand-held bags set `fig.grip[side]` (the default finger curl), exactly as `give()` does for props.

Limits: `dress` on an already dressed figure raises. Kits are built for the base named in the table; `kong_plus` expects
`T3.Kong`. The umbrella rides the chest bone (not the hand), so use `C2.pose` for that figure or the hand hangs free.

## Files

| file | what |
|---|---|
| `costume2.py` | the layer: `KITS`, `dress`, `make`, `pose`, the part helpers (`slab`, `tstrap`, `ring`, `coil`, `skirt`, `headwear`, ...) |
| `proof2.py` | `test <kit> [angles] [W H]`, `tests <kits..>`, `ba`, `lineup`, `walk`, `walkx [kits]`, `check [kits]`, `outline` (threads: env `C2_THREADS`, default 2) |
| `run_all.sh` | `ba`, `lineup`, `walk`, `check`, `outline` one after the other, logs in `out/log_*.txt` |
| `before_after.png` | BEFORE / AFTER front at the same scale + AFTER 3/4, back, action, for the rescuer, the driver, Kong / Kong plus |
| `lineup2.png` | Kong (current), Kong plus, rescuer, driver + 7 extras, true relative scale, both rows at one scale |
| `walk_stills.png` | the three principals mid-walk (motion library) + the driver in the seated poses of `cast_shots.py` |
| `walk_extras.png` | office woman, student, poncho at the walk frame where the check found the deepest leg / cloth contact |
| `out/checks2.json` | per part: slip against the body surface and new penetration through the walk / turn / idle (199 frames, every 2nd) |
| `out/outline2.json`, `out/outline_weights.json` | ink width transects and the outline weights of each kit |
| `out/ba_cost.json` | wall and CPU seconds of every panel of `before_after.png`, vertex counts |

## Measured (run of 2026-12-03, 2 threads, 432x760, 96 spp, studio of Kong's turnaround)

* Cost per still, front view, CPU s before -> after: rescuer 26.9 -> 29.0, driver 25.7 -> 26.8, Kong 31.8 -> 30.1 (Kong plus).
  Another job was rendering on the same machine, so about +-2 s is noise. Kit size: crew2 6690 vertices, driver2 2060,
  kong_plus 3728, rider 2474, office_woman 1256, salaryman 1602, poncho 1356, worker 640, student 3082, teen 2602.
* Follow: parts on the torso, limbs, head and pack slip 0 to 3.3 mm against the surface they sit on; kneepads 3.7 mm (rescuer)
  and 4.6 mm (Kong) across the knee bend. Belt items are meant to shift (hips / thigh blend): 8 to 23 mm.
* New penetration over the walk: none for harness, plates, torch, cable, bands, kneepads, pouches, helmet (rescuer) and all driver
  parts except the trouser crease (5.9 mm into the hips). Carabiner 1.8 mm (rescuer) / 4.5 mm (Kong). Kong's cable 5.8 mm
  into the swinging upper arm. Rider's box 12.6 mm against the forearm. Skirts and poncho: the raised shin reaches 26 to
  30 mm into the cloth from below at one stride phase (not visible in `walk_extras.png`). Kong's boot mud reads 29 mm because
  the hidden trouser tube inside the boot crosses it; nothing shows.
* Outline: the kit uses the figure's own ink shell (`T3_OUTLINE`, same width law). On the rescuer 3/4 still the body's ink on
  the orange sleeve is 4 px (median), the helmet on the belt 4 px, the reflective cuff 3 px, the yellow arm band 7 px (its
  shell stacks on the sleeve's; lower its `ow` if it looks heavy).
