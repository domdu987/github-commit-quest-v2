"""hook3d/anim3d.py -- the PERFORMANCE layer of the hook (draft v1): every shot of shots3d.py animated over its whole range.

    import shots3d, anim3d          # anim3d.install() runs on import: it replaces cast() (and a few props() / setup()) of the
                                    # shot classes; cameras, ranges, lenses and camera moves are NOT touched

What is here (shots3d.py keeps the staging; `python3 run_hook3d.py` still renders the staging stills):
  * raw performances per shot (c_S01 .. c_S24): the puppet shots' beats and timing as 3D acting: anticipation, eye-led turns,
    lagged chest / arms (overlap), overshoot + settle, breathing, weight shifts, blinks, lip-sync (common.mouth), work rhythms
  * Stepper: automatic PLANTED feet for any actor whose root moves or turns (S01 turn, S16 step back, S21 stagger, S22 turn,
    S23 / S24 struggle, S24 Kong's steps): a foot stays where it is in the world until the body has moved `thr` away from
    it, then it steps (lift, ease in / out) to where the body will be; S19 keeps the motion library's planted walk
  * contact locks solved on the pose (Newton on the solver, no constraints): Kong's left hand on the cutter he carries
    (lockL), both gloves on the hero cutter's handles (hold, S08 / S09), the young worker's hands on the door edge (lockH, S16)
  * props: door rattle + opening (S16), hero cutter kick (S08), POV phone life (S11), S18 brightening
The whole cast() of a shot is cached per half frame (the bake asks once per actor).
"""
import math
from mathutils import Vector, Matrix, Quaternion, Euler
import bpy
import common as C
import toon3d as T3, t3_motion as M
import poses3d as PZ
import shots3d as SH
from shots3d import (A, Z, opened, kshift, extras as stage_extras, drv_seat, attack_dirs, bitten_pose, hero_hold, kong_props,
                     crew_at_door, door_dir, facing, mix, BITE_T, PHONE_T, LIFT_T, BITE2_T, DOOR_OPEN, ATK_C, ATK_D,
                     KONG_H, CREW_H, DRV_H, DRV_SEAT_K, C2)
from stageH import S3

seg, smooth, smoother, bell, overshoot = M.seg, M.smooth, M.smoother, M.bell, M.overshoot
TAU = 2 * math.pi


# ------------------------------------------------------------------------------------------------------ small maths
def sm(t, a, b): return smooth(seg(t, a, b))
def smr(t, a, b): return smoother(seg(t, a, b))
def bl(t, a, b): return bell(seg(t, a, b))
def osh(t, a, b, k=1.0): return overshoot(seg(t, a, b) ** 1.7, k)          # eased in (no start pop), overshoots, settles
def wrap(a): return (a + 180.0) % 360.0 - 180.0
def cl(x, a=0.0, b=1.0): return max(a, min(b, x))


def addv(P, key, *d):
    v = list(P.get(key, ()))
    while len(v) < len(d): v.append(0.0)
    for i, x in enumerate(d): v[i] += x
    P[key] = tuple(v); return P


def arm_w(P, side, dx=0.0, dy=0.0, dz=0.0):
    a = dict(P["arm" + side]); w = a["w"]; a["w"] = (w[0] + dx, w[1] + dy, w[2] + dz); P["arm" + side] = a; return P


def gaze(P, gx, gy):
    fc = dict(P.get("face", {})); fc["gaze"] = (cl(gx, -1, 1), cl(gy, -1, 1)); P["face"] = fc; return P


def breathe(P, t, amp=1.0, per=3.4, ph=0.0):
    br = math.sin(TAU * (t / per + ph))
    addv(P, "chest", -1.3 * amp * br); addv(P, "spine", 0.4 * amp * br); addv(P, "head", 0.7 * amp * br)
    P["shrugL"] = P.get("shrugL", 0.0) + 0.004 * amp * (br + 1); P["shrugR"] = P.get("shrugR", 0.0) + 0.004 * amp * (br + 1)
    return P


def dart(seed, t, amp=0.35, per=1.7):
    """eye darts: a new fixation every `per` s (own phase per seed), reached in 2 frames."""
    x = t / per + C.hash01(seed, 1.0); k = math.floor(x); u = x - k
    tg = lambda kk: ((C.hash01(seed, kk, 2.0) - 0.5) * 2 * amp, (C.hash01(seed, kk, 3.0) - 0.5) * amp)
    a = tg(k - 1); b = tg(k); w = smooth(min(1.0, u * per / 0.085))
    return a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w


def env_s(g):
    """the narration's loudness round film frame g (3-frame mean, 0..1): speech accents for the head and the chest."""
    e = C.envelope(); gi = int(round(g)); n = len(e)
    return float(sum(e[min(max(gi + k, 0), n - 1)] for k in (-1, 0, 1)) / 3.0)


def work_rhythm(t, per=1.9, ph=0.0):
    """a man leaning on a tool: slow push (50 %), held strain (22 %), ease off (28 %). 0..1"""
    x = (t / per + ph) % 1.0
    if x < 0.5: return smooth(x / 0.5)
    if x < 0.72: return 1.0
    return 1.0 - smooth((x - 0.72) / 0.28)


def heave(t, per=1.45, ph=0.0):
    """prying: a quick pull, the strain held, a slower release. 0..1"""
    x = (t / per + ph) % 1.0
    if x < 0.20: return M.ease_out(x / 0.20, 2.0)
    if x < 0.55: return 1.0
    return 1.0 - smooth((x - 0.55) / 0.33)


def lagmix(P0, P1, W, default):
    """blend two poses with one weight per body part (W[key], else `default`): the parts arrive one after the other
    (overlap); arms that hold a prop by an absolute hand orientation are blended with the orientation slerped."""
    out = {}
    for k in set(P0) | set(P1):
        if k not in P1: out[k] = P0[k]; continue
        if k not in P0: out[k] = P1[k]; continue
        w = W.get(k, default)
        if k in ("armL", "armR"): out[k] = M.blend_spec(P0[k], P1[k], cl(w)) if w > 0 else dict(P0[k])
        elif k == "face": out[k] = dict(P1[k] if w >= 0.5 else P0[k])
        else: out[k] = T3.lerp(P0[k], P1[k], w)
    return out


# ------------------------------------------------------------------------------------------- planted feet (Stepper)
def _sc(F, nm, e):
    h = e.get("h") or F.h0[nm]; a = F.actors[nm]
    return S3.SC * h / KONG_H if nm == "kong" else h / a.h_model


def _feet_world(F, nm, e):
    """where the pose's own (root-space) feet are in the world, model metres: {"L": (x, y, yaw), "R": ...}"""
    sc = _sc(F, nm, e); P = e["P"]; x0, y0 = e["loc"][0] / sc, e["loc"][1] / sc; rot = e["rot"]; out = {}
    for s in "LR":
        f = P["foot" + s]; dx, dy = M._rot((f[0], f[1]), rot); out[s] = (x0 + dx, y0 + dy, rot + f[3])
    return out


class Stepper:
    def __init__(self, nominal, t0, t1, thr=0.10, ythr=18.0, dur=0.24, gap=0.03, lead=0.5, free_until=None, fps=48.0):
        self.ev = {"L": [], "R": []}; self.t_start = t0 if free_until is None else max(t0, free_until)
        cur = dict(nominal(self.t_start)); self.start = dict(cur); busy = -1e9; last = None
        n = int(round((t1 - self.t_start) * fps))
        for i in range(n + 1):
            t = self.t_start + i / fps
            if t < busy: continue
            nom = nominal(min(t + 0.4 * dur, t1)); best = None; be = 1.0          # looks ahead: a fast body gets its step in time
            for s in ("L", "R") if last != "L" else ("R", "L"):
                d = math.hypot(nom[s][0] - cur[s][0], nom[s][1] - cur[s][1]); e = max(d / thr, abs(nom[s][2] - cur[s][2]) / ythr)
                if e > be: be = e; best = s
            if best:
                tb = t + dur; to = nominal(min(tb + lead * dur, t1))[best]
                self.ev[best].append((t, tb, cur[best], to)); cur[best] = to; busy = tb + gap; last = best

    def foot(self, s, t):
        if t < self.t_start - 1e-9: return None
        p = self.start[s]
        for ta, tb, fr, to in self.ev[s]:
            if t >= tb: p = to; continue
            if t <= ta: break
            u = (t - ta) / (tb - ta); e = smooth(u); dist = math.hypot(to[0] - fr[0], to[1] - fr[1])
            lift = min(0.085, 0.03 + 0.22 * dist)
            return (fr[0] + (to[0] - fr[0]) * e, fr[1] + (to[1] - fr[1]) * e, lift * math.sin(math.pi * u), fr[2] + (to[2] - fr[2]) * e, 16.0 * math.sin(math.pi * u) * (1 - u))
        return (p[0], p[1], 0.0, p[2], 0.0)

    def steps(self): return sum(len(v) for v in self.ev.values())


# ------------------------------------------------------------------------------------------------ contact solving
def reach_to(F, nm, d, side, target, iters=6, tol=0.004):
    """move the wrist target of arm `side` until the palm centre is on the world point `target` (Newton on the solver).
    Returns the miss in stage units."""
    sx = 1 if side == "L" else -1; key = "arm" + side; pt = (sx * T3.SH_X, 0.0, T3.HAND_Z); bone = "prop." + side
    arm = dict(d["P"][key]); d["P"][key] = arm; w = Vector(arm["w"]); target = Vector(target); e = Vector((9, 9, 9))
    for it in range(iters):
        arm["w"] = tuple(w); p0 = F.solve_entry(nm, d, bone, pt); e = target - p0
        if e.length < tol: break
        J = Matrix.Identity(3)
        for i in range(3):
            w2 = w.copy(); w2[i] += 0.02; arm["w"] = tuple(w2); c = (F.solve_entry(nm, d, bone, pt) - p0) / 0.02
            for r in range(3): J[r][i] = c[r]
        try: dw = J.inverted() @ e
        except Exception: break
        if dw.length > 0.12: dw = dw.normalized() * 0.12
        w += dw
    arm["w"] = tuple(w); return (target - F.solve_entry(nm, d, bone, pt)).length


