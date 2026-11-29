#!/usr/bin/env python3
"""s12: row 12 (g 285-315) M "เจอปืนกลทันที": the German MG nest across the wire puffs; the helmet on tommy_c25's stick PINGS and SPINS (comic, bloodless); PUNCH 20 % on the ping (g 295).
FRONT front_parapet (mg nest with flash).  german_c25 crouched at the gun."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "s06"))
import ck, rig25 as R
C, F = R.C, R.F; from mathutils import Vector
PRESET = "front_parapet"; HAZE = 0.0006; ROWS = (12, 285, 316)
ACTORS = dict(tc="tommy_c25", gc="german_c25"); CANVAS_POSE = dict(tc="tommy_c25_helmet_on_stick", gc="german_c25_mg_fire"); PLATE = None; FACTORY = False
PRE = dict(cards=[])
TX, TY = -29.5, 0.4
NX, NY = -5.2, 5.0
PING = 295


def gz(x, y): return F.gh(x, y)


def cam(g):
    k = C.out_cubic((g - PING) / 7.0) if g >= PING else 0.0                   # PUNCH 20 %
    u = C.calm((g - 279) / 43.0)
    loc = Vector((-33.0, -0.5, 2.6))
    look = Vector((-4.0 + 1.0 * u, 5.0, 1.4))
    return loc, look, 30.0 * (1 + 0.2 * k)


def acts(g):
    k = g - 285
    tc = R.story("tommy_c25_helmet_on_stick"); tc["light25"] = -1; tc["rim25"] = 0.6
    pr = dict(tc["prop_r"]) if isinstance(tc.get("prop_r"), dict) else {"type": "helmet_stick25", "angle": -82}
    since = g - PING
    if since >= 0:                                                                # ping: the stick jerks and the helmet spins away
        pr["angle"] = round(pr.get("angle", -82) + 40 * math.exp(-since / 5.0) * math.sin(since * 1.6), 2)
        tc["squash"] = [1.04, 0.96] if since < 3 else [1.0, 1.0]
        tc["expr"] = "shocked"
    tc["prop_r"] = pr; tc["blink"] = R.blink(g, [289])
    gcp = R.story("german_c25_mg_fire"); gcp["light25"] = 1 if False else -1; gcp["rim25"] = 0.6
    gcp["fire25"] = 1.0 if (k % 4) < 2 else 0.0
    return {"tc": dict(pos=(TX, TY, gz(TX, TY)), pose=tc, flip=False),
            "gc": dict(pos=(NX + 0.6, NY, gz(NX + 0.6, NY)), pose=gcp, flip=True)}


def focus(g): return (TX, TY, gz(TX, TY) + 2.5)


ck.main(sys.modules[__name__])
