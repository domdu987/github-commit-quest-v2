"""views9.py -- LOOK TEST v2: a complete turnaround for every puppet spec (pure Python, no bpy).  OFF until install().

    import views9; views9.install()          # patches draw8 / draw9 in this process;  views9.uninstall() restores
    fig = draw9.build(spec, dict(view="qb", s=1))

Views after install():  front | q (3/4) | side | qb (3/4 back, NEW) | back, each with s = +1 (faces screen-right) / -1.
    views9.TURN         the eight drawings of a full turn, in order
    views9.view_for(rel_deg)   camera-relative yaw -> view (front < 20, q < 52, side < 128, qb < 160, back beyond)

What it changes (only while installed):
  * qb: the q skeleton (the camera-side arm on top at the leading side is exactly what a 3/4 back view shows) with the
    back of the head (no face, the back hair moved toward the trailing side), the back of the torso (the outfit's own back
    drawing, panel / seam moved toward the trailing side), the pack in front of the torso, no knee pads.
  * sides are ANATOMICAL in every view (draw9.label_of): a figure facing screen-right shows its RIGHT side.
    draw8 drew the flag patch (right sleeve) and the driver's sleeve rip (left sleeve) by limb LABEL, which is mirrored
    in q / side / back; they now follow the anatomical arm: flag visible facing screen-right, on screen-left in the
    front drawing, on screen-right from behind.
  * back / qb: no knee pads or knee dirt on the backs of the legs; qb: the neck wound shows as a stain on the near side
    of the collar (never the front drawing's blood down the chest), the crowbar stays on the pack's anatomical left.
Nothing here changes a proportion, a colour or a costume.
"""
import os, sys, math, re

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
if os.path.join(PROJ, "v8", "cast") not in sys.path:
    sys.path.append(os.path.join(PROJ, "v8", "cast"))
import draw8 as D
import draw9 as D9

ON = False
TURN = (("front", 1), ("q", 1), ("side", 1), ("qb", 1), ("back", 1), ("qb", -1), ("side", -1), ("q", -1))
NAMES = {"front": "front", "q": "3/4", "side": "side", "qb": "3/4 back", "back": "back"}
EDGES = (20.0, 52.0, 128.0, 160.0)   # front | q | side keep the film's own limits (a face that showed still shows); the old back range splits into qb and back
QB_HAIR = 0.07            # D: the back hair sits this far toward the trailing side in the 3/4 back drawing
QB_SEAM = 0.45            # share of b * sin(body yaw) the back's centre line moves toward the trailing side
_S = {}                   # saved originals
_CTX = {}


def view_for(rel_deg):
    a = abs(rel_deg)
    if a < EDGES[0]: return "front"
    if a < EDGES[1]: return "q"
    if a < EDGES[2]: return "side"
    if a < EDGES[3]: return "qb"
    return "back"


def _other(w):
    return "L" if w == "R" else "R"


# ------------------------------------------------------------------------------------------------ wrappers
def _arm0(sp, pose, view, s, shoulder, hand, which, **kw):
    """draw8's arm with the ANATOMICAL side as its label (flag patch, sleeve rip)."""
    back = bool(pose.get("back"))
    anat = which if ((view == "front" and not back) or pose.get("_label_sides")) else _other(which)   # _label_sides: a shot keeps its approved drawing (shade9.SHOT_POSE)
    return _S["arm0"](sp, pose, view, s, shoulder, hand, anat, **kw)


def _leg(sp, pose, view, s, K, hip, foot, which, *a, **kw):
    if pose.get("back") and (sp.get("kneepads") or sp.get("knee_dirt")):
        sp = dict(sp, kneepads=False, knee_dirt=False)
    return _S["leg"](sp, pose, view, s, K, hip, foot, which, *a, **kw)


def _head(sp, pose, view, s, hc, tilt):
    head, face, hair = _S["head"](sp, pose, view, s, hc, tilt)
    if pose.get("_qb"):
        hair = D.g(hair, "translate(%s 0)" % D.f(-s * QB_HAIR))
    return head, face, hair


