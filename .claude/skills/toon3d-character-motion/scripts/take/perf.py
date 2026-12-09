"""film/perf.py -- the 10 s performance of the toon-3D test (one continuous take, three cameras) and its cameras.

Clip time t (s), clip frame g = round(t * 24), Blender frame f = g + 1. World = stage units (1 unit = 0.60 m); Kong's rig sits
at the origin with scale SC, so world = model metres x SC.

  A  0.0-3.8   3/4 front tracking shot: Kong walks up lane 1 beside the wreck with the cutter, slows, stops; the phone buzzes
  B  3.8-7.2   medium close-up: he looks down, takes the phone from the strap pouch, reads it, raises it, turns away from the
               car as he speaks ("พ่อมีเคสด่วนลูก รออีกแป๊บเดียว", 4.80-7.20), glances back at the car
  C  7.2-10.0  medium-wide from behind / side: lowers the phone, turns 180 with steps toward the car, walks into the flood light
"""
import os, sys, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); T3DIR = os.path.dirname(HERE)
for p in (T3DIR, HERE):
    if p not in sys.path: sys.path.insert(0, p)
import bpy
from mathutils import Vector, Matrix
import toon3d as T3, t3_motion as M, t3_geom as G, t3_face as FACE
from t3_motion import smooth, smoother, seg, bell, overshoot, clamp01
FACE.EXPR.setdefault("serious", dict(brow=(0.235, 0.39), eyes="oval", mouth="flat"))      # the take's two extra expressions
FACE.EXPR.setdefault("soft", dict(brow=(0.36, 0.30), eyes="oval", mouth="flat", brow_th=0.08))

FPS = 24; NF = 240
T3.HAIR_GAIN, T3.PACK_GAIN = 0.85, 0.80       # this take has faster head moves than the studio walk: at 1.5 / 1.25 the springs sat on their clamps
KONG_H = 2.86; SC = KONG_H / T3.H_TOTAL
CUTS = [0.0, 3.8, 7.2, 10.0]                     # shot starts (s); frames 0-90, 91-172, 173-239
P_STOP = (-4.5, 33.3)                            # where he stops (world)
T0 = 1.90                                        # plan time at clip 0 (he is already walking)
T_BUZZ = 2.86; T_LINE = 4.80
T_GRAB = 3.97                                    # the hand closes on the phone: pouch phone hides, hand phone shows
MOUTH = json.load(open(os.path.join(HERE, "audio", "mouth.json")))["levels"] if os.path.exists(os.path.join(HERE, "audio", "mouth.json")) else [0] * NF


def shot_of(t):
    return "A" if t < CUTS[1] - 1e-6 else ("B" if t < CUTS[2] - 1e-6 else "C")


# ------------------------------------------------------------------------------------------------------------- plan
class Plan(M.Steps):
    soft = 0.22

    def _hold_soft(self):
        self.t += self.soft; self._hold()

    def walk_seq(self, specs, first="L", ant=0.10, close=True, swing=0.80):
        """like Steps.walk, with a (step length, period, amplitude) per step: he can slow down into a stop."""
        self._hold(); t = self.t + ant; hd = M._rot((0.0, -1.0), self.h); foot = first; T = 0.5
        for step, T, amp in specs:
            other = "R" if foot == "L" else "L"; st = self.cur[other]; sg = 1 if foot == "L" else -1
            side = M._rot((sg * self.sx * 0.72, 0.0), self.h)
            along = (st[0] - self.c[0]) * hd[0] + (st[1] - self.c[1]) * hd[1]; d = along + step
            to = (self.c[0] + hd[0] * d + side[0], self.c[1] + hd[1] * d + side[1], self.h + sg * self.toe * 0.45)
            self._step(foot, t, t + swing * T, to, lift=0.075 * (0.55 + 0.45 * amp), roll=amp, sway=0.34, amp=amp, twist=5.5, gait=min(1.0, amp + 0.1), T=T)
            t += T; foot = other
        if close:
            sw = swing * T
            other = "R" if foot == "L" else "L"; st = self.cur[other]; sg = 1 if foot == "L" else -1
            along = (st[0] - self.c[0]) * hd[0] + (st[1] - self.c[1]) * hd[1]
            cc = (self.c[0] + hd[0] * along, self.c[1] + hd[1] * along)
            o = M._rot((sg * self.sx, 0.0), self.h); to = (cc[0] + o[0], cc[1] + o[1], self.h + sg * self.toe)
            self._step(foot, t, t + sw * 1.05, to, lift=0.055, roll=0.45, sway=0.30, amp=0.45, twist=2.0, gait=0.4, dip=0.6, T=T)
            t += T * 1.05
            o2 = M._rot((-sg * self.sx, 0.0), self.h); to2 = (cc[0] + o2[0], cc[1] + o2[1], self.h - sg * self.toe)
            self._step(other, t, t + 0.26, to2, lift=0.03, roll=0.12, sway=0.45, amp=0.2, twist=0.0, gait=0.0, dip=0.3, T=0.34, lead=0.0)
            t += 0.30; self.c = cc
        self.last_foot = foot
        self.t = t; self._hold_soft(); return self


