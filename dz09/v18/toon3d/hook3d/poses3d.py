"""hook3d/poses3d.py -- key poses of the hook's cast for the toon-3D rig (pose dicts of toon3d.Actor.solve, model metres).

Every function returns a NEW pose dict without `root` (the stage fills it from the shot's loc / rot). They are staging keys:
the shots blend them with `mix(a, b, w)`; the animation step replaces the blends by timed performances.
Axes of a pose: the figure faces -Y, its left is +X; arm `w` = wrist relative to the shoulder in chest space.
"""
import math
import toon3d as T3, t3_motion as M
import cast3d as C3

mix = T3.lerp
smooth = M.smooth


def seg(x, a, b):
    return M.seg(x, a, b)


def face(P, expr=None, mouth=None, blink=None, gaze=None):
    fc = dict(P.get("face", {}))
    if expr is not None: fc["expr"] = expr
    if mouth is not None: fc["mouth"] = int(mouth)
    if blink is not None: fc["blink"] = int(blink)
    if gaze is not None: fc["gaze"] = tuple(gaze)
    P["face"] = fc; return P


def blink_of(name, t):
    """0 open, 1 half, 2 shut: the puppet film's blink clock (common.blink)."""
    import common as C
    return C.blink(name, t)


def wide(P, st=0.20, fwd=0.05, yaw=18.0):
    P["footL"] = (st, -fwd, 0.0, yaw, 0.0); P["footR"] = (-st, fwd, 0.0, -yaw, 0.0); P["foot_space"] = "root"
    return P


# ------------------------------------------------------------------------------------------------------------- Kong
def kong_stand(expr="serious"):
    P = T3.rest_pose(); face(P, expr); P["fingR"] = T3.FING_GRIP["cutter"]
    return P


def kong_cutter(lean=10.0, raise_=1.0, expr="serious", head=(6.0, 0.0, 0.0), gaze=(0.0, 0.0)):
    """braced at the door, the cutter in BOTH hands levelled at the seam: right hand in the D-handle, left hand on the
    tool's body ahead of it. raise_ 0 = the tool hangs low in front of him, 1 = up at the seam."""
    P = T3.rest_pose(); face(P, expr, gaze=gaze); wide(P, 0.21, 0.07)
    P["hips"] = (0.0, 0.02, -0.065, lean * 0.55, 0.0, 0.0); P["spine"] = (lean * 0.25, 0.0, 0.0); P["chest"] = (lean * 0.20, 0.0, 0.0)
    P["neck"] = (-lean * 0.3, 0.0, 0.0); P["head"] = tuple(head)
    # the right hand's orientation is absolute (chest space): the rest hand (tool hanging straight down) turned about X, so the
    # tool points ahead and a little down whatever the forearm does; its battery gauge then faces up toward his eyes
    from mathutils import Quaternion
    q = lambda deg: tuple(Quaternion((1.0, 0.0, 0.0), math.radians(deg)))
    lo_r = dict(w=(0.13, -0.14, -0.40), pole=(-0.5, 0.6, -0.4), hand=(0.0, 0.0, 0.0), habs=q(-38.0), hw=1.0)
    hi_r = dict(w=(0.17, -0.25, -0.27), pole=(-0.6, 0.5, -0.6), hand=(0.0, 0.0, 0.0), habs=q(-78.0), hw=1.0)
    lo_l = dict(w=(-0.17, -0.26, -0.36), pole=(0.6, 0.4, -0.5), hand=(0.0, 0.0, 0.0)); hi_l = dict(w=(-0.20, -0.37, -0.22), pole=(0.7, 0.3, -0.6), hand=(0.0, 0.0, 0.0))
    P["armR"] = mix(lo_r, hi_r, raise_); P["armL"] = mix(lo_l, hi_l, raise_)
    P["fingR"] = T3.FING_GRIP["cutter"]; P["fingL"] = (62.0, 70.0); P["shrugR"] = -0.010; P["shrugL"] = 0.006
    return P


def kong_idle_cutter(expr="neutral", down=0.0):
    """S10: standing, the cutter hanging from his right hand; `down` 0..1 = head and eyes drop to the pocket."""
    P = T3.rest_pose(); face(P, expr, gaze=(0.0, -0.8 * down)); wide(P, 0.17, 0.0, 15.0)
    P["armR"] = T3.arm_fk(fwd=4.0, out=11.0, elbow=8.0, side=-1); P["fingR"] = T3.FING_GRIP["cutter"]; P["shrugR"] = -0.012
    P["neck"] = (10.0 * down, 0.0, 0.0); P["head"] = (4.0 + 20.0 * down, 0.0, 0.0); P["chest"] = (2.0 + 3.0 * down, 0.0, 0.0)
    return P


