"""hook3d/shots3d.py -- the hook's 24 shots re-staged with the toon-3D cast (one class per shot, table SHOTS / by_id / shot_of).

Each shot exposes (F = stageH.HookStage, g = film frame, may be fractional for motion-blur keys, t = g / 24, u = 0..1 in the shot):

    ID, RANGE (g0, g1)      the approved cut (v10/film/common.shot_range: unchanged)
    REP                     the representative frame of the staging sheet
    cam(F, g, t, u)         the camera: transcribed from v10/film/shots/sNN.py (same positions, lenses, moves, shake)
    setup(F)                per-shot set dressing + F.set_lamp(...) (the puppet shot's work-lamp place)
    cast(F, g)              {actor: dict(loc=world soles, rot=facing deg, P=pose dict[, h=height][, raw=True])}: who is in the
                            shot and the pose at g. Now: key poses blended with the puppet shot's own timing; the animation
                            step replaces these by performances (same signature)
    props(F, g, t, u)       props / door / screens for g; may return post options
    baked(F, ga, gb)        optional: called after the poses are baked (anchors that depend on the 3D pose)
    POST                    post options of the set's post (exposure, tilt, vignette ...) as the puppet shot returned them
    NOTE                    what differs from the puppet shot and why

Actor names: kong, crew, driver, x0..x9 (extras). Props: F.props["radio" | "phone" | "sparks"], Kong's own cutter / phone.
"""
import math
from mathutils import Vector, Euler, Quaternion, Matrix
import bpy
import common as C
from common import clamp, smooth, lerp, ramp, ease_out, ease_in
import toon3d as T3, t3_motion as M
import poses3d as PZ
from poses3d import mix
from stageH import facing, KONG_H, CREW_H, DRV_H, DRV_SEAT_K, B, presets, C2

BITE_T = C.CUES["cutter"]; PHONE_T = C.CUES["phone"]; LIFT_T = 41.657; LUNGE_T = C.CUES["lunge"]; BITE2_T = C.CUES["scream"]; DOOR_OPEN = 68.0
SEAT_Z, SEAT_F = 0.70, -0.05          # the seated driver's root: height of his soles' plane and offset along the car from the seat's middle


def Z(z): return Vector((0, 0, z))
def hand_cam(t, amp, hz=2.2, seed=0.0): return C.shake(t, amp, hz, seed)
def twos(t): return C.on_twos(t)
def crew_at_door(F): return F.P(F.DM0(), -0.45, 1.25)
def door_dir(F): return F.A["kong_to_door_deg"]


# ----------------------------------------------------------------------------------------------- shared staging
def A(loc, rot, P, h=None, **kw):
    d = dict(loc=tuple(loc), rot=float(rot), P=P)
    if h: d["h"] = h
    d.update(kw); return d


def drv_seat(F, lift=0.0, wheel=0.0, fwd=0.0, up=0.0, head=None):
    a = F.actors["driver"]; loc = Vector((F.seat.x, F.seat.y, 0.0)) + F.fwd * (SEAT_F + fwd) + Z(SEAT_Z + up)
    P = PZ.drv_seated(a, lift, wheel)
    if head: P["head"] = head
    return A(loc, facing(F.fwd), P, h=DRV_H * DRV_SEAT_K)


def opened(d, ang, head=0.6):
    """turn a figure's feet and hips by `ang` degrees toward the lens side (+ = to his left) while the chest stays on its work
    (the spine twists back) and the head comes `head` x ang round with the hips: how a 3D figure shows the face the puppet
    showed by drawing a 3/4 head on a profile body."""
    if not ang: return d
    P = d["P"]
    for k in ("spine", "chest"):
        v = P.get(k, (0.0, 0.0, 0.0)); P[k] = (v[0], v[1] - ang * 0.5, v[2])
    v = P.get("head", (0.0, 0.0, 0.0)); P["head"] = (v[0], v[1] + ang * head, v[2])
    d["rot"] += ang; return d


def kshift(F, open_=0.0):
    """how far Kong stands from the set's kong_mark at the door so that the tips of the cutter in his two hands (raised key pose)
    sit on the door seam (the set's cutter_jaw mark). Solved once per stance from the 3D pose; used by every shot that has him
    at the door. F._jaw[open_] = where the tips then are."""
    ks = F.__dict__.setdefault("_ks", {}); jw = F.__dict__.setdefault("_jaw", {})
    if open_ not in ks:
        e = opened(A(F.K, door_dir(F), PZ.kong_cutter(lean=10.0, raise_=1.0)), open_)
        tip = F.solve_entry("kong", e, "prop.R", TIP)
        d = Vector(F.A["cutter_jaw"]) + F.right * 0.30 - tip; d.z = 0.0          # the mark is 0.22 inside the door skin (the set cutter bites the edge there): the toon tips stop on the skin
        if d.length > 0.9: d = d.normalized() * 0.9
        print("kong door shift (open %g): %.2f units" % (open_, d.length), flush=True)
        ks[open_] = d; jw[open_] = tip + d
    return ks[open_]


TIP = (-T3.SH_X, 0.0, T3.HAND_Z - 0.52)          # rest-space point near the blades' tips of the cutter in the right hand
GAUGE = (-T3.SH_X, -0.046, T3.HAND_Z - 0.171)    # its battery gauge (middle bar)


def kong_door(F, g, raise_=1.0, lean=10.0, open_=45.0, **kw):
    """Kong braced at the driver's door with the cutter in both hands (F.K + the shift that puts the jaws on the seam); feet and
    hips `open_` degrees toward the lens side (the car's rear)."""
    t = g / 24.0; P = PZ.kong_cutter(lean=lean, raise_=raise_, **kw); PZ.face(P, blink=C.blink("kong", t))
    return opened(A(F.K + kshift(F, open_), door_dir(F), P), open_, head=0.65)


def crew_pry(F, g, loc=None, open_=40.0):
    t = g / 24.0; a = F.actors["crew"]; P = PZ.crew_pry(a, math.sin(t * 2 * math.pi * 1.1)); PZ.face(P, blink=C.blink("crew", t))
    return opened(A(loc if loc is not None else F.P(F.DM0(), 0.15, 1.25), facing(-F.right), P), open_, head=0.6)


def extras(F, g, only=None, spots=None):
    d = {}; t = g / 24.0
    for i, e in enumerate(F.extras):
        if only is not None and i not in only: continue
        loc, rot = (spots or {}).get(i) or F.extra_home[e.name]
        d[e.name] = A(loc, rot, C2.pose(e, PZ.extra_idle(e, i, t)))          # C2.pose: the umbrella hand goes to the handle
    return d


ATK_C, ATK_D = (-0.48, 1.90), (-0.78, 0.93)     # the pair's marks (forward, out) from the door's middle: clear of the door opened to 68 deg (it sweeps forward -0.35..0.46, out 0.2..1.67)


def attack_dirs(F):
    """the bitten worker has twisted away from the car toward the road behind it (where every lens of S21-S24 stands); the
    driver, out of the doorway, is on him from behind his shoulder."""
    c = (-F.fwd * 0.60 + F.right * 0.80).normalized()
    return c, (F.fwd * 0.30 + F.right * 0.97).normalized()


def bitten_pose(F, w=0.0, w2=0.0):
    cr = F.actors["crew"]; P = PZ.crew_bitten(cr, w, w2, turn=14.0)
    P["hips"] = (0.0, -0.03, -0.03, 7.0 + 2.5 * w, 0.0, 0.0); P["chest"] = (3.0, 0.0, 0.0); P["head"] = (-9.0 + 3.0 * w2, 14.0, 5.0)
    P["armL"] = T3.arm_fk(fwd=58.0, out=30.0, elbow=44.0, side=1); P["armR"] = T3.arm_fk(fwd=44.0, out=22.0, elbow=74.0, side=-1)
    return P


def attack(F, g):
    """the driver on the young worker after the bite (S21 end, S22-S24): the worker faces away from the car, the driver behind
    his shoulder 0.64 m (model) away, a small stagger. Marks in the car's frame (forward, out of the door)."""
    t = g / 24.0; w = math.sin(t * 2 * math.pi * 1.7); w2 = math.sin(t * 2 * math.pi * 2.3 + 1.0); b = F.DM0(); c, dd = attack_dirs(F)
    dv = F.actors["driver"]
    return {"crew": A(F.P(b, ATK_C[0] + 0.05 * w, ATK_C[1] + 0.06 * w2), facing(c), bitten_pose(F, w, w2)),
            "driver": A(F.P(b, ATK_D[0] + 0.05 * w, ATK_D[1] + 0.06 * w2), facing(dd), PZ.drv_bite(dv, w))}


def rescue_lamp(F, cam_side=1.0, energy=8000.0):
    base = F.P(F.door_mid, 5.5, 3.2 * cam_side); F.set_lamp((base.x, base.y), tuple(F.P(F.door_mid, 0, 1.0, 0)), energy)