REL_L = Vector((-0.209, -0.081, 0.626))      # Kong's left palm in the rest space of the cutter in his right hand (the staged raised key)


def lock_left(F, d, wgt=1.0):
    """Kong's left hand stays on the body of the cutter in his right hand, whatever the arms and the chest do. Where the
    left arm cannot reach it (the tool held low on his right), the RIGHT hand brings the tool over by the miss."""
    if wgt <= 0.001: return None
    P = d["P"]; w0 = Vector(P["armL"]["w"]); k = F.kong; miss = 0.0
    for rnd in range(4):
        tgt = F.solve_entry("kong", d, "prop.R", tuple(REL_L)); miss = reach_to(F, "kong", d, "L", tgt, tol=0.002)
        if miss < 0.004: break
        sc_ = _sc(F, "kong", d); Rc = k.solve(F._pose(d, sc_))["chest"].to_3x3()
        e = F.solve_entry("kong", d, "prop.L", (T3.SH_X, 0.0, T3.HAND_Z)) - tgt
        aR = dict(P["armR"]); aR["w"] = tuple(Vector(aR["w"]) + Rc.inverted() @ (e / sc_)); P["armR"] = aR
    if wgt < 0.999:
        arm = P["armL"]; arm["w"] = tuple(w0.lerp(Vector(arm["w"]), wgt)); return None
    return miss


def door_pt(F, ang, u=1.0, z=1.4, out=0.0):
    """world point on the driver's door swung to `ang` degrees: u 0 = hinge .. 1 = free edge, `out` off the outer skin."""
    if F._door0 is None: F.door(0.0)
    ob = bpy.data.objects.get(F.A["hero_car"] + "_door_fr"); M0, h = F._door0
    pts = [M0 @ Vector(c) for c in ob.bound_box]; f = [p.dot(F.fwd) for p in pts]; r = [p.dot(F.right) for p in pts]
    p0 = F.fwd * (max(f) - (max(f) - min(f)) * u) + F.right * (max(r) + out); p0.z = z
    return Matrix.Translation(h) @ Matrix.Rotation(math.radians(ang), 4, "Z") @ Matrix.Translation(-h) @ p0


# --------------------------------------------------------------------------------------------- shared performances
def drv_bg(F, g, **kw):
    """the driver slumped in his seat: slack, slow breathing only."""
    t = g / 24.0; d = drv_seat(F, **kw); P = d["P"]; br = math.sin(TAU * t / 4.4)
    addv(P, "chest", 0.9 * br); addv(P, "head", -0.5 * br, 0.0, 0.35 * math.sin(TAU * t / 6.1)); addv(P, "hips", 0.0, 0.0, 0.0, 0.25 * br)
    return d


def kong_work(F, g, raise_=1.0, lean=10.0, open_=45.0, ph=0.0, gz=(0.0, -0.25), shift=True, head=(6.0, 0.0, 0.0)):
    """Kong braced at the door, leaning on the cutter in a slow push rhythm (feet planted, both hands on the tool)."""
    t = g / 24.0; e = work_rhythm(t, 2.1, ph); e2 = work_rhythm(t - 0.12, 2.1, ph)
    P = PZ.kong_cutter(lean=lean + 2.5 * e, raise_=raise_, head=(head[0] + 2.0 * e2, head[1], head[2]), gaze=gz)
    addv(P, "hips", 0.0, -0.012 * e, -0.008 * e)
    P["shrugR"] += 0.005 * e; P["shrugL"] += 0.005 * e
    breathe(P, t, 0.6, 2.8, ph); PZ.face(P, blink=C.blink("kong", t))
    d = opened(A(F.K + (kshift(F, open_) if shift else Vector((0, 0, 0))), door_dir(F), P), open_, head=0.65); d["lockL"] = 1.0
    return d


def crew_work(F, g, loc=None, open_=40.0, per=1.45, ph=0.0):
    """the young worker prying at the door: pull, strain, release; the chest and the head follow the hips (overlap)."""
    t = g / 24.0; a = F.actors["crew"]; h = heave(t, per, ph); h2 = heave(t - 0.08, per, ph); h3 = heave(t - 0.15, per, ph)
    P = PZ.crew_pry(a, 2.0 * h - 1.0)
    addv(P, "hips", 0.0, 0.018 * h, -0.016 * h); addv(P, "chest", 2.5 * h2); addv(P, "neck", -2.0 * h3); addv(P, "head", 3.0 * h3 - 1.5)
    P["shrugL"] = 0.008 * h2; P["shrugR"] = 0.008 * h2
    breathe(P, t, 0.5, 2.3, 0.3); PZ.face(P, blink=C.blink("crew", t), gaze=(0.0, -0.2))
    return opened(A(loc if loc is not None else F.P(F.DM0(), 0.15, 1.25), facing(-F.right), P), open_, head=0.6)


def extras_live(F, g, only=None, spots=None, look=None, alarm_t=None):
    """the stranded people: the staging's idle (breath, weight shift, head turns, blinks) + they look toward the crash for a
    while, the umbrella sways, and from alarm_t on they turn to the scream one after the other and shrink back."""
    d = stage_extras(F, g, only=only, spots=spots); t = g / 24.0
    for i, e in enumerate(F.extras):
        en = d.get(e.name)
        if en is None: continue
        P = en["P"]; cp = getattr(e, "c2_pose", None)
        if cp and cp.startswith("umbrella"):
            arm_w(P, cp[-1], 0.010 * math.sin(t * 1.9 + i), 0.008 * math.sin(t * 1.3 + 2 * i), 0.0)
            addv(P, "chest", 0.0, 0.0, 1.2 * math.sin(t * 1.9 + i - 0.5))
        k = 0.0; al = 0.0
        if look is not None:
            per = 5.0 + 3.0 * C.hash01(i, 11.0); x = (t + 7.0 * C.hash01(i, 12.0)) % per
            k = sm(x, 0.0, 0.5) * (1 - sm(x, per * 0.62, per * 0.62 + 0.5))
        if alarm_t is not None:
            ta = alarm_t + 0.15 + 0.7 * C.hash01(i, 13.0); al = osh(t, ta, ta + 0.32, 1.0); k = max(k, cl(al))
        if k > 0 and look is not None:
            v = Vector(look) - Vector(en["loc"]); want = cl(wrap(facing(v) - en["rot"]), -75.0, 75.0)
            hd = P["head"]; nk = P["neck"]; ch = P["chest"]
            P["head"] = (hd[0], hd[1] * (1 - k) + want * 0.55 * k, hd[2]); P["neck"] = (nk[0], nk[1] * (1 - k) + want * 0.30 * k, nk[2])
            P["chest"] = (ch[0], ch[1] + want * 0.15 * k, ch[2])
        if al > 0:
            addv(P, "hips", 0.0, 0.03 * al, -0.01 * al, -3.0 * al); P["shrugL"] = P.get("shrugL", 0.0) + 0.012 * al; P["shrugR"] = P.get("shrugR", 0.0) + 0.012 * al
            if al > 0.5: PZ.face(P, expr="worried")
        M.cap_hips(P)
    return d


POUCH = (-0.122, 1.150)                 # film_b/perf.py: x, z of the phone pouch on his right strap (model metres)


def _chest_rel(x, y, z): return tuple(Vector((x, y, z)) - Vector((T3.SH_X, 0.0, T3.SH_Z)))


def pouch_spec():
    py = T3._torso_y(POUCH[0], POUCH[1]) - 0.020
    return dict(w=_chest_rel(POUCH[0] + 0.062, py - 0.048, POUCH[1] + 0.012), pole=(0.30, -0.25, -0.92), hand=(0.0, 0.0, 0.0))


POUCH_VIA = _chest_rel(T3.SH_X + 0.03, -0.30, T3.SH_Z - 0.36)


def call_pose(t, expr, head, gaze_, sag=0.0, mouth=0, side="R", mods=None, idle=0.6, seed=0.0):
    """Kong on the phone (S12-S15). The body, the gestures and the idle are set FIRST and the phone goes to the ear LAST
    (M.phone_to_ear builds the ear pose from the head's final place): the phone stays on the ear whatever the head does."""
    P = T3.rest_pose(); PZ.face(P, expr, mouth=mouth, gaze=gaze_)
    P["armR"] = T3.arm_fk(0, 9, 12, side=-1); P["armL"] = T3.arm_fk(0, 9, 12, side=1)
    P["hips"] = (0.0, 0.0, -0.05 * sag, 2.0 + 5.0 * sag, 0.0, 0.0); P["spine"] = (4.0 * sag, 0.0, 0.0); P["chest"] = (5.0 * sag, 0.0, 0.0)
    P["neck"] = (8.0 * sag, 0.0, 0.0); P["head"] = (head[0] + 12.0 * sag, head[1], head[2])
    P["shrugL"] = -0.012 * sag; P["shrugR"] = -0.012 * sag
    if mods: mods(P)
    if idle: M.idle(P, t, idle, seed=seed)
    M.phone_to_ear(P, 10.0, t0=0.0, hold=None, side=side)
    return P


