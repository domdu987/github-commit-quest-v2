#!/usr/bin/env python3
"""s10: row 10 (g 232-259) C "ขุดสนามเพลาะ": tommy_d25 digging furiously with the SHOVEL (dig_a / dig_b alternate, dirt25 flies), waist-up inside the British trench, sandbag wall behind.
FRONT front_close_britishtrench.  PUSH 10 %."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "s06"))
import ck, rig25 as R
C, F = R.C, R.F; from mathutils import Vector
PRESET = "front_close_britishtrench"; HAZE = 0.0006; ROWS = (10, 232, 260)
ACTORS = dict(td="tommy_d25"); PLATE = None; FACTORY = False
PRE = dict(cast=[])


def mk():
    m = F.S["mark"]; return Vector(m["pos"]), math.radians(m["face_deg"])


def cam(g):
    p, a = mk()
    d, u = ck.push(g, sys.modules[__name__], 3.0, 0.10)
    loc = Vector((p.x + math.cos(a) * d + 0.5, p.y + math.sin(a) * d, p.z + 2.0))
    look = Vector((p.x + 0.5, p.y, p.z + 1.9))
    return loc, look, 28.0


def acts(g):
    p, a = mk(); k = g - 232
    ph = (k // 4) % 2
    ps = ck.pose("tommy_d25_dig_a" if ph == 0 else "tommy_d25_dig_b", g)
    ps["dirt25"] = 1.0 if ph == 1 else 0.3; ps["t"] = round((k * 0.13) % 1.0, 3)
    ps["blink"] = R.blink(g, [240, 254])
    ps["squash"] = [1.03, 0.97] if ph == 1 and k % 4 == 0 else [1.0, 1.0]
    return {"td": dict(pos=(p.x, p.y, p.z), pose=ps, flip=False)}


def focus(g): p, a = mk(); return (p.x, p.y, p.z + 2.4)


ck.main(sys.modules[__name__])
