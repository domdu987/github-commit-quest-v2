"""t3_motion.py -- easing, footstep planner and the motion library for the toon-3D cast (pure math, no bpy).

    st = Steps(center=(0, 0), heading=0.0)      # feet in the sheet's A-stance
    st.wait(1.0); st.walk(4); st.wait(0.6); st.turn(180); st.wait(0.4); st.walk(4); st.wait(1.0)
    pose = st.pose(t)                           # lower body + gait-driven upper body, a full pose dict for Actor.solve
    idle(pose, t); phone_to_ear(pose, t, t0=...); look_over_shoulder(pose, t, t0=...); blink(pose, t)

Units: model metres and degrees, model axes (the figure faces -Y at heading 0, +X = its left, yaw + = turn left).
A foot is (x, y, z, yaw, pitch): the point under the ankle when the sole is flat, the foot's heading, and its roll:
pitch > 0 = heel up, pivoting on the ball of the foot; pitch < 0 = toes up, pivoting on the heel.
"""
import math
import toon3d as T3
from toon3d import arm_fk, lerp, rest_pose, STANCE_X, STANCE_YAW, L_LEG, HIP_X, HIP_Z, AN_Z, TOE_Y, HEEL_Y, HEAD_R, HEAD_C, SH_X, SH_Z
from mathutils import Vector, Matrix


# ------------------------------------------------------------------------------------------------------------ easing
def clamp01(x): return 0.0 if x < 0 else (1.0 if x > 1 else x)
def seg(t, t0, t1): return clamp01((t - t0) / (t1 - t0)) if t1 > t0 else (1.0 if t >= t1 else 0.0)
def smooth(x): x = clamp01(x); return x * x * (3 - 2 * x)
def smoother(x): x = clamp01(x); return x * x * x * (x * (6 * x - 15) + 10)
def ease_in(x, p=2.0): return clamp01(x) ** p
def ease_out(x, p=2.0): return 1 - (1 - clamp01(x)) ** p
def overshoot(x, k=1.4):
    """ease out with a small overshoot that settles at 1."""
    x = clamp01(x) - 1.0
    return 1 + x * x * ((k + 1) * x + k)
def bell(x): return math.sin(math.pi * clamp01(x))


class Track:
    """keyed value (float or tuple) with Catmull-Rom tangents on a non-uniform time axis and flat ends."""

    def __init__(self): self.k = []
    def key(self, t, v):
        v = tuple(v) if isinstance(v, (tuple, list)) else (float(v),)
        if self.k and abs(self.k[-1][0] - t) < 1e-6: self.k[-1] = (t, v)
        else: self.k.append((t, v)); self.k.sort(key=lambda a: a[0])
        return self
    def __call__(self, t):
        k = self.k
        if not k: return 0.0
        if t <= k[0][0]: v = k[0][1]
        elif t >= k[-1][0]: v = k[-1][1]
        else:
            i = max(j for j in range(len(k) - 1) if k[j][0] <= t)
            t0, v0 = k[i]; t1, v1 = k[i + 1]; h = t1 - t0; u = (t - t0) / h
            def tan(j):
                if j == 0 or j == len(k) - 1: return tuple(0.0 for _ in k[j][1])
                ta, va = k[j - 1]; tb, vb = k[j + 1]
                return tuple((b - a) / (tb - ta) for a, b in zip(va, vb))
            m0, m1 = tan(i), tan(i + 1)
            h00 = 2 * u ** 3 - 3 * u ** 2 + 1; h10 = u ** 3 - 2 * u ** 2 + u; h01 = -2 * u ** 3 + 3 * u ** 2; h11 = u ** 3 - u ** 2
            v = tuple(h00 * a + h10 * h * ma + h01 * b + h11 * h * mb for a, b, ma, mb in zip(v0, v1, m0, m1))
        return v[0] if len(v) == 1 else v


HEEL_OFF = 0.70          # share of the full heel rise reached while the ball of the foot is still planted (was 0.55)