WALK_A = [(0.32, 0.50, 0.75), (0.52, 0.50, 1.0), (0.52, 0.50, 1.0), (0.52, 0.50, 1.0), (0.52, 0.50, 1.0), (0.50, 0.52, 1.0), (0.42, 0.58, 0.85)]


def make_plan():
    # where the walk has to start so that the stop lands on P_STOP: lay the plan once from the origin and shift it
    def lay(c):
        st = Plan(center=c, heading=180.0, cutter=True)
        st.wait(0.20); st.walk_seq(WALK_A)
        return st
    st = lay((0.0, 0.0)); end = st.c
    st = lay((P_STOP[0] / SC - end[0], P_STOP[1] / SC - end[1]))
    ev = dict(walk_end=st.t - T0)
    st.wait(max(0.05, (4.28 + T0) - st.t)); ev["turn1"] = st.t - T0
    st.turn(-90.0, swing=0.30, gap=0.06, ant=0.16); ev["turn1_end"] = st.t - T0
    st.wait(max(0.05, (7.20 + T0) - st.t)); ev["turn2"] = st.t - T0
    st.soft = 0.06
    st.turn(-180.0, swing=0.27, gap=0.05, ant=0.14); ev["turn2_end"] = st.t - T0
    st.soft = 0.22
    st.walk_seq([(0.30, 0.48, 0.8), (0.50, 0.48, 1.0), (0.52, 0.48, 1.0), (0.52, 0.50, 1.0), (0.52, 0.50, 1.0)], first="R", ant=0.06, close=False)
    st.ev = ev
    return st


# ----------------------------------------------------------------------------------------------- cutter pendulum
class Pendulum:
    """the cutter arm as a damped pendulum driven by the pelvis: it lags when he starts, swings on when he stops, and swings
    out in the turns. Precomputed once over the whole take (deterministic)."""

    def __init__(self, st, t_a=-1.9, t_b=10.6, dt=1.0 / 96, hz=0.92, zeta=0.20):
        n = int((t_b - t_a) / dt) + 1; self.t_a = t_a; self.dt = dt; w = 2 * math.pi * hz
        self.fw = [0.0] * n; self.sd = [0.0] * n; th = 0.0; v = 0.0; ph = 0.0; pv = 0.0
        def pos(t):
            x, y = st.pel(t + T0); return Vector((x, y, 0.0)), st.yaw(t + T0)
        for i in range(n):
            t = t_a + i * dt; h = 0.03
            p0, y0 = pos(t - h); p1, y1 = pos(t); p2, y2 = pos(t + h)
            acc = (p2 - 2 * p1 + p0) / (h * h); yr = math.radians(y2 - y0) / (2 * h)
            fwd = Vector(M._rot((0.0, -1.0), y1) + (0.0,)); lft = Vector(M._rot((1.0, 0.0), y1) + (0.0,))
            af = max(-6.0, min(6.0, acc.dot(fwd))); al = max(-6.0, min(6.0, acc.dot(lft)))
            L = 0.34
            a = -w * w * th - 2 * zeta * w * v - af / L          # forward acceleration of the body throws the arm back
            v += a * dt; th += v * dt
            a2 = -w * w * ph - 2 * zeta * w * pv + (al / L) + 0.55 * yr * abs(yr)     # (his right arm) a turn throws it outward
            pv += a2 * dt; ph += pv * dt
            self.fw[i] = max(-0.5, min(0.5, th)); self.sd[i] = max(-0.4, min(0.4, ph))

    def __call__(self, t):
        x = (t - self.t_a) / self.dt; i = max(0, min(len(self.fw) - 2, int(x))); u = x - i
        return (math.degrees(self.fw[i] * (1 - u) + self.fw[i + 1] * u), math.degrees(self.sd[i] * (1 - u) + self.sd[i + 1] * u))