def kong_phone_front(P, w=1.0):
    """S10: the left hand holds the phone in front of the chest, screen up toward his face."""
    a = T3.arm_fk(fwd=8.0, out=-4.0, elbow=84.0, side=1); a["hand"] = (0.0, 0.0, 0.0)
    P["armL"] = mix(P["armL"], a, w); P["propL"] = M.PHONE_FLAT; P["fingL"] = T3.FING_GRIP["phone"]
    return P


def kong_phone_chest(P, w=1.0, yaw=0.0, tilt=42.0):
    """S10 (v2): the left hand holds the phone up in front of the chest. The hand's orientation is absolute (chest space): the
    phone's top up and tipped `tilt` deg back toward him, its screen toward the lens side (yaw deg about the vertical: + = to
    his left), as the puppet drew it (a cheat: the screen is for the audience)."""
    from mathutils import Vector, Matrix
    a = math.radians(tilt); t_ = Vector((0.0, math.sin(a), math.cos(a))); n_ = Vector((0.0, -math.cos(a), math.sin(a)))
    R = Matrix((-n_, t_.cross(n_), -t_)).transposed()            # rest hand: the phone's top = -Z, its screen normal = -X (left hand)
    R = Matrix.Rotation(math.radians(yaw), 3, "Z") @ R
    arm = dict(w=(-0.115, -0.265, -0.215), pole=(0.75, 0.35, -0.55), hand=(0.0, 0.0, 0.0), habs=tuple(R.to_quaternion()), hw=1.0)
    lo = dict(P["armL"]); lo.setdefault("habs", (1.0, 0.0, 0.0, 0.0)); lo.setdefault("hw", 0.0)
    P["armL"] = mix(lo, arm, w) if w < 1.0 else arm
    P["fingL"] = T3.FING_GRIP["phone"]
    return P


def kong_call(expr="guilty", head=(3.0, 0.0, 0.0), gaze=(0.0, 0.0), sag=0.0, side="R", mouth=0):
    """S12-S15: on the phone, phone at the ear of `side` (the motion library's ear pose), the other arm down.
    sag 0..1: head, shoulders and knees drop (S14)."""
    P = T3.rest_pose(); face(P, expr, mouth=mouth, gaze=gaze)
    P["armR"] = T3.arm_fk(0, 9, 12, side=-1); P["armL"] = T3.arm_fk(0, 9, 12, side=1)
    P["hips"] = (0.0, 0.0, -0.05 * sag, 2.0 + 5.0 * sag, 0.0, 0.0); P["spine"] = (4.0 * sag, 0.0, 0.0); P["chest"] = (5.0 * sag, 0.0, 0.0)
    P["neck"] = (8.0 * sag, 0.0, 0.0); P["head"] = (head[0] + 12.0 * sag, head[1], head[2])
    P["shrugL"] = -0.012 * sag; P["shrugR"] = -0.012 * sag
    M.phone_to_ear(P, 10.0, t0=0.0, hold=None, side=side)
    return P


def open_hand(P, side="L", w=1.0):
    """S13: the free hand comes up open, palm out, a small calming gesture."""
    sg = 1 if side == "L" else -1
    a = T3.arm_fk(fwd=38.0, out=14.0, elbow=92.0, side=sg)
    P["arm" + side] = mix(P["arm" + side], a, w); P["fing" + side] = (4.0, 6.0)
    return P


def kong_pocket(expr="tired", w=1.0):
    """S22: he puts the phone away at his hip (left hand at the trouser pocket), head a little down."""
    P = T3.rest_pose(); face(P, expr)
    a = T3.arm_fk(fwd=-8.0, out=10.0, elbow=58.0, side=1)
    P["armL"] = mix(P["armL"], a, w); P["armR"] = T3.arm_fk(0, 9, 12, side=-1)
    P["head"] = (10.0, 0.0, 0.0); P["hips"] = (0.0, 0.0, 0.0, 3.0, 0.0, 0.0)
    return P


def kong_alarm(turn=60.0):
    """S01 / S22 / S24: he hears it: head (and a share of the chest) turned by `turn` degrees (+ = to his left), alarmed."""
    P = T3.rest_pose(); face(P, "alarmed")
    P["chest"] = (0.0, turn * 0.18, 0.0); P["neck"] = (0.0, turn * 0.30, 0.0); P["head"] = (-3.0, turn * 0.52, 0.0)
    return P


def kong_guard_step(step=1.0):
    """S24: a step toward the struggle, the right arm coming up."""
    P = kong_alarm(0.0)
    P["footL"] = (0.145, -0.26 * step, 0.0, 12.0, 0.0); P["footR"] = (-0.145, 0.10 * step, 0.0, -12.0, 14.0 * step); P["foot_space"] = "root"
    P["hips"] = (0.0, -0.08 * step, -0.03 * step, 6.0 * step, 0.0, 0.0)
    P["armR"] = mix(P["armR"], T3.arm_fk(fwd=48.0, out=18.0, elbow=70.0, side=-1), step)
    return P


