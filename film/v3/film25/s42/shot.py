#!/usr/bin/env python3
"""s42: row 42 (g 1266-1300) M "ที่เหลือติดหล่ม": a Mark I sunk to its sponsons in the mud, four Tommies (different members, staggered push poses, steps) push on the hull; mud heaps round the tracks.
FRONT front_stuck.  PULL 10 %."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "s06"))
import ck, rig25 as R
C, F = R.C, R.F; from mathutils import Vector
PRESET = "front_stuck"; HAZE = 0.0006; ROWS = (42, 1266, 1301)
ACTORS = dict(a="tommy_a25", b="tommy_b25", c="tommy_c25", d="tommy_d25"); PLATE = None; FACTORY = False
PRE = dict(cards=[])
CREW = dict(a=(1.4, -45.6), b=(2.3, -47.2), c=(1.2, -48.8), d=(2.2, -50.4))


def gz(x, y): return F.gh(x, y)


def cam(g):
    u = C.calm((g - 1260) / 47.0)
    d = 1.0 + 0.10 * u
    c0 = Vector((5.2, -53.2, 1.7)); look = Vector((-0.2, -48.4, 1.3))
    return c0 + (c0 - look) * (d - 1.0) * 0.8, look, 26.0


def acts(g):
    k = g - 1266; out = {}
    for i, (nm, mem) in enumerate((("a", "tommy_a25"), ("b", "tommy_b25"), ("c", "tommy_c25"), ("d", "tommy_d25"))):
        x, y = CREW[nm]
        p = ck.pose(mem + "_push", g)
        ph = (k * 0.35 + i * 1.3)
        p["lean"] = round(24 + 5 * math.sin(ph), 2); p["t"] = round((k * 0.1 + i * 0.2) % 1.0, 3)
        p["squash"] = [round(1.0 - 0.03 * math.sin(ph), 3), round(1.0 + 0.03 * math.sin(ph), 3)]
        p["blink"] = R.blink(g, [1272 + 5 * i, 1290 - 3 * i])
        out[nm] = dict(pos=(x + 0.12 * math.sin(ph), y, gz(x, y)), pose=p, flip=True)
    return out


def focus(g): return (1.5, -48.0, 1.8)


ck.main(sys.modules[__name__])
