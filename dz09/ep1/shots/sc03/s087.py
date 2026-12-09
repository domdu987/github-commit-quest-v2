"""S087 (A)  'แล้วหันมา / พร้อมกัน'  -- M 50 mm locked, on the shoulder behind the truck looking back: three infected standing at three
depths; each comes round to the lens: profile -> three-quarter -> full face, one, two, three, on twos; red pupils."""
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

LOC = "CAB"; CLASS = "A"; CAST = ["d_inf13", "d_inf9", "d_inf2"]
PPD = {"d_inf13": 420, "d_inf9": 360, "d_inf2": 300}
WHO = [("d_inf13", (-19.0, 185.2), 0.30, 96.0), ("d_inf9", (-19.8, 182.8), 0.63, -96.0), ("d_inf2", (-20.5, 180.0), 0.96, 96.0)]
CAM = Vector((-19.6, 189.3, 2.3))


def setup(F):
    L.prep_cab(F, ext=True, siren=True)


def frame(F, g, t, u):
    L.always(F)
    tau, tc, tt = L.clock(F, t)
    F.camera(CAM, Vector((-19.78, 182.8, 2.22)), F.pick(50, 40), focus=Vector((-19.8, 182.8, 2.3)), k=5.0, kmax=16, shake=hand_cam(t, 0.02, 0.6))
    for i, (key, xy, ts, off) in enumerate(WHO):
        a = getattr(F, key)
        loc = Vector((xy[0], xy[1], 0.0))
        f0 = L.face_to(loc, CAM)
        if tau < ts: face, ex = f0 + off, "searching"
        elif tau < ts + 0.17: face, ex = f0 + off * 0.40, "searching"
        else: face, ex = f0, "snap_open"
        tw = (0, 3, -2)[int((tau + 0.2 * i) * 6) % 3] if tau < ts else 0
        L.stand(a, loc, face=face, expr=ex, blink=0, legs="stand", lean=5.0, head=(0, tw, 0.0, 0.0), **L.both("hang"))
    return L.post_cab(1.6, lift_kind="x")


def late(F, g, t, u):
    if once(F):
        B.no_lamp(F); F.shadows(Vector((-19.8, 182.8, 1.0)))
    for key, _, _, _ in WHO: getattr(F, key).a.set_glow((1.0, 0.35, 0.3), 0.22)