def _shift_clip(o, clip_id, dx):
    """move the detail drawn inside the torso's clip group (panel, text, seam) by dx; the outline stays."""
    tag = '<g clip-path="url(#%s)">' % clip_id
    i = o.find(tag)
    if i < 0:
        return o
    j = i + len(tag)
    depth, k = 1, j
    while depth and k < len(o):
        a, b = o.find("<g", k), o.find("</g>", k)
        if b < 0:
            return o
        if 0 <= a < b and o[a + 2] in " >":
            depth += 1; k = a + 2
        else:
            depth -= 1; k = b + 4
    inner = o[j:k - 4]
    return o[:j] + '<g transform="translate(%s 0)">%s</g>' % (D.f(dx), inner) + o[k - 4:]


_EL = re.compile(r"<(?:path|rect|ellipse|line)\b[^>]*/>")


def _drop(o, test):
    """remove the self-closing SVG elements for which test(element text) is true."""
    return _EL.sub(lambda m: "" if test(m.group(0)) else m.group(0), o)


def _torso(sp, pose, view, s, K):
    o = _torso_qb(sp, pose, view, s, K) if pose.get("_qb") else _S["torso"](sp, pose, view, s, K)
    if pose.get("back"):                                   # from behind: no belt buckle, no rips of the shirt FRONT (the torn hem stays)
        bk = 'stroke="%s" stroke-width="0.022"' % sp["col"].get("buckle", "#c9c9c4")
        rip = 'fill="%s" stroke="%s" stroke-width="0.014"' % (sp.get("skin_dk"), sp["ink"])
        o = _drop(o, lambda e: (e.startswith("<rect") and 'fill="none"' in e and bk in e) or (e.startswith("<path") and rip in e))
    return o


def _foot(sp, view, s, ank, foot, lift, toe, which):
    """feet of a figure seen from behind: the heel (no laces, no toe cap); in the 3/4 back drawing the toes point away."""
    if not _CTX.get("back"):
        return _S["foot"](sp, view, s, ank, foot, lift, toe, which)
    kind = sp.get("shoe", "boot")
    front_marks = lambda e: "#5a5a5a" in e or "#4a4a4a" in e
    if view == "front":
        o = _drop(_S["foot"](sp, view, s, ank, foot, lift, toe, which), front_marks)
        x, gy, w = foot[0], foot[1], sp["boot_w"]
        top = gy - sp["boot_h"]
        if kind in ("boot", "sneaker_high"):
            o += D.line((x, top + 0.05), (x, gy - 0.18), "#4a4a4a", 0.014)
            o += D.path("M%s %s Q%s %s %s %s" % (D.f(x - w * 0.40), D.f(gy - 0.21), D.f(x), D.f(gy - 0.11), D.f(x + w * 0.40), D.f(gy - 0.21)), stroke="#4a4a4a", sw=0.014)
        return o
    sp2 = dict(sp, sole_len=tuple(v * 0.84 for v in sp["sole_len"]))
    o = _drop(_S["foot"](sp2, view, s, ank, foot, lift, toe, which), front_marks)
    if kind in ("boot", "sneaker_high"):
        L = sp2["sole_len"][1 if view == "q" else 2]
        heel = -L * (0.38 if view == "q" else 0.32)
        o += D.g(D.line((heel + 0.06, -sp["boot_h"] + 0.05), (heel + 0.06, -0.11), "#4a4a4a", 0.014),
                 "translate(%s %s) scale(%s 1) rotate(%s)" % (D.f(foot[0]), D.f(foot[1]), D.f(s), D.f(toe * s)))
    return o


