"""S102 (B)  'เครื่องตัด / ชะแลง / วิทยุ / กระเป๋าพยาบาลใบเล็ก'  -- INSERT x4, a straight cut on each word, one glove
each: (a) the cutter lifted by its D-handle, three LEDs steady; (b) the crowbar pulled out of its clips; (c) the chest
radio's volume knob turned down, its LED still on; (d) the small red pouch taken off its hook and pushed into Praew's
blue gloves.  The gloves are drawn cards (sc04_lib.glove) in the puppets' manner.
v2 (12-04, review): every insert is a LOCKED camera framed on the whole move (the props and the gloves stay in frame);
the gear wall is reset every frame (frame() used += on the cutter and crowbar, so a frame depended on its worker); the
glove holds the cutter's D-handle, the crowbar's bar as it slides out of its clips (its hook comes into view clear of the
extinguisher), the radio knob (a white index line shows it turn), and
the pouch goes into Praew's two blue gloves in the middle of the frame."""
import os, sys, math, importlib.util
from epbase import *


def _lib():
    m = sys.modules.get("sc04_lib")
    if m is None:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sc04_lib.py")
        sp = importlib.util.spec_from_file_location("sc04_lib", p); m = importlib.util.module_from_spec(sp)
        sys.modules["sc04_lib"] = m; sp.loader.exec_module(m)
    return m


L = _lib(); B = L.B
DEPS = L.DEPS

LOC = "CAB"; CLASS = "B"; CAST = []
CUTS = (0, 22, 37, 64)                                      # shot frames of the four words (scene 203, 225, 240, 267)
# cab-local cameras (position, look-at, lens): one locked set-up per insert (v2)
CAM_A, LOOK_A, LENS_A = (0.14, -1.20, 2.62), (0.15, -2.66, 2.20), 30.0      # the cutter: glove, body and LEDs (LEDs above the caption)
CAM_B, LOOK_B, LENS_B = (0.95, -1.05, 3.30), (0.92, -2.60, 3.42), 50.0      # the crowbar: bar + glove, its hook slides in from
                                                            # the left (at 35 mm the hook sat on the extinguisher's top and read as
                                                            # its hose, with the 'ถังดับเพลิง' label under the caption)
CAM_C, LOOK_C, LENS_C = (0.70, -1.80, 3.70), (0.84, -2.62, 3.22), 50.0      # the radio from above: knob + LED (1 D back: the glove fits)
CAM_D, LOOK_D, LENS_D = (0.22, -1.05, 2.98), (0.24, -2.40, 2.50), 35.0      # the pouch into Praew's hands
LIFT_A = 0.10                                               # D the cutter rises (the glove stays in frame)
TIP_C, R_C = (0.815, -2.60, 3.29), (-15.0, 10.0)           # (c) fingertips at the knob's right side, the hand from the right,
                                                            # its card in front of the antenna (y -2.63 put it behind)
DST_D = (0.24, -2.34, 2.66)                                 # where the pouch is handed over (mid-frame)
PULL_V = (-0.25, 0.30, 0.04)                                # D the crowbar travels out of its clips (cab-local x, y, z): along the
                                                            # bar to the right and toward the lens, so its hook clears the extinguisher


def setup(F):
    L.prep_cab4(F, ext=False, shutter=1.0)


def _index(kn):
    """a white index line on top of the radio's volume knob (sc04_: hidden in every other shot by props_off)."""
    ob = bpy.data.objects.get("sc04_knob_index")
    if ob is None:
        ob = L.K.box("sc04_knob_index", (0.022, 0.006, 0.004), (0.011, 0.0, 0.026), L.K.simple("knob_index", "#f2f2ec", 0.4), kn)
        ob.matrix_parent_inverse.identity()
        ob.location = (0.011, 0.0, 0.026)
    ob.hide_render = False
    return ob