def call_lamp(F):
    F.set_lamp(F.PM + Vector((5.2, 6.5, 0)), F.PM + Z(1.2), 9000.0)


def hide_suv_lamps(F):
    F.hide_roots(["headlight_l2_b_-1", "headlight_l2_b_1", "cone_headlight_l2_b_-1", "cone_headlight_l2_b_1"])


def kong_props(F, cutter=True, phone=None, pouch=True, screen=None):
    """Kong's own props for the shot: the cutter in his right hand, the phone in hand `phone` ("L" / "R" / None), the phone's
    top edge showing in the strap pouch. screen = "missed" | "incoming" | "ended": the hook's screen PNG on the phone in his LEFT hand."""
    k = F.kong; k.give("cutter", "R", on=cutter)
    ks = getattr(F, "kscreen", None)
    if ks is not None:
        ks.show(bool(screen) and phone == "L")
        if screen: ks.screen(screen)
    k.give("phone", phone or "L", on=phone is not None)
    for nm in ("pouch_phone", "pouch_phone_hull"): F.extra[nm].hide_render = not pouch
    if F.extra.get("buzz") is not None: F.extra["buzz"].hide_render = True


def reach(F, nm, d, side, target, iters=6):
    """move the wrist target of arm `side` of cast entry d (pose arm dict with `w`) until the palm centre (the prop bone's
    origin) is on the world point `target`: Newton steps on the solver itself (no bake). Returns the miss in stage units."""
    sx = 1 if side == "L" else -1; key = "arm" + side; pt = (sx * T3.SH_X, 0.0, T3.HAND_Z); bone = "prop." + side
    arm = dict(d["P"][key]); d["P"][key] = arm; w = Vector(arm["w"]); target = Vector(target); e = Vector((9, 9, 9))
    for it in range(iters):
        arm["w"] = tuple(w); p0 = F.solve_entry(nm, d, bone, pt); e = target - p0
        if e.length < 0.008: break
        J = Matrix.Identity(3)
        for i in range(3):
            w2 = w.copy(); w2[i] += 0.02; arm["w"] = tuple(w2); c = (F.solve_entry(nm, d, bone, pt) - p0) / 0.02
            for r in range(3): J[r][i] = c[r]
        try: dw = J.inverted() @ e
        except Exception: break
        if dw.length > 0.12: dw = dw.normalized() * 0.12
        w += dw
    arm["w"] = tuple(w); return e.length


def hero_hold(F, g, expr="determined", head=(12.0, 0.0, 0.0), gaze=(0.0, -0.6)):
    """S08 / S09: Kong beside the hero cutter that bites the door seam (fixes3d: the set's cutter in toon style), facing the
    macro lens as the puppet did, his right hand in the D-handle and his left on the fore handle (wrist targets solved once
    with reach())."""
    from mathutils import Quaternion
    t = g / 24.0; c = F.props["cutter"]; Ct, Wd = presets.table(F.A); to_cam = Vector(Ct["macro"]["loc"]) - F.K; to_cam.z = 0; to_cam.normalize()
    P = T3.rest_pose(); PZ.face(P, expr, gaze=gaze, blink=C.blink("kong", t)); PZ.wide(P, 0.19, 0.0)
    P["hips"] = (0.0, 0.0, -0.03, 5.0, 0.0, 0.0); P["chest"] = (3.0, 0.0, 0.0); P["neck"] = (6.0, 0.0, 0.0); P["head"] = tuple(head)
    q = tuple(Quaternion((1.0, 0.0, 0.0), math.radians(-62.0)))
    P["armR"] = dict(w=(0.10, -0.22, -0.24), pole=(-0.8, 0.4, -0.4), hand=(0.0, 0.0, 0.0), habs=q, hw=1.0)
    P["armL"] = dict(w=(-0.14, -0.24, -0.22), pole=(0.8, 0.3, -0.5), hand=(0.0, 0.0, 0.0), habs=q, hw=1.0)
    P["fingR"] = (72.0, 84.0); P["fingL"] = (72.0, 84.0); P["shrugR"] = -0.008
    d = A(F.K - to_cam * 0.9, facing(to_cam), P)
    hw = F.__dict__.setdefault("_hold", {})
    if "R" not in hw:
        for sd in ("R", "L"):
            miss = reach(F, "kong", d, sd, c.grip(sd)); hw[sd] = d["P"]["arm" + sd]["w"]
            print("hero cutter: Kong's %s hand to the handle, miss %.3f units" % (sd, miss), flush=True)
    for sd in ("R", "L"): d["P"]["arm" + sd]["w"] = hw[sd]
    return d


def cutter_tip(F, f): return F.kong.world("prop.R", TIP, f)
def cutter_gauge(F, f): return F.kong.world("prop.R", GAUGE, f)


# ====================================================================================================== the shots
class Shot:
    PCT = 100; POST = {}; SUBJECT = None; NOTE = ""
    @classmethod
    def setup(cls, F): pass
    @classmethod
    def props(cls, F, g, t, u): return None