# ================================================================================================= the performances
def c_S01(cls, F, g):
    t = g / 24.0; TH = cls.T_HEY; dd = door_dir(F)
    rot1 = dd + 75.0; lens = cls.RP + Vector((0.78, -0.63, 0)).normalized() * 1.1
    need = cl(wrap(facing(lens - F.K) - rot1) + cls.PAST, -110.0, 110.0); sg = 1.0 if need >= 0 else -1.0
    busy = 1 - sm(t, TH - 0.02, TH + 0.08); e = work_rhythm(t, 1.9, 0.15) * busy; e2 = work_rhythm(t - 0.12, 1.9, 0.15) * busy
    P0 = PZ.kong_cutter(lean=10 + 2.5 * e, raise_=1.0, head=(6.0 + 2.0 * e2, 0.0, 0.0), gaze=(0.0, -0.3)); addv(P0, "hips", 0.0, -0.012 * e, -0.008 * e)
    P1 = PZ.kong_alarm(turn=need); PZ.wide(P1, 0.19, 0.0); P1["neck"] = (5.0, P1["neck"][1], 0.0); P1["head"] = (cls.NOD, P1["head"][1], 0.0)
    P1["fingR"] = T3.FING_GRIP["cutter"]; P1["armR"] = T3.arm_fk(fwd=10.0, out=12.0, elbow=22.0, side=-1); P1["armL"] = T3.arm_fk(fwd=14.0, out=14.0, elbow=38.0, side=1)
    wh = osh(t, TH + 0.09, TH + 0.33, 1.2); wc = osh(t, TH + 0.14, TH + 0.40, 0.9); wr = sm(t, TH + 0.16, TH + 0.46); wa = osh(t, TH + 0.20, TH + 0.52, 0.7)
    P = lagmix(P0, P1, dict(head=wh, neck=wh, chest=wc, spine=wc, hips=wr, footL=wr, footR=wr, armL=wa, armR=wa, fingL=wa, shrugL=wa, shrugR=wa), wr)
    st = bl(t, TH + 0.02, TH + 0.22)                                    # the start: shoulders jump, the knees give, the chin comes up
    addv(P, "hips", 0.0, 0.0, -0.014 * st); addv(P, "head", -5.0 * st, -sg * 5.0 * st); addv(P, "chest", -2.5 * st)
    P["shrugL"] = P.get("shrugL", 0.0) + 0.018 * st; P["shrugR"] = P.get("shrugR", 0.0) + 0.018 * st
    dead = sm(t, cls.T_DEAD + 0.02, cls.T_DEAD + 0.14); addv(P, "head", 2.0 * dead, 0.0, sg * 3.0 * dead)       # the radio dies: he stares at it
    breathe(P, t, 0.6 + 0.8 * cl(wh), 2.8 - 1.2 * cl(wh))
    eye = sm(t, TH + 0.03, TH + 0.09) * (1 - sm(t, TH + 0.26, TH + 0.36))
    turning = TH + 0.10 <= t < TH + 0.19
    PZ.face(P, "alarmed" if t > TH + 0.15 else "serious", blink=2 if turning else (0 if t > TH else C.blink("kong", t)), gaze=(sg * 0.9 * eye, -0.3 * (1 - sm(t, TH, TH + 0.1))))
    return {"kong": A(F.K, dd + 45.0 + 30.0 * wr, P, lockL=1.0 - cl(wa * 1.6)), "driver": drv_bg(F, g)}


def c_S02(cls, F, g):
    d = {"kong": kong_work(F, g), "crew": crew_work(F, g, F.P(F.DM0(), 1.5, 1.3)), "driver": drv_bg(F, g)}
    d.update(extras_live(F, g, look=F.K)); return d


def c_S04(cls, F, g):
    d = {"kong": kong_work(F, g), "crew": crew_work(F, g, F.P(F.DM0(), 1.5, 1.3)), "driver": drv_bg(F, g)}
    d.update(extras_live(F, g, only=cls.ONLY, spots=F._x4, look=F.K)); return d


def c_S06(cls, F, g):
    t = g / 24.0; to_cam, side = cls.axes(); TN = C.word("เจ้าหน้าที่กู้ภัย")
    heft = bl(t, 11.16, 11.50); grip = bl(t, 11.20, 11.40)             # he hefts the tool and takes a new grip
    eyes = sm(t, TN - 0.04, TN + 0.08); up = osh(t, TN + 0.06, TN + 0.56, 1.0); upc = sm(t, TN + 0.14, TN + 0.74)
    P = PZ.kong_cutter(lean=6 - 1.5 * upc, raise_=0.55 + 0.10 * heft - 0.05 * upc, head=(10.0 - 16.0 * up, 6.0 * up, 0.0), gaze=(0.3 * eyes, -0.35 + 0.45 * eyes))
    P["fingL"] = (62.0 - 30.0 * grip, 70.0 - 34.0 * grip); addv(P, "chest", -2.0 * upc); addv(P, "hips", 0.0, 0.0, -0.010 * heft)
    M.idle(P, t, 0.5, seed=2.0); PZ.face(P, blink=2 if TN + 0.05 <= t < TN + 0.13 else C.blink("kong", t))
    cl_ = F.P(F.DM0(), cls.CREW[0], cls.CREW[1]); cr = F.actors["crew"]
    Pc = PZ.crew_ready(cr, math.sin(t * TAU * 0.7)); lk = sm(t, TN + 0.50, TN + 0.62)       # his eyes go from the tool up to Kong's face when Kong looks up
    Pc["neck"] = (0.0, -8.0, 0.0); Pc["head"] = (5.0 - 6.0 * sm(t, TN + 0.56, TN + 0.86), -14.0, 0.0)
    M.idle(Pc, t, 0.7, seed=5.0); PZ.face(Pc, blink=C.blink("crew", t), gaze=(-0.5, -0.2 + 0.45 * lk))
    return {"kong": A(F.K, facing(to_cam) - 25, P, lockL=1.0), "crew": A(cl_, facing(to_cam * 0.62 + side * 0.78), Pc), "driver": drv_bg(F, g)}


def c_S07(cls, F, g):
    t = g / 24.0; ant = bl(t, 12.60, 12.88); r = osh(t, 12.80, 13.52, 0.9); rl = sm(t, 12.92, 13.70)
    push = work_rhythm(t - 13.62, 1.5) if t > 13.62 else 0.0; eyes = sm(t, 12.64, 12.76)
    P = PZ.kong_cutter(lean=6 + 8 * rl + 2.5 * push - 2.0 * ant, raise_=0.25 + 0.75 * r - 0.08 * ant, head=(6.0 + 3.0 * ant - 2.0 * rl, 0.0, 0.0), gaze=(0.1 * eyes, -0.45 + 0.35 * eyes))
    addv(P, "hips", 0.0, -0.012 * push, -0.016 * ant - 0.008 * push); P["shrugR"] += 0.006 * r; P["shrugL"] += 0.006 * r
    breathe(P, t, 0.6, 2.8); PZ.face(P, blink=C.blink("kong", t))
    dk = opened(A(F.K + kshift(F, 55.0), door_dir(F), P), 55.0, head=0.65); dk["lockL"] = 1.0
    cr = F.actors["crew"]; Pc = PZ.crew_ready(cr, math.sin(t * TAU * 0.7)); st = sm(t, 13.10, 13.80)        # he brings a hand up to steady the door
    Pc["armR"] = mix(T3.arm_fk(fwd=22.0, out=10.0, elbow=64.0, side=-1), T3.arm_fk(fwd=46.0, out=8.0, elbow=34.0, side=-1), st)
    Pc["fingR"] = (50.0 - 40.0 * st, 60.0 - 48.0 * st); addv(Pc, "head", 3.0 - 5.0 * sm(t, 12.9, 13.5)); addv(Pc, "hips", 0.0, -0.02 * st, 0.0, 3.0 * st)
    M.idle(Pc, t, 0.7, seed=3.0); gx, gy = dart(31.0, t, 0.2, 1.3); PZ.face(Pc, blink=C.blink("crew", t), gaze=(gx, -0.2 + gy))
    d = {"kong": dk, "crew": A(F.K + F.right * 0.50 + F.fwd * 2.3, facing(-F.right) + 65.0, Pc), "driver": drv_bg(F, g)}
    d.update(extras_live(F, g, look=F.K)); return d


def s08_off(F, t):
    """the hero cutter's own motion: pushed onto the seam, kicked back by each bite, shaking while it cuts (stage units)."""
    c = F.props["cutter"]; ax = (c.M0.to_3x3() @ Vector((0, 1, 0))).normalized(); B2 = BITE_T + 0.62; ts = SH.S08.RANGE[0] / 24.0
    push = sm(t, ts + 0.1, BITE_T - 0.04); k1 = bl(t, BITE_T, BITE_T + 0.22); k2 = bl(t, B2, B2 + 0.20)
    cut = (max(0.0, 1 - (t - BITE_T) / 0.5) if t >= BITE_T else 0.0) + (max(0.0, 0.8 - (t - B2) / 0.6) if t >= B2 else 0.0)
    return ax * (0.035 * push - 0.045 * k1 - 0.035 * k2) + Vector((0, 0, 0.006 * cut * math.sin(TAU * 11.0 * t))) + Z(0.012 * k1 + 0.008 * k2)


