"""bar6b.py -- S158 / S159's own copy of bar6.raise_bar (v2 of those two shots; bar6.py itself is unchanged: it is in
every scene-06 shot's DEPS and S154 / S155 / S158's rest pose shares it).  Pure pose dicts, no bpy.

v2 (review): at the top of bar6's raise the climax did not read as a raised crowbar: the gloves ended behind the head
(UP_N (-0.55, -0.80)), so they were hidden and only 5-7 % of the frame height of steel showed above the hair.  The review
asked for the gloves above and just behind the head with both arms in FRONT of it past the middle of the raise.  Still
tests (wk6/sc06v2: four end poses with the arms in front) put a sleeve or a glove across his mouth or nose in every
one: this cast's arms are too short to clear the big head.  So the arms stay BEHIND the head through the raise (bar6's
layers; FRONT_W None) and the gloves end further back and lower (UP_N), OUTSIDE the head's outline: both gloves show at
the back of his head, the steel runs from them up past the hair to the hook against the slab, and the face stays clear.
The strike (down) tips the bar DOWN_ANG forward and brings the gloves DOWN_D (x, y) toward the front; past DOWN_FRONT
of it (S159) the arms come over in front of the head as the bar comes down."""
import os, sys, importlib.util

B6 = sys.modules.get("sc06_bar6")                           # sc06_lib's copy of bar6, else load it
if B6 is None:
    _sp = importlib.util.spec_from_file_location("sc06_bar6", os.path.join(os.path.dirname(os.path.abspath(__file__)), "bar6.py"))
    B6 = importlib.util.module_from_spec(_sp); sys.modules["sc06_bar6"] = B6; _sp.loader.exec_module(B6)

UP_N = (-0.80, -0.55)                                       # bar6: (-0.55, -0.80); the review's (-0.35, -0.60) covered the mouth
UP_ANG = 145.0                                              # bar6: 165
FRONT_W = None                                              # past this much of the raise the arms are in front of the head (None: never)
DOWN_FRONT = None                                           # past this much of the strike the arms are in front (None: never)
ARM_N_FRONT, ARM_F_FRONT = 2.5, 2.45
DOWN_D = (0.10, 0.22)                                       # bar6's
DOWN_ANG = 34.0                                             # bar6's


def raise_bar(s, w, join=None, tremble=0.0, down=0.0, up_n=None, up_ang=None, front_w=None, down_d=None, down_ang=None,
              down_front=None):
    """bar6.raise_bar with this module's end pose and layer switch (the keyword overrides are for tests)."""
    up_n = UP_N if up_n is None else up_n
    up_ang = UP_ANG if up_ang is None else up_ang
    front_w = FRONT_W if front_w is None else front_w
    down_front = DOWN_FRONT if down_front is None else down_front
    ddx, ddy = DOWN_D if down_d is None else down_d
    dang = DOWN_ANG if down_ang is None else down_ang
    j = B6._sm(w / 0.45) if join is None else join
    hn = B6._lerp(B6.REST_N, up_n, w)
    hn = (hn[0] + ddx * down + tremble, hn[1] + ddy * down)
    on_bar = (hn[0] + B6.FAR_REL[0], hn[1] + B6.FAR_REL[1])
    hf = B6._lerp(B6.HANG_F, on_bar, j)
    ang = (B6.REST_ANG + (up_ang - B6.REST_ANG) * w + dang * down) * s
    z = {"prop_n": B6.BAR_Z, "arm_n": B6.ARM_N_Z}
    if hf[1] < -0.30:
        z["arm_f"] = B6.ARM_F_Z
    if (front_w is not None and w > front_w) or (down_front is not None and down > down_front):   # in front (the bar behind)
        z["arm_n"] = ARM_N_FRONT; z["arm_f"] = ARM_F_FRONT
    return dict(arm_n=dict(hand=hn, elbow=None, hand_shape="grip"),
                arm_f=dict(hand=hf, elbow=None, hand_shape="grip" if j > 0.6 else "open"),
                prop_n=dict(type="crowbar", angle=ang), z=z, lean=-5.0 * w + 6.0 * down)