# ------------------------------------------------------------------------------------------------------- the take
BLINKS = [0.62, 2.96, 4.26, 6.20, 7.30, 8.9]      # s: on the buzz, on each change of expression, before the glance
POUCH = (-0.122, 1.150)                           # x, z of the pouch on his right strap (model metres)


def _arm_to(P, key, tgt, w, via=None):
    P[key] = M._blend_arm(dict(P[key]), tgt, w, via=via)


class Take:
    def __init__(self):
        self.st = make_plan(); self.pen = Pendulum(self.st)

    def pose(self, t):
        st = self.st; tp = t + T0
        P = st.pose(tp); g = st.gait(tp)
        # ---- the cutter arm: the weight keeps it straighter and lower, it swings late (pendulum), the shoulder drops
        s = st.arm(tp - 0.06); pf, ps = self.pen(t)
        P["armR"] = T3.arm_fk(fwd=9.0 * s + 1.5 * g + 0.55 * pf, out=11.5 + 1.0 * abs(s) + max(-4.0, min(9.0, ps)), elbow=7.0 + 5.0 * max(s, 0) + 2.5 * g + 0.10 * abs(pf), side=-1)
        P["armR"]["hand"] = (4.0, 0.0, -3.0)
        P["propR"] = (-0.45 * pf - 3.0 * s, 0.0, -0.5 * ps)
        P["fingR"] = T3.FING_GRIP["cutter"]
        P["shrugR"] = -0.013; P["shrugL"] = 0.004
        sp = P["spine"]; P["spine"] = (sp[0], sp[1], sp[2] + 1.6)            # leans a little away from the load
        ch = P["chest"]; P["chest"] = (ch[0], ch[1], ch[2] + 0.8)
        M.idle(P, t + 3.0, 0.30 + 0.70 * (1 - g))
        # ---- left arm: relaxed, a little bent, the hand turned in
        aL = dict(P["armL"]); aL["hand"] = (6.0, 0.0, 5.0); P["armL"] = aL
        # ---- eyes and head ------------------------------------------------------------------------------------
        face = dict(expr="serious", mouth=0, blink=0, gaze=(0.0, 0.0))
        hd = list(P["head"]); nk = list(P["neck"]); chs = list(P["chest"])
        # A: eyes on the wreck ahead-left while he walks up
        car = smooth(seg(t, -0.5, 0.5)) * (1 - smooth(seg(t, T_BUZZ + 0.02, T_BUZZ + 0.30)))
        hd[1] += 5.0 * car; nk[1] += 2.0 * car; face["gaze"] = (0.55 * car, 0.0)
        # the buzz: a small start (anticipation up), then he looks down at his chest
        st_up = bell(seg(t, T_BUZZ, T_BUZZ + 0.20))
        dn = smoother(seg(t, T_BUZZ + 0.10, T_BUZZ + 0.46)) * (1 - smoother(seg(t, 4.46, 4.84)))
        rd = smooth(seg(t, 4.00, 4.24)) * (1 - smooth(seg(t, 4.46, 4.80)))          # reading the screen: a little less down, toward the phone
        hd[0] += -4.0 * st_up + 21.0 * dn - 5.0 * rd; nk[0] += 9.0 * dn - 2.0 * rd; hd[1] += -9.0 * dn + 3.0 * rd; hd[2] += -3.0 * dn
        chs[0] += 3.0 * dn
        gz = smooth(seg(t, T_BUZZ + 0.04, T_BUZZ + 0.22)) * (1 - smooth(seg(t, 4.44, 4.66)))
        face["gaze"] = (face["gaze"][0] - 0.35 * gz, -0.95 * gz)
        # B opens while he still faces up the road, 55 deg off the lens: with the phone out he turns his head toward it (and the lens)
        lb = smooth(seg(t, CUTS[1], CUTS[1] + 0.40)) * (1 - smooth(seg(t, 4.50, 5.00)))
        hd[1] -= 9.0 * lb; nk[1] -= 5.0 * lb                     # (to his right: the lens is still 60 deg on his right there)
        P["head"] = tuple(hd); P["neck"] = tuple(nk); P["chest"] = tuple(chs)
        if 4.30 <= t < 7.34: face["expr"] = "soft"
        # ---- the call: he turns his face toward the lens side while he speaks (the lens is 40 deg to his left after the turn;
        # v1 kept the head on the body's heading and then turned it 96 deg for the glance, 52 deg PAST the lens)
        tw = smooth(seg(t, 4.55, 5.25)) * (1 - smooth(seg(t, CUTS[2], CUTS[2] + 0.30)))
        hd = list(P["head"]); nk = list(P["neck"]); hd[1] += TALK_YAW * 0.65 * tw; nk[1] += TALK_YAW * 0.35 * tw
        tpd = smooth(seg(t, 4.46, 4.90)) * (1 - smooth(seg(t, CUTS[2], CUTS[2] + 0.30)))          # chin a little down: the lens of B is below his eye line
        hd[0] += TALK_PITCH * 0.7 * tpd; nk[0] += TALK_PITCH * 0.3 * tpd; P["head"] = tuple(hd); P["neck"] = tuple(nk)
        P["face"] = face
        # the glance back at the car (straight behind him): the EYES go, the head follows a little (GLANCE deg in all, eyes
        # first, a blink on the turn); the face stays toward the lens and the phone ear stays in view
        M.look_over_shoulder(P, t, t0=6.14, turn=0.42, hold=0.34, back=0.48, side="L", angle=GLANCE)
        face = dict(P["face"]); gl = smooth(seg(t, 6.10, 6.26)) * (1 - smooth(seg(t, 6.86, 7.08)))
        face["gaze"] = (face["gaze"][0] + 0.95 * gl, face["gaze"][1] + 0.10 * gl); P["face"] = face
        # ---- left hand: to the pouch (end of shot A, as v1), grip, out with the phone, read, to the ear, down (shot C)
        left_hand(P, t)
        face = dict(P["face"])
        # ---- face: lip sync from the hook audio's loudness (on ones), blinks
        gi = int(round(t * FPS))
        if 0 <= gi < len(MOUTH) and MOUTH[gi]: face["mouth"] = MOUTH[gi]
        for tb in BLINKS:
            fb = int(round((t - tb) * FPS))
            if 0 <= fb < 4: face["blink"] = (1, 2, 2, 1)[fb]
        face["gaze"] = (max(-1.0, min(1.0, face["gaze"][0])), max(-1.0, min(1.0, face["gaze"][1])))
        P["face"] = face
        M.cap_hips(P)
        return P

    # ---- props: what is visible at time t
    def props(self, t):
        buzz = 0.0
        if T_BUZZ <= t < T_GRAB:                                   # two buzzes of 0.42 s with a 0.20 s gap, repeating
            ph = (t - T_BUZZ) % 0.62; buzz = 1.0 if ph < 0.42 else 0.12
        return dict(hand_phone=t >= T_GRAB, pouch_phone=t < T_GRAB, buzz=buzz)

    def pel_world(self, t, w=0.0):
        """pelvis ground point in world units; w > 0 averages over +-w seconds (camera targets: no gait sway)."""
        if w <= 0:
            x, y = self.st.pel(t + T0); return Vector((x * SC, y * SC, 0.0))
        acc = Vector((0, 0, 0)); n = 9
        for i in range(n):
            x, y = self.st.pel(t + T0 + (i / (n - 1) - 0.5) * 2 * w); acc += Vector((x * SC, y * SC, 0.0))
        return acc / n


