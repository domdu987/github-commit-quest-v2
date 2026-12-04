"""S122 (B)  'จอสว่างวาบ / กลางความมืด'  -- W from the street side (east), looking west at pier 200: the four in the dark
under the deck.  The one bright thing is the small screen in Kong's left glove; it throws his shadow big up the pier
face behind him.  Praew, James and Tos turn to it (eased, 14 frames each, staggered); Kong turns the screen into his
chest and the light shrinks to a slit (the throw dies with it).  +s, the way out, is screen right.  2 % creep."""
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
TURN = dict(praew=(4, 18), james=(7, 21), tos=(11, 26))       # shot frames: each one turns to the light
K_CUP = (38, 50)                                               # he turns the screen into his chest
NORTH = Vector((0.15, 1.0, 0.0))                               # where they were looking: the way out
THROW_W = 0.0                     # tested at 320 and 3200 W: from this side his shadow falls behind him; a bright pool haloes his head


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
    L.phone_light(ph + fd * 0.05, 26.0 * glow)
    L.throw(F, ph + fd * 0.06, Vector((L.PIER_FACE_X, 200.2, L.ZG + 3.0)), THROW_W * (1.0 - 0.92 * cup))
    a = F.d_kong5
    v, s = "front", 1
    look = 1.0 - smooth(ramp(kp, K_CUP[0] - 2, K_CUP[1] + 2))
    pose = dict(expr="serious", blink=C.blink("d_kong5", t), head=(0.0, 4.0 + 12.0 * look, 0.0, 0.0), gaze=(0.0, 1.2 * look), legs="stand")
    pose.update(L.kong_hands(v, s, "look", to="chest", w=cup, glow=glow))
    L.stand(a, K_, face=facing(fd), view=v, s=s, **pose)
    face = {}
    for nm, p_ in (("praew", L.PM), ("james", L.JM), ("tos", L.TM)):
        w = smooth(ramp(kp, *TURN[nm]))
        to = L.KM - p_; to.z = 0.0; to.normalize()
        if nm == "tos": to = (to + Vector((0.0, -0.5, 0.0))).normalized()      # he looks, but stays turned half away
        face[nm] = L.turn(NORTH, to, w)
    L.others(F, t, g, face=face, expr=dict(praew="worried", james="alarmed"), tos_expr="wary")
    return L.post(2.05, flat=dict(AMB=0.50, GLOW=0.24))


def late(F, g, t, u):
    tw = bpy.data.objects.get("sc05_throw") if THROW_W > 0 else None
    L.fin(F, L.KM + Z(1.2), (F.d_kong5, F.d_praew, F.d_james, F.d_tost), glow=0.24, key=tw)