def c_S08(cls, F, g):
    t = g / 24.0; d = hero_hold(F, g, expr="serious", head=(14.0, 0.0, 0.0)); P = d["P"]; B2 = BITE_T + 0.62; ts = cls.RANGE[0] / 24.0
    push = sm(t, ts + 0.1, BITE_T - 0.04); j = bl(t, BITE_T + 0.02, BITE_T + 0.26) + 0.7 * bl(t, B2 + 0.02, B2 + 0.24)
    jh = bl(t, BITE_T + 0.08, BITE_T + 0.36) + 0.7 * bl(t, B2 + 0.08, B2 + 0.34)
    addv(P, "hips", 0.0, -0.012 * push, 0.0, 3.0 * push - 2.0 * j); addv(P, "chest", 2.0 * push - 3.0 * j); addv(P, "head", 5.0 * jh)
    P["shrugR"] = P.get("shrugR", 0.0) + 0.012 * j; P["shrugL"] = P.get("shrugL", 0.0) + 0.012 * j
    breathe(P, t, 0.5, 2.6); d["hold"] = s08_off(F, t)
    return {"kong": d, "driver": drv_bg(F, g)}


def s09_off(F, t):
    c = F.props["cutter"]; ax = (c.M0.to_3x3() @ Vector((0, 1, 0))).normalized(); ts = SH.S09.RANGE[0] / 24.0
    return ax * (-0.02 * sm(t, ts, ts + 0.5)) + Z(0.004 * math.sin(TAU * t / 2.9))


def c_S09(cls, F, g):
    t = g / 24.0; nod = sum(bl(t, b + 0.02, b + 0.20) for b in cls.BARS); ok = sm(t, cls.BARS[2] + 0.22, cls.BARS[2] + 0.55)
    d = hero_hold(F, g, head=(12.0 + 2.0 * nod - 5.0 * ok, 0.0, 0.0), gaze=(0.0, -0.6 + 0.3 * ok)); P = d["P"]
    breathe(P, t, 0.8, 3.0, 0.2); addv(P, "hips", 0.006 * math.sin(TAU * t / 5.0), 0.0, 0.0, 0.0, 0.0, -0.8 * math.sin(TAU * t / 5.0))
    PZ.face(P, blink=2 if cls.BARS[2] + 0.30 <= t < cls.BARS[2] + 0.38 else C.blink("kong", t)); d["hold"] = s09_off(F, t)
    return {"kong": d, "driver": drv_bg(F, g)}


def c_S10(cls, F, g):
    t = g / 24.0; T = PHONE_T; buzz = T <= t < T + 0.9 and ((t - T) % 0.45) < 0.28
    st = bl(t, T, T + 0.22); eyes = sm(t, T + 0.05, T + 0.16); down = osh(t, T + 0.14, T + 0.52, 0.8)
    P = PZ.kong_idle_cutter("determined" if t < T + 0.05 else ("neutral" if t < T + 0.34 else "guilty"), down)
    addv(P, "head", -4.0 * st); P["shrugL"] = 0.012 * st; P["shrugR"] = P.get("shrugR", 0.0) + 0.012 * st
    if buzz: addv(P, "hips", 0.004 * math.sin(TAU * 20.0 * t))
    # the left hand: up to the pouch on the strap, the fingers open then close on the phone, out and up in front of the chest
    w_p = smoother(seg(t, T + 0.30, T + 0.74)); P["armL"] = M.blend_spec(dict(P["armL"]), pouch_spec(), w_p, via=POUCH_VIA)
    opn = sm(t, T + 0.34, T + 0.60) * (1 - sm(t, T + 0.72, T + 0.80)); g1, g2 = T3.FING_RELAX; P["fingL"] = (g1 - 8.0 * opn, g2 - 12.0 * opn)
    out = sm(t, T + 0.82, T + 1.18)
    if out > 0:
        PZ.kong_phone_chest(P, out, yaw=cls.YAW); arm_w(P, "L", 0.0, 0.0, 0.015 * bl(t, T + 1.05, T + 1.32))
    sw = math.sin(TAU * (t - cls.RANGE[0] / 24.0) / 1.1) * math.exp(-(t - cls.RANGE[0] / 24.0) / 0.9); P["propR"] = (4.0 * sw, 0.0, 0.0); arm_w(P, "R", 0.0, -0.012 * sw, 0.0)
    M.idle(P, t, 0.45, seed=1.0)
    read = sm(t, T + 1.05, T + 1.25)
    PZ.face(P, blink=2 if T + 0.14 <= t < T + 0.21 else C.blink("kong", t), gaze=(0.25 * eyes - 0.25 * read, 0.1 - 0.6 * eyes))
    return {"kong": A(F.K, facing(cls.TC) + 24, P), "crew": crew_work(F, g, F.P(F.DM0(), 1.6, 1.25)), "driver": drv_bg(F, g)}


def c_S12(cls, F, g):
    t = g / 24.0; T_PROM, T_PICK = C.word("วันนี้พ่อสัญญา"), C.word("ว่าจะมารับหนูไง")
    eyes = sm(t, T_PICK - 0.22, T_PICK + 0.10); drop = smoother(seg(t, T_PICK - 0.05, T_PICK + 0.95)); hit = sm(t, T_PROM + 0.05, T_PROM + 0.40)
    gx, gy = dart(12.0, t, 0.18, 1.4)

    def mods(P):
        addv(P, "head", 0.0, 0.0, -3.0 * hit); addv(P, "chest", 1.5 * drop)
        P["fingL"] = (14.0 + 46.0 * drop, 20.0 + 50.0 * drop); arm_w(P, "L", 0.0, -0.02 * hit, 0.0)       # the free hand closes
    P = call_pose(t, "guilty+sweat" if t > T_PROM + 0.10 else "neutral", (-8.0 + 7.0 * drop, -3.0 * drop, 0.0), (-0.2 + gx * (1 - eyes), -0.2 - 0.6 * eyes + gy * (1 - eyes)),
                  sag=0.15 * drop, mods=mods, idle=0.7, seed=4.0)
    PZ.face(P, blink=2 if T_PROM + 0.08 <= t < T_PROM + 0.16 else C.blink("kong", t))
    d = {"kong": A(F.PM, facing(cls.TC) + 12, P), "crew": crew_work(F, g, crew_at_door(F)), "driver": drv_bg(F, g)}
    d.update(extras_live(F, g, look=F.K)); return d


def c_S13(cls, F, g):
    t = g / 24.0; T_W = C.word("รออีกแป๊บเดียว"); m = C.mouth(int(round(g))); es = env_s(g)
    ge = sm(t, 25.31, 25.37) * (1 - sm(t, 25.82, 25.90)); gh = sm(t, 25.38, 25.58) * (1 - sm(t, 25.84, 26.06))       # the glance back at the car: eyes, then the head a little
    ant = bl(t, T_W - 0.42, T_W - 0.18); hand = osh(t, T_W - 0.30, T_W + 0.08, 1.0) * (1 - smoother(seg(t, 27.0, 27.32)))
    pat = math.sin(TAU * (t - T_W) / 0.34) * sm(t, T_W + 0.1, T_W + 0.2) * (1 - sm(t, 26.9, 27.05))

    def mods(P):
        addv(P, "head", 2.5 * es, 9.0 * gh); addv(P, "neck", 0.0, 4.0 * gh); addv(P, "chest", 1.5 * es, 2.0 * gh)
        arm_w(P, "L", 0.0, 0.015 * ant, -0.012 * ant)
        if hand > 0: PZ.open_hand(P, "L", hand); arm_w(P, "L", 0.0, 0.0, -0.014 * pat * cl(hand))
    P = call_pose(t, "guilty+sweat", (-3.0, 0.0, 0.0), (0.6 * ge, -0.1), mouth=int(round(m * 4)), mods=mods, idle=0.6, seed=6.0)
    PZ.face(P, blink=2 if 25.30 <= t < 25.37 else C.blink("kong", t))
    d = {"kong": A(F.PM, facing(cls.TC) + 20, P), "crew": crew_work(F, g, crew_at_door(F)), "driver": drv_bg(F, g)}
    d.update(extras_live(F, g, look=F.K)); return d


def c_S14(cls, F, g):
    t = g / 24.0; inh = bl(t, 27.33, 27.80); sag = smoother(seg(t, 27.50, 28.55)); sagh = smoother(seg(t, 27.62, 28.75))

    def mods(P):
        addv(P, "chest", -3.0 * inh); P["shrugL"] += 0.010 * inh; P["shrugR"] += 0.010 * inh                 # the breath in before the sigh
        addv(P, "hips", 0.028 * sag, 0.0, 0.0, 0.0, 0.0, -2.0 * sag); addv(P, "head", 12.0 * 0.6 * (sagh - sag))   # the head follows the shoulders down
    P = call_pose(t, "tired" if sag > 0.3 else "guilty", (-12.0, 0.0, 0.0), (0.0, -0.6 * sag), sag=sag * 0.6, mods=mods, idle=0.5, seed=7.0)
    PZ.face(P, blink=C.blink("kong", t))
    return {"kong": A(F.PM, facing(Vector((0.65, -0.75, 0))) + 15, P), "crew": crew_work(F, g, crew_at_door(F)), "driver": drv_bg(F, g)}


def c_S15(cls, F, g):
    t = g / 24.0; m = C.mouth(int(round(g))); es = env_s(g); T_NA = C.word("โทรกลับนะ"); nod = bl(t, T_NA + 0.55, T_NA + 0.95)
    shut = t >= 30.14

    def mods(P):
        addv(P, "head", 1.8 * es + 4.0 * nod, -3.0 * math.sin(TAU * (t - 28.96) / 1.9)); addv(P, "chest", 1.0 * es)
    P = call_pose(t, "tired", (7.0, 0.0, 0.0), (0.0, -0.4), sag=0.35, mouth=int(round(m * 4)), mods=mods, idle=0.4, seed=8.0)
    PZ.face(P, blink=2 if shut else (1 if t >= 30.10 else C.blink("kong", t)))
    return {"kong": A(F.PM, facing(cls.TC) - 20, P)}


