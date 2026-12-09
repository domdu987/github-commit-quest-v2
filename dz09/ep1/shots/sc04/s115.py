"""S115 (A)  'ถ้ามีคนเจ็บหนัก'  -- OTS: over Kong's wet shoulder and the crowbar hook onto Praew; she looks up at him and
says the first half, level.
v3: the lightbox over Praew (the set's pharmacy, green cross) carries S113's repair-shop dressing (sc04_ quads, hidden in
every other shot by props_off), so the two shots match."""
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

LOC = "UND"; CLASS = "A"; CAST = ["d_kong4", "d_praew"]
SHOP_EMIT = 1.6                                             # v3: as S113


def setup(F):
    L.prep_und(F)


def _shop_sign():
    """S113's dressing of the pharmacy lightbox as a motorbike-repair shop (the same texture and placement)."""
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
    M = L.marks(G); K_ = M["kong"]; P_ = M["praew"]
    fk = (P_ - K_); fk.z = 0; fk.normalize(); rk = Vector((fk.y, -fk.x, 0.0))
    if rk.x < 0: rk = -rk
    cam = K_ - fk * (1.30 - 0.05 * u) + rk * 1.05 + Z(2.55)           # world units are D (0.6 m); clear of his head
    F.camera(cam, P_ + rk * 0.10 + Z(2.22), F.pick(40, 35), focus=P_ + Z(2.3), k=3.0, kmax=10, shake=hand_cam(t, 0.03, 0.6))
    under.fill(0.0); under.bounce(under.BOUNCE_W, (P_.x + 3.0, P_.y - 1.0, P_.z + 5.0))
    L.key_light(P_ - fk * 1.8 + rk * 0.8 + Z(3.2), 90.0)
    _shop_sign()
    k = F.d_kong4
    v, s, d = L.kong_cut(F, K_, facing(fk))
    kw = dict(expr="tired", blink=0); kw.update(d)
    L.stand(k, K_, face=facing(fk), view=v, s=s, **kw)
    a = F.d_praew
    L.stand(a, P_, face=facing(-fk), expr="serious", blink=C.blink("d_praew", t), head=(0.0, -7.0, 0.0, 0.0),
            arm_n=dict(hand=(0.10, 0.95), elbow=None), prop_n=dict(type="medbag"), arm_f="down", arm_r="down",
            arm_l=dict(hand=(0.10, 0.95), elbow=None), prop_l=dict(type="medbag"), **talk("praew", g, "e"))   # flat wide mouth: grave, not a smile
    return L.post_und(2.05, flat=dict(AMB=0.60, GLOW=0.26))


def late(F, g, t, u):
    G = F.d_geo
    L.fin(F, L.marks(G)["praew"] + Z(1.2), (F.d_kong4, F.d_praew), glow=0.26)
