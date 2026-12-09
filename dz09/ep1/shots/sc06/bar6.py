"""bar6.py -- Kong's crowbar poses for scene 06 (pure pose dicts, no bpy: sc06_lib and the flat proofs both use it).

d_kong6b (kong_ep1_06b: the crowbar in his hands) in a q / side drawing facing s:
    shoulder_bar(s, ...)     the bar resting on his shoulder: the near glove across the chest at chest height, the bar up
                             over the far shoulder, its hook end behind the head (the bar's layer between torso and head)
    raise_bar(s, w, ...)     from that rest (w 0) to cocked up behind his head in both hands (w 1), the far glove joining
                             on the way up.  Both arms are layered BEHIND the head (in front of the torso and the bar):
                             with this cast's head and arm lengths a hand "over the head" can only reach the forehead, so
                             gait9.raise_crowbar's end pose (hands in front of the face) hid the face in the 3D stills
                             (S158 k40, S159's eyes); cocked back behind the head the face stays clear
Hand points are draw8 arm targets (x forward, y down from the shoulder); prop angles are screen degrees (times s).
"""
import math

REST_N = (0.15, 0.30)                                       # near glove at rest (on the bar, across the chest)
REST_ANG = 125.0                                            # the bar up over the far shoulder
UP_N = (-0.55, -0.80)                                       # raised: the gloves behind the head's back edge, ear high
UP_ANG = 165.0                                              # the bar up and a little back (the strike tips it forward)
FAR_REL = (0.17, 0.08)                                      # the far glove on the bar, from the near one (raise_crowbar)
HANG_F = (0.10, 0.95)
BAR_Z = 0.5                                                 # the bar's layer: in front of the torso, behind the head
ARM_N_Z, ARM_F_Z = 0.8, 0.75                                # raise_bar's arms: in front of torso and bar, behind the head


def _sm(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def _lerp(a, b, w):
    return (a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w)


def shoulder_bar(s, hand_shape="grip", squeeze=0.0, tremble=0.0):
    hx, hy = REST_N
    return dict(arm_n=dict(hand=(hx - 0.02 * squeeze + tremble, hy - 0.03 * squeeze), elbow=None, hand_shape=hand_shape),
                prop_n=dict(type="crowbar", angle=(REST_ANG - 4.0 * squeeze) * s), arm_f="down", z={"prop_n": BAR_Z})


def raise_bar(s, w, join=None, tremble=0.0, down=0.0):
    """w 0..1 (eased by the caller): the raise; join 0..1: the far glove onto the bar (default: early in the raise);
    down 0..1: the strike starting (the bar tips forward and the hands come down a little)."""
    j = _sm(w / 0.45) if join is None else join
    hn = _lerp(REST_N, UP_N, w)
    hn = (hn[0] + 0.10 * down + tremble, hn[1] + 0.22 * down)
    on_bar = (hn[0] + FAR_REL[0], hn[1] + FAR_REL[1])
    hf = _lerp(HANG_F, on_bar, j)
    ang = (REST_ANG + (UP_ANG - REST_ANG) * w + 34.0 * down) * s
    z = {"prop_n": BAR_Z, "arm_n": ARM_N_Z}
    if hf[1] < -0.30:                                       # the far arm comes round in front of the torso once the glove
        z["arm_f"] = ARM_F_Z                                # is above the shoulder (behind the torso until then)
    return dict(arm_n=dict(hand=hn, elbow=None, hand_shape="grip"),
                arm_f=dict(hand=hf, elbow=None, hand_shape="grip" if j > 0.6 else "open"),
                prop_n=dict(type="crowbar", angle=ang), z=z, lean=-5.0 * w + 6.0 * down)