def frame(F, g, t, u):
    import gear
    G = F.d_geo; L.always(F)
    L.gear_reset(1.0)                                       # v2: absolute prop positions every frame
    tau, tc, tt = L.clock(F, t)
    k = int(round(tc * 24.0))
    part = max(i for i, c in enumerate(CUTS) if k >= c)
    for _o in bpy.data.objects:                             # each cut shows only its own glove cards, key and index
        if _o.name.startswith(("sc04_radio_key", "sc04_bar_key", "sc04_knob_index", "sc04_glove_")): _o.hide_render = True
    kk = k - CUTS[part]
    it = gear._S["G"]["items"]
    X = 1.9 * L.LIFT["c"]["expo"]
    cam = lambda c, l, n: F.camera(L.cw(c), L.cw(l), n, focus=L.cw(l), k=6.0, kmax=18, clip=0.02)
    if part == 0:                                           # (a) the cutter, lifted by its D-handle
        cam(CAM_A, LOOK_A, LENS_A)
        h = LIFT_A * smooth(ramp(kk, 5, 17))
        cu = it["cutter"]; cu.location = L._GEAR0["cutter"][0] + Vector((0.0, 0.0, h))
        L.glove(F, "kong", L.cw((0.0, -2.57, 2.46 + h)), L.cdir((0.0, 0.0, -1.0)), exposure=X)     # on the carry strap's top
    elif part == 1:                                         # (b) the crowbar out of its clips, the glove at the claw end
        cam(CAM_B, LOOK_B, LENS_B)
        p = smooth(ramp(kk, 3, 12)); dv = Vector(PULL_V) * p
        cb = it["crowbar"]; cb.location = L._GEAR0["crowbar"][0] + dv
        L.key_light(L.cw((0.95, -1.95, 3.68)), 22.0, colour=(1.0, 0.92, 0.82), radius=0.35, name="sc04_bar_key")   # soft: the dark bar reads
        L.glove(F, "kong", L.cw((1.04 + dv.x, -2.62 + dv.y, 3.42 + dv.z)), L.cdir((0.0, 0.0, -1.0)), exposure=X)   # fingers down over the bar
    elif part == 2:                                         # (c) the radio's volume knob turned down
        cam(CAM_C, LOOK_C, LENS_C)
        a = smooth(ramp(kk, 4, 20))
        if "_knob" in L._GEAR0:
            kn = L._GEAR0["_knob"][0]; kn.rotation_euler.z = L._GEAR0["_knob"][1].z - 4.4 * a
            _index(kn)
        L.key_light(L.cw((0.56, -2.24, 3.58)), 40.0, colour=(1.0, 0.92, 0.80), radius=0.05, name="sc04_radio_key")
        r = math.radians(R_C[0] + R_C[1] * a)              # the hand comes in from the right, its fingertips on the knob's side (knob + index stay clear)
        L.glove(F, "kong", L.cw(TIP_C), L.cdir((math.cos(r), 0.0, math.sin(r))), exposure=X)
    else:                                                   # (d) the pouch off its hook into Praew's blue gloves
        cam(CAM_D, LOOK_D, LENS_D)
        p0 = L._GEAR0["pouch"][0]
        lift = smooth(ramp(kk, 3, 8)); m = smooth(ramp(kk, 8, 24)); take = smooth(ramp(kk, 30, 42))
        pc = (p0 + Vector((0.0, 0.03, 0.07)) * lift).lerp(Vector(DST_D), m) + Vector((0.0, 0.05, -0.05)) * take
        po = it["pouch"]; po.location = pc
        lv = smooth(ramp(kk, 28, 38))
        if lv < 0.99:
            L.glove(F, "kong", L.cw(tuple(pc + Vector((0.03, 0.08, 0.10 + 0.55 * lv)))), L.cdir((0.0, 0.0, -1.0)), exposure=X)
        rc = smooth(ramp(kk, 6, 22))
        for slot, sx in ((0, 1.0), (1, -1.0)):
            tip = pc + Vector((0.11 * sx, 0.06, -0.02 - 0.35 * (1.0 - rc)))      # fingers up over the pouch's lower half
            L.glove(F, "praew", L.cw(tuple(tip)), L.cdir((-0.30 * sx, 0.0, 1.0)), mirror=(slot == 1), exposure=X, slot=slot)
    return L.post_cab(1.9, rain=False)


def late(F, g, t, u):
    if once(F): B.no_lamp(F)