class S01(Shot):
    ID = "S01"; REP = 70; SUBJECT = "kong"
    T_WAIT, T_HEY, T_DEAD = C.word("เดี๋ยว!"), C.word("เฮ้ย!"), C.CUES["static2"]
    RISE = -0.10; RP = Vector((-5.1, 31.9, 1.72)); NOD = 12.0; PAST = 20.0
    NOTE = "radio = 3D toon handset + glove + sleeve (was one flat card), same size and place; Kong's turn to the lens is a body + head turn (was a drawing swap)"
    POST = {"exposure": 1.5, "tilt": 0.0}

    @classmethod
    def setup(cls, F):
        F.set_lamp(F.P(F.DM0(), 6.5, 6.0), F.K + Z(1.0), 8000.0); kong_props(F)
        F.fill("fill_a", tuple(cls.RP + Vector((1.2, -1.6, 1.4))), 60.0, (0.75, 0.85, 1.0), 0.4)

    @classmethod
    def cam(cls, F, g, t, u):
        R = cls.RP + Z(0.30); d = Vector((0.78, -0.63, 0)).normalized()
        push = smooth(ramp(t, cls.T_WAIT, cls.T_WAIT + 0.22))
        dist = 1.32 - 0.12 * ramp(t, 0, cls.T_WAIT) - 0.20 * push
        sh = hand_cam(t, 0.12, 1.0)
        k = max(0.0, 1 - (t - cls.T_HEY) / 0.45) if t >= cls.T_HEY else 0.0
        sh = tuple(a + b for a, b in zip(sh, hand_cam(t, 1.6 * k, 7.0)))
        loc = R + d * dist + Z(0.30 + 0.04 * u + cls.RISE * push)
        return F.camera(loc, R + Z(0.02 + 0.06 * push) + F.right * 0.05, F.pick(28, 24), roll=-3, focus=R, k=F.pick(10, 9), kmax=14, clip=0.03, shake=sh)

    @classmethod
    def cast(cls, F, g):
        t = g / 24.0; turn = smooth(ramp(t, cls.T_HEY + 0.10, cls.T_HEY + 0.34))      # he hears it and looks round (the puppet swapped drawings at +0.15)
        # v2: the skull itself comes round to the lens (it stopped about 40 deg short and the decal's cheat did the rest: the hair
        # cap was then behind the head ball and he read bald) and the head tips forward, so the fringe and the spikes show
        rot1 = door_dir(F) + 75.0; lens = cls.RP + Vector((0.78, -0.63, 0)).normalized() * 1.1
        need = (facing(lens - F.K) - rot1 + 180.0) % 360.0 - 180.0
        need += cls.PAST                                                # PAST deg beyond the lens: his mouth clears the handset's antenna stub
        P0 = PZ.kong_cutter(lean=10, raise_=1.0); P1 = PZ.kong_alarm(turn=max(-110.0, min(110.0, need))); PZ.wide(P1, 0.19, 0.0)
        P1["neck"] = (5.0, P1["neck"][1], 0.0); P1["head"] = (cls.NOD, P1["head"][1], 0.0)
        P = mix(P0, P1, turn); PZ.face(P, "alarmed" if turn > 0.5 else "serious", blink=0 if turn > 0.1 else C.blink("kong", t))
        return {"kong": A(F.K, door_dir(F) + 45.0 + 30.0 * turn, P), "driver": drv_seat(F)}

    @classmethod
    def props(cls, F, g, t, u):
        r = F.props["radio"]; r.show(True)
        kj = max(0.0, 1 - (t - cls.T_HEY) / 0.35) if t >= cls.T_HEY else 0.0
        sway = Vector((0.012 * math.sin(t * 2.1), 0.0, 0.016 * math.sin(t * 1.6 + 1) + 0.05 * kj * math.sin((t - cls.T_HEY) * 40)))
        r.put(cls.RP + sway, (math.radians(2 * math.sin(t * 1.3) + 5 * kj), 0, math.radians(47 + 3 * math.sin(t * 0.9))))
        gi = int(round(g)); e = float(C.envelope()[min(max(gi, 0), C.NF - 1)]) if t < cls.T_DEAD else 0.0
        if cls.T_HEY <= t < cls.T_DEAD and (gi // 2) % 2: e *= 0.15
        live = t < cls.T_DEAD
        r.led.node_tree.nodes["Emission"].inputs["Strength"].default_value = (1.5 + 70.0 * e) if live else 0.0
        r.disp.node_tree.nodes["Emission"].inputs["Strength"].default_value = 2.2 if live else (1.0 if (gi % 3 == 0 and t < cls.T_DEAD + 0.1) else 0.0)


class S02(Shot):
    ID = "S02"; REP = 126; SUBJECT = "kong"; POST = {"exposure": 1.7, "streak": 0.8}

    @classmethod
    def setup(cls, F): hide_suv_lamps(F); rescue_lamp(F); kong_props(F)

    @classmethod
    def cam(cls, F, g, t, u):
        e = ease_out(ramp(u, 0.12, 1.0), 2.0)
        loc = lerp((-12.35, 13.0, 0.32), (-12.0, 7.5, 8.5), e); look = lerp((-13.2, 30.0, 0.5), (-10.0, 37.0, 0.5), smooth(e))
        return F.camera(loc, look, F.pick(24, 20), roll=4.0 * math.sin(e * math.pi), focus=F.K, k=2.2, kmax=14, shake=hand_cam(t, 0.1, 1.0))

    @classmethod
    def cast(cls, F, g):
        d = {"kong": kong_door(F, g), "crew": crew_pry(F, g, F.P(F.DM0(), 1.5, 1.3)), "driver": drv_seat(F)}; d.update(extras(F, g)); return d


class S03(S02):
    ID = "S03"; REP = 160; POST = {"exposure": 1.7}

    @classmethod
    def setup(cls, F): rescue_lamp(F); kong_props(F); F.foreground("pole", side="left", cover=0.07, depth=6.0)

    @classmethod
    def cam(cls, F, g, t, u):
        return F.camera(lerp((7.2, 0.0, 21.0), (6.0, 4.5, 19.6), u), lerp((-9.0, 46.0, 0.0), (-10.2, 43.0, 0.0), u), F.pick(40, 34), focus=F.K, k=1.4, kmax=10)


class S04(S02):
    ID = "S04"; REP = 214; POST = {"exposure": 1.7}
    NOTE = "the six stranded people ahead of the dolly are the low-detail 3D extras (no umbrella, skirt, cap, glasses or phone as some puppets had)"

    @classmethod
    def setup(cls, F):
        hide_suv_lamps(F); rescue_lamp(F); kong_props(F)
        F._x4 = {}
        for a in F.actors.values(): a.arm.location = (0, 0, -500.0)
        bpy.context.view_layer.update()
        for i in range(6):                                   # ahead of where the dolly stops (y 10), beside their cars
            x0 = (-7.85, -5.25)[i % 2]; y0 = 16.0 + i * 3.6; best = None
            for k in range(30):
                dx = (k % 5 - 2) * 0.3 * (1 if i % 2 else -1); dy = (k // 5) * 0.6
                if F.free(x0 + dx, y0 + dy, 0.5): best = (x0 + dx, y0 + dy); break
            x, y = best or (x0, y0); F._x4[i] = ((x, y, 0.0), facing((0.5 if i % 2 == 0 else -0.5, -1.0)))
        for a in F.actors.values(): a.arm.location = (0, 0, 0)
        cls.ONLY = [i for i, e in enumerate(F.extras) if i < 6 or not (abs(F.extra_home[e.name][0][0] + 6.55) < 2.5 and -30 < F.extra_home[e.name][0][1] < 14)]

    @classmethod
    def cam(cls, F, g, t, u):
        e = ease_out(u, 2.4); y = -9.0 + 20.0 * e
        loc = Vector((-6.55 + 0.25 * math.sin(u * 3.0), y, 3.25 - 0.85 * e + 0.15 * math.sin(u * 2.0))); look = Vector((-7.6, 36.0, 1.9))
        return F.camera(loc, look, F.pick(22, 18), focus=look, k=2.0, kmax=16, shake=hand_cam(t, 0.15, 1.2))

    @classmethod
    def cast(cls, F, g):
        d = {"kong": kong_door(F, g), "crew": crew_pry(F, g, F.P(F.DM0(), 1.5, 1.3)), "driver": drv_seat(F)}
        d.update(extras(F, g, only=cls.ONLY, spots=F._x4)); return d


class S05(S02):
    ID = "S05"; REP = 246; POST = {"exposure": 1.75}

    @classmethod
    def cam(cls, F, g, t, u):
        loc = Vector((-9.45 + 1.2 * u, -34.0 + 3.0 * u, 13.0 + 9.0 * smooth(u))); look = Vector((-9.45, 150.0, 2.0 - 2.0 * u))
        return F.camera(loc, look, F.pick(50, 42), roll=-2.0 * u, focus=(-9.45, 60.0, 0.0), k=1.2, kmax=8)


class S06(Shot):
    ID = "S06"; REP = 292; SUBJECT = "kong"
    TC = Vector((4.4, -8.4, 0)).normalized(); CREW = (-0.72, 0.47)
    NOTE = "both hands are really on the tool (the puppet's rear hand was drawn on the handle); the young worker's free hand is empty (no pry bar)"

    @classmethod
    def axes(cls): return cls.TC, Vector((-cls.TC.y, cls.TC.x, 0))

    @classmethod
    def setup(cls, F):
        K = F.K; to_cam, side = cls.axes()
        F.hide_roots(["bike_a"]); kong_props(F)
        F.foreground("wheel", side="left", cover=F.pick(0.34, 0.22), depth=1.6)
        F.set_lamp(K - to_cam * 5.5 + side * F.pick(5.2, 6.5), K + Z(1.0), 9000.0)

    @classmethod
    def cam(cls, F, g, t, u):
        K = F.K; to_cam, side = cls.axes()
        d = F.pick(3.5, 5.6) - 0.35 * ease_out(u)
        loc = K + to_cam * d + side * (0.55 - 0.55 * u) + Z(0.90 + 0.10 * u)
        look = K + Z(1.62 + 0.20 * u) + side * F.pick(-0.55, -1.2)
        return F.camera(loc, look, F.pick(28, 24), focus=K + Z(2.4), k=7.0, kmax=22)

    @classmethod
    def cast(cls, F, g):
        t = g / 24.0; to_cam, side = cls.axes(); T_NAME = C.word("เจ้าหน้าที่กู้ภัย")
        up = smooth(ramp(t, T_NAME + 0.05, T_NAME + 0.55))        # he settles his grip, then looks up from the tool toward the wreck
        P = PZ.kong_cutter(lean=6, raise_=0.55, head=(10.0 - 16.0 * up, 6.0 * up, 0.0), gaze=(0.3 * up, 0.1 * up)); PZ.face(P, blink=C.blink("kong", t))
        # v2: the young worker BEHIND Kong and smaller: against the rear door's skin (0.47 out of it: his back clears the car),
        # 0.95 to Kong's right on screen and 0.2 further from the lens than Kong (v1: 0.47 NEARER, as big as Kong and square to the
        # lens; the puppet card at K - side * 1.30 - to_cam * 0.15 stood inside the door skin). He watches Kong's tool: body 3/4, head to Kong
        cl = F.P(F.DM0(), cls.CREW[0], cls.CREW[1]); cr = F.actors["crew"]
        Pc = PZ.crew_ready(cr, math.sin(t * 2 * math.pi * 0.7)); PZ.face(Pc, blink=C.blink("crew", t), gaze=(-0.5, -0.2))
        Pc["neck"] = (0.0, -8.0, 0.0); Pc["head"] = (5.0, -14.0, 0.0)
        return {"kong": A(F.K, facing(to_cam) - 25, P), "crew": A(cl, facing(to_cam * 0.62 + side * 0.78), Pc), "driver": drv_seat(F)}


class S07(Shot):
    ID = "S07"; REP = 334; SUBJECT = "kong"; POST = {"exposure": 1.6}
    NOTE = "Kong stands where his 3D arms + tool reach the door seam (up to 0.6 D nearer the door than the puppet's mark)"

    @classmethod
    def setup(cls, F): F.set_lamp(F.P(F.DM0(), 6.0, 5.0), F.K + Z(1.0), 9000.0); kong_props(F)

    @classmethod
    def cam(cls, F, g, t, u):
        b = F.DM0(); e = ease_out(u, 1.8)
        loc = F.P(b, -6.4 + 1.5 * e, 3.3 - 0.5 * e, 0.85 + 0.25 * e); look = F.P(b, 0.2, 0.6, 1.55)
        return F.camera(loc, look, F.pick(30, 26), focus=F.K + Z(2.2), k=5.0, kmax=20, shake=hand_cam(t, 0.12, 1.2))

    @classmethod
    def cast(cls, F, g):
        t = g / 24.0; r = smooth(ramp(t, 12.7, 13.6))            # he raises the cutter to the seam and leans into it
        cr = F.actors["crew"]; Pc = PZ.crew_ready(cr, math.sin(t * 2 * math.pi * 0.7)); PZ.face(Pc, blink=C.blink("crew", t))
        return {"kong": kong_door(F, g, raise_=0.25 + 0.75 * r, lean=6 + 8 * r, open_=55.0), "crew": A(F.K + F.right * 0.50 + F.fwd * 2.3, facing(-F.right) + 65.0, Pc),
                "driver": drv_seat(F), **extras(F, g)}


class S08(Shot):
    ID = "S08"; REP = 364; SUBJECT = "kong"; POST = {"exposure": 1.05, "tilt": 0.0}
    NOTE = ("v2: the puppet macro restored: the big rescue cutter (fixes3d: the set's modelled cutter rebuilt in toon style at its own place) "
            "horizontal at the door seam, jaws working, sparks at the contact; the camera is the puppet shot's (offsets from the set's cutter_jaw mark). "
            "Kong really holds it (both gloves on the handles), sharp behind it; the hero tool is 2.2 x the size of the cutter he carries in the wide shots")

    @classmethod
    def setup(cls, F): F.set_lamp(F.P(F.DM0(), -6.0, 5.0), F.K + Z(1.0), 4000.0); kong_props(F, cutter=False)

    @classmethod
    def jaw(cls, F): return Vector(F.A["cutter_jaw"])

    @classmethod
    def cam(cls, F, g, t, u):
        jaw = cls.jaw(F)
        k = max(0.0, 1 - (t - BITE_T) / 0.5) if t >= BITE_T else 0.0
        sh = tuple(a + b for a, b in zip(hand_cam(t, 0.15, 1.5), hand_cam(t, 1.2 * k, 9.0))); p = smooth(u)
        loc = jaw + F.fwd * (1.95 - 0.60 * p) + F.right * (1.70 - 0.42 * p) + Z(0.62 - 0.14 * p); look = jaw + F.right * 0.50 + Z(0.05)
        return F.camera(loc, look, F.pick(50, 40), focus=jaw + F.right * 0.3, k=F.pick(24, 20), kmax=30, clip=0.03, shake=sh)

    @classmethod
    def cast(cls, F, g): return {"kong": hero_hold(F, g, expr="serious", head=(14.0, 0.0, 0.0)), "driver": drv_seat(F)}

    @classmethod
    def props(cls, F, g, t, u):
        B2 = BITE_T + 0.62; ts = cls.RANGE[0] / 24.0; c = F.props["cutter"]; c.show(True)
        # the jaws work as in the puppet shot: they feel for the seam (open -> half), bite shut on the sound cue, ease, bite again
        jw = 1.0 - 0.45 * smooth(ramp(t, ts + 0.1, BITE_T - 0.06))
        if t >= BITE_T: jw = 0.55 * (1 - ease_out(ramp(t, BITE_T, BITE_T + 0.14), 2.5)) + 0.30 * smooth(ramp(t, BITE_T + 0.25, BITE_T + 0.52))
        if t >= B2: jw = 0.30 * (1 - ease_out(ramp(t, B2, B2 + 0.12), 2.5))
        c.jaw(jw); c.bars(3)
        amt = 0.0 if t < BITE_T else max(1.0 - (t - BITE_T) / 0.6, (0.8 - (t - B2) / 0.7) if t >= B2 else 0.0, 0.0)
        F.props["sparks"].show(amt > 0); F.props["sparks"].at(cls.jaw(F) + F.right * 0.05, int(round(g)), amt, away=F.right * 0.8 + F.fwd * 0.6)


class S09(Shot):
    ID = "S09"; REP = 412; SUBJECT = "kong"; POST = {"exposure": 1.2}
    BARS = (16.30, 16.50, 16.70)
    NOTE = ("v2: the puppet macro restored (the set's own macro camera on the gauge, unchanged): the hero cutter horizontal at the seam, its "
            "gauge lighting 1-2-3 at 16.30 / 16.50 / 16.70, Kong's torso beside it with both gloves on the handles (the puppet's tool floated)")

    @classmethod
    def setup(cls, F): kong_props(F, cutter=False)

    @classmethod
    def cam(cls, F, g, t, u):
        Ct, Wd = presets.table(F.A); p = dict(Ct["macro"])
        if not F.v: p.update(Wd.get("macro", {}))
        loc = Vector(p["loc"]); look = Vector(p["look"]); loc = loc + (look - loc) * (0.06 * u)
        return F.camera(loc, look, p["lens"], focus=p["focus"], k=16.0, kmax=14, clip=p.get("clip", 0.02), shake=hand_cam(t, 0.06, 1.0))

    @classmethod
    def cast(cls, F, g): return {"kong": hero_hold(F, g), "driver": drv_seat(F)}

    @classmethod
    def props(cls, F, g, t, u):
        c = F.props["cutter"]; c.show(True); c.jaw(0.0); c.bars(sum(1 for b in cls.BARS if t >= b))


class S10(Shot):
    ID = "S10"; REP = 452; SUBJECT = "kong"; POST = {"exposure": 1.6}
    TC = Vector((0.62, -0.78, 0)).normalized(); YAW = 24.0
    NOTE = "the phone comes out of the strap pouch of the approved 3D Kong (the puppet reached into a trouser pocket the 3D model does not have)"

    @classmethod
    def setup(cls, F):
        side = Vector((-cls.TC.y, cls.TC.x, 0)); F.set_lamp(F.K - cls.TC * 5.5 + side * 5.5, F.K + Z(1.2), 9000.0)

    @classmethod
    def cam(cls, F, g, t, u):
        side = Vector((-cls.TC.y, cls.TC.x, 0)); hc = F.K + Z(2.40)
        loc = hc + cls.TC * (3.3 - 0.45 * ease_out(u)) + side * 0.25 + Z(0.05); look = hc + Z(-0.50)
        buzz = 0.25 if (PHONE_T <= t < PHONE_T + 0.9 and ((t - PHONE_T) % 0.45) < 0.28) else 0.0
        return F.camera(loc, look, F.pick(42, 36), focus=hc, k=9.0, kmax=24, shake=hand_cam(t, 0.10 + buzz, 1.2 if not buzz else 14.0))

    @classmethod
    def cast(cls, F, g):
        t = g / 24.0; down = smooth(ramp(t, PHONE_T + 0.10, PHONE_T + 0.45)); out = smooth(ramp(t, PHONE_T + 0.80, PHONE_T + 1.15))
        # v2: worried (his "guilty" set: raised inner brows, small eyes, frown) once it buzzes; the phone comes up to chest height,
        # its screen (the hook's missed-call PNG) tipped toward the lens as the puppet drew it
        P = PZ.kong_idle_cutter("guilty" if t > PHONE_T else "determined", down); PZ.kong_phone_chest(P, out, yaw=cls.YAW); PZ.face(P, blink=C.blink("kong", t), gaze=(0.25, 0.1 - 0.5 * down))
        return {"kong": A(F.K, facing(cls.TC) + 24, P), "crew": crew_pry(F, g, F.P(F.DM0(), 1.6, 1.25)), "driver": drv_seat(F)}

    @classmethod
    def props(cls, F, g, t, u):
        out = t >= PHONE_T + 0.80; kong_props(F, cutter=True, phone="L" if out else None, pouch=not out, screen="missed" if out else None)


class S11(Shot):
    ID = "S11"; REP = 496; POST = {"exposure": 1.25, "tilt": 0.0, "ink": 0.0}
    TC = Vector((0.62, -0.78, 0)).normalized()
    NOTE = "POV phone = toon 3D slab with the hook's own missed-call screen PNG, Kong's glove and bare forearm (was a dark box with box fingers); same oversize and distance as the puppet prop"

    @classmethod
    def rig(cls, F, g, t, u):
        c0 = F.K + cls.TC * 0.5 + Z(2.55); d = (cls.TC * 0.55 + Z(-1.0)).normalized()
        j = 0.012 * math.sin(t * 2 * math.pi * 15) if (t < 19.5 and ((t - 19.05) % 0.45) < 0.28) else 0.0
        return c0, d, c0 + d * (2.75 - 0.30 * u) + Vector((j, 0, 0)) + Z(0.30)

    @classmethod
    def cam(cls, F, g, t, u):
        c0, d, ph = cls.rig(F, g, t, u)
        return F.camera(c0, c0 + d * 2.0 + Z(-0.02), F.pick(50, 34), roll=-3 + 2 * u, focus=ph, k=16.0, kmax=26, clip=0.03, shake=hand_cam(t, 0.12, 1.1))

    @classmethod
    def cast(cls, F, g): return {}

    @classmethod
    def props(cls, F, g, t, u):
        c0, d, ph = cls.rig(F, g, t, u); p = F.props["phone"]; p.show(True); p.screen("missed", 1.5)
        q = (c0 - ph).to_track_quat("Z", "Y") @ Euler((math.radians(-6), 0, math.radians(-3)), "XYZ").to_quaternion()
        from stageH import S3
        p.put(ph, q.to_euler(), 1.3 * S3.SC)


class S12(Shot):
    ID = "S12"; REP = 586; SUBJECT = "kong"; POST = {"exposure": 1.6}
    TC = Vector((0.25, -1.0, 0)).normalized()

    @classmethod
    def setup(cls, F): call_lamp(F); kong_props(F, cutter=False, phone="R", pouch=False)

    @classmethod
    def cam(cls, F, g, t, u):
        side = Vector((-cls.TC.y, cls.TC.x, 0)); hc = F.PM + Z(2.40)
        loc = hc + cls.TC * (3.0 - 0.35 * u) + side * (0.7 - 0.25 * u) + Z(1.25); look = hc + Z(0.14) + side * 0.05
        return F.camera(loc, look, F.pick(40, 34), focus=hc, k=8.0, kmax=22, shake=hand_cam(t, 0.08, 1.0))

    @classmethod
    def cast(cls, F, g):
        t = g / 24.0; T_PROM, T_PICK = C.word("วันนี้พ่อสัญญา"), C.word("ว่าจะมารับหนูไง")
        drop = smooth(ramp(t, T_PICK - 0.15, T_PICK + 0.85))      # the eyes and the head go down
        P = PZ.kong_call("guilty+sweat" if t > T_PROM else "neutral", head=(-8.0 + 6.0 * drop, 0.0, 0.0), gaze=(-0.2, -0.2 - 0.6 * drop)); PZ.face(P, blink=C.blink("kong", t))
        return {"kong": A(F.PM, facing(cls.TC) + 12, P), "crew": crew_pry(F, g, crew_at_door(F)), "driver": drv_seat(F), **extras(F, g)}


class S13(Shot):
    ID = "S13"; REP = 640; SUBJECT = "kong"; POST = {"exposure": 1.6}
    TC = Vector((-0.10, -1.0, 0)).normalized()
    NOTE = "v2: the sweat drop is on Kong's decal (fixes3d.kong_face_fn, expression '<expr>+sweat'), S12 from the promise line on, S13, S22 after the scream"

    @classmethod
    def setup(cls, F): call_lamp(F); kong_props(F, cutter=False, phone="R", pouch=False)

    @classmethod
    def cam(cls, F, g, t, u):
        side = Vector((-cls.TC.y, cls.TC.x, 0)); hc = F.PM + Z(2.40); e = ease_out(u, 2.0)
        loc = hc + cls.TC * (3.5 - 0.7 * e) - side * F.pick(0.35, 0.9) + Z(0.10); look = hc + Z(-0.42) - side * F.pick(0.05, 0.9)
        return F.camera(loc, look, F.pick(35, 30), focus=hc, k=10.0, kmax=24, shake=hand_cam(t, 0.08, 1.0))

    @classmethod
    def cast(cls, F, g):
        t = g / 24.0; glance = 25.35 <= t < 25.85; T_WAITK = C.word("รออีกแป๊บเดียว")
        hand = smooth(ramp(t, T_WAITK - 0.25, T_WAITK + 0.05)) * (1 - smooth(ramp(t, 27.0, 27.3)))
        m = C.mouth(int(round(g)))
        P = PZ.kong_call("guilty+sweat", head=(-3.0, 0.0, 0.0), gaze=(0.5 if glance else 0.0, -0.1), mouth=int(round(m * 4))); PZ.open_hand(P, "L", hand); PZ.face(P, blink=C.blink("kong", t))
        return {"kong": A(F.PM, facing(cls.TC) + 20, P), "crew": crew_pry(F, g, crew_at_door(F)), "driver": drv_seat(F), **extras(F, g)}


class S14(Shot):
    ID = "S14"; REP = 686; SUBJECT = "kong"; POST = {"exposure": 1.25}

    @classmethod
    def setup(cls, F): call_lamp(F); kong_props(F, cutter=False, phone="R", pouch=False)

    @classmethod
    def cam(cls, F, g, t, u):
        loc = F.PM + Vector((5.6 - 0.5 * u, -6.6 + 0.6 * u, 8.6 - 0.3 * u)); look = F.PM + Vector((-0.6, 1.2, 1.1))
        return F.camera(loc, look, F.pick(38, 32), focus=F.PM + Z(1.5), k=2.4, kmax=12)

    @classmethod
    def cast(cls, F, g):
        t = g / 24.0; sag = smooth(ramp(t, 27.5, 28.5))
        P = PZ.kong_call("tired" if sag > 0.3 else "guilty", head=(-12.0, 0.0, 0.0), gaze=(0.0, -0.6 * sag), sag=sag * 0.6)   # the lens is 45 deg above him: the head stays up enough to show the face; PZ.face(P, blink=C.blink("kong", t))
        return {"kong": A(F.PM, facing(Vector((0.65, -0.75, 0))) + 15, P), "crew": crew_pry(F, g, crew_at_door(F)), "driver": drv_seat(F)}


class S15(Shot):
    ID = "S15"; REP = 712; SUBJECT = "kong"; POST = {"exposure": 1.6}
    TC = Vector((0.45, -0.9, 0)).normalized()

    @classmethod
    def setup(cls, F): call_lamp(F); kong_props(F, cutter=False, phone="R", pouch=False)

    @classmethod
    def cam(cls, F, g, t, u):
        side = Vector((-cls.TC.y, cls.TC.x, 0)); hc = F.PM + Z(2.40)
        loc = hc + cls.TC * 2.55 + side * (-0.35 + 0.5 * u) + Z(-0.95)
        return F.camera(loc, hc, F.pick(38, 32), focus=hc, k=10.0, kmax=24, shake=hand_cam(t, 0.10, 1.1))

    @classmethod
    def cast(cls, F, g):
        t = g / 24.0; m = C.mouth(int(round(g)))
        P = PZ.kong_call("tired", head=(7.0, 0.0, 0.0), gaze=(0.0, -0.4), sag=0.35, mouth=int(round(m * 4))); PZ.face(P, blink=C.blink("kong", t))
        return {"kong": A(F.PM, facing(cls.TC) - 20, P)}


class S16(Shot):
    ID = "S16"; REP = 758; SUBJECT = "crew"; POST = {"exposure": 1.5}
    T_OFF, T_DOWN, T_DOOR = 31.75, 32.15, 32.45
    NOTE = "POV phone = the toon 3D slab with the hook's 'call ended' screen PNG and Kong's glove; the young worker's hands are near the door edge, not locked to it (contact is animation work)"

    @classmethod
    def setup(cls, F): F.set_lamp(F.P(F.DM0(), 5.5, 6.0), crew_at_door(F) + Z(1.2), 9000.0)

    @classmethod
    def rig(cls, F, g, t, u):
        c0 = F.PM + Z(2.50) + F.fwd * (0.25 * u); tgt = crew_at_door(F) + Z(1.9); d = (tgt - c0).normalized()
        down = ease_in(ramp(t, cls.T_DOWN, cls.T_DOWN + 0.55), 2.0)
        ph = c0 + d * 2.35 + Z(-0.62 - 2.3 * down) + F.right * (0.12 + 0.6 * down)
        return c0, d, ph, tgt, down

    @classmethod
    def cam(cls, F, g, t, u):
        c0, d, ph, tgt, down = cls.rig(F, g, t, u)
        look = c0 + d * 6.0 + Z(-2.6 + 2.0 * smooth(ramp(t, cls.T_DOWN, cls.T_DOWN + 0.8))); rack = smooth(ramp(t, cls.T_DOWN, cls.T_DOWN + 0.6))
        return F.camera(c0, look, F.pick(40, 30), focus=Vector(ph).lerp(tgt, rack), k=lerp(15.0, 7.0, rack), kmax=24, clip=0.03, shake=hand_cam(t, 0.10, 1.1))

    @classmethod
    def cast(cls, F, g):
        t = g / 24.0; cr = F.actors["crew"]; b = smooth(ramp(t, cls.T_DOOR, cls.T_DOOR + 0.6)); heave = math.sin(t * 2 * math.pi * 1.4)
        P = mix(PZ.crew_pry(cr, heave), PZ.crew_stepback(cr, 1.0), b); PZ.face(P, blink=C.blink("crew", t))
        return {"crew": A(crew_at_door(F) + F.right * 0.35 * b - F.fwd * 0.9 * b, facing(-F.right), P), "driver": drv_seat(F)}

    @classmethod
    def props(cls, F, g, t, u):
        c0, d, ph, tgt, down = cls.rig(F, g, t, u); p = F.props["phone"]; p.show(down < 0.98)
        dim = smooth(ramp(t, cls.T_OFF, cls.T_OFF + 0.35)); dark = t >= cls.T_DOWN + 0.12
        p.screen("off" if dark else "ended", 0.0 if dark else 1.5 - 1.22 * dim)
        q = (c0 - ph).to_track_quat("Z", "Y") @ Euler((math.radians(-8 - 40 * down), 0, math.radians(-4 - 30 * down)), "XYZ").to_quaternion()
        from stageH import S3
        p.put(ph, q.to_euler(), 0.80 * S3.SC)
        F.door(DOOR_OPEN * ease_out(ramp(t, cls.T_DOOR, cls.T_DOOR + 0.5), 2.5))
        return {"sharp_idx": [2] if t > cls.T_DOWN + 0.5 else []}


class S17(Shot):
    ID = "S17"; REP = 818; SUBJECT = "crew"; POST = {"exposure": 1.6}
    NOTE = "Kong's shoulder in the foreground is in the sharp cast pass (the puppet card was lens-blurred as a foreground element)"

    @classmethod
    def crew_loc(cls, F): return F.P(F.DM0(), -0.90, 1.70)        # puppet: (-0.65, 1.6), where a 3D shoulder is in the opened door's window frame

    @classmethod
    def setup(cls, F): F.set_lamp(F.P(F.DM0(), -2.0, 8.5), cls.crew_loc(F) + Z(1.2), 9000.0); kong_props(F, cutter=False, phone="R", pouch=False)

    @classmethod
    def cam(cls, F, g, t, u):
        hc = cls.crew_loc(F) + Z(2.35); back = (F.PM - cls.crew_loc(F)); back.z = 0; back.normalize(); side = Vector((-back.y, back.x, 0)); e = ease_out(u, 2.0)
        loc = F.PM + back * (1.9 - 1.0 * e) + side * F.pick(-1.15, -1.5) + Z(2.55); look = hc + Z(-0.45) + side * F.pick(0.15, 0.8)
        return F.camera(loc, look, F.pick(40, 34), focus=hc, k=7.0, kmax=22, shake=hand_cam(t, 0.35, 2.0))

    @classmethod
    def cast(cls, F, g):
        t = g / 24.0; cr = F.actors["crew"]; to_k = (F.PM - cls.crew_loc(F)); to_k.z = 0
        m = C.mouth(int(round(g))); Pc = PZ.crew_call(cr, math.sin(t * 2 * math.pi * 2.2), mouth=max(2, int(round(m * 4))))
        p = smooth(ramp(t, 33.5, 34.2)); Pk = PZ.kong_pocket("neutral", p)
        Pk["armR"] = mix(T3.arm_fk(fwd=20.0, out=8.0, elbow=70.0, side=-1), T3.arm_fk(fwd=-6.0, out=10.0, elbow=50.0, side=-1), p); Pk["armL"] = T3.arm_fk(0, 9, 12, side=1); Pk["head"] = (0.0, 0.0, 0.0)
        return {"crew": A(cls.crew_loc(F), facing(to_k), Pc), "kong": A(F.PM, facing(-to_k), Pk), "driver": drv_seat(F)}

    @classmethod
    def props(cls, F, g, t, u): F.door(DOOR_OPEN)


class S18(Shot):
    ID = "S18"; REP = 870; SUBJECT = "driver"
    POST = {"exposure": 1.45, "tilt": 0.6, "vignette": 0.55}
    HEAD = (-12.0, 0.0, 9.0)                           # v2: the slack head is tipped back 12 deg (the pose's own is 12 forward: from this high lens it showed the top of his hair, not his face)
    HEAD_W = 0.36; HEAD_AT = (0.14, 0.0, -0.14)        # head ball's width (share of the frame width) and offset from where the 1 x figure's head is (forward, right, up)
    NOTE = ("v2, the reveal: the camera rule is unchanged (it aims at his head, as the puppet shot's did); the 3D driver is scaled about his seat so that "
            "his head is as large as the puppet's in this lens (a size cheat for this shot only, as the puppet card's 0.75 was); rendered in the cast pass through the see-through panes and laid over the cracked glass at 72 %")

    @classmethod
    def setup(cls, F):
        B.pov_windscreen(F.A, True); F.practical("sodium_2_1", 0.5); F.practical("sodium_2_-1", 0.5)
        F.hide_roots(["l2_b", "headlight_l2_b_-1", "headlight_l2_b_1", "cone_headlight_l2_b_-1", "cone_headlight_l2_b_1", "flood_beam"])
        F.windscreen_soft(True)
        F.crack_window(True, center=(0.50, 0.535), r0=0.15, r1=0.34, floor=0.0, ky=F.pick(1.35, 0.8))
        for nm, e, col in (("pov_dash", 5.0, (0.55, 0.9, 1.0)), ("pov_dome", 80.0, (1.0, 0.86, 0.66))):
            ob = bpy.data.objects.get(nm)
            if ob: ob.data.energy = e; ob.data.color = col
        ws = Vector(F.A["windscreen"]); F.set_lamp(ws + F.fwd * 2.2 + F.right * 5.5, ws + F.fwd * 1.2 + Z(-0.4), 2600.0 / 0.30)
        F.cast_alpha = 0.72; F.glass_tint = (1.0, 1.0, 1.0); F.key_az = 35.0; F.key_gain = 0.6; F._hc18 = None; F._s18 = None

    @classmethod
    def cam(cls, F, g, t, u):
        ws = Vector(F.A["windscreen"]); hc0 = Vector(F.A["driver_head"])
        loc = ws + F.fwd * (F.pick(1.95, 2.2) - 0.22 * u) - F.right * (0.30 - 0.10 * u); loc.z = hc0.z + 0.42 - 0.05 * u
        hc = getattr(F, "_hc18", None) or hc0                                    # as the puppet shot: the lens aims at where his head really is
        return F.camera(loc, hc + Z(F.pick(-0.10, -0.1)) - F.right * 0.05, F.pick(50, 34), focus=hc, k=8.0, kmax=18, clip=0.02)

    @classmethod
    def cast(cls, F, g):                                                       # no blink, no breath: he does not move at all
        s_ = getattr(F, "_s18", None); d = drv_seat(F, 0.0, up=0.10, head=cls.HEAD)
        if s_: d["h"] = DRV_H * DRV_SEAT_K * s_["k"]; d["loc"] = tuple(Vector(d["loc"]) + s_["off"])
        return d and {"driver": d}

    @classmethod
    def baked(cls, F, ga, gb):
        """v2 (the reveal): the camera rule is untouched (the puppet shot's: it aims at his head); the FIGURE is scaled about his
        seat so that his head ball is HEAD_W of the frame width (the puppet frame's size) and moved so that the head's centre
        stays where the 1 x figure's head was + HEAD_AT (forward, right, up): the lens therefore stands and looks as before."""
        if getattr(F, "_s18", None): return False
        from bpy_extras.object_utils import world_to_camera_view as w2c
        a = F.actors["driver"]; d = drv_seat(F, 0.0, up=0.10); loc = Vector(d["loc"]); hp = F.head("driver", ga + 1)
        Tg = hp + F.fwd * cls.HEAD_AT[0] + F.right * cls.HEAD_AT[1] + Z(cls.HEAD_AT[2]); F._hc18 = Tg
        F.cam_at(cls, ga); bpy.context.view_layer.update(); cx = F.cam.matrix_world.to_3x3() @ Vector((1, 0, 0))
        du = abs(w2c(F.sc, F.cam, Tg + cx * 0.5).x - w2c(F.sc, F.cam, Tg - cx * 0.5).x)       # frame widths per stage unit at his head
        k = cls.HEAD_W / (2.0 * getattr(a, "R", T3.HEAD_R) * a.scale * du)
        F._s18 = dict(k=k, off=Tg - (loc + (hp - loc) * k))
        print("S18 driver: x %.2f about the seat, moved %s (head ball %.2f of the frame width)" % (k, tuple(round(x, 2) for x in F._s18["off"]), cls.HEAD_W), flush=True)
        return True

    @classmethod
    def props(cls, F, g, t, u): F.door(DOOR_OPEN)


class S19(Shot):
    ID = "S19"; REP = 952; SUBJECT = "crew"; POST = {"exposure": 1.6}
    T0 = 37.618; STEPS = 3; STEP = 0.40; TS = 0.47
    NOTE = "the walk is the motion library's planted-foot walk (3 steps of 0.40 m in the time the puppet took 2.5), then the lean-in key"
    _st = None

    @classmethod
    def plan(cls, F):
        if cls._st is None or cls._st.F is not F:
            a = F.actors["crew"]; sc = CREW_H / a.h_model; start = F.P(F.DM0(), -0.75, 3.25)          # puppet: -0.55; 0.2 further from the opened door's frame
            st = M.Steps(center=(start.x / sc, start.y / sc), heading=facing(-F.right), stance=a.spec["stance"], cutter=False)
            st.wait(0.04); st.walk(cls.STEPS, step=cls.STEP, T=cls.TS); st.t_stop = st.t; st.wait(6.0); st.F = F; st.sc = sc; cls._st = st
        return cls._st

    @classmethod
    def root(cls, F, t):
        st = cls.plan(F); x, y = st.pel(max(0.0, t - cls.T0)); return Vector((x * st.sc, y * st.sc, 0.0))

    @classmethod
    def setup(cls, F): F.set_lamp(F.P(F.DM0(), 6.0, 6.5), F.P(F.DM0(), -0.5, 1.5, 1.2), 9000.0)

    @classmethod
    def cam(cls, F, g, t, u):
        b = F.DM0(); rr = (cls.root(F, t) - b).dot(F.right)
        loc = F.P(b, -4.9 + 0.3 * u, rr + 0.9, 1.25); look = F.P(b, -0.5, rr - 0.25, 1.85)
        return F.camera(loc, look, F.pick(32, 26), focus=F.P(b, -0.55, rr, 2.0), k=6.0, kmax=20, shake=hand_cam(t, 0.12, 1.2))

    @classmethod
    def cast(cls, F, g):
        t = g / 24.0; st = cls.plan(F); tw = max(0.0, t - cls.T0); a = F.actors["crew"]
        P = st.pose(tw); PZ.face(P, "neutral", blink=C.blink("crew", t))
        k = smooth(ramp(tw, st.t_stop + 0.1, st.t_stop + 1.25))                     # the slow lean-in
        if k > 0:
            L = PZ.crew_lean_in(a, k); h = list(P["hips"]); h[1] -= 0.03 * k; h[2] -= 0.035 * k; h[3] += 13.0 * k; P["hips"] = tuple(h)
            for key in ("spine", "chest", "neck", "head", "armL", "armR", "fingL", "fingR"): P[key] = mix(P[key], L[key], k) if key in P else L[key]
        hd = P.get("head", (0.0, 0.0, 0.0)); nk = P.get("neck", (0.0, 0.0, 0.0))
        P["head"] = (hd[0], hd[1] + 26.0, hd[2]); P["neck"] = (nk[0], nk[1] + 10.0, nk[2])      # the head a third of the way round to the lens (the puppet drew a 3/4 head on the profile body)
        return {"crew": dict(P=P, raw=True, loc=(0, 0, 0), rot=0.0), "driver": drv_seat(F), **extras(F, g, only=[9])}

    @classmethod
    def props(cls, F, g, t, u): F.door(DOOR_OPEN)


class S20(Shot):
    ID = "S20"; REP = 1024; SUBJECT = "driver"; POST = {"exposure": 1.3}
    KONG_AT = (-0.37, 1.80)          # the puppet card's mark (reference only): a 3D back there fills 70 % of the 66 mm frame; see kong_mark
    NOTE = ("the 3D driver sits 0.50-0.64 forward of the seat mark and leans to the wheel so the B-pillar does not cross his face (puppet: 0.52); "
            "Kong's mark is solved from the lens so that his arm and pack take the left fifth (a 3D back at the puppet card's mark fills 70 % of the "
            "frame); he is a sharp toon figure, not a blurred dark card")

    @classmethod
    def setup(cls, F):
        F.door_glass(True); F.hide_roots([F.A["hero_car"] + "_airbag"]); b = F.DM0()
        F.set_lamp(F.P(b, 3.8, 2.6), F.P(b, -2.0, 0.4, 1.15), 2600.0 / 0.30); kong_props(F, cutter=False, phone=None, pouch=False)
        F.key_az = 40.0; F.key_gain = 0.75; F._hc20 = None

    @classmethod
    def hc(cls, F): return getattr(F, "_hc20", None) or (Vector(F.A["driver_head"]) + Z(-0.15) + F.fwd * 0.3)

    @classmethod
    def cam(cls, F, g, t, u):
        hc = cls.hc(F); lift = smooth(ramp(t, LIFT_T, LIFT_T + 0.9)); b = F.DM0(); e = ease_out(u, 1.6)
        loc = F.P(b, 0.22 - 0.04 * e, 3.05 - 0.25 * e, 2.12); look = hc + Z(-0.10) - F.fwd * F.pick(0.16, 0.5)
        return F.camera(loc, look, F.pick(66, 38), roll=9.0 * lift, focus=hc, k=9.0, kmax=22, shake=hand_cam(t, 0.40 * lift, 2.4) if lift > 0 else None)

    @classmethod
    def cast(cls, F, g):
        t = g / 24.0; k = smooth(ramp(t, LIFT_T, LIFT_T + 1.05)); b = F.DM0()
        d = drv_seat(F, lift=k, wheel=smooth(ramp(k, 0.5, 0.8)), fwd=0.50 + 0.14 * k); P = d["P"]      # forward of the B-pillar (the puppet: + 0.52), more as he comes up
        d["loc"] = tuple(Vector(d["loc"]) + F.right * 0.12 * k); h = P["hips"]; P["hips"] = (h[0], h[1], h[2], h[3] + 4.0 + 6.0 * k, h[4], h[5])
        P["head"] = (P["head"][0], -30.0 * k, P["head"][2]); P["neck"] = (P["neck"][0], -14.0 * k, P["neck"][2]); PZ.face(P, gaze=(-0.6 * k, 0.2 * k))   # he turns to the open door
        Pk = PZ.kong_stand("neutral"); Pk["hips"] = (0.0, 0.0, 0.0, 6.0 - 6.0 * k, 0.0, 0.0); Pk["head"] = (4.0 - 8.0 * k, 0.0, 0.0)
        return {"driver": d, "kong": A(cls.kong_mark(F) - F.fwd * 0.05 * k + F.right * 0.10 * k, facing(-F.right), Pk)}

    @classmethod
    def kong_mark(cls, F):
        """Kong's soles: 1.15 in front of the lens (as the puppet card), his body centre 0.41 left of the lens axis, so that his
        right arm and pack fill about the left fifth of the 66 mm frame (the frame is only 0.35 wide there; his back is 0.6 wide)."""
        b = F.DM0(); C0 = F.P(b, 0.20, 2.92, 0.0); L = cls.hc(F) - F.fwd * F.pick(0.16, 0.5); v = Vector((L.x - C0.x, L.y - C0.y, 0.0)).normalized()
        s_ = Vector((v.y, -v.x, 0.0)); return C0 + v * 1.15 - s_ * 0.34

    @classmethod
    def baked(cls, F, ga, gb):
        if F._hc20 is None:
            F._hc20 = F.solve_point(cls, "driver", cls.RANGE[0], "head", T3.HEAD_C)       # as the puppet shot: the lens aims at where his head is when the shot starts
            return True                                                                    # Kong's mark follows the lens axis: bake again
        return False

    @classmethod
    def props(cls, F, g, t, u): F.door(112.0)


class S21(Shot):
    CABIN_SHADE = False
    ID = "S21"; REP = 1058; SUBJECT = "crew"; POST = {"exposure": 1.6}
    T_L = LUNGE_T + 2.0 / 24; ARMS = (40.0, 38.0)
    NOTE = "v2: the puppet film's flash grade is back (finish3d: lunge frame, bite flash, draining red cast = the violet look of g 1058); after the lunge the worker twists away from the car (toward the lens) and the driver bites from behind his shoulder: with two solid 3D heads a face-to-face bite hides both faces; the pair is 1.0 D apart (puppets 0.80); no violet flash frames and no smear drawings yet"

    @classmethod
    def setup(cls, F): F.set_lamp(F.P(F.DM0(), 6.0, 6.5), F.P(F.DM0(), -0.5, 1.5, 1.2), 9000.0)

    @classmethod
    def cam(cls, F, g, t, u):
        b = F.DM0(); T_L = cls.T_L
        k = max(0.0, 1 - (t - T_L) / 1.0) if t >= T_L else 0.0; hard = max(0.0, 1 - (t - T_L) / (8 / 24.0)) if t >= T_L else 0.0
        sh = tuple(a + c + d_ for a, c, d_ in zip(hand_cam(t, 0.4, 2.6), hand_cam(t, 1.6 * k, 6.5), hand_cam(t, 4.2 * hard, 11.0, 3.0)))
        j = ease_out(ramp(t, T_L, T_L + 0.20), 2.0); loc = F.P(b, -3.0 + 0.25 * u, 0.95, 1.05)
        back = smooth(ramp(t, BITE2_T, BITE2_T + 0.8)) * 0.45; look = F.P(b, -0.38, 1.02 + 0.30 * j + 1.0 * back, 2.10)
        return F.camera(loc, look, F.pick(28, 24), roll=-10 - 2 * u, focus=look, k=6.0, kmax=20, shake=sh)

    @classmethod
    def cast(cls, F, g):
        t = g / 24.0; b = F.DM0(); T_L = cls.T_L; cr = F.actors["crew"]; dv = F.actors["driver"]
        if t < T_L:                                             # the beat before: he is leaning in, the head is up
            d = drv_seat(F, lift=1.0, wheel=1.0, fwd=0.42); d["P"]["head"] = (d["P"]["head"][0], -30.0, 0.0)
            return {"crew": A(F.P(b, -0.75, 1.30), facing(-F.right), PZ.crew_lean_in(cr, 1.0)), "driver": d}
        j = ease_out(ramp(t, T_L, T_L + 0.20), 2.0); bit = smooth(ramp(t, BITE2_T - 0.06, BITE2_T + 0.04))
        back = smooth(ramp(t, BITE2_T, BITE2_T + 0.8)) * 0.45; w = math.sin(t * 2 * math.pi * 2.1); w2 = math.sin(t * 2 * math.pi * 3.0 + 1)
        tw = smooth(ramp(t, T_L + 0.05, T_L + 0.55)); c, dd = attack_dirs(F)            # the worker twists away from the car
        # v2: the lunge's arms open round the worker (v1: both clawed hands reached straight ahead, through his torso at g 1049)
        Pl = PZ.drv_lunge(dv, "snarl"); Pl["armR"] = T3.arm_fk(fwd=66.0, out=cls.ARMS[0], elbow=44.0, side=-1); Pl["armL"] = T3.arm_fk(fwd=88.0, out=cls.ARMS[1], elbow=34.0, side=1)
        Pd = mix(Pl, PZ.drv_bite(dv, w), bit); PZ.face(Pd, "bite" if bit > 0.5 else "snarl")
        Pc = mix(PZ.crew_lean_in(cr, 0.3), bitten_pose(F, w, w2), j); PZ.face(Pc, "scared", mouth=4 if bit > 0.5 else 3)
        ld = lerp(tuple(F.P(b, -0.90, -0.35)), tuple(F.P(b, ATK_D[0], ATK_D[1] - 0.50)), j); ld = Vector(ld) + F.right * (0.17 * bit + back) + F.fwd * 0.05 * w
        lc = lerp(tuple(F.P(b, -0.75, 1.30)), tuple(F.P(b, ATK_C[0] - 0.24, ATK_C[1] - 0.50)), j)        # nearer the car than in S22-S24: the lens of S21 aims between the two heads, and 3D heads are 0.4 further out than their soles
        lc = Vector(lc) + F.right * back + F.fwd * 0.05 * w        # only the driver closes the last 0.17 at the bite: the worker keeps his place in the lens (his face is near the right edge)
        r0 = facing(-F.right); r1 = facing(c); r1 += 360.0 * round((r0 - r1) / 360.0); r1 += 360.0 if r1 < r0 else 0.0       # he turns to his left (+), toward the lens
        if r1 - r0 > 180.0: r1 -= 360.0
        return {"crew": A(lc, r0 + (r1 - r0) * tw, Pc), "driver": A(ld, facing(F.right) + (facing(dd) - facing(F.right)) * tw, Pd)}

    @classmethod
    def props(cls, F, g, t, u): F.door(DOOR_OPEN)


class S22(Shot):
    CABIN_SHADE = False
    ID = "S22"; REP = 1108; SUBJECT = "kong"; POST = {"exposure": 1.6}
    TC = Vector((0.55, -0.83, 0)).normalized()
    NOTE = "Kong looks back over his left shoulder toward the scream (the puppet swapped to a profile drawing); the attack behind him is sharp (cast pass), not soft"

    @classmethod
    def setup(cls, F): call_lamp(F); kong_props(F, cutter=False, phone="L", pouch=False)

    @classmethod
    def cam(cls, F, g, t, u):
        side = Vector((-cls.TC.y, cls.TC.x, 0)); hc = F.PM + Z(2.40)
        loc = hc + cls.TC * 3.3 - side * (1.05 - 0.6 * u) + Z(-0.1); look = hc + Z(-0.45) + side * 0.42
        return F.camera(loc, look, F.pick(35, 30), roll=8.0, focus=hc, k=5.0, kmax=16, shake=hand_cam(t, 0.5, 2.4))

    @classmethod
    def cast(cls, F, g):
        t = g / 24.0; turn = smooth(ramp(t, 45.96, 46.20))
        # v2: head 40 + body 26 deg (v1: 58 + 42 put the skull in full profile: eye and mouth sat on the rim of the head ball)
        P = mix(PZ.kong_pocket("tired", 1.0), PZ.kong_alarm(turn=40.0), turn); PZ.face(P, "alarmed+sweat" if turn > 0.5 else "tired", blink=0 if turn > 0.1 else C.blink("kong", t))
        d = {"kong": A(F.PM, facing(cls.TC) - 15 + 26.0 * turn, P)}; d.update(attack(F, g)); d.update(extras(F, g, only=[5, 9])); return d

    @classmethod
    def props(cls, F, g, t, u):
        F.door(DOOR_OPEN); kong_props(F, cutter=False, phone="L" if t < 45.7 else None, pouch=t >= 45.7)


class S23(Shot):
    CABIN_SHADE = False
    ID = "S23"; REP = 1130; SUBJECT = "crew"; POST = {"exposure": 1.6}

    @classmethod
    def setup(cls, F):
        F.nudge("bike_a_box", tuple(F.right * 0.45 + Vector((0, 0, -0.40))), 0.55); F.set_lamp(F.P(F.DM0(), 6.0, 7.5), F.P(F.DM0(), -0.5, 1.5, 1.2), 9000.0)

    @classmethod
    def cam(cls, F, g, t, u):
        b = F.DM0(); hc = F.P(b, -0.35, 1.75, 2.30)
        loc = F.P(b, -2.9 + 0.3 * u, 3.7 - 0.3 * u, 1.05); look = hc + Z(-0.30) - F.right * 0.20 + F.fwd * 0.25
        return F.camera(loc, look, F.pick(32, 28), roll=7 + u, focus=hc, k=8.0, kmax=22, shake=hand_cam(t, 0.8, 3.0))

    @classmethod
    def cast(cls, F, g): return attack(F, g)

    @classmethod
    def props(cls, F, g, t, u): F.door(DOOR_OPEN)


class S24(Shot):
    CABIN_SHADE = False
    ID = "S24"; REP = 1162; SUBJECT = "kong"; POST = {"exposure": 1.7}

    @classmethod
    def setup(cls, F): F.set_lamp((-2.6, 40.0), (-7.2, 32.5, 0.6), 9000.0); kong_props(F, cutter=False, phone=None, pouch=True)

    @classmethod
    def cam(cls, F, g, t, u):
        b = F.DM0(); e = smooth(ramp(t, 47.78, 51.6)) * 0.86 + 0.14 * ramp(t, 47.78, 53.32)
        loc = lerp(tuple(F.P(b, -5.2, 5.2, 3.0)), tuple(F.P(b, -17.0, 9.0, 34.0)), e); look = lerp(tuple(F.P(b, -1.2, 1.9, 1.4)), tuple(F.P(b, 14.0, -3.5, 0.0)), smooth(e))
        return F.camera(loc, look, F.pick(30, 24), roll=9.0 * smooth(e), focus=lerp(tuple(F.P(b, -1.0, 1.8, 1.5)), tuple(F.P(b, 6.0, 0, 0)), e), k=lerp(3.5, 1.4, e), kmax=12)

    @classmethod
    def cast(cls, F, g):
        t = g / 24.0; to = (crew_at_door(F) - F.PM); to.z = 0; to.normalize(); step = smooth(ramp(t, 48.3, 49.2))
        d = {"kong": A(F.PM + to * 0.9 * step, facing(to), PZ.kong_guard_step(step))}; d.update(attack(F, g)); d.update(extras(F, g)); return d

    @classmethod
    def props(cls, F, g, t, u): F.door(DOOR_OPEN)


SHOTS = [S01, S02, S03, S04, S05, S06, S07, S08, S09, S10, S11, S12, S13, S14, S15, S16, S17, S18, S19, S20, S21, S22, S23, S24]
for _s in SHOTS: _s.RANGE = C.shot_range(_s.ID)
BY_ID = {s.ID: s for s in SHOTS}


def shot_of(g):
    return BY_ID[C.shot_of(int(g))]
