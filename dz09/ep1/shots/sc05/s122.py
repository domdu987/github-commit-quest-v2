"""S122 (B)  'จอสว่างวาบ / กลางความมืด'  -- W from the street side (east), looking west at pier 200: the four in the dark
under the deck.  The one bright thing is the small screen in Kong's left glove.  Praew, James and Tos turn to it (eased,
13-14 frames each, staggered); Kong turns the screen into his chest and the light shrinks to a slit.  +s, the way out, is
screen right.  2 % creep.
v2 (review): the three start 3/4 front (looking screen-left, down the street) and turn through the front to face Kong
with their faces to us (the eyelines cheated toward the camera; v1 turned them into back views): James and Tos end in
profile, Praew in 3/4 (her profile drawing is nearly all hair); Tos turns too, without v1's half-away offset.  The phone has its own light, invisible to glossy rays (v1's point light mirrored in the wet ground was
the brightest thing in frame); the practicals and the lens are as v1.  The plan's throw (his shadow up the pier) is cut:
from this side his shadow falls behind him (v1 tested 320 and 3200 W: a pool round his head, no shadow).  The shot is
51 frames (S123 now leads 'พ่อ!' by 0.70 s); Kong keeps S121's listening face and level head."""
import os, sys, math, importlib.util
from epbase import *


def _lib():
    m = sys.modules.get("sc05_lib")
    if m is None:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sc05_lib.py")
        sp = importlib.util.spec_from_file_location("sc05_lib", p); m = importlib.util.module_from_spec(sp)
        sys.modules["sc05_lib"] = m; sp.loader.exec_module(m)
    return m


L = _lib(); B = L.B
DEPS = L.DEPS
LOC = "UND"; CLASS = "B"; CAST = ["d_kong5", "d_praew", "d_james", "d_tost"]
TURN = dict(praew=(3, 16), james=(6, 19), tos=(9, 23))        # shot frames: each one turns to the light
K_CUP = (31, 43)                                               # he turns the screen into his chest (the mix's cloth at k 31)
START = Vector((0.75, -0.66, 0.0))                             # where they were looking: down the street, 3/4 to us
CHEAT = dict(praew=1.5, james=0.9, tos=0.9)                    # their end facing: toward Kong + this much east (to the camera):
# James and Tos end in their side drawings (72-74 deg off the lens: the visor's open front, the glasses), Praew in her 3/4
# (42 deg: her side drawing is nearly all hair and bun, which read as v1's back view)
PHONE_W = 45.0


def setup(F):
    L.prep(F)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    k = int(round(tc * 24)); kp = int(round(tau * 24))
    cam = Vector((19.5 - 0.4 * u, 197.5, L.ZG + 1.6))
    F.camera(cam, Vector((6.8, 197.6, L.ZG + 2.5)), F.pick(32, 26), focus=L.KM + Z(1.6), k=3.0, kmax=10)
    cup = smooth(ramp(k, *K_CUP))
    glow = 1.0 - 0.80 * cup
    K_ = L.KM; fd = L.kfd()
    ph = K_ + fd * (0.50 - 0.28 * cup) + Z(1.86 - 0.12 * cup)
    L.phone_light(ph + fd * 0.05, PHONE_W * glow, name="sc05_phone122", glossy=False)
    a = F.d_kong5
    v, s = "front", 1
    look = 1.0 - smooth(ramp(kp, K_CUP[0] - 2, K_CUP[1] + 2))
    pose = dict(expr="sc05_listen", blink=C.blink("d_kong5", t), head=(0.0, 2.0, 0.0, 0.03 * look), gaze=(0.0, 2.2 * look), legs="stand")
    pose.update(L.kong_hands(v, s, "look", to="chest", w=cup, glow=glow))
    L.stand(a, K_, face=facing(fd), view=v, s=s, **pose)
    face = {}
    for nm, p_ in (("praew", L.PM), ("james", L.JM), ("tos", L.TM)):
        w = smooth(ramp(kp, *TURN[nm]))
        to = L.KM - p_; to.z = 0.0; to.normalize()
        face[nm] = L.turn(START.normalized(), (to + Vector((CHEAT[nm], 0.0, 0.0))).normalized(), w)
    L.others(F, t, g, face=face, expr=dict(praew="worried", james="alarmed"), tos_expr="wary")
    return L.post(2.05, flat=dict(AMB=0.50, GLOW=0.24))


def late(F, g, t, u):
    L.fin(F, L.KM + Z(1.2), (F.d_kong5, F.d_praew, F.d_james, F.d_tost), glow=0.24)