S16_L0, S16_L1 = (-0.85, 1.05), (-1.35, 1.55)        # the young worker's marks (forward, out of the door): pulling at the free edge, clear of the door's sweep / after the stumble
S16_PER = 1.30


def s16_door(t):
    """door angle: it rattles a little on every heave, then gives at T_DOOR and swings open (the puppet shot's 0.5 s ease-out)."""
    TD = SH.S16.T_DOOR
    if t < TD: return 1.6 * heave(t, S16_PER, -TD / S16_PER + 0.80)
    return 1.6 + (DOOR_OPEN - 1.6) * C.ease_out(C.ramp(t, TD, TD + 0.5), 2.5)


def c_S16(cls, F, g):
    t = g / 24.0; TD = cls.T_DOOR; cr = F.actors["crew"]; b = F.DM0()
    h = heave(t, S16_PER, -TD / S16_PER + 0.80) if t < TD else 1.0; h2 = heave(t - 0.08, S16_PER, -TD / S16_PER + 0.80) if t < TD + 0.08 else 1.0
    bb = M.ease_out(seg(t, TD + 0.02, TD + 0.90), 1.6); up = sm(t, TD, TD + 0.42); fall = bl(t, TD + 0.03, TD + 0.60); rec = sm(t, TD + 0.55, TD + 0.95)
    P0 = PZ.crew_pry(cr, 2.0 * h - 1.0); addv(P0, "hips", 0.0, 0.018 * h, -0.016 * h, -5.0 * h); addv(P0, "chest", -2.0 * h2); addv(P0, "head", 2.0 * h2 - 1.0)
    P1 = PZ.crew_stepback(cr, 1.0)
    P = lagmix(P0, P1, dict(head=sm(t, TD + 0.10, TD + 0.60), neck=sm(t, TD + 0.10, TD + 0.60), armL=sm(t, TD + 0.14, TD + 0.62), armR=sm(t, TD + 0.20, TD + 0.80)), up)
    addv(P, "hips", 0.0, 0.0, -0.03 * fall, -9.0 * fall); addv(P, "chest", -5.0 * fall); addv(P, "head", 10.0 * fall - 4.0 * rec)       # he falls back, the head whips forward
    arm_w(P, "L", 0.06 * fall, -0.05 * fall, 0.10 * fall); arm_w(P, "R", -0.04 * fall, 0.0, 0.08 * fall)                          # the arms fly up for balance
    breathe(P, t, 0.6, 2.2); PZ.face(P, "scared" if TD + 0.04 <= t < TD + 0.7 else "neutral", blink=C.blink("crew", t), gaze=(0.0, -0.2))
    loc = F.P(b, S16_L0[0] + (S16_L1[0] - S16_L0[0]) * bb, S16_L0[1] + (S16_L1[1] - S16_L0[1]) * bb)
    d = A(loc, facing(-F.right) - 10.0 * bb, P); ang = min(s16_door(t), 8.0); hold = 1 - sm(t, TD + 0.04, TD + 0.24)       # the edge slips out of his hands at 8 deg
    if hold > 0: d["lockH"] = dict(L=(door_pt(F, ang, 1.0, 1.30, 0.06), hold), R=(door_pt(F, ang, 0.97, 1.62, 0.06), hold))
    return {"crew": d, "driver": drv_bg(F, g)}


def c_S17(cls, F, g):
    t = g / 24.0; cr = F.actors["crew"]; to_k = (F.PM - cls.crew_loc(F)); to_k.z = 0; t0 = cls.RANGE[0] / 24.0
    m = C.mouth(int(round(g))); ph = TAU * 2.2 * (t - t0) - 0.6; up = osh(t, t0 - 0.10, t0 + 0.22, 1.2)
    w1 = math.sin(ph); w2 = math.sin(ph - 0.9); w3 = math.sin(ph - 1.7)                                   # shoulder, elbow, hand: each a beat later
    Pc = PZ.crew_call(cr, 0.0, mouth=max(2, int(round(m * 4))))
    ar = T3.arm_fk(fwd=22.0 + 6.0 * w2, out=(128.0 + 17.0 * w1) * (0.62 + 0.38 * up), elbow=26.0 - 16.0 * w2, side=-1); ar["hand"] = (0.0, 0.0, 22.0 * w3); Pc["armR"] = ar
    sh1 = bl(t, 33.40, 33.86); sh2 = bl(t, 33.84, 34.50); jab = bl(t, 33.90, 34.14) + bl(t, 34.22, 34.48)
    Pc["armL"] = T3.arm_fk(30.0 + 14.0 * jab, 42.0, 8.0 + 10.0 * (1 - jab), side=1)                         # he jabs a finger down at the open door
    addv(Pc, "hips", -0.010 * w1, -0.02 * sh1, 0.010 * abs(w1), 4.0 * sh1 + 2.0 * sh2, 0.0, 1.5 * w1)
    addv(Pc, "spine", 0.0, 0.0, -2.0 * w1); addv(Pc, "chest", 5.0 * sh1 + 2.0 * sh2, 0.0, -3.5 * math.sin(ph - 0.4))
    lk = sm(t, 33.98, 34.10) * (1 - sm(t, 34.34, 34.46))                                                  # a look down at the door between the two calls
    addv(Pc, "head", -6.0 * sh1 - 3.0 * sh2 + 6.0 * lk, 16.0 * lk, 2.5 * math.sin(ph - 0.8)); addv(Pc, "neck", 0.0, 6.0 * lk)
    Pc["shrugR"] = 0.025 + 0.008 * w1; PZ.face(Pc, "call", blink=0, gaze=(0.5 * lk, -0.3 * lk))
    p = sm(t, 33.5, 34.2); Pk = PZ.kong_pocket("neutral", p); hr = bl(t, 33.44, 33.80); go = sm(t, 34.15, 34.62)
    Pk["armR"] = mix(T3.arm_fk(fwd=20.0, out=8.0, elbow=70.0, side=-1), T3.arm_fk(fwd=-6.0, out=10.0, elbow=50.0, side=-1), p); Pk["armL"] = T3.arm_fk(0, 9, 12, side=1)
    Pk["head"] = (-4.0 * hr, 0.0, 0.0); addv(Pk, "hips", 0.0, -0.03 * go, 0.0, 3.0 * go); breathe(Pk, t, 0.6, 3.0)
    Pk["shrugL"] = P_get(Pk, "shrugL") + 0.010 * hr; Pk["shrugR"] = P_get(Pk, "shrugR") + 0.010 * hr
    return {"crew": A(cls.crew_loc(F), facing(to_k), Pc), "kong": A(F.PM, facing(-to_k), Pk), "driver": drv_bg(F, g)}


def P_get(P, k): return P.get(k, 0.0)


def c_S18(cls, F, g):
    t = g / 24.0; s_ = getattr(F, "_s18", None); d = drv_seat(F, 0.0, up=0.10, head=cls.HEAD); P = d["P"]
    br = math.sin(TAU * (t - 34.6) / 4.2); sink = sm(t, 35.4, 37.6)                    # slack breathing, the head sinking a hair: nothing else
    addv(P, "chest", 1.1 * br); addv(P, "spine", 0.4 * br); addv(P, "head", -0.7 * br + 1.2 * sink, 0.0, 1.4 * sink)
    P["shrugL"] = P.get("shrugL", 0.0) + 0.003 * br; P["shrugR"] = P.get("shrugR", 0.0) + 0.003 * br
    if s_: d["h"] = DRV_H * DRV_SEAT_K * s_["k"]; d["loc"] = tuple(Vector(d["loc"]) + s_["off"])
    return {"driver": d}


def c_S19(cls, F, g):
    t = g / 24.0; st = cls.plan(F); tw = max(0.0, t - cls.T0); a = F.actors["crew"]; ts = st.t_stop
    P = st.pose(tw)
    kf = lambda x: 0.55 * smoother(seg(x, ts + 0.08, ts + 0.62)) + 0.45 * smoother(seg(x, ts + 0.80, ts + 1.45))      # he leans in, stops, then dares further
    k = kf(tw); ka = kf(tw - 0.09); kh = kf(tw + 0.07)
    if k > 0 or ka > 0 or kh > 0:
        L = PZ.crew_lean_in(a, 1.0); h = list(P["hips"]); h[1] -= 0.03 * k; h[2] -= 0.035 * k; h[3] += 13.0 * k; P["hips"] = tuple(h)
        for key, w in (("spine", k), ("chest", k), ("neck", kh), ("head", kh), ("armL", ka), ("armR", ka), ("fingL", ka), ("fingR", ka)):
            P[key] = mix(P[key], L[key], w) if key in P else L[key]
    hd = P.get("head", (0.0, 0.0, 0.0)); nk = P.get("neck", (0.0, 0.0, 0.0)); peek = sm(tw, ts + 0.7, ts + 1.3)
    P["head"] = (hd[0], hd[1] + 26.0, hd[2] + 5.0 * peek); P["neck"] = (nk[0], nk[1] + 10.0, nk[2])
    if tw > ts: breathe(P, t, 0.7, 2.4)
    gx, gy = dart(19.0, t, 0.15, 1.1); PZ.face(P, "neutral", blink=C.blink("crew", t), gaze=(-0.3 + gx, -0.1 + gy)); M.cap_hips(P)
    d = {"crew": dict(P=P, raw=True, loc=(0, 0, 0), rot=0.0), "driver": drv_bg(F, g)}; d.update(extras_live(F, g, only=[9], look=F.K)); return d