def _torso_qb(sp, pose, view, s, K):
    W = sp.get("neck_wound")
    sp2 = dict(sp)
    sp2.pop("neck_wound", None)
    o = _S["torso"](sp2, pose, view, s, K)
    a = sp["chest"] / 2
    dx = -s * a * 0.62 * math.sin(math.radians(D.BODY_YAW[view])) * QB_SEAM
    o = _shift_clip(o, "tc_%s_%s" % (sp["name"], view), dx)
    if W and D9.is_near(W.get("side", "L"), view, s):
        top = K["chin"] + sp["neck"]
        c2 = "#3d100e" if W.get("dried") else D9.BLOOD_DK
        wx, wy = s * 0.17, top + 0.06
        o += D9._blob(wx, wy, 0.085, 0.065, 3, c2, sp["ink"], 0.012)
        if W.get("gauze") is not None:
            o += D.g(D9.rect(-0.07, -0.085, 0.14, 0.17, "#f3f1ea", sp["ink"], 0.018, rx=0.02), "translate(%s %s) rotate(%s)" % (D.f(wx + s * 0.03), D.f(wy - 0.01), D.f(s * 18)))
    return o


def _pack(sp, view, s, K):
    o = _S["pack"](sp, view, s, K)
    if o and _CTX.get("qb") and s < 0 and sp.get("pack"):
        cx = -s * 0.32                                     # draw8's q pack centre: mirror about it (crowbar to the anatomical left)
        o = D.g(o, "translate(%s 0) scale(-1 1) translate(%s 0)" % (D.f(cx), D.f(-cx)))
    elif o and sp.get("crowbar_pack") and view in ("q", "side") and s > 0 and not _CTX.get("back"):
        # facing screen-right shows the RIGHT side: the crowbar sits in the pack's LEFT loops, on the far side.  It is drawn
        # behind the pack where that side projects to (lateral 0.30 .. 0.74 D left of the spine, foreshortened by the body yaw):
        # only the hook over the far shoulder and the tip below the pack show.
        o0 = D9._pack0(sp, view, s, K)
        if o0 and o.startswith(o0):
            cs = math.cos(math.radians(D.BODY_YAW[view]))
            pcx = -s * (0.32 if view == "q" else 0.55)
            p_lo, p_hi = (pcx + s * 0.30 * cs, K["shoulder_y"] + 0.95), (pcx + s * 0.74 * cs, K["chin"] - 0.22)
            d = D.sub(p_hi, p_lo)
            ang = math.degrees(math.atan2(d[1], d[0])) - 90
            bar = D.g(D9._crowbar_shape(math.hypot(d[0], d[1])), "translate(%s %s) rotate(%s) scale(%s 1) translate(0 0.34)" % (
                D.f(p_lo[0]), D.f(p_lo[1]), D.f(ang), D.f(-s if ang < 0 else s)))
            o = bar + o0
    return o


def build(spec, pose=None):
    pose = dict(pose or {})
    qb = pose.get("view") == "qb"
    _CTX.clear(); _CTX.update(qb=qb, back=qb or pose.get("view") == "back" or bool(pose.get("back")))
    if not qb:
        return _S["build"](spec, pose)
    pose.update(view="q", back=True, _qb=True)
    fig = _S["build"](spec, pose)
    for L in fig["layers"]:
        if L["name"] == "pack":
            L["z"] = 0.6                                   # on the back, in front of the torso, under the head
    fig["layers"].sort(key=lambda L: L["z"])
    fig["view"] = "qb"
    return fig


def install():
    global ON
    if ON:
        return
    _S.update(build=D.build, build9=D9.build, arm0=D9._arm0, leg=D.leg_layer, head=D.head_layers, torso=D.torso_layer, pack=D.pack_layer, foot=D._foot)
    D9._arm0 = _arm0
    D.leg_layer = _leg
    D.head_layers = _head
    D.torso_layer = _torso
    D.pack_layer = _pack
    D._foot = _foot
    D.build = build
    D9.build = build
    ON = True


def uninstall():
    global ON
    if not ON:
        return
    D9._arm0 = _S["arm0"]
    D.leg_layer, D.head_layers, D.torso_layer, D.pack_layer = _S["leg"], _S["head"], _S["torso"], _S["pack"]
    D.build, D9.build = _S["build"], _S["build9"]
    D._foot = _S["foot"]
    ON = False
