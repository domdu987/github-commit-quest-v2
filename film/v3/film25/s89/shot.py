#!/usr/bin/env python3
"""s89 (rows 8+9, g 191-231) M "สงครามโลก ทั้งสองฝ่าย": low across no-man's-land: tommy_a25 peeks over the British sandbags in the foreground (left); across the wire german_a25 (mirrored,
drawn 1.5x so he reads at that distance) peeks back from the German trench (right).  FRONT front_parapet.  FOLLOW pan from the Tommy to the German (~30 % of the width per second)."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "s06"))
import ck, rig25 as R
C, F = R.C, R.F; from mathutils import Vector
PRESET = "front_parapet"; HAZE = 0.0006; ROWS = (8, 191, 232)
ACTORS = dict(ta="tommy_a25", ga="german_a25"); PLATE = None; FACTORY = False
PRE = dict(cards=[], extras=[])
TX, TY = -29.8, -0.1
GX, GY = -2.0, -4.0


def gz(x, y): return F.gh(x, y)


def cam(g):
    u = C.calm((g - 185) / 53.0)
    loc = Vector((-33.5, -1.4, 2.6))
    ang = math.radians(15.0 - 19.5 * u)                                  # pan from the Tommy (left) to the German (right)
    look = Vector((loc.x + 30 * math.cos(ang), loc.y + 30 * math.sin(ang), 1.5))
    return loc, look, 26.0 + 8.0 * u


def acts(g):
    k = g - 191
    ta = R.story("tommy_a25_peek"); ta["light25"] = -1; ta["rim25"] = 0.6; ta["blink"] = R.blink(g, [199, 214])
    ta["yaw"] = round(0.7 + 0.2 * math.sin(k * 0.2), 3)
    ga = R.story("german_a25_peek"); ga["light25"] = -1; ga["rim25"] = 0.6; ga["blink"] = R.blink(g, [206, 224])
    ga["head_roll"] = round(3 * math.sin(k * 0.25), 2)
    return {"ta": dict(pos=(TX, TY, gz(TX, TY)), pose=ta, flip=False),
            "ga": dict(pos=(GX, GY, gz(GX, GY)), pose=ga, flip=True, scale=2.3)}


def focus(g): return (TX, TY, gz(TX, TY) + 2.0)


FSTOP = 4.0
ck.main(sys.modules[__name__])
