"""S113 (A)  'ของเหลือ / แค่นี้เองเหรอ'  -- MCU Praew under the deck: the red pouch open in both hands at her chest, she
looks down into it and whispers the line without looking up; James soft behind her.  Slow push (4 %).
v3: the pouch opens on screen (k2-k12: the flap comes up in her gloves, one gauze roll and two plasters inside) and her
eyes go down into it; the lightbox over her head (the set's pharmacy, green cross) is dressed as a repair shop here and in
S115.  Both are shot-local: a new prop kind 'medbag_open' added in front of draw8.prop_svg (every other kind is passed
through unchanged) and sc04_ quads over the sign's two faces (hidden in every other shot by props_off)."""
import os, sys, math, importlib.util
from epbase import *


def _lib():
    m = sys.modules.get("sc04_lib")
    if m is None:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sc04_lib.py")
        sp = importlib.util.spec_from_file_location("sc04_lib", p); m = importlib.util.module_from_spec(sp)
        sys.modules["sc04_lib"] = m; sp.loader.exec_module(m)
    return m


L = _lib(); B = L.B
DEPS = L.DEPS

LOC = "UND"; CLASS = "A"; CAST = ["d_praew", "d_james"]
T_OPEN = (0.08, 0.50)                                       # v3: the flap comes up (s; k2-k12; the v2 mix's soft rustle is at 0.15 s)
HANDS = ((0.02, 0.44), (0.02, 0.44))                       # v3: her gloves (r, l) at the pouch's two top corners: x is OUT from
POUCH_DX = 0.30                                             # each shoulder (+-0.283), so the wrists sit at +-0.30 (v2: (-0.10, 0.46 /
                                                            # 0.50), the gloves met in the middle over the pouch's mouth); the pouch
                                                            # is drawn this far from the right wrist to the middle (+x = screen right)
LOOK_Z = 2.00                                               # v3: the camera's look height above her mark (v2 2.05): the frame comes
                                                            # down 3 %, the whole pouch shows, her gloves stay under the caption band
GAZE, PITCH = (0.0, 1.8), (13.0, 21.0)                      # eyes and head down into the pouch (v2: no gaze, pitch 13)
SHOP_EMIT = 1.6                                             # the repair-shop dressing over the pharmacy lightbox (the set's is 2.4)


def setup(F):
    L.prep_und(F)


def _pouch_open(P):
    """the red first-aid pouch with its flap up: P["open"] 0..1 (0 = draw9's closed 'medbag', loop=False), drawn in the same
    prop units (origin at the glove, y down): the flap's pale lining behind her gloves, the dark inside, what is left in it
    (one gauze roll, two plasters), the front panel pulled down and out with the white patch and red cross."""
    D8 = L.D9.D; rect = L.D9.rect; f, path, ell, INK = D8.f, D8.path, D8.ell, D8.INK
    o = max(0.0, min(1.0, float(P.get("open", 1.0))))
    fr, sag, bot = 0.08 + 0.11 * o, 0.05 * o, 0.44 + 0.02 * o   # the front panel's top edge (sags in the middle) and its foot
    s = ""
    if o > 0.02:
        ft = 0.08 - 0.20 * o                                   # the flap folded up between her gloves: its top edge
        s += path("M-0.24 0.11 L-0.24 %s Q-0.24 %s -0.18 %s L0.18 %s Q0.24 %s 0.24 %s L0.24 0.11 Z" % (
            f(ft + 0.06), f(ft), f(ft), f(ft), f(ft), f(ft + 0.06)), "#e88b80", INK, 0.03)
        s += path("M-0.20 %s L0.20 %s" % (f(ft + 0.035), f(ft + 0.035)), "none", "#b5463e", 0.014)        # its stitched edge
        s += path("M-0.23 0.10 L0.23 0.10 L0.23 %s Q0 %s -0.23 %s Z" % (f(fr + 0.01), f(fr + 2 * sag + 0.01), f(fr + 0.01)),
                  "#240807", INK, 0.022)                   # the dark inside
        y0 = fr - 0.13 * o                                     # what is left: a gauze roll, two plasters
        s += rect(-0.15, y0, 0.13, 0.18, "#f4f1e8", INK, 0.016, rx=0.025) + ell(-0.085, y0 + 0.02, 0.055, 0.02, "#dcd5c6")
        s += ell(-0.085, y0 + 0.02, 0.02, 0.008, "none", "#a9a294", 0.008)
        s += D8.g(rect(0.0, -0.02, 0.15, 0.04, "#e3b98d", INK, 0.012, rx=0.015), "translate(%s %s) rotate(-35)" % (f(0.03), f(fr - 0.04 * o)))
        s += D8.g(rect(0.0, -0.018, 0.13, 0.036, "#edcaa4", INK, 0.012, rx=0.015), "translate(%s %s) rotate(-70)" % (f(0.09), f(fr + 0.005)))
    s += path("M-0.23 %s Q0 %s 0.23 %s L0.23 %s Q0.23 %s 0.17 %s L-0.17 %s Q-0.23 %s -0.23 %s Z" % (
        f(fr), f(fr + 2 * sag), f(fr), f(bot - 0.06), f(bot), f(bot), f(bot), f(bot), f(bot - 0.06)), "#c8322c", INK, 0.03)
    cy = 0.215 + 0.055 * o
    s += rect(-0.085, cy, 0.17, 0.17, "#f6f4ee", INK, 0.014, rx=0.02)
    s += rect(-0.018, cy + 0.023, 0.036, 0.124, "#c8322c") + rect(-0.062, cy + 0.067, 0.124, 0.036, "#c8322c")
    dx = float(P.get("dx", 0.0))
    if dx: s = D8.g(s, "translate(%s 0)" % f(dx))
    return D8.g(s, "translate(%s %s) rotate(%s)%s" % (f(P["at"][0]), f(P["at"][1]), f(P.get("angle", 0.0)),
                                                       " scale(%s)" % f(P["scale"]) if P.get("scale") else ""))