def c_S20(cls, F, g):
    t = g / 24.0; LT = LIFT_T
    tw = bl(t, 41.02, 41.20)                                                            # a twitch before anything else
    k = 0.30 * smoother(seg(t, LT, LT + 0.36)) + 0.70 * smoother(seg(t, LT + 0.44, LT + 1.02)) + 0.05 * bl(t, LT + 0.96, LT + 1.40)   # the head comes up in two pulls
    yw = osh(t, LT + 0.62, LT + 1.22, 1.2); eye = sm(t, LT + 0.50, LT + 0.60); wheel = sm(t, LT + 0.85, LT + 1.50)
    d = drv_seat(F, lift=cl(k), wheel=wheel, fwd=0.50 + 0.14 * cl(k)); P = d["P"]
    d["loc"] = tuple(Vector(d["loc"]) + F.right * 0.12 * cl(k)); h = P["hips"]; P["hips"] = (h[0], h[1], h[2], h[3] + 4.0 + 6.0 * k, h[4], h[5])
    roll = 9.0 * (1 - sm(t, LT + 0.70, LT + 0.92)) - 5.0 * bl(t, LT + 0.86, LT + 1.30)                 # the head hangs to the side until it is up, then it snaps over
    P["head"] = (P["head"][0] + 1.5 * tw, -30.0 * yw, roll); P["neck"] = (P["neck"][0], -14.0 * yw, P["neck"][2])
    br = math.sin(TAU * t / 4.2) * (1 - cl(k)); addv(P, "chest", 1.0 * br); P["shrugL"] = P.get("shrugL", 0.0) + 0.012 * tw
    P["fingL"] = (30.0 + 25.0 * tw, 40.0 + 25.0 * tw); PZ.face(P, gaze=(-0.7 * eye, 0.2 * cl(k)))
    Pk = PZ.kong_stand("neutral"); fb = osh(t, LT + 0.52, LT + 0.80, 1.4); fs = bl(t, LT + 0.50, LT + 0.95)      # Kong, his back to the lens: he starts back when the eyes open
    Pk["hips"] = (0.0, 0.05 * fb, -0.012 * fs, 6.0 - 8.0 * fb, 0.0, 0.0); Pk["head"] = (4.0 - 8.0 * fb, 0.0, 0.0); Pk["chest"] = (-3.0 * fb, 0.0, 0.0)
    Pk["shrugL"] = 0.016 * fs; Pk["shrugR"] = 0.016 * fs; fa = osh(t, LT + 0.60, LT + 0.92, 1.0)
    Pk["armR"] = mix(T3.arm_fk(0, 9, 12, side=-1), T3.arm_fk(fwd=16.0, out=16.0, elbow=38.0, side=-1), fa); Pk["armL"] = mix(T3.arm_fk(0, 9, 12, side=1), T3.arm_fk(fwd=12.0, out=14.0, elbow=30.0, side=1), fa)
    M.idle(Pk, t, 0.4, seed=9.0)
    return {"driver": d, "kong": A(cls.kong_mark(F), facing(-F.right), Pk)}


S21_C, S21_D = (-0.85, 1.30), (-0.38, 0.74)     # the bite's marks (forward, out of the door): worker / driver. The staging's pair was low-left and small in this lens


def s21_dirs(F):
    """S21 only: both are cheated out to this shot's lens (it stands behind the door, looking forward along the car): the worker
    recoils facing the car and the lens (24 deg off it), the driver comes out of the doorway turned toward the lens (22 deg off
    it) and his head lands on the worker's right shoulder, in the middle of the frame, as the puppet frame has it."""
    return (-F.fwd * 0.80 - F.right * 0.60).normalized(), (-F.fwd * 0.85 + F.right * 0.53).normalized()


def c_S21(cls, F, g):
    t = g / 24.0; b = F.DM0(); T_L = cls.T_L; cr = F.actors["crew"]; dv = F.actors["driver"]
    c, dd = s21_dirs(F); w = math.sin(t * TAU * 2.1); w2 = math.sin(t * TAU * 3.0 + 1)
    j = M.ease_out(seg(t, T_L, T_L + 0.20), 2.0); jc = M.ease_out(seg(t, T_L + 0.02, T_L + 0.26), 2.0)
    bit = sm(t, BITE2_T - 0.06, BITE2_T + 0.04); back = smooth(C.ramp(t, BITE2_T, BITE2_T + 0.8)) * 0.45; tw = sm(t, T_L + 0.03, T_L + 0.40)
    land = bl(t, T_L + 0.16, T_L + 0.40); strg = sm(t, T_L + 0.2, T_L + 0.5)
    # ---- the driver: out through the door opening on a curve, arms first; the head goes in at the bite and worries it
    Pl = PZ.drv_lunge(dv, "snarl"); Pl["armR"] = T3.arm_fk(fwd=66.0, out=cls.ARMS[0], elbow=44.0, side=-1); Pl["armL"] = T3.arm_fk(fwd=88.0, out=cls.ARMS[1], elbow=34.0, side=1)
    Pb = PZ.drv_bite(dv, 0.0); Pb["head"] = (-8.0, 6.0, 14.0); Pb["neck"] = (-8.0, 4.0, 6.0)
    Pb["armR"] = T3.arm_fk(fwd=74.0, out=4.0, elbow=58.0, side=-1); Pb["armL"] = T3.arm_fk(fwd=84.0, out=30.0, elbow=44.0, side=1)
    for Px in (Pl, Pb): Px["footR"] = (Px["footR"][0], 0.20, 0.0, -14.0, 16.0)             # a shorter stride: the rear boot stays out of the sill
    Pd = mix(Pl, Pb, bit)
    wor = math.sin(TAU * 5.0 * (t - BITE2_T)) * sm(t, BITE2_T + 0.05, BITE2_T + 0.2) * (0.55 + 0.45 * math.sin(TAU * (t - BITE2_T) / 0.9))
    addv(Pd, "hips", 0.012 * w * strg, 0.0, -0.03 * land, 3.0 * land + 2.0 * w * strg); addv(Pd, "head", 0.0, 5.0 * wor, 5.0 * wor); addv(Pd, "chest", 0.0, 2.0 * wor)
    PZ.face(Pd, "bite" if bit > 0.5 else "snarl")
    p0 = F.P(b, -0.90, -0.35, 0.45); pv = F.P(b, -0.55, 0.30, 0.12); p1 = F.P(b, S21_D[0], S21_D[1] - 0.14, 0.0)
    ld = p0 * (1 - j) ** 2 + pv * (2 * j * (1 - j)) + p1 * (j * j) + F.right * (0.14 * bit + back)
    rd = facing(F.right) + wrap(facing(dd) - facing(F.right)) * tw
    if t < T_L:                                             # the beat before: in his seat, the head up (full size: one scale per bake)
        drv = drv_seat(F, lift=1.0, wheel=1.0, fwd=0.42); drv["P"]["head"] = (drv["P"]["head"][0], -30.0, 0.0); drv["h"] = DRV_H; drv["loc"] = tuple(Vector(drv["loc"]) + Z(-0.22))
    else:
        if j < 1.0:                                         # in the air until he lands: the boots do not skim the road
            for kf in ("footL", "footR"): f_ = Pd[kf]; Pd[kf] = (f_[0], f_[1], f_[2] + 0.07 * (1 - j ** 6), f_[3], f_[4])
        drv = A(ld, rd, Pd)
    # ---- the young worker: the head goes back first, then the chest; the arms come up late; he staggers back on real steps
    Pa = PZ.crew_lean_in(cr, 1.0); Pb2 = bitten_pose(F, 0.0, 0.0); Pb2["head"] = (-14.0, 12.0, 6.0)
    # this lens is low and close in front of him: arms that reach forward cover his mouth and the driver's face, so in this shot
    # the left one is thrown out high to the side and the right one claws low in front of his own chest, at the arms that hold him
    Pb2["armL"] = T3.arm_fk(fwd=8.0, out=96.0, elbow=34.0, side=1); Pb2["armR"] = T3.arm_fk(fwd=22.0, out=14.0, elbow=78.0, side=-1)
    hw = M.ease_out(seg(t, T_L, T_L + 0.14), 2.0)
    Pc = lagmix(Pa, Pb2, dict(head=hw, neck=hw, armL=osh(t, T_L + 0.04, T_L + 0.36, 1.2), armR=osh(t, T_L + 0.07, T_L + 0.40, 1.2)), jc)
    addv(Pc, "hips", 0.014 * w * strg, 0.012 * w2 * strg, -0.02 * land, 2.5 * w * strg - 6.0 * bl(t, T_L + 0.02, T_L + 0.30)); addv(Pc, "head", 3.0 * w2 * strg - 6.0 * bl(t, BITE2_T, BITE2_T + 0.3), 0.0, 0.0)
    arm_w(Pc, "L", 0.0, 0.0, 0.03 * w2 * strg); arm_w(Pc, "R", 0.0, 0.0, -0.03 * w * strg)
    PZ.face(Pc, "scared" if t >= T_L else "neutral", mouth=(4 if bit > 0.5 else 3) if t >= T_L else 0, blink=0)
    lc = Vector(C.lerp(tuple(F.P(b, -0.75, 1.30)), tuple(F.P(b, S21_C[0], S21_C[1])), jc)) + F.right * back
    r0 = facing(-F.right)
    return {"crew": A(lc, r0 + wrap(facing(c) - r0) * tw, Pc), "driver": drv}