# ----------------------------------------------------------------------------------------------- the young worker
def crew_ready(a, sway=0.0):
    """standing by, feet apart, the right hand ready at the waist, watching the door (S06, S07)."""
    P = C3.neutral_pose(a, "neutral"); wide(P, a.spec["stance"] * 1.6, 0.0, 16.0)
    P["hips"] = (0.0, 0.0, -0.015, 3.0 + 1.5 * sway, 0.0, 0.0); P["head"] = (3.0, 0.0, 0.0)
    P["armR"] = T3.arm_fk(fwd=22.0, out=10.0, elbow=64.0, side=-1); P["fingR"] = (50.0, 60.0)
    return P


def crew_pry(a, heave=0.0):
    """working the door edge with both hands, leaning into it (S02-S05, S10-S16)."""
    P = C3.neutral_pose(a, "neutral"); wide(P, a.spec["stance"] * 1.7, 0.10, 16.0)
    P["hips"] = (0.0, 0.03, -0.05, 9.0 + 2.5 * heave, 0.0, 0.0); P["spine"] = (4.0, 0.0, 0.0); P["chest"] = (3.0, 0.0, 0.0); P["neck"] = (-6.0, 0.0, 0.0)
    P["armR"] = T3.arm_fk(fwd=58.0 + 3 * heave, out=6.0, elbow=34.0, side=-1); P["armL"] = T3.arm_fk(fwd=46.0 + 3 * heave, out=6.0, elbow=44.0, side=1)
    P["fingR"] = (66.0, 76.0); P["fingL"] = (66.0, 76.0)
    return P


def crew_stepback(a, b=1.0):
    """S16 after the door gives: a step back, one arm out to the door, upright."""
    P = C3.neutral_pose(a, "neutral"); st = a.spec["stance"]
    P["footL"] = (st * 1.4, -0.16 * b, 0.0, 14.0, 0.0); P["footR"] = (-st * 1.4, 0.14 * b, 0.0, -14.0, 0.0); P["foot_space"] = "root"
    P["hips"] = (0.0, 0.03 * b, -0.02, 9.0 - 12.0 * b, 0.0, 0.0)
    P["armR"] = mix(T3.arm_fk(58, 6, 34, side=-1), T3.arm_fk(fwd=52.0, out=12.0, elbow=22.0, side=-1), b); P["fingR"] = (10.0, 14.0)
    P["armL"] = mix(T3.arm_fk(46, 6, 44, side=1), T3.arm_fk(-1, 8, 12, side=1), b)
    return P


def crew_call(a, wave=0.0, mouth=3):
    """S17: he shouts and waves: right arm up, left arm pointing down at the door (cast3d.pose_call + a wave phase -1..1)."""
    P = C3.pose_call(a); face(P, "call", mouth=mouth); wide(P, a.spec["stance"] * 1.6, 0.0, 16.0)
    P["armR"] = T3.arm_fk(fwd=22.0, out=128.0 + 14.0 * wave, elbow=24.0 - 10.0 * wave, side=-1)
    return P


def crew_lean_in(a, k=1.0):
    """S19 / S21 start: at the open door, leaning in slowly, both hands coming forward."""
    P = C3.neutral_pose(a, "neutral"); st = a.spec["stance"]
    P["footL"] = (st, -0.10, 0.0, 10.0, 0.0); P["footR"] = (-st, 0.12, 0.0, -10.0, 0.0); P["foot_space"] = "root"
    P["hips"] = (0.0, -0.03 * k, -0.035 * k, 3.0 + 13.0 * k, 0.0, 0.0); P["spine"] = (6.0 * k, 0.0, 0.0); P["chest"] = (5.0 * k, 0.0, 0.0)
    P["neck"] = (-8.0 * k, 0.0, 0.0); P["head"] = (2.0 * k, 0.0, 0.0)
    P["armR"] = mix(T3.arm_fk(-1, 8, 12, side=-1), T3.arm_fk(fwd=44.0, out=12.0, elbow=48.0, side=-1), k)
    P["armL"] = mix(T3.arm_fk(-1, 8, 12, side=1), T3.arm_fk(fwd=34.0, out=10.0, elbow=58.0, side=1), k)
    P["fingR"] = (8.0, 10.0); P["fingL"] = (8.0, 10.0)
    return P


