"""S086 (B)  'ทุกตัวบนทางด่วน / หยุดวิ่ง'  -- EW 24 mm locked, high on the median side looking back down the jam behind the
truck: the infected sprint north between the cars, and on 'หยุดวิ่ง' every one of them stops where it is and stands,
head twitching (on twos), while three living people keep running past them."""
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

LOC = "CAB"; CLASS = "B"; CAST = L.INF[:11] + ["c_x1", "c_x4", "c_x6"]
CAM, LOOK, LENS = (-3.0, 190.0, 8.0), (-13.0, 172.5, 0.6), 42     # 12-04: was (3, 186, 9.5) 24 mm: tiny figures
# v3: the rows FREEZE at these marks (x, y_stop): all in the part of the road this lens sees, the whole figure above the
# caption band (feet above y 395 of 640; the band starts at 410), staggered in depth; each runs in from 6-7 m behind its mark.  The three cars in the
# foreground are moved out of the shot (setup) and the lane test skips hidden cars (L.path_clear's ray still hit them).
ROWS = [("d_inf0", -12.4, 175.4, 0.10), ("d_inf1", -9.9, 174.6, 0.55), ("d_inf2", -10.9, 172.6, 0.30), ("d_inf3", -14.8, 175.8, 0.80),
        ("d_inf4", -13.4, 173.6, 0.20), ("d_inf5", -9.6, 170.6, 0.65), ("d_inf6", -12.0, 171.0, 0.40), ("d_inf7", -15.6, 173.0, 0.90),
        ("d_inf8", -14.2, 170.6, 0.05), ("d_inf9", -16.9, 175.2, 0.50), ("d_inf10", -17.0, 171.4, 0.75)]   # feet y 306-389 of 640
RUN = [("c_x1", "praew", -12.35, 181.5, 0.10, "terrified"), ("c_x4", "tos", -19.5, 178.0, 0.55, "scared"), ("c_x6", "james", -6.55, 178.5, 0.30, "terrified")]
T_STOP = 1.20


def setup(F):
    L.prep_cab(F, ext=True, siren=True)
    rows = bpy.data.collections.get("ROWS")
    near = []
    for o in (rows.objects if rows else []):                # the instanced jam cars between this camera and the freeze marks
        p = o.matrix_world.translation                      # (hide_render on an instancer did not take them out of the
        if -21.5 <= p.x <= -5.0 and 166.0 <= p.y <= 192.0:  # render, and the lane test's ray still hit them): moved 400 m
            near.append(o.name); F.nudge(o.name, dloc=(0.0, 0.0, -400.0))   # down for this shot; begin() puts them back
    if bpy.data.objects.get("truck_b") is not None:         # the blue box truck in lane 2 (s 160-177, its cyan box was the
        near.append("truck_b"); F.nudge("truck_b", dloc=(0.0, 0.0, -400.0))   # clipped box at top left): a set prop, not a ROWS car
    F.hide_roots(["unipole_panel_0"])                     # its magenta face + amber sun mirrored in the wet road at left
    bpy.context.view_layer.update()                       # once the box truck was gone (the panel is above this frame)
    print("S086 v3 cars moved out of the shot:", near, flush=True)


def _hidden(ob):
    while ob is not None:
        if ob.hide_render: return True
        ob = ob.parent
    return False


def _clear(F, x, y, r=0.4):
    """L.deck_clear that also skips hidden objects."""
    dg = bpy.context.evaluated_depsgraph_get()
    bad = ("beam", "steam", "cone", "rain", "shaft", "glow", "halo", "smoke", "spark", "fog", "x1_burst", "_sil")
    for dx, dy in ((0, 0), (r, 0), (-r, 0), (0, r), (0, -r)):
        o = Vector((x + dx, y + dy, 7.0))
        for _ in range(64):
            hit, loc, nrm, i, ob, m = F.sc.ray_cast(dg, o, Vector((0, 0, -1)))
            if not hit: break
            if ob is not None and (any(b in ob.name.lower() for b in bad) or ob.pass_index == 2 or not ob.visible_camera or _hidden(ob)):
                o = loc + Vector((0, 0, -0.01)); continue
            if loc.z > 0.35: return False
            break
    return True


def _lane(F, x, y0, y1):
    """the first x near the mark whose run-in is clear (None: no lane)."""
    for dx in (0.0, 0.6, -0.6, 1.2, -1.2):
        y = y0; ok = True
        while y <= y1 + 1e-6:
            if not _clear(F, x + dx, y): ok = False; break
            y += 1.0
        if ok and _clear(F, x + dx, y1): return x + dx
    return None


def frame(F, g, t, u):
    L.always(F)
    tau, tc, tt = L.clock(F, t)
    tau = max(tau, 0.0)
    F.camera(Vector(CAM), Vector(LOOK), F.pick(LENS, LENS - 3), focus=Vector(LOOK) + Z(0.2), k=4.0, kmax=12, shake=hand_cam(t, 0.02, 0.5))
    for i, (key, x, ys, ph) in enumerate(ROWS):
        a = getattr(F, key)
        ts = T_STOP - 0.16 + 0.083 * (i % 4)
        cyc = B.take_cached(F, key, lambda a=a, ph=ph, key=key: L.gait9.Sprint(a.a.spec, phase=ph, seed=sum(ord(c) for c in key)))
        y0 = ys - cyc.v * a.a.sc * ts
        x = B.take_cached(F, "x_" + key, lambda x=x, y0=y0, ys=ys, key=key: (lambda r: (print("S086 v3 row", key, "mark", (x, ys), "lane", r, flush=True), r)[1])(_lane(F, x, y0, ys)))
        if x is None:
            a.hide(); continue
        if tau < ts + 0.084:
            B.seq_put(F, a, cyc, min(tau, ts), Vector((x, y0, 0.0)), L.NORTH, view="side", upd=dict(blink=0))
        else:
            loc = (x, y0 + cyc.v * a.a.sc * ts, 0.0)
            rel = B.rel_side(F, loc, facing(L.NORTH)); s = -1 if rel > 0 else 1
            tw = int((tau + 0.13 * i) * 6) % 3
            a.set(loc=loc, face=facing(L.NORTH), view="side", s=s, expr="searching", blink=0, legs="wide" if i % 2 else "stand", lean=6.0,
                  head=(0, (-8, 0, 7)[tw], 0.02, 0.0), arm_n="hang", arm_f="hang")
            a.a.walk_lock = 90.0 if rel >= 0 else -90.0
    for key, who, x, y0, ph, ex in RUN:
        a = getattr(F, key)
        L.run(F, a, who, tau, (x, y0, 0.0), L.NORTH, phase=ph, upd=dict(expr=ex, blink=0))
    return L.post_cab(1.6, lift_kind="x", flat=dict(AMB=0.85, GLOW=0.42))


def late(F, g, t, u):
    if once(F):
        B.no_lamp(F); F.shadows(Vector((-11.0, 175.0, 1.0)))
