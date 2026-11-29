#!/usr/bin/env python3
"""s11: row 11 (g 260-284) M "ใครปีนออกไป": tommy_c25 pokes his helmet up on a STICK over the sandbags (ducked -> stick raised, lerp_pose in-betweens), the camera tilts up with the helmet.
FRONT front_close_britishtrench.  FOLLOW the helmet up (tilt)."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "s06"))
import ck, rig25 as R
C, F = R.C, R.F; from mathutils import Vector
PRESET = "front_close_britishtrench"; HAZE = 0.0006; ROWS = (11, 260, 285)
ACTORS = dict(tc="tommy_c25"); CANVAS_POSE = dict(tc="tommy_c25_helmet_on_stick"); PLATE = None; FACTORY = False
PRE = dict(cast=[])


def mk():
    m = F.S["mark"]; return Vector(m["pos"]), math.radians(m["face_deg"])


def cam(g):
    p, a = mk(); u = C.calm((g - 254) / 37.0)
    d = 4.1
    loc = Vector((p.x + math.cos(a) * d + 0.4, p.y + math.sin(a) * d, p.z + 2.0))
    look = Vector((p.x + 0.4, p.y, p.z + 1.3 + 1.5 * u))                 # tilt up with the helmet
    return loc, look, 28.0


def acts(g):
    import puppet
    p, a = mk(); k = g - 260
    duck = R.story("tommy_c25_duck"); up = R.story("tommy_c25_helmet_on_stick")
    t = C.smooth((k - 4) / 12.0)
    ps = puppet.lerp_pose("tommy_c25", duck, up, t)
    ps["prop_r"] = up["prop_r"]; ps["prop_l"] = up.get("prop_l"); ps["light25"] = -1; ps["rim25"] = 0.6
    ps["blink"] = R.blink(g, [268])
    if "prop_r" in up and isinstance(up["prop_r"], dict):
        pr = dict(up["prop_r"]); pr["angle"] = round(pr.get("angle", -80) + 6 * math.sin(k * 0.7) * t, 2); ps["prop_r"] = pr
    return {"tc": dict(pos=(p.x, p.y, p.z), pose=ps, flip=False)}


def focus(g): p, a = mk(); return (p.x, p.y, p.z + 2.0)


ck.main(sys.modules[__name__])
