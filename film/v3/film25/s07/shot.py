#!/usr/bin/env python3
"""s07: row 7 (g 154-190) W "คืออย่างนี้นะ ปี 1915": front_aerial over the two zig-zag trench lines; tiny Tommies dig with shovels in the British line (drawn 2x so they read), a German
digging across the wire.  Crane-down tilt + PUSH 10 %."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "s06"))
import ck, rig25 as R
C, F = R.C, R.F; from mathutils import Vector
PRESET = "front_aerial"; HAZE = 0.0006; ROWS = (7, 154, 191)
ACTORS = dict(t1="tommy_d25", t2="tommy_a25", g1="german_b25"); PLATE = None; FACTORY = False
PRE = dict(cards=[])
SC = 2.2
SPOTS = dict(t1=(-28.0, -6.0), t2=(-33.0, 8.0), g1=(-1.0, 4.0))
DOF = False


def gz(x, y): return F.gh(x, y)


def cam(g):
    u = C.calm((g - 148) / 49.0)
    loc = Vector((-62.0 + 5.5 * u, -22.0 + 2.0 * u, 42.0 - 8.0 * u))                   # crane down
    look = Vector((-18.0, 2.0, 2.0))
    return loc, look, 24.0 * (1 + 0.10 * u)


def acts(g):
    k = g - 154; out = {}
    for nm, mem in (("t1", "tommy_d25"), ("t2", "tommy_a25"), ("g1", "german_b25")):
        x, y = SPOTS[nm]
        if mem.startswith("tommy_d"):
            ph = ((k + 0) // 4) % 2
            p = ck.pose("tommy_d25_dig_a" if ph == 0 else "tommy_d25_dig_b", g); p["dirt25"] = 1.0 if ph else 0.3; p["t"] = round((k * 0.13) % 1.0, 3)
        elif mem.startswith("tommy_a"):
            ph = ((k + 2) // 4) % 2
            p = ck.pose("tommy_d25_dig_a" if ph == 0 else "tommy_d25_dig_b", g); p["dirt25"] = 1.0 if ph else 0.3
        else:
            p = ck.pose("german_b25_stand", g)
        out[nm] = dict(pos=(x, y, gz(x, y)), pose=p, flip=(nm == "g1"), scale=SC)
    return out


def focus(g): return (-28.0, -6.0, 1.0)


ck.main(sys.modules[__name__])
