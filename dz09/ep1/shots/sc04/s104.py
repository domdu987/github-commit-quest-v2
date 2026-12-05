"""S104 (A)  'ก้องจุดพลุไฟฉุกเฉิน'  -- CU from the wall: Kong strikes a road flare from the box: it catches, and hard red
light jumps onto his face and onto the three faces turned toward him behind (Praew and Tos on the bench, James in
the passenger seat).  The flare is the cast's drawn prop; its light is a red point light beside his hand.
v2 (12-04, review): the lit flare is held low by the jaw and angled out (its drawn glow sat on his eye and read as an
infected eye); the red light follows the burning end every frame (late(), after the posing), so the red stays on his
face after the pop; the catch is at 0.40 s (light and shake on the strike pop, which was 2 frames early); Praew and
Tos cheated 0.3 D inward so their faces turned toward him are in frame."""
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

LOC = "CAB"; CLASS = "A"; CAST = ["d_kong4", "d_praew", "d_tos", "d_james"]
T_CATCH = 0.40
FL_SIDE, LIT_HAND, LIT_ANG = "l", (0.14, -0.06), 28.0      # v2: lit in his LEFT hand (screen right, in frame), by the jaw,
                                                           # the jet up and out toward James (the right hand was off frame)
CHEAT = 0.30


def _arms(sw, lit, tc):
    """the stick hand (the strike pulls the cap down along it, then the lit flare by the jaw) and the cap hand."""
    hold = dict(hand=(0.02, 0.10 + 0.20 * (1 - sw)) if not lit else LIT_HAND, elbow=None, hand_shape="grip")
    cap = dict(hand=(0.04, 0.25 - 0.15 * sw) if not lit else (0.04, 0.42), elbow=None, hand_shape="grip")
    fl = dict(type="flare", lit=lit, angle=(-12.0 if FL_SIDE == "r" else 12.0) if not lit else LIT_ANG, flick=int(tc * 12))
    if FL_SIDE == "r":
        return dict(arm_r=hold, prop_r=fl, arm_l=cap)
    return dict(arm_l=hold, prop_l=fl, arm_r=cap)


def setup(F):
    L.prep_cab4(F, ext=False, shutter=1.0, taken=("cutter", "crowbar", "radio", "pouch"), crack=2)


def frame(F, g, t, u):
    import cab
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t); tau = max(tau, 0.0)
    FL = G.FL
    lit = tau >= T_CATCH
    pop = max(0.0, 1.0 - (tc - T_CATCH) / 0.25) if tc >= T_CATCH else 0.0
    F.camera(L.cw((0.55, -2.47, FL + 2.80)), L.cw((-0.10, -1.25, FL + 2.12)), F.pick(22, 20), focus=L.cw((-0.12, -1.9, FL + 2.5)),     # 12-04: was 0.5 D from his face
             k=6.0, kmax=18, clip=0.02, shake=tuple(a + b for a, b in zip(hand_cam(t, 0.05, 0.9), hand_cam(t, 0.5 * pop, 8.0))))
    back = -L.cdir((0.0, 1.0, 0.0))
    k = F.d_kong4; legs = (k.a.spec["legs"] + 0.06) * k.a.sc
    kp = L.cw((-0.12, -1.92, cab.CUSH + 0.25 - legs))
    sw = smooth(ramp(tau, 0.10, T_CATCH))                   # the strike: cap scraped down along the stick
    k.a.pitch_override = 0.0
    k.set(loc=tuple(kp), face=facing(back), view="front", s=1, expr="serious", blink=0 if lit else C.blink("kong", t),
          legs=dict(seated=True), lean=4.0, head=(0, 6, 0, 0),
          **_arms(sw, lit, tc))
    k.a.walk_lock = None
    for a, nm, ex in ((F.d_praew, "rl", dict(expr="alarmed")), (F.d_tos, "rr", dict(expr="panicked")), (F.d_james, "pas", dict(expr="terrified", visor="up"))):
        lg = (a.a.spec["legs"] + 0.06) * a.a.sc                # turned round on the seat, toward him
        a.a.pitch_override = 0.0
        dx = {"rl": CHEAT, "rr": -CHEAT}.get(nm, 0.0)
        a.set(loc=tuple(Vector(cab.seat(nm, lg)) + L.cdir((1.0, 0.0, 0.0)) * dx), face=facing(back), view="front", s=1, legs=dict(seated=True), blink=C.blink(a.name, t), lean=8.0,
              arm_r="lap", arm_l="lap", arm_n="lap", arm_f="lap", **ex)
        a.a.walk_lock = None
    F._s104_red = 110.0 * L.flick(tc) * (1.0 + 1.5 * pop) if lit else 0.0
    _o = bpy.data.objects.get("sc04_red")
    if _o is not None: _o.hide_render = True                   # placed in late(), on the posed figure
    return L.post_cab(1.8, flat=dict(AMB=0.55))


def late(F, g, t, u):
    if once(F): B.no_lamp(F)
    w = getattr(F, "_s104_red", 0.0)
    if w > 0.0:                                                # the burning end: by his jaw, toward the lens, on the flare's side
        hd = Vector(F.d_kong4.head()); cm = F.cam.matrix_world
        r = cm.to_3x3() @ Vector((1.0, 0.0, 0.0)); tc_ = (cm.translation - hd).normalized()
        L.red_light(hd + tc_ * 0.30 + r * (0.30 if FL_SIDE == "l" else -0.30) - Vector((0.0, 0.0, 0.24)), w, 0.04)
