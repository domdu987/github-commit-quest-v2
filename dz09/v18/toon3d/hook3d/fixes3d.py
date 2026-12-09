"""hook3d/fixes3d.py -- props and face additions of the v2 fix pass (all built in the stage; toon3d.py / cast3d.py / costume2.py
are not edited):

  cutter   S08 / S09  the HERO rescue cutter: the set's modelled cutter (v11 set, object `cutter3d`, hidden by stage3) rebuilt
                      in the cast's toon style (flat two-tone + ink shell) at the SAME place, size and layout, so the puppet
                      film's macro cameras frame it unchanged: orange body + cylinder, dark battery with the gauge on the
                      lens side, D-handle, fore handle, hose, steel jaws.  .jaw(v) 1 open .. 0 bitten shut, .bars(n) 0..3
                      (3 green, 2 yellow, 1 red, as the puppet film's drawn gauge), .grip("R" | "L") = where Kong's hands go
  screen   S10        the hook's own call-screen PNG on the phone in Kong's hand (a quad skinned to his prop bone)
  sweat    S12 S13 S22  a sweat drop on Kong's face decal: expression "<expr>+sweat" (cast_face's drop, drawn on his decal)

    ensure(F)   builds what is missing (called by HookStage.__init__ and again by the review server after a reload)
"""
import os, math
import numpy as np
import bpy
from mathutils import Vector, Matrix
import toon3d as T3, t3_geom as G
import stage3 as S3
import props3d
from props3d import Prop, _hull, _root

VERSION = 11
HERE = os.path.dirname(os.path.abspath(__file__))
FACES = os.path.join(HERE, "tex_faces")
BAR_COL = {3: (0.05, 0.75, 0.12), 2: (0.90, 0.62, 0.03), 1: (1.0, 0.045, 0.03), 0: (0.03, 0.03, 0.03)}
YEL = T3.lin((255, 190, 40))
STJ = T3.lin((112, 110, 106))        # the hero jaws: a warm mid grey (T3.C_STEEL goes sky blue against the pale door in the macro)