def _rot(v, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return (v[0] * c - v[1] * s, v[0] * s + v[1] * c)


def softmin(a, b, k=0.008):
    m = min(a, b)
    if k < 1e-6: return m
    return m - k * math.log(math.exp(-(a - m) / k) + math.exp(-(b - m) / k))


def reach_cap(P, frac, k=0.0):
    """highest pelvis z offset at which both ankles are within `frac` of the leg length, for the pose's root, pelvis
    rotation / side shift and feet (world foot space)."""
    Rr = T3.E3(0, P["root"][3], 0); pr = Vector(P["root"][:3]); h = P["hips"]; Rh = Rr @ T3.E3(*h[3:6]); r = T3.J
    Lmax = (L_LEG[0] + L_LEG[1]) * frac; caps = []
    world = P.get("foot_space", "world") == "world"
    for s in "LR":
        f = P["foot" + s]; pf = Vector(f[:3]); Rf_yaw = T3.E3(0, f[3], 0)
        if not world: pf = pr + Rr @ pf; Rf_yaw = Rr @ Rf_yaw
        Rf = Rf_yaw @ Matrix.Rotation(math.radians(f[4]), 3, "X")
        piv = Vector((0, TOE_Y if f[4] > 0 else HEEL_Y, 0)); ankle = pf + Rf_yaw @ piv + Rf @ (Vector((0, 0, AN_Z)) - piv)
        hj0 = pr + Rr @ (Vector(r["hips"][1]) + Vector((h[0], h[1], 0.0))) + Rh @ (Vector(r["thigh." + s][1]) - Vector(r["hips"][1]))
        dx, dy = hj0.x - ankle.x, hj0.y - ankle.y; hh = dx * dx + dy * dy
        zmax = ankle.z - hj0.z if hh >= Lmax * Lmax else ankle.z + math.sqrt(Lmax * Lmax - hh) - hj0.z
        caps.append(zmax)
    # a soft minimum over the two legs: in double support the limit passes from the rear leg to the front leg, and a hard
    # minimum there makes the pelvis bounce off a corner (a 20 mm / frame change of vertical speed in one frame)
    return softmin(caps[0], caps[1], k)


def cap_hips(P, g=None):
    """lower the pelvis (smoothly) so that both legs can reach their feet. Standing (g = 0) the legs are almost straight
    (99.85 % of their length, like the sheet); walking (g = 1) they keep more slack so the knees never snap."""
    g = P.get("_gait", 0.0) if g is None else g
    frac = 0.9985 - 0.0020 * g; margin = 0.0005 + 0.0040 * g; k = 0.002 + 0.005 * g
    h = P["hips"]; z = softmin(h[2], reach_cap(P, frac, 0.012 * g) - margin, k)
    P["hips"] = (h[0], h[1], z) + tuple(h[3:])
    return P


# ------------------------------------------------------------------------------------------------------------- steps
class Steps:
    """footstep plan: planted feet never move; the pelvis, the twist, the arm swing and the bob are tracks keyed on the steps."""

    def __init__(self, center=(0.0, 0.0), heading=0.0, stance=STANCE_X, toe_out=STANCE_YAW, cutter=True):
        self.sx = stance; self.toe = toe_out; self.t = 0.0; self.c = tuple(center); self.h = heading
        self.cur = {}
        for s, sg in (("L", 1), ("R", -1)):
            o = _rot((sg * stance, 0.0), heading)
            self.cur[s] = (center[0] + o[0], center[1] + o[1], heading + sg * toe_out)
        self.sw = {"L": [], "R": []}                 # swings: (t0, t1, from, to, lift, roll)
        self.start = dict(self.cur)
        self.pel = Track().key(0.0, self._mid()); self.yaw = Track().key(0.0, heading)
        self.twist = Track().key(0.0, 0.0); self.hroll = Track().key(0.0, 0.0); self.arm = Track().key(0.0, 0.0)
        self.gait = Track().key(0.0, 0.0); self.dips = []; self.cutter = cutter
        self.stand_drop = 0.002; self.walk_drop = 0.012

    def _mid(self):
        return ((self.cur["L"][0] + self.cur["R"][0]) / 2, (self.cur["L"][1] + self.cur["R"][1]) / 2)

    def _hold(self):
        t = self.t
        self.pel.key(t, self._mid()); self.yaw.key(t, self.h); self.twist.key(t, 0.0); self.hroll.key(t, 0.0); self.arm.key(t, 0.0); self.gait.key(t, 0.0)

    def wait(self, sec):
        self._hold(); self.t += sec; self._hold(); return self

    def _step(self, foot, t0, t1, to, lift, roll, sway, amp, twist, lead=0.02, gait=1.0, dip=1.0, T=None):
        other = "R" if foot == "L" else "L"; fr = self.cur[foot]; st = self.cur[other]
        self.sw[foot].append((t0, t1, fr, to, lift, roll))
        tm = (t0 + t1) / 2; sm = ((fr[0] + to[0]) / 2, (fr[1] + to[1]) / 2)
        M = ((st[0] + sm[0]) / 2, (st[1] + sm[1]) / 2)
        hd = _rot((0.0, -1.0), self.yaw.k[-1][1][0])
        self.pel.key(tm, (M[0] + sway * (st[0] - M[0]) + hd[0] * lead * gait, M[1] + sway * (st[1] - M[1]) + hd[1] * lead * gait))
        sg = 1 if foot == "L" else -1
        self.hroll.key(tm, sg * 2.6 * amp); self.hroll.key(t1, 0.0)
        self.twist.key(t1, -sg * twist * amp); self.arm.key(t1 + 0.04, sg * amp)
        self.gait.key(tm, gait)
        self.dips.append((t1 + 0.12 * (T or (t1 - t0)), (T or (t1 - t0)) * 0.5, dip * amp))
        self.cur[foot] = to

    def walk(self, n=4, step=0.52, T=0.50, swing=0.80, close=True, ant=0.10):
        """n steps straight ahead along the current heading, then (close) the trailing foot comes up beside the leading one.
        T = time between heel strikes, swing = share of T a foot is in the air (the rest is double support)."""
        self._hold(); t = self.t + ant; hd = _rot((0.0, -1.0), self.h); foot = "L"      # ant: the weight goes onto the stance foot first
        sw = swing * T
        for i in range(n):
            other = "R" if foot == "L" else "L"; st = self.cur[other]
            # land `step` ahead of the stance foot (half a step from standing), on this foot's own side line
            sg = 1 if foot == "L" else -1
            side = _rot((sg * self.sx * 0.72, 0.0), self.h)          # walking stance is narrower than standing
            along = (st[0] - self.c[0]) * hd[0] + (st[1] - self.c[1]) * hd[1]
            d = along + (step if i > 0 else step * 0.62)
            to = (self.c[0] + hd[0] * d + side[0], self.c[1] + hd[1] * d + side[1], self.h + sg * self.toe * 0.45)
            amp = 0.75 if i == 0 else 1.0
            self._step(foot, t, t + sw, to, lift=0.075, roll=amp, sway=0.34, amp=amp, twist=5.5, gait=1.0, T=T)
            t += T; foot = other
        if close:
            other = "R" if foot == "L" else "L"; st = self.cur[other]; sg = 1 if foot == "L" else -1
            along = (st[0] - self.c[0]) * hd[0] + (st[1] - self.c[1]) * hd[1]
            cc = (self.c[0] + hd[0] * along, self.c[1] + hd[1] * along)
            o = _rot((sg * self.sx, 0.0), self.h); to = (cc[0] + o[0], cc[1] + o[1], self.h + sg * self.toe)
            # the leading foot also settles outward to the standing stance with a small shuffle after the close
            self._step(foot, t, t + sw * 1.05, to, lift=0.055, roll=0.45, sway=0.30, amp=0.45, twist=2.0, gait=0.4, dip=0.6, T=T)
            t += T * 1.05
            o2 = _rot((-sg * self.sx, 0.0), self.h); to2 = (cc[0] + o2[0], cc[1] + o2[1], self.h - sg * self.toe)
            self._step(other, t, t + 0.26, to2, lift=0.03, roll=0.12, sway=0.45, amp=0.2, twist=0.0, gait=0.0, dip=0.3, T=0.34, lead=0.0)
            t += 0.30
            self.c = cc
        self.t = t; self._hold_soft(); return self

    def _hold_soft(self):
        self.t += 0.22; self._hold()

    def turn(self, angle=180.0, swing=0.32, gap=0.06, max_step=62.0, ant=0.16, sway=0.46):
        """turn in place with steps (no sliding): the inside foot opens first, the other follows round, until both face the new
        heading. angle > 0 = to the character's left."""
        self._hold(); t = self.t + ant; sgn = 1 if angle > 0 else -1; A = abs(angle)      # ant: time to shift the weight before the first foot lifts
        f = "L" if sgn > 0 else "R"; done = {"L": 0.0, "R": 0.0}; h0 = self.h
        while min(done.values()) < A - 1e-6:
            o = "R" if f == "L" else "L"
            if done[f] < A - 1e-6:
                th = min(A, done[o] + max_step); done[f] = th
                sg = 1 if f == "L" else -1; hh = h0 + sgn * th
                p = _rot((sg * self.sx, 0.0), hh); to = (self.c[0] + p[0], self.c[1] + p[1], hh + sg * self.toe)
                self._step(f, t, t + swing, to, lift=0.05, roll=0.22, sway=sway, amp=0.30, twist=0.0, gait=0.0, dip=0.55, T=swing + gap, lead=0.0)
                t += swing + gap
                self.yaw.key(t - gap, h0 + sgn * (done["L"] + done["R"]) / 2)
            f = o
        self.h = h0 + sgn * A; self.t = t; self.yaw.key(t, self.h); self._hold_soft(); return self

    # ---------------------------------------------------------------------------------------------------- evaluation
    def foot(self, s, t):
        """(x, y, z, yaw, pitch) of foot s at time t."""
        pos = self.start[s]; pre = 0.22; post = 0.085
        sws = self.sw[s]
        for i, (t0, t1, fr, to, lift, roll) in enumerate(sws):
            p_off = 52.0 * roll; p_str = 20.0 * roll
            if t < t0:
                # planted before this swing: heel rises on the ball of the foot (a late-stance roll)
                pitch = p_off * HEEL_OFF * smooth(seg(t, t0 - pre, t0)) ** 1.6
                if i > 0:
                    pt1 = sws[i - 1][1]; ps = 20.0 * sws[i - 1][5]
                    if t < pt1 + post and pitch == 0.0: pitch = -ps * (1 - smooth(seg(t, pt1, pt1 + post)))
                return (fr[0], fr[1], 0.0, fr[2], pitch)
            if t <= t1:
                u = (t - t0) / (t1 - t0); e = smooth(u) * 0.75 + u * 0.25
                z = lift * math.sin(math.pi * u ** 0.9)          # (was ** 1.15: the foot left and met the floor so softly that the toe skimmed it for half a frame)
                a = p_off * (HEEL_OFF + (1 - HEEL_OFF) * math.sin(math.pi * min(u / 0.30, 1.0) / 2))       # keeps rolling up just after lift-off
                b = -p_str
                w = smooth(seg(u, 0.22, 0.92)); pitch = a * (1 - w) + b * w
                return (fr[0] + (to[0] - fr[0]) * e, fr[1] + (to[1] - fr[1]) * e, z, fr[2] + (to[2] - fr[2]) * smooth(u), pitch)
            pos = to
        if sws:
            t1 = sws[-1][1]; ps = 20.0 * sws[-1][5]
            if t < t1 + post: return (pos[0], pos[1], 0.0, pos[2], -ps * (1 - smooth(seg(t, t1, t1 + post))))
        return (pos[0], pos[1], 0.0, pos[2], 0.0)

    def planted(self, s, t):
        """'flat' | 'toe' | 'heel' | 'air' for the drift measurement."""
        f = self.foot(s, t)
        for (t0, t1, *_r) in self.sw[s]:
            if t0 < t < t1: return "air"
        return "flat" if abs(f[4]) < 1e-6 else ("toe" if f[4] > 0 else "heel")

    def dip(self, t):
        d = 0.0
        for tc, hw, a in self.dips:
            x = (t - tc) / hw
            if -1 < x < 1: d += a * 0.5 * (1 + math.cos(math.pi * x))
        return d

    def _lower(self, t, bob=0.010):
        """feet, root and pelvis at time t, the pelvis capped so both ankles stay in reach."""
        P = dict(foot_space="world")
        fl = self.foot("L", t); fr = self.foot("R", t); P["footL"] = fl; P["footR"] = fr
        px, py = self.pel(t); yaw = self.yaw(t); g = self.gait(t); tw = self.twist(t); hr = self.hroll(t); dp = self.dip(t)
        pitch = 4.5 * g + 1.0 * dp
        P["root"] = (px, py, 0.0, yaw)
        zdes = -(self.stand_drop + (self.walk_drop - self.stand_drop) * g) - bob * dp
        P["hips"] = (0.0, 0.0, zdes, pitch, tw, hr); P["_gait"] = g
        cap_hips(P, g)
        return P, (yaw, g, tw, hr, dp)

    def pose(self, t, bob=0.010):
        P = rest_pose(); L0, (yaw, g, tw, hr, dp) = self._lower(t, bob); P.update(L0)
        # the reach limit has a corner at every toe-off (the rear leg lets go at once). The pelvis follows the lower envelope
        # of the limit under a parabola instead (never above the limit, vertical acceleration <= 2 * ACC), so it rolls
        # through the low point of the step instead of bouncing off it.
        ACC = 1.6; z = P["hips"][2]
        for i in range(1, 8):
            d = i * 0.022
            for sg in (-1, 1):
                z = min(z, self._lower(t + sg * d, bob)[0]["hips"][2] + ACC * d * d)
        P["hips"] = P["hips"][:2] + (z,) + P["hips"][3:]
        P["spine"] = (1.5 * g, -0.75 * tw, -0.55 * hr); P["chest"] = (1.5 * g - 0.8 * dp, -0.95 * tw, -0.25 * hr)
        P["neck"] = (-2.5 * g, 0.35 * tw, -0.1 * hr); P["head"] = (-3.5 * g + 1.6 * dp, 0.35 * tw, -0.1 * hr)
        # turning: the head and chest lead the feet
        ld = max(-55.0, min(55.0, self.yaw(t + 0.26) - yaw))
        if abs(ld) > 1e-4:
            P["chest"] = (P["chest"][0], P["chest"][1] + 0.24 * ld, P["chest"][2]); P["spine"] = (P["spine"][0], P["spine"][1] + 0.10 * ld, P["spine"][2])
            P["neck"] = (P["neck"][0], P["neck"][1] + 0.28 * ld, P["neck"][2]); P["head"] = (P["head"][0], P["head"][1] + 0.32 * ld, P["head"][2])
        s = self.arm(t - 0.035)                      # > 0: right arm forward (the left leg leads)
        ampR = 0.42 if self.cutter else 1.0
        # the hand that swings forward also opens a little outward, so it never crosses in front of the belt
        P["armR"] = arm_fk(fwd=24 * s * ampR + 2 * g, out=(12.5 if self.cutter else 9) + 1.5 * abs(s) + 3.0 * max(s, 0), elbow=12 + 15 * max(s, 0) * ampR + 4 * g, side=-1)
        P["armL"] = arm_fk(fwd=-25 * s + 2 * g, out=9 + 1.5 * abs(s) + 4.0 * max(-s, 0), elbow=12 + 17 * max(-s, 0) + 5 * g, side=1)
        P["propR"] = (-6.0 * s * ampR, 0.0, 0.0)
        return P

    def _zcap(self, P, hips, fl, fr):
        """highest pelvis offset at which both ankles are within 99.6 % of the leg length."""
        Rr = T3.E3(0, P["root"][3], 0); pr = Vector(P["root"][:3]); Rh = Rr @ T3.E3(*hips[3:6]); r = T3.J
        Lmax = (L_LEG[0] + L_LEG[1]) * 0.996; cap = 1e9
        for s, f in (("L", fl), ("R", fr)):
            Rf_yaw = T3.E3(0, f[3], 0); Rf = Rf_yaw @ Matrix.Rotation(math.radians(f[4]), 3, "X")
            piv = Vector((0, TOE_Y if f[4] > 0 else HEEL_Y, 0)); ankle = Vector(f[:3]) + Rf_yaw @ piv + Rf @ (Vector((0, 0, AN_Z)) - piv)
            hj0 = pr + Rr @ Vector(r["hips"][1]) + Rh @ (Vector(r["thigh." + s][1]) - Vector(r["hips"][1]))
            dx, dy = hj0.x - ankle.x, hj0.y - ankle.y; hh = dx * dx + dy * dy
            if hh >= Lmax * Lmax: zmax = ankle.z - hj0.z
            else: zmax = ankle.z + math.sqrt(Lmax * Lmax - hh) - hj0.z
            cap = min(cap, zmax)
        return cap


# ------------------------------------------------------------------------------------------------------------- layers
def idle(P, t, amount=1.0, seed=0.0):
    """breathing and slow weight shifts, added onto a pose (feet stay planted)."""
    br = math.sin(2 * math.pi * (t + seed) / 3.6); a = amount
    h = list(P["hips"]); sway = math.sin(2 * math.pi * (t + seed * 1.7) / 7.4) * 0.6 + math.sin(2 * math.pi * (t + 1.3 + seed) / 4.3) * 0.25
    h[0] += 0.018 * sway * a; h[2] += -0.004 * abs(sway) * a + 0.0015 * br * a; h[5] += -2.2 * sway * a; h[4] += 1.2 * math.sin(2 * math.pi * t / 9.1) * a
    P["hips"] = tuple(h)
    sp = P["spine"]; P["spine"] = (sp[0] + 0.3 * br * a, sp[1], sp[2] + 1.6 * sway * a)
    ch = P["chest"]; P["chest"] = (ch[0] - 1.1 * br * a, ch[1] - 1.0 * math.sin(2 * math.pi * t / 9.1) * a, ch[2] + 0.9 * sway * a)
    P["shrugL"] = P.get("shrugL", 0.0) + 0.0035 * (br + 1) * a; P["shrugR"] = P.get("shrugR", 0.0) + 0.0035 * (br + 1) * a
    hd = P["head"]; P["head"] = (hd[0] + 0.6 * br * a + 0.8 * math.sin(2 * math.pi * t / 5.3) * a, hd[1] + 1.8 * math.sin(2 * math.pi * (t + 0.6) / 6.7) * a, hd[2] - 0.5 * sway * a)
    for k, sg in (("armL", 1), ("armR", -1)):
        ar = dict(P[k]); w = ar["w"]; ar["w"] = (w[0] + sg * 0.004 * br * a, w[1] + 0.006 * math.sin(2 * math.pi * (t + sg) / 4.9) * a, w[2] + 0.002 * br * a); P[k] = ar
    cap_hips(P)                                      # the weight shift must not pull a planted foot off its place
    return P


def blink(P, t, seed=1.0, fps=24.0):
    """a blink every 2-5 s (deterministic): half, shut, shut, half on consecutive frames."""
    tb = 0.9 + seed * 0.37; i = 0
    while tb < t + 1:
        f = int(round((t - tb) * fps))
        if 0 <= f < 4:
            fc = dict(P["face"]); fc["blink"] = (1, 2, 2, 1)[f]; P["face"] = fc; break
        i += 1; tb += 2.0 + 3.0 * (0.5 + 0.5 * math.sin(12.9898 * (i + seed) * 1.7))
    return P


def _blend_arm(a, b, w, via=None):
    """blend two arm specs; `via` (a wrist point) bends the path into an arc."""
    if w <= 0: return a
    if w >= 1 and via is None: return b
    out = lerp(a, b, w)
    if via is not None:
        A = Vector(a["w"]); Bv = Vector(b["w"]); V = Vector(via)
        out["w"] = tuple((1 - w) ** 2 * A + 2 * w * (1 - w) * V + w * w * Bv)
    return out


PHONE_FLAT = (-28.0, 0.0, 0.0)   # the phone along the palm (prop rotation, left hand), its top leaning to the thumb side so it shows beside the fingers
PHONE_GRIP = (-45.0, 0.0, 0.0)   # at the ear: the hand holds the phone's LOWER END, fingers across its back at 45 deg, thumb up along its rear edge:
#                                  the upper two thirds of the phone stay visible above the hand (the glove is bigger than the phone)
PHONE_HOLD = (0.100, 0.030)      # that grip: the palm centre sits this far below the phone's centre along it, and this far behind it across the fingers
FING_EAR = (8.0, 16.0)           # finger curl of that grip (they lie across the phone's back; nothing enters the head)


def grip_of(sg=1, g=None):
    g = PHONE_GRIP if g is None else g
    return (g[0], sg * g[1], sg * g[2])


def grip_off(sg=1, g=None, hold=None):
    """the pose's propoff for a phone grip: where the phone's centre sits in the hand (PHONE_HOLD) minus where prop rotation g puts it."""
    g = PHONE_GRIP if g is None else g; d, e = PHONE_HOLD if hold is None else hold
    Rp = T3.E3(*g); c = Vector((T3.PHONE_C[0], 0.0, 0.0)) + (Rp @ Vector((0.0, 0.0, -1.0))) * d + Vector((0.0, 0.0, -e))
    o = c - Rp @ Vector(T3.PHONE_C)
    return (sg * o.x, o.y, o.z)


def hold_spec(c_ph, n, a, sg=1, prop=None, pole=(0.3, -0.3, -0.9), space="chest", P=None, shrug=0.0, off=(0.0, 0.0, 0.0)):
    """arm spec (for Actor.solve) that holds the PHONE at a given place: c_ph = its centre, n = the direction its back faces
    (from the screen through the phone to the palm), a = the direction of its top end; all in rest coordinates of `space`
    ("chest": moves with the chest; "head": moves with the head of pose P). The hand's orientation is absolute (habs, hw = 1):
    palm on the phone's back, fingers along it toward the top, the lower half in the hand (T3.PHONE_C). `prop` = the phone's
    rotation in the hand (pitch = a turn in the palm plane)."""
    r = T3.J; n = Vector(n).normalized(); a = Vector(a); a = (a - n * a.dot(n)).normalized()
    X = n * sg; Z = -a; Y = Z.cross(X)
    Rph = Matrix((X, Y, Z)).transposed(); Rp = T3.E3(*(grip_of(sg) if prop is None else prop)); Rhand = Rph @ Rp.inverted()
    off = Vector((0.0, 0.0, T3.HAND_Z - T3.WR_Z)) + Vector(off) + Rp @ Vector((sg * T3.PHONE_C[0], T3.PHONE_C[1], T3.PHONE_C[2]))     # `off` = the pose's propoff (the phone slid in the hand)
    W = Vector(c_ph) - Rhand @ off
    if space == "head":
        Rn = T3.E3(*P["neck"]); Rh = Rn @ T3.E3(*P["head"])
        neck = Vector(r["neck"][1]) - Vector(r["chest"][1]); head = neck + Rn @ (Vector(r["head"][1]) - Vector(r["neck"][1]))
        Wc = head + Rh @ (W - Vector(r["head"][1])); Rhand = Rh @ Rhand
    else:
        Wc = W - Vector(r["chest"][1])
    shv = Vector((sg * SH_X, 0, SH_Z)) - Vector(r["chest"][1]) + Vector((0, 0, shrug))
    return dict(w=tuple(Wc - shv), pole=tuple(pole), hand=(0.0, 0.0, 0.0), habs=tuple(Rhand.to_quaternion()), hw=1.0)


def blend_spec(a, b, w, via=None):
    """_blend_arm for specs with an absolute hand orientation (habs / hw): the orientation is slerped."""
    from mathutils import Quaternion
    if w <= 0: return dict(a)
    out = dict(_blend_arm(dict(a), dict(b), w, via=via)); wc = clamp01(w)
    ha, hb = float(a.get("hw", 0.0)), float(b.get("hw", 0.0))
    if "habs" in a and "habs" in b and ha > 0 and hb > 0:
        out["habs"] = tuple(Quaternion(a["habs"]).slerp(Quaternion(b["habs"]), wc))
    elif "habs" in b and hb > 0: out["habs"] = b["habs"]
    elif "habs" in a: out["habs"] = a["habs"]
    out["hw"] = ha + (hb - ha) * wc
    out.setdefault("hand", (0.0, 0.0, 0.0))
    return out


def ear_phone(P, sg=1, az=22.0, el=-6.0, tilt=30.0, touch=0.066, gap=0.004, pole=(0.95, 0.10, -0.50), prop=None, off=None, open_=None):
    """the phone at the ear of pose P's head (the head is a 43 cm ball that sits 7 cm above the shoulders, so the pose is built
    from the phone, not from the arm). Its FRONT long edge lies against the side of the head `az` degrees in front of the pure
    side and `el` degrees above the equator, `touch` m below its top end (the top is at ear height); the top leans `tilt`
    degrees back so the lower end points at the corner of the mouth; and the phone is swung `open_` degrees off the head about
    that edge (EAR_OPEN), its back turned toward the front: seen from a lens in front of the face it shows as a slab beside
    the head instead of edge-on (the 2D puppet drew it flat to the viewer). open_ = 0: flat against the head. -> hold_spec."""
    psi = math.radians(EAR_OPEN if open_ is None else open_)
    ce, se = math.cos(math.radians(el)), math.sin(math.radians(el)); ca, sa = math.cos(math.radians(az)), math.sin(math.radians(az))
    rr = Vector((sg * ce * ca, -ce * sa, se))                                # radial direction of the contact point
    up = Vector((0, 0, 1)); up = (up - rr * up.dot(rr)).normalized(); bk = Vector((0, 1, 0)); bk = (bk - rr * bk.dot(rr)).normalized()
    a = (up * math.cos(math.radians(tilt)) + bk * math.sin(math.radians(tilt))).normalized()       # the phone's long axis: tangent to the head
    w0 = rr.cross(a); w0 = w0 if w0.y > 0 else -w0                           # across the phone, tangent, toward the back of the head
    n = rr * math.cos(psi) - w0 * math.sin(psi); wb = w0 * math.cos(psi) + rr * math.sin(psi)       # swung open about the edge along a
    hx, hy, hz = T3.PHONE_H
    c = Vector(HEAD_C) + rr * (HEAD_R + gap + 0.002) + n * hx + wb * ((hy - 0.004) * min(1.0, psi / math.radians(12.0))) - a * (hz - touch)
    pole = (sg * pole[0], pole[1], pole[2])
    return hold_spec(c, n, a, sg, prop=prop, pole=pole, off=(grip_off(sg) if off is None else off), space="head", P=P, shrug=P.get("shrug" + ("L" if sg > 0 else "R"), 0.0))


EAR_OPEN = 30.0          # deg the phone is swung off the head about its front edge (see ear_phone)
EAR_SHRUG = -0.020       # the phone-side shoulder DROPS 2 cm (a 2D cheat: the wrist is only ~12 cm from the shoulder joint under this head)
EAR_STRETCH = 1.00        # forearm stretch with the phone at the ear: the elbow can hang below the shoulder (see ear_phone)


def ear_target(P, side=1, actor_rest=None):
    """wrist position (chest space, relative to the shoulder) that puts the hand at the ear for the pose's head angles."""
    r = T3.J; Rn = T3.E3(*P["neck"]); Rh = Rn @ T3.E3(*P["head"])
    neck = Vector(r["neck"][1]) - Vector(r["chest"][1]); head = neck + Rn @ (Vector(r["head"][1]) - Vector(r["neck"][1]))
    ear = head + Rh @ (Vector(HEAD_C) + Vector((side * (HEAD_R + 0.078), -0.030, -0.085)) - Vector(r["head"][1]))
    sh = Vector((side * SH_X, 0, SH_Z)) - Vector(r["chest"][1]) + Vector((0, 0, P.get("shrug" + ("L" if side > 0 else "R"), 0.0)))
    return ear - sh


def PHONE_POLE(sg):
    """elbow direction with the phone at the ear. The wrist ends close to the shoulder (big head, short arms), so the elbow has
    to go somewhere: forward and slightly down reads as a phone call from the side and from 3/4; out to the side (the first
    version) turned the stiff sleeve end-on to a side camera."""
    return (sg * 0.06, -0.86, -0.50)


def phone_to_ear(P, t, t0=0.0, up=0.75, hold=None, down=0.7, side="L"):
    """raise the phone hand to the ear from t0 (anticipation dip, arc, small overshoot, settle); lower it after `hold` seconds.
    The pose is ear_phone's: phone against the side of the head, hand round its lower half, forearm up from a low elbow (the
    forearm is stretched by EAR_STRETCH while it is up)."""
    sg = 1 if side == "L" else -1; key = "arm" + side
    w = min(1.0, overshoot(seg(t, t0 + 0.08, t0 + up), 0.9)) if t < t0 + up else 1.0        # no overshoot INTO the head
    ant = bell(seg(t, t0, t0 + 0.22)) * (1 - seg(t, t0 + 0.08, t0 + 0.3))
    if hold is not None:
        w *= 1 - smoother(seg(t, t0 + up + hold, t0 + up + hold + down))
    if w <= 0 and ant <= 0: return P
    wc = clamp01(w)
    hd = P["head"]; P["head"] = (hd[0] + 1.5 * wc, hd[1] + sg * 4.0 * wc, hd[2])
    P["shrug" + side] = P.get("shrug" + side, 0.0) + EAR_SHRUG * wc
    tgt = ear_phone(P, sg)
    a = dict(P[key]); a.setdefault("hand", (0.0, 0.0, 0.0))
    aw = Vector(a["w"]); a["w"] = tuple(aw + Vector((0, 0.035, -0.006)) * ant)
    P[key] = blend_spec(a, tgt, w, via=(sg * 0.10, -0.36, -0.20))
    P["stretch" + side] = 1.0 + (EAR_STRETCH - 1.0) * smooth(wc); P["prop" + side] = grip_of(sg); P["propoff" + side] = grip_off(sg); P["fing" + side] = FING_EAR
    ch = P["chest"]; P["chest"] = (ch[0], ch[1], ch[2] + sg * 1.2 * wc)
    return P


def look_over_shoulder(P, t, t0=0.0, turn=0.55, hold=1.0, back=0.6, side="L", angle=118.0):
    """look back over one shoulder: eyes, then head, then chest and hips follow; returns after `hold`."""
    sg = 1 if side == "L" else -1
    def w(lag, k=1.3):
        a = overshoot(seg(t, t0 + lag, t0 + lag + turn), k * 0.6)
        return a * (1 - smoother(seg(t, t0 + turn + hold + lag * 0.5, t0 + turn + hold + back + lag * 0.5)))
    wh, wc, wp = w(0.0), w(0.07), w(0.13)
    if abs(wh) < 1e-5 and abs(wp) < 1e-5: return P
    parts = dict(hips=0.07, spine=0.11, chest=0.17, neck=0.25, head=0.40)
    h = list(P["hips"]); h[4] += sg * angle * parts["hips"] * wp; h[5] += sg * 1.5 * wp; P["hips"] = tuple(h)
    for k, ww in (("spine", wp), ("chest", wc), ("neck", wh), ("head", wh)):
        v = P[k]; P[k] = (v[0] + (2.0 if k == "head" else 0.0) * ww, v[1] + sg * angle * parts[k] * ww, v[2] + (sg * 4.0 * ww if k == "head" else 0.0))
    fc = dict(P["face"]); g = fc.get("gaze", (0.0, 0.0)); lead = smooth(seg(t, t0 - 0.08, t0 + 0.12)) * (1 - smooth(seg(t, t0 + turn * 0.7, t0 + turn + 0.1)))
    fc["gaze"] = (g[0] + sg * 0.9 * lead, g[1]); P["face"] = fc
    # the far arm swings a little with the twist
    for key, s2 in (("armL", 1), ("armR", -1)):
        a = dict(P[key]); wv = Vector(a["w"]); a["w"] = tuple(wv + Vector((0.0, -s2 * sg * 0.035 * wc, 0.0))); P[key] = a
    cap_hips(P)
    return P


def talk(P, level):
    """lip-sync opening 0..4 (0 keeps the expression's mouth)."""
    fc = dict(P["face"]); fc["mouth"] = int(level); P["face"] = fc; return P
