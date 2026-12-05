"""S066 (A)  'แต่ประตูที่ยุบ / อัดเขาติดเบาะ'  -- CU on Tos in the frame: on his side, glasses crooked, the buckled edge of
the door frame across his middle; his free hand shoves at it in three pushes (on twos) and it does not move."""
import os, sys, math, importlib.util
from epbase import *


def _lib():
    m = sys.modules.get("sc03_lib")
    if m is None:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sc03_lib.py")
        sp = importlib.util.spec_from_file_location("sc03_lib", p); m = importlib.util.module_from_spec(sp)
        sys.modules["sc03_lib"] = m; sp.loader.exec_module(m)
    return m


L = _lib(); B = L.B
DEPS = L.DEPS

LOC = "X1s"; CLASS = "A"; CAST = ["d_tos"]
PPD = {"d_tos": 480}
ROLL = 68.0


def setup(F):
    L.prep_x1s(F)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    a = F.d_tos
    ws = G.ws
    c0 = ws + Vector((-1.0, 4.3, 0.55))
    nn = Vector((c0.x - ws.x, c0.y - ws.y, 0.0)).normalized(); r = Vector((-nn.y, nn.x, 0.0))
    hips = ws + G.nws * 0.10 + r * 0.15 + nn * 0.25 + Z(-0.10)
    th = math.radians(abs(ROLL)); sgn = -1.0 if ROLL < 0 else 1.0
    ax = r * (sgn * math.sin(th)) + Z(math.cos(th))             # his body axis on the rolled card (hips -> head)
    perp = r * math.cos(th) - Z(sgn * math.sin(th))
    head = hips + ax * ((a.a.spec["torso"] + 0.55) * a.a.sc)
    cam = head + (c0 - head).normalized() * 2.4
    F.camera(cam, head - ax * 0.25, F.pick(50, 40), roll=-sgn * 26.0, focus=head, k=7.0, kmax=20, clip=0.03, shake=hand_cam(t, 0.08, 1.0))
    push = max(0.0, math.sin(2 * math.pi * tau / 0.80)) ** 2 if tau < 2.4 else 0.0
    L.tos_pulled(F, hips, expr="angry" if push > 0.3 else "panicked", head=(0, -4 + 5 * push, 0, 0),
                 arm_n=dict(hand=(0.40 + 0.08 * push, 0.66), elbow=None, hand_shape="press"),
                 arm_f=dict(hand=(0.20, -0.95), elbow=None, hand_shape="open"))
    L.bar(F, hips + ax * 0.34 + (c0 - hips).normalized() * 0.12, perp, length=1.15, tilt=0.0)
    return L.post_x(exposure=1.7)


def late(F, g, t, u):
    L.fin(F, F.d_geo.pm + Z(1.0), (F.d_tos,), glow=0.26)
    L.tos_late(F, ROLL)