# --------------------------------------------------------------------------------------------------- the hero cutter
def build_cutter(F, coll):
    """local frame = the set cutter's (x = along the car toward the lens side, y = the tool's axis toward the jaws, z = up),
    origin = its head; dimensions in stage units (divided by SC: the root is scaled by SC so the ink matches the figures')."""
    cu = bpy.data.objects.get(F.A.get("cutter3d", "cutter3d")); bpy.context.view_layer.update()
    M0 = cu.matrix_world.copy() if cu is not None else Matrix.Translation(Vector(F.A["cutter_jaw"]) + F.right * 0.66)
    Fm = T3.mat_flat(); root = _root("hk_cutter_root", coll); u = 1.0 / S3.SC
    ORG, DK, CR, ST, GR = T3.C_ORANGE, T3.C_DARK, T3.C_CREAM, T3.C_STEEL, T3.C_GEAR
    V = lambda *p: tuple(np.array(p, float) * u)
    pts = lambda L: [V(*p) for p in L]
    B = G.MeshBuilder("hk_cutter")
    box = lambda c, r, col, ow=1.0, p=6.0: B.add(G.sellipsoid(V(*c), V(*r), n=24, k=12, p=p, q=p), Fm, col, ow=ow)
    tube = lambda L, r, col, ow=1.0, r1=None, n=18, flat=True: B.add(G.sweep(pts(L), r * u, (r1 or r) * u, up=G.Z3, n=n, m=2, round0=not flat, round1=not flat), Fm, col, ow=ow)
    box((0, -0.61, 0.0), (0.135, 0.215, 0.14), ORG)                                   # motor body
    box((-0.02, -0.61, 0.02), (0.138, 0.15, 0.05), CR, ow=0.3)                        # cream label band (as Kong's own tool)
    tube([(0, -0.52, 0), (0, -0.05, 0)], 0.105, ORG)                                  # cylinder
    tube([(0, -0.47, 0), (0, -0.41, 0)], 0.125, DK, ow=0.6); tube([(0, -0.13, 0), (0, -0.06, 0)], 0.122, DK, ow=0.6)       # two collars
    tube([(0, -0.07, 0), (0, 0.15, 0)], 0.090, ORG, r1=0.082)                         # blade head (orange, as on the cutter he carries)
    box((0, 0.13, 0), (0.108, 0.040, 0.040), DK, ow=0.5, p=3.0)                       # pivot bolt through the head
    box((0, -0.67, -0.20), (0.115, 0.165, 0.09), DK)                                  # battery under the body
    box((0.112, -0.66, -0.19), (0.014, 0.105, 0.052), GR, ow=0.4)                     # gauge plate on the lens side
    box((0, -0.55, 0.145), (0.03, 0.045, 0.02), YEL, ow=0.4, p=3.0)                   # rocker switch
    # D-handle at the rear (a closed loop in the y-z plane) and the fore handle (a bar across the tool on two posts)
    lp = G.catmull(pts([(0, -0.76, -0.07), (0, -0.74, 0.20), (0, -0.90, 0.27), (0, -1.05, 0.21), (0, -1.06, 0.0), (0, -0.92, -0.09), (0, -0.76, -0.07)]), 6)[:-1]
    T_, Nn, Bn = G.frames_along(np.vstack([lp, lp[:1]]), G.X3)
    B.add(G.loft(np.array([G.sring(lp[i], 0.046 * u, 0.046 * u, Bn[i], Nn[i], 10) for i in range(len(lp))]), wrap=True), Fm, DK)
    tube([(-0.21, -0.17, 0.215), (0.21, -0.17, 0.215)], 0.04, DK, flat=False)
    for sx in (-1, 1): tube([(sx * 0.17, -0.17, 0.215), (sx * 0.15, -0.17, 0.04)], 0.028, DK, ow=0.6)
    B.add(G.sweep(G.catmull(pts([(0.07, -0.56, 0.12), (0.10, -0.42, 0.25), (0.10, -0.26, 0.27), (0.08, -0.10, 0.11)]), 6), 0.02 * u, 0.02 * u, up=G.X3, n=10, m=2), Fm, DK, ow=0.6)   # hose
    ob = B.build(coll); ob.parent = root; objs = [ob, _hull(ob, root, coll)]
    # the two jaws: own objects, origin at the pivot, blades in the y-z plane (they open up / down as the set model's)
    jaws = []
    for s2 in (1, -1):
        Bj = G.MeshBuilder("hk_cutter_jaw%d" % (0 if s2 > 0 else 1))
        # two slim hooks that open wide right after the pivot and meet at the tips: in the macro the tips are behind the door
        # edge, so the part that reads is the fork next to the head (v7-v10: wide blades, they closed to a blue disc)
        path = G.catmull(pts([(0, -0.02, s2 * 0.030), (0, 0.10, s2 * 0.105), (0, 0.28, s2 * 0.125), (0, 0.44, s2 * 0.070), (0, 0.55, s2 * 0.012)]), 4)
        sv = np.linspace(0, 1, len(path)); wd = (0.020 * (1 - sv ** 2.0) + 0.011) * u
        Bj.add(G.sweep(path, 0.034 * u, wd, up=(0, 0, s2), n=12, p=2.6, m=2), Fm, STJ, ow=0.8)
        oj = Bj.build(coll); oj.parent = root; n_ = len(oj.data.vertices); co = np.empty(n_ * 3, np.float32); oj.data.vertices.foreach_get("co", co)
        jaws.append((oj, s2, co.reshape(-1, 3).astype(np.float64))); objs += [oj, _hull(oj, root, coll)]      # the ink shell shares the mesh: the jaw turns in its vertices, not in an object transform
    # gauge: three bars, each its own emissive material (rear to front along the tool: bar 0 is the last one to go out)
    bars = []
    for i in range(3):
        m = S3._emit("hk_cutter_bar%d" % i, BAR_COL[3], 6.0)
        try: m.cycles.emission_sampling = "NONE"
        except Exception: pass
        Bb = G.MeshBuilder("hk_cutter_bar%d" % i); Bb.add(G.sellipsoid(V(0.127, -0.725 + i * 0.065, -0.19), V(0.006, 0.024, 0.034), n=12, k=6, p=5.0, q=5.0), m, (1, 1, 1))
        ob2 = Bb.build(coll); ob2.parent = root; ob2["no_set"] = 1; ob2.visible_shadow = False; ob2.visible_diffuse = False; ob2.visible_glossy = False
        bars.append(m); objs.append(ob2)
    root.matrix_world = M0 @ Matrix.Scale(S3.SC, 4)
    p = Prop("cutter", root, objs, 1.5); p.M0 = M0

    def jaw(v):
        a = math.radians(-1.5 + 16.0 * max(0.0, min(1.0, v)))
        piv = np.array(V(0, 0.13, 0))
        for oj, s2, co in jaws:
            c_, s_ = math.cos(s2 * a), math.sin(s2 * a); y = co[:, 1] * c_ - co[:, 2] * s_; z = co[:, 1] * s_ + co[:, 2] * c_
            out = np.stack([co[:, 0], y, z], 1) + piv
            oj.data.vertices.foreach_set("co", out.astype(np.float32).ravel()); oj.data.update()

    def set_bars(n):
        n = max(0, min(3, int(n)))
        for i, m in enumerate(bars):
            on = i < n; nd = m.node_tree.nodes["Emission"]
            nd.inputs["Color"].default_value = tuple(BAR_COL[n] if on else BAR_COL[0]) + (1.0,); nd.inputs["Strength"].default_value = 6.0 if on else 1.0

    def grip(side):
        """world point for Kong's hand: R = the D-handle's rear bar, L = the middle of the fore handle."""
        return M0 @ (Vector((0.0, -1.07, 0.10)) if side == "R" else Vector((0.0, -0.17, 0.235)))

    def tip(): return M0 @ Vector((0.0, 0.68, 0.0))
    p.jaw = jaw; p.bars = set_bars; p.grip = grip; p.tip = tip; jaw(1.0); set_bars(3)
    return p


