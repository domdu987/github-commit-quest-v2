#!/usr/bin/env python3
"""s59: row 59 (g 1746-1777) W "ที่ที่คนข้ามไม่ได้": the Mark I stands across the trench (set_crossing u = 1); four Tommies (different members, real walk cycles, 0.1 D per frame) walk over the
crossing behind it.  FRONT cross_flee wide.  PULL 10 % (reveals the Tommies)."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "s06"))
import ck, rig25 as R
C, F, cast25 = R.C, R.F, R.cast25; from mathutils import Vector
PRESET = "cross_flee"; HAZE = 0.0006; ROWS = (59, 1746, 1778)
ACTORS = dict(a="tommy_a25", b="tommy_b25", c="tommy_c25", d="tommy_d25"); PLATE = None; FACTORY = False
PRE = dict(cards=[])
DOF = False
LANES = dict(a=(-7.0, 0.2), b=(-9.6, 2.0), c=(-6.0, 3.6), d=(-11.0, -1.2))


def gz(x, y): return F.gh(x, y)


def hook(rig, g):
    import tank25 as TK
    TK.set_crossing(F.S["tank"], 1.0)


def cam(g):
    u = C.calm((g - 1740) / 44.0)
    k = 1.0 + 0.10 * u
    c0 = Vector((-15.0, -5.0, 3.0)); look = Vector((3.0, 3.0, 2.2))
    return look + (c0 - look) * k, look, 26.0


def acts(g):
    k = g - 1746; out = {}
    for nm in "abcd":
        x0, y = LANES[nm]
        x = x0 + 0.1 * k
        mem = ACTORS[nm]
        p = cast25.cycle(mem, (k + 6 * "abcd".index(nm)) / 28.0, "walk")
        p = dict(p); p["light25"] = -1; p["rim25"] = 0.6
        out[nm] = dict(pos=(x, y, gz(x, y)), pose=p, flip=False)
    return out


def focus(g): return (0.0, 2.0, 1.5)


ck.main(sys.modules[__name__])
