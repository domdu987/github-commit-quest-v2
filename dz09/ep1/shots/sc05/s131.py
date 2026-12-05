"""S131 (A)  'คุณอาจไปไม่ถึงลูก'  -- the reverse: ECU Kong's eyes (50 mm close), fixed past the lens on the dark ahead
(the strap holds him from behind).  On 'ไปไม่ถึงลูก' the words land: his eyes go down and his head drops a little
(eased from the line, no snap) - he stops pulling.  (No tear drawing exists: the 'wet' is the cool phone-side light.)
v3: the camera and its aim 0.03 lower (CAM_DZ): the face rides 0.05 of the frame higher, so his closed-mouth frown
(v2: y 0.62-0.645, on the caption band's top) clears the band; the eyes stay in the upper third."""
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
LOC = "UND"; CLASS = "A"; CAST = ["d_kong5", "d_praew"]
T_LAND = (1.05, 1.75)          # shot seconds: 'ไปไม่ถึงลูก' (scene 21.53 ..) -> the eyes go down
CAM_DZ = -0.03                 # v3: camera and aim lowered together (a lower camera puts the face higher in the frame)


def setup(F):
    L.prep(F)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    k_stop, p_goal, tk, tp, p_start, pd = L.catch_marks(F)
    eye_z = 2.44                          # measured on S127's first still
    land = smooth(ramp(tau, *T_LAND))
    # (x -0.06 against the first try: the face sat right of centre)
    cam = k_stop + Vector((0.04, 0.94 - 0.02 * u, 0.0)) + Z(eye_z - 0.04 + CAM_DZ)     # both eyes in the upper third, the mouth above the caption band
    F.camera(cam, k_stop + Vector((-0.04, 0.10, 0.0)) + Z(eye_z - 0.13 + CAM_DZ), F.pick(50, 38), focus=k_stop + Vector((0, 0.12, 0)) + Z(eye_z), k=3.0, kmax=10)
    L.soft_key(k_stop + Vector((1.2, 1.0, 0.0)) + Z(3.0), 40.0)
    L.soft_key(k_stop + Vector((-1.1, 0.7, 0.0)) + Z(2.7), 14.0, name="sc05_key2", colour=(0.72, 0.84, 1.0))
    a = F.d_kong5
    fdv = L.NORTH_V.copy()
    v, s = "front", 1
    # v2 (review): lean 0 throughout (in the front drawing lean swings the upper body about the hip in the picture
    # plane: the face slid 0.33 of the frame sideways on the line); the words land as a small chin drop (head dy, no
    # roll ramp) and the eyes going down.  At lean 0 this lens holds both eyes (x ~0.25 / 0.82).
    pose = dict(expr="sc05_hold", blink=C.blink("d_kong5", t), head=(0.0, 2.0, 0.0, 0.03 * land),
                gaze=(0.45 * (1.0 - land), 2.0 * land), lean=0.0, legs="stand")
    pose.update(L.kong_hands(v, s, "fist", glow=0.0))
    L.stand(a, k_stop, face=facing(fdv), view=v, s=s, **pose)
    return L.post(2.05, flat=dict(AMB=0.55, GLOW=0.24))


def late(F, g, t, u):
    k_stop, p_goal, tk, tp, p_start, pd = L.catch_marks(F)
    L.fin(F, k_stop + Z(1.2), (F.d_kong5,), glow=0.24)
