"""S100 (A)  'ก้องเปิดตู้อุปกรณ์ / ของเต็มตู้'  -- M from the front of the cab at the equipment wall: Kong twists out
of the driver's seat, over the console, to the wall behind the rear bench and throws the roll shutter up (the strip
lamps come on); Praew and Tos duck aside on the bench.
v2 (12-04, review): the camera hangs inside the windscreen, right of the interior mirror, in front of the driver: Kong
starts face to the lens (`serious`), turns and climbs away from it through the gap between the front seats (his head
only moves away from the lens), and a gentle pan follows him to the shutter, which goes up at the far end of the gap.
A soft cab key (inside the glass) lifts his face and the wall."""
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

LOC = "CAB"; CLASS = "A"; CAST = ["d_kong", "d_praew", "d_tos"]
T_TURN, T_MOVE, T_GRAB, T_UP = 0.42, 1.15, 1.38, 1.80
CAM, LENS, CRAB = (0.60, 1.75, 3.28), 22.0, -0.18           # cab-local (v2): inside the glass, right of the mirror, below the visor;
                                                             # it crabs 0.18 D toward the gap with the pan
LOOK0, LOOK1, PAN = (0.85, 0.40, 2.65), (-0.10, -1.80, 2.70), (0.30, 1.50)  # v2: on his face, then a pan with him to the wall
                                                             # (LOOK0 z 2.95 put his mouth on the caption line; 2.65 lifts it to ~0.58)
KEY, KEY_W, KEY_COL = (0.30, 1.30, 3.50), 35.0, (0.92, 0.94, 1.0)   # v2 cab key: soft (r 0.45), inside the glass over the console
CTRL, P1 = (-0.05, 0.70), (-0.10, -1.25)                     # Kong's path: the gap between the seats, then the bench


def setup(F):
    L.prep_cab4(F, ext=False)


def frame(F, g, t, u):
    import cab, gear
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t); tau = max(tau, 0.0)
    gear.shutter(smooth(ramp(tau, T_GRAB, T_UP)))
    pn = smooth(ramp(tc, PAN[0], PAN[1]))
    look = Vector(LOOK0).lerp(Vector(LOOK1), pn); fo = Vector((0.80, 0.70, 3.00)).lerp(Vector((-0.05, -1.60, 2.90)), pn)
    F.camera(L.cw((CAM[0] + CRAB * pn, CAM[1] - 0.06 * smooth(u), CAM[2])), L.cw(tuple(look)), F.pick(LENS, LENS - 4.0),
             focus=L.cw(tuple(fo)), k=4.0, kmax=14, clip=0.02, shake=hand_cam(t, 0.04, 0.9))
    L.key_light(L.cw(KEY), KEY_W, colour=KEY_COL, radius=0.45, name="sc04_cab_key")
    k = F.d_kong; legs = (k.a.spec["legs"] + 0.06) * k.a.sc
    m = smooth(ramp(tau, T_TURN, T_MOVE))
    p0 = Vector(cab.seat("drv", legs)); c1 = L.cw((CTRL[0], CTRL[1], cab.CUSH - legs + 0.10)); p1 = L.cw((P1[0], P1[1], cab.CUSH + 0.25 - legs))
    p = p0 * (1 - m) ** 2 + c1 * (2 * m * (1 - m)) + p1 * m * m + Z(0.25 * math.sin(math.pi * m))
    th = math.pi * smooth(ramp(tau, T_TURN - 0.05, T_TURN + 0.45))          # turns to his left, away from the lens
    fd = L.cdir((-math.sin(th), math.cos(th), 0.0))
    if tau < T_MOVE:
        w = smooth(ramp(tau, 0.10, T_TURN))
        arms = dict(arm_r=dict(hand=(0.45, 0.35), elbow=None), arm_l=dict(hand=(0.45, 0.20), elbow=None, hand_shape="open"),
                    arm_n="down", arm_f="down")
        head = (0.0, 6.0 - 6.0 * w, 0.0, 0.0)
    elif tau < T_GRAB:
        arms = dict(arm_r=dict(hand=(0.30, 0.15), elbow=None, hand_shape="grip"), arm_l=dict(hand=(0.40, 0.25), elbow=None), arm_n="down", arm_f="down")
        head = (0.0, 0.0, 0.0, 0.0)
    else:
        h = smooth(ramp(tau, T_GRAB, T_UP))
        arms = dict(arm_r=dict(hand=(0.30, 0.15 - 1.10 * h), elbow=None, hand_shape="grip"), arm_l=dict(hand=(0.40, 0.25 - 0.70 * h), elbow=None, hand_shape="open"),
                    arm_n="down", arm_f="down")
        head = (0.0, 0.0, 0.0, 0.0)
    k.a.pitch_override = 0.0
    k.set(loc=tuple(p), face=facing(fd), view=None, s=None, expr="serious", blink=C.blink("kong", t) if tau < T_TURN else 0,
          legs=dict(seated=True), lean=14.0 * m, head=head, **arms)
    k.a.walk_lock = None
    dk = smooth(ramp(tau, T_TURN + 0.25, T_TURN + 0.65))
    L.seat(F, F.d_praew, "rl", expr="scared", blink=C.blink("d_praew", t), lean=6.0 + 12.0 * dk, hip=(0.16 * dk, 0.04 * dk))
    L.seat(F, F.d_tos, "rr", expr="panicked", blink=C.blink("d_tos", t), lean=6.0 + 12.0 * dk, hip=(-0.16 * dk, 0.04 * dk))
    return L.post_cab(2.05, flat=dict(AMB=0.55))                 # 12-04: Kong's back read as a black hole


def late(F, g, t, u):
    if once(F): B.no_lamp(F)
    for a in (F.d_kong, F.d_praew, F.d_tos):
        if a.visible: a.a.set_glow(L.RIM, 0.2)