# ------------------------------------------------------------------------------------------- the phone's call screen
def build_screen(F, coll, hand="L"):
    """the hook's own screen PNG (v10/film/tex/screen_*.png, read only) on the phone Kong holds: a quad 1.5 mm over the phone's
    blue screen slab, skinned to prop.<hand> like the phone itself. Top of the picture = the phone's free end."""
    k = F.kong; sx = 1 if hand == "L" else -1; cx, cy, cz = T3.PHONE_C; hx, hy, hz = T3.PHONE_H
    x = sx * (T3.SH_X + cx - hx - 0.0035) if hand == "L" else -(T3.SH_X + cx - hx - 0.0035)
    x = sx * T3.SH_X + sx * (cx - hx - 0.0035)
    y0, y1 = cy - (hy - 0.006), cy + (hy - 0.006); zt, zb = T3.HAND_Z + cz - (hz - 0.008), T3.HAND_Z + cz + (hz - 0.008)
    mat = S3._emit_img("hk_kphone_screen", props3d.SCREENS["missed"], 1.6)
    try: mat.cycles.emission_sampling = "NONE"
    except Exception: pass
    vs = [(x, y0, zb), (x, y1, zb), (x, y1, zt), (x, y0, zt)]; uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    if sx < 0: uv = [(1, 0), (0, 0), (0, 1), (1, 1)]
    B = G.MeshBuilder("kong_phone_screen"); B.add((vs, [(0, 1, 2, 3)], [uv]), mat, (1, 1, 1), {"prop." + hand: 1})
    ob = B.build(k.coll); ob.parent = k.arm; md = ob.modifiers.new("arm", "ARMATURE"); md.object = k.arm
    ob["no_set"] = 1; ob.visible_shadow = False; ob.visible_diffuse = False; ob.visible_glossy = False
    p = Prop("kscreen", ob, [ob], 0.3); p.mat = mat

    def screen(state, strength=1.6):
        img = bpy.data.images.load(props3d.SCREENS[state], check_existing=True)
        for nd in mat.node_tree.nodes:
            if nd.type == "TEX_IMAGE": nd.image = img
        mat.node_tree.nodes["Emission"].inputs["Strength"].default_value = strength
    p.screen = screen
    return p


# ---------------------------------------------------------------------------------------------- Kong's sweat drop
def kong_face_fn(expr=None, mouth=0, blink=0, gaze=(0.0, 0.0)):
    """Kong's decal set + '<expr>+sweat': the cast's sweat drop (cast_face._drop, at his left temple) drawn over his own decal."""
    import t3_face as TF
    expr = expr or "determined"
    if not expr.endswith("+sweat"): return TF.face_png(expr, mouth, blink, gaze)
    base = TF.face_png(expr[:-6], mouth, blink, gaze); os.makedirs(FACES, exist_ok=True)
    fp = os.path.join(FACES, os.path.basename(base)[:-4] + "_sweat_v2.png")
    if not os.path.exists(fp):
        from PIL import Image
        import cast_face as CF
        C = TF._Cv(); C.rgb = Image.new("RGB", (C.n, C.n), (0, 0, 0)); C.a = Image.new("L", (C.n, C.n), 0)
        from PIL import ImageDraw
        C.d = ImageDraw.Draw(C.rgb); C.m = ImageDraw.Draw(C.a)
        CF._drop(C); drop = C.out()
        im = Image.open(base).convert("RGBA"); im.alpha_composite(drop.resize(im.size, Image.LANCZOS))
        tmp = fp + ".%d.tmp.png" % os.getpid(); im.save(tmp); os.replace(tmp, fp)
    return fp


def ensure(F):
    """build (or rebuild after a code change) the fix-pass props into F.props and give Kong the sweat-capable face set."""
    if getattr(F, "_fx_version", None) == VERSION: return
    coll = bpy.data.collections.get("HOOK3D_PROPS")
    for nm in ("cutter", "kscreen"):
        p = F.props.pop(nm, None) if nm == "cutter" else F.__dict__.pop("kscreen", None)
        if p is not None:
            for o in list(p.objs) + ([p.root] if p.root not in p.objs else []):
                try: bpy.data.objects.remove(o)
                except Exception: pass
    F.props["cutter"] = build_cutter(F, coll)
    F.kong.give("phone", "L", on=False)
    F.kscreen = build_screen(F, coll, "L")          # not in F.props: it is skinned to Kong's rig (its object sits at the origin), so it must not enter the cast border / holdout anchors
    for p in (F.props["cutter"], F.kscreen): p.show(False)
    F.kong.face_fn = kong_face_fn
    F._fx_version = VERSION
    F.refresh_cast()