TALK_PITCH = 11.0; TALK_YAW = 13.0            # head + neck turn toward the lens while he speaks (deg, to his left)
GLANCE = 24.0              # the glance back: total turn of hips .. head (deg); the eyes do the rest
T_RAISE = 4.42; UP = 0.46  # the phone leaves the "read" pose / time to the ear
T_DOWN = 7.20; DOWN = 0.66 # lowered at the head of shot C (v1 started 2 frames before the cut)
HAND_POUCH = (0.0, 0.0, 0.0)
RAISE_OUT, RAISE_OUT_T = 0.035, (4.50, 4.74)   # outward swing of the wrist on the last frames of the way up to the ear (m, clip s)
DOWN_OUT, DOWN_OUT_T = 0.05, 0.40   # outward swing of the wrist as the phone leaves the ear (m, over s)
C_OUT = 0.015                # the left wrist's outward offset while he carries the phone in shot C (m)
SLIDE = 0.085              # the phone sits this far back in the hand when it is gripped in the pouch and slides out to the hold as it is pulled


def _chest_rel(x, y, z):
    return tuple(Vector((x, y, z)) - Vector((T3.SH_X, 0.0, T3.SH_Z)))


def left_hand(P, t, sg=1):
    """the left arm of the whole take. Poses that hold the phone are built from the PHONE (M.hold_spec / M.ear_phone): where it
    is, which way its back and its top point; the hand's orientation is absolute, the wrist follows, the elbow goes by a pole."""
    py = T3._torso_y(POUCH[0], POUCH[1]) - 0.020
    base = dict(P["armL"]); base.setdefault("hand", (0.0, 0.0, 0.0)); flat = M.grip_of(sg, M.PHONE_FLAT); grip = M.grip_of(sg)
    fade = 1 - smooth(seg(t, 5.0, 5.3))                                      # hidden under the ear pose: the way down (shot C) is direct
    w_p = smoother(seg(t, 3.20, 3.66)) * fade
    tug = bell(seg(t, T_GRAB - 0.14, T_GRAB + 0.04))
    pouch = dict(w=_chest_rel(POUCH[0] + 0.062, py - 0.048, POUCH[1] + 0.012 - 0.012 * tug), pole=(0.30, -0.25, -0.92), hand=HAND_POUCH)      # v1 (shot A's reach)
    arm = M.blend_spec(base, pouch, w_p, via=_chest_rel(T3.SH_X + 0.03, -0.30, T3.SH_Z - 0.36))
    # grip: palm on the phone in the pouch, fingers up along it toward his right shoulder
    grab = M.hold_spec((POUCH[0] + 0.012, py - 0.030, POUCH[1] + 0.082), n=(0.10, -1.0, 0.12), a=(-0.74, 0.0, 0.67), sg=sg, prop=flat, pole=(0.36, -0.22, -0.90))
    w_g = smoother(seg(t, 3.79, 3.95)) * fade
    arm = M.blend_spec(arm, grab, w_g)
    # read: the phone in front of the chest, screen up toward his face, top pointing forward-right
    look = M.hold_spec((0.035, py - 0.225, POUCH[1] + 0.115), n=(0.06, -0.66, -0.75), a=(-0.42, -0.60, 0.68), sg=sg, prop=flat, pole=(0.46, -0.10, -0.88))
    w_l = overshoot(seg(t, T_GRAB + 0.02, T_GRAB + 0.30), 0.8) * fade
    arm = M.blend_spec(arm, look, w_l, via=_chest_rel(-0.07, py - 0.25, POUCH[1] + 0.06) if w_l < 1 else None)
    # to the ear
    w = (min(1.0, overshoot(seg(t, T_RAISE + 0.05, T_RAISE + UP), 0.8)) if t < T_RAISE + UP else 1.0) * (1 - smoother(seg(t, T_DOWN, T_DOWN + DOWN)))
    ant = bell(seg(t, T_RAISE - 0.10, T_RAISE + 0.12)); wc = clamp01(w)
    if w > 0 or ant > 0:
        hd = P["head"]; P["head"] = (hd[0] + 1.5 * wc, hd[1], hd[2])
        P["shrugL"] = P.get("shrugL", 0.0) + M.EAR_SHRUG * wc                                 # the phone shoulder drops: room for the forearm
        ear = M.ear_phone(P, sg)
        aw = Vector(arm["w"]); arm["w"] = tuple(aw + Vector((0.0, 0.02, -0.025)) * ant)
        arm = M.blend_spec(arm, ear, w, via=(sg * 0.13, -0.36, -0.10) if t < T_DOWN else (sg * 0.12, -0.30, -0.10))
        if RAISE_OUT and t < T_RAISE + UP:                     # v2: the phone's top end comes in from further OUT on the last frames of the raise (it
            aw = Vector(arm["w"])                              # passed through the side hair on g112); 0 from g114 on: the held pose is untouched
            arm["w"] = tuple(aw + Vector((sg * RAISE_OUT * bell(seg(t, RAISE_OUT_T[0], RAISE_OUT_T[1])), 0.0, 0.0)))
        ch = P["chest"]; P["chest"] = (ch[0], ch[1], ch[2] + sg * 1.0 * wc)
    if t > T_DOWN:                                             # v2 (shot C only; 0 at the cut): the phone leaves the ear OUTWARD first (it cut through the
        aw = Vector(arm["w"])                                  # sideburn lock at g175 / g177), and the hanging hand carries it a little off the thigh (g203-225)
        arm["w"] = tuple(aw + Vector((sg * DOWN_OUT * bell(seg(t, T_DOWN, T_DOWN + DOWN_OUT_T)) + sg * C_OUT * smooth(seg(t, T_DOWN + 0.25, T_DOWN + DOWN)), 0.0, 0.0)))
    P["armL"] = arm
    P["stretchL"] = 1.0 + (M.EAR_STRETCH - 1.0) * smooth(wc)
    ue = smooth(wc); P["propL"] = tuple(a + (b - a) * ue for a, b in zip(flat, grip))            # flat in the palm -> in the fingers at the ear
    sl = SLIDE * (1 - smooth(seg(t, T_GRAB, T_GRAB + 0.24))); eo = M.grip_off(sg)
    P["propoffL"] = (eo[0] * ue, eo[1] * ue, sl + (eo[2] - sl) * ue)                            # at the ear the hand holds the phone's lower end
    # fingers: open as the hand comes to the pouch, close on the phone, then lie along its back
    opn = smooth(seg(t, 3.25, 3.60)) * (1 - smooth(seg(t, 3.84, 3.97)))
    g1, g2 = T3.FING_RELAX; h1, h2 = T3.FING_GRIP["phone"]; hold = smooth(seg(t, 3.84, 3.97))
    e1, e2 = M.FING_EAR
    P["fingL"] = (g1 + (h1 - g1) * hold - 8.0 * opn + (e1 - h1) * ue, g2 + (h2 - g2) * hold - 12.0 * opn + (e2 - h2) * ue)
    return P