def crew_bitten(a, w=0.0, w2=0.0, turn=30.0):
    """S21-S24: grabbed from the front: leaning back, guard arms, head thrown back and turned, scream (stagger phases w, w2)."""
    P = C3.pose_scared(a); st = a.spec["stance"]; face(P, "scared", mouth=4)
    P["hips"] = (0.0, 0.05, -0.03, -10.0 + 2.5 * w, 0.0, 0.0); P["chest"] = (-8.0, 0.0, 0.0); P["head"] = (-12.0 + 3.0 * w2, turn, 6.0)
    P["footL"] = (st, -0.10, 0.0, 12.0, 0.0); P["footR"] = (-st, 0.16, 0.0, -12.0, 0.0); P["foot_space"] = "root"
    P["armL"] = T3.arm_fk(fwd=40.0, out=24.0, elbow=84.0, side=1); P["armR"] = T3.arm_fk(fwd=46.0, out=20.0, elbow=70.0, side=-1)
    P["fingL"] = (4.0, 6.0); P["fingR"] = (4.0, 6.0)
    return P


# ------------------------------------------------------------------------------------------------------ the driver
def drv_seated(a, lift=0.0, wheel=0.0):
    """in the driver's seat (cast/cast_shots.seated): pelvis down and back, feet forward on the floor, hands in the lap.
    lift 0 = slumped and slack (S18), 1 = the head has come up and the eyes are open (S20); wheel 1 = left hand on the wheel."""
    P = C3.neutral_pose(a, "slack" if lift < 0.5 else "lift"); st = a.spec["stance"]
    P["hips"] = (0.0, 0.0, -0.36, -10.0, 0.0, 0.0)
    P["spine"] = (10.0 - 4 * lift, 0.0, 0.0); P["chest"] = (10.0 - 6 * lift, 0.0, -3.0 * (1 - lift))
    P["neck"] = (12.0 - 14 * lift, 0.0, 4.0 * (1 - lift)); P["head"] = (12.0 - 18 * lift, 0.0, 9.0 * (1 - lift))
    P["footL"] = (st, -0.46, 0.0, 6.0, 0.0); P["footR"] = (-st, -0.44, 0.0, -6.0, 0.0); P["foot_space"] = "root"
    P["armL"] = mix(T3.arm_fk(34, 4, 62, side=1), T3.arm_fk(62, 8, 40, side=1), wheel)
    P["armR"] = T3.arm_fk(32, 4, 64, side=-1); P["fingL"] = (30.0, 40.0); P["fingR"] = (30.0, 40.0)
    P["shrugL"] = -0.012 * (1 - lift); P["shrugR"] = -0.012 * (1 - lift)
    return P


def drv_lunge(a, expr="snarl"):
    P = C3.pose_lunge(a, expr); return P


def drv_bite(a, w=0.0):
    """on the victim: the lunge with the head turned in to the neck, arms round him (cast/cast_shots.bite_driver)."""
    P = C3.pose_lunge(a, "bite")
    P["hips"] = (0.0, -0.10, -0.075, 15.0 + 2.0 * w, 0.0, 0.0)
    P["head"] = (-6.0, -22.0, -10.0); P["armR"] = T3.arm_fk(fwd=70.0, out=14.0, elbow=62.0, side=-1); P["armL"] = T3.arm_fk(fwd=86.0, out=16.0, elbow=50.0, side=1)
    return P


# ---------------------------------------------------------------------------------------------------------- extras
def extra_idle(a, i, t):
    """background people: stand and look about (two alternating head / gaze keys, own rhythm), blink."""
    import common as C
    per = 1.3 + 1.4 * C.hash01(i, 7); x = (t + 3.1 * i) / per; k = int(x) % 2; u = smooth(min(1.0, (x - int(x)) * 4.0))
    yaw = lambda kk: (-14.0 if kk else 14.0) * (1 if i % 2 else -1)
    y = yaw(1 - k) + (yaw(k) - yaw(1 - k)) * u
    P = C3.neutral_pose(a, "worried" if i % 3 == 0 else "neutral")
    P["neck"] = (0.0, y * 0.4, 0.0); P["head"] = (0.0, y * 0.6, 0.0)
    face(P, blink=C.blink(a.name, t), gaze=(0.4 if y > 0 else -0.3, 0.0))
    M.idle(P, t, 0.8, seed=float(i))
    return P


def kong_gauge(expr="determined"):
    """S09: he lifts the tool by its D-handle in front of his chest to read the battery gauge: the hand keeps its rest
    orientation (tool hanging straight down, gauge toward the lens he faces), the forearm comes up."""
    P = T3.rest_pose(); face(P, expr)
    P["armR"] = dict(w=(0.15, -0.27, -0.01), pole=(-0.8, 0.3, -0.5), hand=(0.0, 0.0, 0.0), habs=(1.0, 0.0, 0.0, 0.0), hw=1.0)
    P["fingR"] = T3.FING_GRIP["cutter"]; P["neck"] = (6.0, 0.0, 0.0); P["head"] = (12.0, 0.0, 0.0); face(P, gaze=(0.0, -0.6))
    return P