def attack_live(F, g, scare=None, weak=0.0):
    """the struggle after the bite (S22-S24), one function of film time so the three shots agree: the pair turns and staggers
    slowly on real steps (Stepper), the fast struggle is in the hips, the chest and the arms; `weak` 0..1 = he gives way."""
    t = g / 24.0; b = F.DM0(); c, dd = attack_dirs(F); cr = F.actors["crew"]; dv = F.actors["driver"]
    w = math.sin(t * TAU * 1.7); w2 = math.sin(t * TAU * 2.3 + 1.0); w3 = math.sin(t * TAU * 1.7 - 0.9)
    dr = F.right * (0.10 * math.sin(TAU * t / 2.6)) + F.fwd * (0.07 * math.sin(TAU * t / 3.7 + 1.0)); live = 1.0 - 0.7 * weak
    Pc = bitten_pose(F, w * live, w2 * live)
    addv(Pc, "hips", 0.016 * w * live, 0.014 * w2 * live, -0.10 * weak, 6.0 * weak + 2.0 * w3 * live); addv(Pc, "chest", 2.0 * w3 * live + 6.0 * weak, 3.0 * w2 * live)
    addv(Pc, "head", 14.0 * weak, 4.0 * w3 * live, 0.0)
    aL = T3.arm_fk(fwd=58.0 + 14.0 * w3 * live - 30.0 * weak, out=30.0 + 8.0 * w2 * live, elbow=44.0 - 14.0 * w * live, side=1); aR = T3.arm_fk(fwd=44.0 - 12.0 * w2 * live - 24.0 * weak, out=22.0 + 6.0 * w * live, elbow=74.0 + 12.0 * w3 * live - 30.0 * weak, side=-1)
    Pc["armL"] = aL; Pc["armR"] = aR; PZ.face(Pc, "scared", mouth=4 if (w2 > -0.3 and weak < 0.6) else 3, blink=0 if weak < 0.7 else 1)
    Pd = PZ.drv_bite(dv, w); wor = math.sin(TAU * 4.6 * t) * (0.5 + 0.5 * math.sin(TAU * t / 1.3))
    addv(Pd, "hips", 0.016 * w, 0.012 * w2, -0.04 * weak, 2.0 * w3); addv(Pd, "head", 2.0 * w3, 5.0 * wor, 4.0 * wor); addv(Pd, "chest", 2.0 * w3)
    PZ.face(Pd, "bite")
    if scare:
        scare(t, Pc, Pd)
    return {"crew": A(F.P(b, ATK_C[0], ATK_C[1]) + dr, facing(c) + 6.0 * math.sin(TAU * t / 3.1), Pc),
            "driver": A(F.P(b, ATK_D[0], ATK_D[1]) + dr, facing(dd) + 6.0 * math.sin(TAU * t / 3.1), Pd)}


def c_S22(cls, F, g):
    t = g / 24.0; T = 45.96; t0 = cls.RANGE[0] / 24.0
    st = bl(t, T - 0.04, T + 0.18); eye = sm(t, T - 0.05, T + 0.02) * (1 - sm(t, T + 0.22, T + 0.34))
    wh = osh(t, T + 0.02, T + 0.26, 1.3); wc = osh(t, T + 0.08, T + 0.34, 0.9); wr = sm(t, T + 0.08, T + 0.40); wa = osh(t, T + 0.14, T + 0.46, 0.8)
    P0 = PZ.kong_pocket("tired", 0.0); P0["head"] = (10.0, 0.0, 0.0); P0["hips"] = (0.0, 0.0, 0.0, 3.0, 0.0, 0.0)
    # the left hand: the phone goes from in front of the belt up into the strap pouch, then the hand comes away
    low = T3.arm_fk(fwd=18.0, out=2.0, elbow=62.0, side=1); wp = smoother(seg(t, t0 - 0.05, t0 + 0.36)); wd = smoother(seg(t, 45.76, 46.10))
    P0["armL"] = M.blend_spec(M.blend_spec(low, pouch_spec(), wp, via=POUCH_VIA), T3.arm_fk(0, 9, 12, side=1), wd)
    P0["fingL"] = T3.FING_GRIP["phone"] if t < 45.7 else T3.FING_RELAX
    P1 = PZ.kong_alarm(turn=40.0); P1["armL"] = T3.arm_fk(fwd=8.0, out=16.0, elbow=30.0, side=1); P1["armR"] = T3.arm_fk(fwd=6.0, out=15.0, elbow=26.0, side=-1)
    P = lagmix(P0, P1, dict(head=wh, neck=wh, chest=wc, spine=wc, armL=wa, armR=wa), wr)
    addv(P, "hips", 0.0, 0.0, -0.014 * st); addv(P, "head", -5.0 * st); P["shrugL"] = P.get("shrugL", 0.0) + 0.018 * st; P["shrugR"] = P.get("shrugR", 0.0) + 0.018 * st
    breathe(P, t, 0.6 + 0.8 * cl(wh), 3.0 - 1.4 * cl(wh)); M.idle(P, t, 0.3, seed=10.0)
    PZ.face(P, "alarmed+sweat" if t > T + 0.10 else "tired", blink=2 if T + 0.04 <= t < T + 0.11 else (0 if t > T else C.blink("kong", t)), gaze=(0.9 * eye, -0.3 * (1 - sm(t, T - 0.05, T + 0.02))))
    d = {"kong": A(F.PM, facing(cls.TC) - 15 + 26.0 * wr, P)}; d.update(attack_live(F, g)); d.update(extras_live(F, g, only=[5, 9], look=F.K, alarm_t=45.6)); return d


def c_S23(cls, F, g):
    cam = F.P(F.DM0(), -2.75, 3.55, 1.05); c, dd = attack_dirs(F)

    def scare(t, Pc, Pd):
        # he throws himself toward the lens, one hand out, and is dragged back; then the thing lifts its face from his neck
        # and snarls straight into the lens before it bites down again
        rch = osh(t, 46.46, 46.74, 1.3) * (1 - sm(t, 46.92, 47.10)); yank = bl(t, 46.90, 47.30)
        a = T3.arm_fk(fwd=92.0, out=6.0, elbow=10.0, side=1); Pc["armL"] = M.blend_spec(Pc["armL"], a, cl(rch)); Pc["fingL"] = (-6.0, 2.0) if rch > 0.5 else (4.0, 6.0)
        addv(Pc, "hips", 0.0, -0.06 * rch + 0.05 * yank, 0.0, 9.0 * rch - 8.0 * yank); addv(Pc, "chest", 6.0 * rch - 5.0 * yank); addv(Pc, "head", -8.0 * rch + 10.0 * yank)
        sn = osh(t, 47.16, 47.36, 1.4) * (1 - sm(t, 47.58, 47.70)); db = F.P(F.DM0(), ATK_D[0], ATK_D[1]); need = cl(wrap(facing(cam - db) - facing(dd)), -70.0, 70.0)
        h0 = Pd["head"]; n0 = Pd["neck"]
        Pd["head"] = (h0[0] * (1 - sn) - 12.0 * sn, h0[1] * (1 - sn) + 0.62 * need * sn, h0[2] * (1 - sn)); Pd["neck"] = (n0[0] - 6.0 * sn, n0[1] + 0.38 * need * sn, n0[2])
        addv(Pd, "chest", -4.0 * sn)
        if sn > 0.5: PZ.face(Pd, "snarl", gaze=(0.0, 0.0))
    return attack_live(F, g, scare=scare)


def c_S24(cls, F, g):
    t = g / 24.0; to = (crew_at_door(F) - F.PM); to.z = 0; to.normalize()
    rec = bl(t, 47.70, 48.40); ant = bl(t, 48.18, 48.46); step = sm(t, 48.34, 49.16); arm = osh(t, 48.50, 49.20, 1.0)
    hes = sm(t, 49.6, 50.3) * (1 - 0.0); hit = bl(t, 50.70, 51.10)
    P = PZ.kong_guard_step(step); P["armR"] = mix(T3.arm_fk(0, 9, 12, side=-1), T3.arm_fk(fwd=48.0, out=18.0, elbow=70.0, side=-1), arm * (1 - 0.35 * hes))
    P["armL"] = mix(T3.arm_fk(0, 9, 12, side=1), T3.arm_fk(fwd=22.0, out=20.0, elbow=48.0, side=1), 0.6 * rec + 0.5 * arm)
    addv(P, "hips", 0.0, 0.035 * rec + 0.02 * ant + 0.03 * hes, -0.018 * ant - 0.012 * hit, -4.0 * rec - 3.0 * hes - 4.0 * hit); addv(P, "chest", -3.0 * rec - 3.0 * hit)
    addv(P, "head", -3.0 * rec + 3.0 * hes, 5.0 * math.sin(TAU * (t - 49.7) / 0.9) * hes * (1 - sm(t, 51.0, 51.6)))
    P["shrugL"] = P.get("shrugL", 0.0) + 0.014 * (rec + hit); P["shrugR"] = P.get("shrugR", 0.0) + 0.014 * (rec + hit)
    breathe(P, t, 1.2, 1.6); gx, gy = dart(24.0, t, 0.2, 0.8); PZ.face(P, "alarmed", blink=0 if t < 49.3 else C.blink("kong", t), gaze=(gx, gy))
    d = {"kong": A(F.PM + to * 0.9 * step - to * 0.10 * hes, facing(to), P)}
    d.update(attack_live(F, g, weak=sm(t, 49.6, 52.6))); d.update(extras_live(F, g, look=F.K, alarm_t=45.6)); return d