# ---------------------------------------------------------------------------------------------------------- cameras
# Look H, v2 (2026-12-03). Angles "az" are measured around Kong from +x (the median side) toward +y (up the road, the way he
# walks): az 90 = straight in front of him while he walks, az 0 = in front of him after the turn in B; his phone ear is on the
# +y side after the turn. What is behind him from a lens at az: 75-90 = the lit skyline, street lamps and the headlights of the
# jam behind; 55-65 = palms, a street lamp, the green car's headlights; 40-50 = the rescue truck's beacons and the wreck's tail.
# (The tail lights, the exit sign and the moon are up the road, +y: only a lens on his right after the turn sees them = shot C.)
# A: leading track that arcs from in front of him to 3/4 front as he arrives beside the wreck, with a slow push (full figure,
#    62 % -> 70 % of the frame height). v1: off (3.45, 3.35, 1.50), lens 33 = az 44, Kong small under an empty sky, and the
#    track ran into the work-lamp stand (the dark bar across g70-90).
CAM_A = dict(az=(78.0, 48.0), r=(4.6, 3.7), z=(1.35, 1.45), look_z=(1.50, 1.70), shift=(0.0, -0.35), lens=30.0)
# B: medium close-up at chest height, level (the horizon and the traffic sit at his shoulders, the hair against the sky): starts
#    22 deg off A's last angle while he still faces up the road (skyline behind him), and arcs slowly with his turn to az 50 on
#    the phone side. fixB: off (2.95, 1.70, 1.18) -> look z 2.08, lens 50 = az 30 from below: empty sky and the white car.
CAM_B = dict(az=(68.0, 50.0), arc=(CUTS[1], CUTS[1] + 2.0), r=2.75, z=1.70, look_z=2.00, shift=0.06, lens=35.0, push=0.04)
# C: the comparison still H_C's low camera up the road (moon, exit sign, taxis, tail lights), a small pan with his walk to the wreck
CAM_C = dict(loc=(-3.5, 28.8, 1.45), look=(-5.6, 34.6, 1.65), lens=28.0, follow=0.35, drift=0.20)
# look H per-shot set dressing (runB.py reads this). ONE work lamp for the three shots (v1: A had its own lamp at (-1.2, 36.2),
# 66 deg from B's: the key on Kong jumped at the cut): at 30 % (the wreck's flank burned out behind him), its warm road pool x 4
# (it was invisible at 6 kW), the moon's mirror glint on the wet road x 0.02 (the blown-out white patch under his feet in C).
LAMP_H = dict(base=(-0.9, 31.6), aim=(-4.9, 32.4, 0.6), energy=2700.0)
LIGHT_H = {"pool_lamp": 4.0, "moon_glint": 0.02}
H_JOBS = dict(
    A=dict(flood_split=True, hide=["paper_6"], lamp=LAMP_H, light=LIGHT_H, noglossy=["cutter"]),   # noglossy: the road mirrored the pale cutter alone (dark legs give no image) = a ghost claw at the bottom of the frame
    B=dict(flood_split=True, hide=["paper_6"], lamp=LAMP_H, light=LIGHT_H),
    C=dict(flood_split=True, hide=["paper_6"], lamp=LAMP_H, light=LIGHT_H, dim={"unipole_panel_0": 0.12}),
)