def _install():
    """put 'medbag_open' in front of draw8.prop_svg (draw9.install() made that prop9); every other kind passes through, so
    other shots in the same process draw exactly as before.  Re-done whenever something re-installs prop_svg."""
    D8 = L.D9.D
    cur = D8.prop_svg
    if getattr(cur, "_sc04_pouch", False): return
    def prop(kind, P, sp=None, _base=cur):
        return _pouch_open(P) if kind == "medbag_open" else _base(kind, P, sp)
    prop._sc04_pouch = True
    D8.prop_svg = prop


def _shop_sign():
    """the lightbox over Praew (the set's pharmacy: green, white cross, 'ขายยา') dressed as a motorbike-repair shop: one quad
    just in front of each of its two faces (sc04_: props_off hides them in every other shot; the same in S115)."""
    K = L.K
    box = bpy.data.objects.get("und_sign_pharm_box")
    if box is None: return
    faces = sorted((o for o in bpy.data.objects if o.name.startswith("und_sign_pharm_face")), key=lambda o: o.name)
    def fn(d, im):
        W, H = im.size
        d.rectangle((0, 0, W, H), fill=(18, 120, 64, 255))
        d.rectangle((14, 14, W - 14, H - 14), outline=(250, 252, 248, 255), width=10)
        for txt, cy, fs in (("ซ่อม", 0.36, 190), ("มอเตอร์ไซค์", 0.70, 96)):
            k = fs
            while True:
                fo = K.font(k); bb = d.textbbox((0, 0), txt, font=fo)
                if bb[2] - bb[0] <= W - 80 or k <= 40: break
                k -= 4
            d.text((W / 2 - (bb[0] + bb[2]) / 2, H * cy - (bb[1] + bb[3]) / 2), txt, font=fo, fill=(250, 252, 248, 255))
    m = K.image_mat("sc04_shop_sign", K.draw_tex("sc04_shop_sign_v1", (512, 640), fn), rough=0.4, emit_strength=SHOP_EMIT)
    for nd in m.node_tree.nodes:
        if nd.type == "BSDF_PRINCIPLED": nd.inputs["Emission Strength"].default_value = SHOP_EMIT
    for i, fc in enumerate(faces):
        fy = 1.0 if fc.location.y > box.location.y else -1.0
        nm = "sc04_shop_sign_%d" % i
        ob = bpy.data.objects.get(nm)
        if ob is None:
            ob = K.quad(nm, fc.dimensions.x, fc.dimensions.z, (0, 0, 0), "+Y" if fy > 0 else "-Y", m)
        ob.location = fc.matrix_world.translation + Vector((0.0, 0.008 * fy, 0.0))
        ob.hide_render = False


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    import under
    M = L.marks(G); P_ = M["praew"]; fd = (M["kong"] - P_); fd.z = 0; fd.normalize()
    cam = L.orbit(P_, fd, 24.0, 2.25 - 0.09 * u, 2.25)                # world units are D (0.6 m)
    F.camera(cam, P_ + Z(LOOK_Z), F.pick(50, 45), focus=P_ + Z(2.1), k=3.0, kmax=10, shake=hand_cam(t, 0.03, 0.7))
    under.fill(0.0); under.bounce(under.BOUNCE_W, (P_.x + 3.0, P_.y - 1.0, P_.z + 5.0))
    L.key_light(L.orbit(P_, fd, -25.0, 2.2, 3.1), 90.0)
    _install(); _shop_sign()
    a = F.d_praew
    look = smooth(ramp(tau, 0.0, 0.35)); op = smooth(ramp(tau, *T_OPEN)); dn = smooth(ramp(tau, T_OPEN[0], T_OPEN[1] + 0.1))
    pose = dict(expr="grief", blink=C.blink("d_praew", t), head=(0.0, PITCH[0] * look + (PITCH[1] - PITCH[0]) * dn, 0.0, 0.0), lean=4.0,
                gaze=(GAZE[0] * dn, GAZE[1] * dn),
                arm_r=dict(hand=HANDS[0], elbow=None, hand_shape="grip"), arm_l=dict(hand=HANDS[1], elbow=None, hand_shape="grip"),
                prop_r=dict(type="medbag_open", open=round(op, 3), dx=POUCH_DX), **talk("praew", g, "o"))   # round mouth: dismay, not a smile
    L.stand(a, P_, face=facing(fd), view="front", s=1, **pose)
    j = F.d_james; jp = M["james"]
    L.stand(j, jp, face=facing((M["kong"] - jp).normalized()), expr="worried", blink=C.blink("d_james", t), visor="up", arm_n="down", arm_f="down")
    return L.post_und(2.05, flat=dict(AMB=0.60, GLOW=0.26))


def late(F, g, t, u):
    G = F.d_geo
    L.fin(F, L.marks(G)["praew"] + Z(1.2), (F.d_praew, F.d_james), glow=0.26)