RAW = dict(S01=c_S01, S02=c_S02, S03=c_S02, S04=c_S04, S05=c_S02, S06=c_S06, S07=c_S07, S08=c_S08, S09=c_S09, S10=c_S10, S12=c_S12, S13=c_S13,
           S14=c_S14, S15=c_S15, S16=c_S16, S17=c_S17, S18=c_S18, S19=c_S19, S20=c_S20, S21=c_S21, S22=c_S22, S23=c_S23, S24=c_S24)
# who gets planted feet from the Stepper (the root moves or turns): thresholds in model metres / degrees
PLANT = dict(S01=dict(kong=dict(thr=0.05, ythr=12.0, dur=0.22)), S16=dict(crew=dict(thr=0.06, ythr=15.0, dur=0.18)),
             S21=dict(crew=dict(thr=0.07, ythr=16.0, dur=0.16), driver=dict(thr=0.06, ythr=16.0, dur=0.16, free_until=SH.S21.T_L + 0.21)),
             S22=dict(kong=dict(thr=0.05, ythr=12.0, dur=0.22), crew=dict(thr=0.07, ythr=10.0, dur=0.26), driver=dict(thr=0.07, ythr=10.0, dur=0.26)),
             S23=dict(crew=dict(thr=0.07, ythr=10.0, dur=0.26), driver=dict(thr=0.07, ythr=10.0, dur=0.26)),
             S24=dict(kong=dict(thr=0.10, ythr=15.0, dur=0.26), crew=dict(thr=0.07, ythr=10.0, dur=0.26), driver=dict(thr=0.07, ythr=10.0, dur=0.26)))
SEATED = ("driver",)          # never cap the pelvis of the seated driver (S21 - S24: he stands, see finalize)


# ------------------------------------------------------------------------------------------------ cache + finalize
_CACHE = {}; _STEP = {}; MISS = {}          # MISS[(shot, actor, what)] = worst contact miss seen (stage units), read by the gates


def clear():
    _CACHE.clear(); _STEP.clear()


def _raw(cls, F, g):
    k = ("r", cls.ID, int(round(g * 2)))
    v = _CACHE.get(k)
    if v is None:
        if len(_CACHE) > 6000: _CACHE.clear()
        v = cls._raw_fn(cls, F, int(round(g * 2)) / 2.0); _CACHE[k] = v
    return v


def _stepper(cls, F, nm, spec):
    st = _STEP.get((cls.ID, nm))
    if st is None:
        g0, g1 = cls.RANGE
        st = Stepper(lambda t: _feet_world(F, nm, _raw(cls, F, t * 24.0)[nm]), (g0 - 1) / 24.0, g1 / 24.0, **spec); _STEP[(cls.ID, nm)] = st
        print("%s %s: %d planted steps" % (cls.ID, nm, st.steps()), flush=True)
    return st


def _note(cls, nm, what, v):
    k = (cls.ID, nm, what); MISS[k] = max(MISS.get(k, 0.0), v)


def finalize(cls, F, g, raw):
    t = int(round(g * 2)) / 48.0; out = {}; plant = PLANT.get(cls.ID, {})
    for nm, e in raw.items():
        e = dict(e); P = dict(e["P"]); e["P"] = P
        if nm in plant and not e.get("raw"):
            st = _stepper(cls, F, nm, plant[nm]); fL = st.foot("L", t); fR = st.foot("R", t)
            if fL is not None:
                sc = _sc(F, nm, e); loc = e["loc"]
                P["root"] = (loc[0] / sc, loc[1] / sc, (loc[2] if len(loc) > 2 else 0.0) / sc, e["rot"]); P["footL"] = fL; P["footR"] = fR; P["foot_space"] = "world"
                M.cap_hips(P, 0.3); e["raw"] = True
        elif not e.get("raw") and not (nm == "driver" and e.get("h")):
            if "root" not in P: P["root"] = (0.0, 0.0, 0.0, 0.0)
            P.setdefault("foot_space", "root"); M.cap_hips(P)
            if tuple(P["root"]) == (0.0, 0.0, 0.0, 0.0): pass
        if e.get("lockL"):
            ms = lock_left(F, e, e["lockL"])
            if ms is not None: _note(cls, nm, "left hand on the cutter", ms)
        if "hold" in e:
            c = F.props["cutter"]
            for sd in ("R", "L"): _note(cls, nm, "glove %s on the hero cutter" % sd, reach_to(F, nm, e, sd, c.grip(sd) + e["hold"]))
        if "lockH" in e:
            for sd, (pt, wgt) in e["lockH"].items():
                w0 = Vector(P["arm" + sd]["w"]); miss = reach_to(F, nm, e, sd, pt)
                if wgt >= 0.999: _note(cls, nm, "hand %s on the door edge" % sd, miss)
                else: arm = e["P"]["arm" + sd]; arm["w"] = tuple(w0.lerp(Vector(arm["w"]), wgt))
        out[nm] = e
    return out


def _cast(cls, F, g):
    k = ("c", cls.ID, int(round(g * 2)))
    v = _CACHE.get(k)
    if v is None:
        v = finalize(cls, F, g, _raw(cls, F, g)); _CACHE[k] = v
    return v


# ------------------------------------------------------------------------------------------------------- props
def p_S08(cls, F, g, t, u):
    r = cls._props0(F, g, t, u); c = F.props["cutter"]
    B2 = BITE_T + 0.62; ts = cls.RANGE[0] / 24.0
    # the jaws open WIDE while he sets them (the bite must read), snap shut on the cue, ease, bite again
    jw = 1.0 - 0.40 * smooth(C.ramp(t, ts + 0.25, BITE_T - 0.05))
    if t >= BITE_T: jw = 0.60 * (1 - C.ease_out(C.ramp(t, BITE_T, BITE_T + 0.11), 2.5)) + 0.42 * smooth(C.ramp(t, BITE_T + 0.24, BITE_T + 0.52))
    if t >= B2: jw = 0.42 * (1 - C.ease_out(C.ramp(t, B2, B2 + 0.10), 2.5))
    c.jaw(jw); c.root.matrix_world = Matrix.Translation(s08_off(F, t)) @ c.M0 @ Matrix.Scale(S3.SC, 4)
    return r


def p_S09(cls, F, g, t, u):
    r = cls._props0(F, g, t, u); c = F.props["cutter"]; c.root.matrix_world = Matrix.Translation(s09_off(F, t)) @ c.M0 @ Matrix.Scale(S3.SC, 4); return r


def p_S10(cls, F, g, t, u):
    r = cls._props0(F, g, t, u); bz = F.extra.get("buzz")
    if bz is not None: bz.hide_render = not (PHONE_T <= t < PHONE_T + 0.74 and ((t - PHONE_T) % 0.45) < 0.28)
    return r


def p_S11(cls, F, g, t, u):
    c0, d, ph = cls.rig(F, g, t, u); p = F.props["phone"]; p.show(True); p.screen("missed", 1.5)
    ph = ph + Z(0.007 * math.sin(TAU * t / 3.1)) + F.right * (0.005 * math.sin(TAU * t / 4.3 + 1.0))          # the hand breathes
    thumb = bl(t, 21.30, 21.75)                                                                              # on her name the hand tightens and tips the screen up
    q = (c0 - ph).to_track_quat("Z", "Y") @ Euler((math.radians(-6 + 1.0 * math.sin(TAU * t / 2.7) + 2.5 * thumb), math.radians(0.8 * math.sin(TAU * t / 3.6)), math.radians(-3 + 1.2 * math.sin(TAU * t / 4.9))), "XYZ").to_quaternion()
    p.put(ph, q.to_euler(), 1.3 * S3.SC)


def p_S16(cls, F, g, t, u):
    r = cls._props0(F, g, t, u); F._door_ang = 1e9; F.door(s16_door(t)); return r


def setup_S18(cls, F):
    cls._setup0(F)
    # the reveal was darker than the puppet frame and the cracks missed his face: more key on him, more of him through the
    # glass, and the crack window keeps 45 % of the cracks over the face instead of none
    F.key_gain = 1.0; F.cast_alpha = 0.80
    F.crack_window(True, center=(0.50, 0.535), r0=0.10, r1=0.30, floor=0.45, ky=F.pick(1.35, 0.8))


def late_S18(cls, F, g): F.dim(1.30)          # the per-object dimmer run above 1: his toon colours x 1.3


def install():
    for cls in SH.SHOTS:
        fn = RAW.get(cls.ID)
        if fn is None: continue
        cls._stage_cast = cls.cast; cls._raw_fn = staticmethod(fn); cls.cast = classmethod(_cast)
    for sid, fn in (("S08", p_S08), ("S09", p_S09), ("S10", p_S10), ("S11", p_S11), ("S16", p_S16)):
        cls = SH.BY_ID[sid]; cls._props0 = cls.props; cls.props = classmethod(fn)
    S18 = SH.BY_ID["S18"]; S18._setup0 = S18.setup; S18.setup = classmethod(setup_S18); S18.late = classmethod(late_S18)
    for cls in SH.SHOTS:                      # a new shot or a moved mark (S18 / S20 baked) invalidates the cached poses
        if "setup" in cls.__dict__ or True:
            s0 = cls.setup

            def setup(c, F, _s0=s0):
                clear(); return _s0(F)
            cls.setup = classmethod(setup)
        if hasattr(cls, "baked"):
            b0 = cls.baked

            def baked(c, F, ga, gb, _b0=b0):
                r = _b0(F, ga, gb)
                if r: clear()
                return r
            cls.baked = classmethod(baked)


install()