def _orbit(p, az, r, z, look_z, shift):
    """camera on a circle of radius r around ground point p at azimuth az (deg from +x toward +y), looking at p + look_z, the aim
    shifted `shift` to screen left (+) / right (-)."""
    a = math.radians(az); left = Vector((math.sin(a), -math.cos(a), 0.0))
    return p + Vector((r * math.cos(a), r * math.sin(a), z)), p + left * shift + Vector((0.0, 0.0, look_z))


def camera(take, t):
    """-> (loc, look, lens, focus) for clip time t (the shot is chosen by t; a frame's camera keys use one shot's function)."""
    return camera_of(take, shot_of(t), t)


def camera_of(take, shot, t):
    L = lambda ab, u: ab[0] + (ab[1] - ab[0]) * u
    if shot == "A":
        p = take.pel_world(min(t, CUTS[1]), 0.36); c = CAM_A; u = smooth(seg(t, CUTS[0], CUTS[1]))
        loc, look = _orbit(p, L(c["az"], u), L(c["r"], u), L(c["z"], u), L(c["look_z"], u), L(c["shift"], u))
        return loc, look, c["lens"], p + Vector((0, 0, 1.5))
    if shot == "B":
        c = CAM_B; p = Vector((P_STOP[0], P_STOP[1], 0.0)); u = smooth(seg(t, c["arc"][0], c["arc"][1])); v = smooth(seg(t, CUTS[1], CUTS[2]))
        loc, look = _orbit(p, L(c["az"], u), c["r"] * (1 - c["push"] * v), c["z"], c["look_z"], c["shift"])
        return loc, look, c["lens"], p + Vector((0, 0, 2.0))
    c = CAM_C; p = take.pel_world(t, 0.40); u = smooth(seg(t, CUTS[2], CUTS[3]))
    look = Vector(c["look"]) + Vector(((p.x - P_STOP[0]) * c["follow"], 0.0, 0.0))
    return Vector(c["loc"]) + Vector((0.0, c["drift"] * u, 0.0)), look, c["lens"], p + Vector((0, 0, 1.5))


# ------------------------------------------------------------------------------------------------------- dressing
def dress(k, emit_mat=None):
    """the phone pouch on his right shoulder strap with the phone's top edge showing, and the buzz glow on its screen."""
    import bpy
    F = T3.mat_flat(); px, pz = POUCH; py = T3._torso_y(px, pz) - 0.020
    Bd = G.MeshBuilder(k.name + "_pouch")
    Bd.add(G.sellipsoid((px, py, pz), (0.034, 0.017, 0.052), n=16, k=10, p=4.5, q=4.5), F, T3.C_DARK, {"chest": 1})
    Bd.add(G.sellipsoid((px, py - 0.016, pz - 0.012), (0.026, 0.004, 0.028), n=12, k=6, p=5, q=4), F, T3.C_GEAR, {"chest": 1}, ow=0.3)
    pouch = k._skin(Bd.build(k.coll))
    Bp = G.MeshBuilder(k.name + "_pouch_phone")
    Bp.add(G.sellipsoid((px, py + 0.002, pz + 0.060), (0.028, 0.0065, 0.026), n=12, k=6, p=5, q=5), F, T3.C_GREY, {"chest": 1}, ow=0.6)
    pp = k._skin(Bp.build(k.coll)); pp_hull = k.hulls[-1]
    out = dict(pouch=pouch, pouch_phone=pp, pouch_phone_hull=pp_hull, buzz=None)
    if emit_mat is not None:
        Bg = G.MeshBuilder(k.name + "_buzz")
        Bg.add(G.sellipsoid((px, py - 0.0055, pz + 0.064), (0.022, 0.0025, 0.017), n=10, k=6, p=5, q=5), emit_mat, (1, 1, 1), {"chest": 1})
        bz = Bg.build(k.coll); bz.parent = k.arm; md = bz.modifiers.new("arm", "ARMATURE"); md.object = k.arm
        out["buzz"] = bz
    return out


def apply_props(k, extra, pr, buzz_mat=None, buzz_gain=9.0):
    k.give("phone", "L", on=pr["hand_phone"])
    for nm in ("pouch_phone", "pouch_phone_hull"): extra[nm].hide_render = not pr["pouch_phone"]
    if extra.get("buzz") is not None:
        extra["buzz"].hide_render = not pr["pouch_phone"] or pr["buzz"] <= 0
        if buzz_mat is not None: buzz_mat.node_tree.nodes["Emission"].inputs["Strength"].default_value = buzz_gain * pr["buzz"]


if __name__ == "__main__":
    tk = Take(); st = tk.st
    print("events (clip s):", {k: round(v, 3) for k, v in st.ev.items()}, "plan end", round(st.t - T0, 3))
    for s in "LR":
        print(s, [(round(a[0] - T0, 2), round(a[1] - T0, 2)) for a in st.sw[s]])
    for t in (0, 1, 2, 3, 3.8, 5, 7.2, 8.6, 9.5, 9.96):
        p = tk.pel_world(t); print(t, "pel", round(p.x, 2), round(p.y, 2), "yaw", round(st.yaw(t + T0), 1))
