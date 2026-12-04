"""S108 (A)  'แขนเสื้อเกี่ยวกระจก / ขาดเป็นทาง / เลือดซึมออกมา'  -- INSERT at the taxi's smashed window: Tos's left
forearm going past; the navy sleeve catches on a tooth of glass and pulls tight; on 'ขาดเป็นทาง' it tears along the
forearm, jacket and white shirt together; under it one straight cut opens and blood wells, thinned at once by the
rain.  A cut, plainly, not a bite.  The forearm is a drawn card (PIL, redrawn each frame, the puppets' ink and flat
fills) standing in front of the real window frame and its teeth.
v2 (12-04, review): aimed lower, so the tooth and the snag sit at mid-frame above the caption; the arm travels less
after the snag and starts further left, so the hand and the white cuff stay on the card and in frame; the rip moves
with the arm and has ragged, uneven edges (it read as a symmetric eye shape); the blood is two or three uneven welling
drops and two or three thin pink runs of different lengths (seven even beads read as a comb)."""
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

LOC = "CAB"; CLASS = "A"; CAST = []
K_TEAR, K_BLOOD = 30, 56                                    # shot frames of 'ขาดเป็นทาง' (scene 629) and 'เลือดซึมออกมา' (655)
CW, CH = 640, 400
CARD_W = 0.78                                               # D
LOOK_DZ = -0.12                                             # v2: was +0.02 (the tooth sat under the caption)
HEM0 = 380                                                  # v2: the sleeve's hem at k8 (was 470: the hand ran off the card)


def setup(F):
    L.prep_cab4(F, ext=True)
    _m = bpy.data.objects.get("rescue_truck_mirror.001")       # v2: S107 hides it
    if _m is not None: _m.hide_render = False


def _state(k):
    x = -170.0 * (1.0 - smooth(ramp(k, 0, 8)))
    x += 10.0 * smooth(ramp(k, 8, 30)) + 14.0 * smooth(ramp(k, K_TEAR, K_TEAR + 6)) + 8.0 * smooth(ramp(k, K_TEAR + 6, 96))
    tent = smooth(ramp(k, 7, 26)) * (1.0 - smooth(ramp(k, K_TEAR, K_TEAR + 3)))
    tear = smooth(ramp(k, K_TEAR, K_TEAR + 8))
    cut = smooth(ramp(k, K_TEAR + 6, K_TEAR + 16))
    blood = smooth(ramp(k, K_BLOOD, K_BLOOD + 22))
    run = smooth(ramp(k, K_BLOOD + 12, 96))
    shake = 3.0 * math.sin(k * 2.7) * tent
    return x, tent, tear, cut, blood, run, shake


def draw(k):
    from PIL import Image, ImageDraw, ImageFilter
    import numpy as np
    x0, tent, tear, cut, blood, run, shake = _state(k)
    INK = (8, 8, 10, 255); NAVY = (52, 61, 82, 255); NAVY_HI = (92, 106, 134, 255); NAVY_DK = (32, 38, 52, 255)
    SHIRT = (240, 240, 235, 255); SKIN = (232, 196, 168, 255); SKIN_DK = (196, 150, 126, 255)
    RED = (178, 22, 27, 255); RED_DK = (124, 16, 21, 255)
    xw = HEM0 + x0                                           # the sleeve's hem (wrist end)
    dxa = (x0 - _state(K_TEAR)[0]) if k >= K_TEAR else 0.0  # v2: the rip rides on the arm after the tear
    yt0, yb0, yt1, yb1 = 128 + shake, 272 + shake, 146 + shake, 256 + shake   # top / bottom at the elbow (x=0) and at the hem
    tx, ty = 290.0, 262 + shake + 34 * tent                 # the tooth's tip (on the card, fixed: the window does not move)

    def yt(x): return yt0 + (yt1 - yt0) * x / float(HEM0)
    def yb(x): return yb0 + (yb1 - yb0) * x / float(HEM0)
    def sleeve_poly(grow):
        pts = [(-40, yt(-40 - x0) - grow)]
        for xx in range(-40, int(xw) + 1, 10): pts.append((xx, yt(xx - x0) - grow))
        pts.append((xw + grow, yt(xw - x0) - grow)); pts.append((xw + grow, yb(xw - x0) + grow))
        for xx in range(int(xw), -41, -10):
            y = yb(xx - x0) + grow
            if tent > 0: y += 34 * tent * max(0.0, 1.0 - abs(xx - tx) / 120.0) ** 1.5
            pts.append((xx, y))
        return pts
    sil = Image.new("L", (CW, CH), 0); ds = ImageDraw.Draw(sil)
    ds.polygon(sleeve_poly(7), fill=255)
    ds.rounded_rectangle((xw - 4, yt(xw - x0) + 4, xw + 175, yb(xw - x0) - 2), 40, fill=255)
    im = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rim = sil.filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * 0.55))
    im.paste((150, 172, 214, 255), (0, 0), rim)
    # the hand (a loose fist) and the shirt cuff beyond the hem
    hy0, hy1 = yt(xw - x0) + 10, yb(xw - x0) - 6
    d.rounded_rectangle((xw + 20, hy0 - 6, xw + 172, hy1 + 6), 42, fill=INK)
    d.rounded_rectangle((xw + 26, hy0, xw + 166, hy1), 36, fill=SKIN)
    for i in range(3): d.line([(xw + 140 + 0 * i, hy0 + 22 + 26 * i), (xw + 162, hy0 + 26 + 26 * i)], fill=SKIN_DK, width=4)
    d.rectangle((xw - 6, hy0 - 10, xw + 40, hy1 + 10), fill=INK); d.rectangle((xw - 2, hy0 - 6, xw + 36, hy1 + 6), fill=SHIRT)
    # the sleeve
    d.polygon(sleeve_poly(5), fill=INK)
    d.polygon(sleeve_poly(0), fill=NAVY)
    for i, (a, b) in enumerate(((60, 140), (180, 240), (285, 345))):          # wet sheen (v2: off the cuff)
        d.line([(a, yt(a - x0) + 22), (b, yt(b - x0) + 18)], fill=NAVY_HI, width=6)
    d.line([(xw - 18, yt(xw - x0) + 4), (xw - 18, yb(xw - x0) - 4)], fill=NAVY_DK, width=4)   # hem seam
    if tent > 0.02:                                         # stress folds pulled toward the tooth
        for ang in (-150, -125, -100, -75, -50, -30):
            a = math.radians(ang); r = 70 + 50 * tent
            d.line([(tx, ty - 6), (tx + r * math.cos(a), ty - 6 + r * math.sin(a) * 0.8)], fill=NAVY_DK, width=4)
    if tear > 0.0:                                          # the rip along the forearm: jacket and shirt, skin, one straight cut
        L_ = 260 * tear; xa, xb = tx + dxa - 0.78 * L_, tx + dxa + 0.22 * L_
        yc = (yt(tx - x0) + yb(tx - x0)) / 2 + 6
        hh = 40 * tear
        n = 18; up, dn = [], []
        rj = lambda i, sd: ((math.sin(i * 12.9898 + sd * 78.233) * 43758.5453) % 1.0) - 0.5
        for i in range(n + 1):                              # v2: ragged, widest near the tooth end, tapering back
            f_ = i / float(n); xx = xa + (xb - xa) * f_
            w = math.sin(math.pi * f_ ** 0.72) * (0.55 + 0.45 * f_)
            saw = 7.0 if i % 2 else -5.0                       # torn cloth: a sawtooth, never a smooth lens
            up.append((xx + 5 * rj(i, 1), yc - hh * w + (saw + 10 * rj(i, 2)) * w - 2)); dn.append((xx + 5 * rj(i, 3), yc + hh * w * 0.8 + (saw + 8 * rj(i, 4)) * w + 2))
        d.polygon(up + dn[::-1], fill=INK)
        sh = [(x, y + 5) for x, y in up] + [(x, y - 5) for x, y in dn[::-1]]
        d.polygon(sh, fill=SHIRT)
        sk = [(x, y + 11) for x, y in up] + [(x, y - 11) for x, y in dn[::-1]]
        if hh > 12: d.polygon(sk, fill=SKIN)
        for i in range(1, n, 2):                            # torn threads on the edges
            x, y = up[i]; d.line([(x, y), (x + 6, y - 9)], fill=SHIRT, width=3)
            x, y = dn[i]; d.line([(x, y), (x - 5, y + 9)], fill=SHIRT, width=3)
        if cut > 0 and hh > 12:
            ca, cb = xa + 30, xa + 30 + (xb - xa - 60) * cut
            wv = 3 + 6 * blood
            d.line([(ca, yc), (cb, yc)], fill=RED_DK, width=int(wv) + 2)
            d.line([(ca, yc), (cb, yc)], fill=RED, width=int(wv))
            if blood > 0:                                   # v2: a few uneven drops welling out of the cut, then thin pink runs
                for i, (fx_, rr, lag, ln0, sl) in enumerate(((0.24, 9.0, 0.00, 70.0, -14.0), (0.57, 13.0, 0.18, 104.0, -22.0), (0.83, 6.0, 0.35, 42.0, -9.0))):
                    bl = max(0.0, min(1.0, (blood - lag) / max(1e-3, 1.0 - lag)))
                    if bl <= 0: continue
                    xx = ca + (cb - ca) * fx_; r_ = 2.0 + rr * bl
                    d.rectangle((xx - r_ * 0.45, yc - 1, xx + r_ * 0.45, yc + r_ * 1.2), fill=RED)          # a drop hanging off the cut
                    d.ellipse((xx - r_ - 1, yc + r_ * 0.2 - 1, xx + r_ + 1, yc + r_ * 2.2 + 1), fill=RED_DK)
                    d.ellipse((xx - r_, yc + r_ * 0.2, xx + r_, yc + r_ * 2.2), fill=RED)
                    rn = max(0.0, min(1.0, (run - 0.3 * lag) / max(1e-3, 1.0 - 0.3 * lag)))
                    if rn > 0 and i != 2 or rn > 0.6:
                        ln = ln0 * rn; y0_ = yc + 2.0 * r_
                        pink = (int(178 + 46 * rn), int(22 + 74 * rn), int(27 + 74 * rn), 255)
                        d.line([(xx, y0_), (xx + sl * 0.5 * rn, y0_ + ln * 0.55), (xx + sl * rn, y0_ + ln)], fill=pink, width=max(2, int(5 - 2.5 * rn)))
    # the tooth of glass, from the window frame at the bottom of the card
    tooth = [(228, CH), (262, ty + 20), (tx, ty), (300, ty + 26), (338, CH)]
    d.polygon([(x - 4, y) for x, y in tooth[:3]] + [(x + 4, y) for x, y in tooth[3:]], fill=(10, 14, 20, 230))
    d.polygon(tooth, fill=(150, 185, 215, 150))
    d.line(tooth[:3], fill=(235, 245, 255, 255), width=3)
    return np.asarray(im).astype(np.float32) / 255.0


def card(F, k, at, exposure):
    import numpy as np
    img = bpy.data.images.get("sc04_arm_img")
    if img is None:
        img = bpy.data.images.new("sc04_arm_img", CW, CH, alpha=True); img.colorspace_settings.name = "sRGB"
    img.pixels.foreach_set(np.ascontiguousarray(draw(k)[::-1]).ravel()); img.update()
    ob = bpy.data.objects.get("sc04_armcard")
    if ob is None:
        m = bpy.data.materials.new("sc04_armcard_m"); m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear(); N, Lk = nt.nodes, nt.links.new
        out = N.new("ShaderNodeOutputMaterial")
        tc = N.new("ShaderNodeTexImage"); tc.image = img; tc.extension = "CLIP"
        em = N.new("ShaderNodeEmission"); em.name = "em"; Lk(tc.outputs["Color"], em.inputs["Color"])
        tr = N.new("ShaderNodeBsdfTransparent")
        mx = N.new("ShaderNodeMixShader"); Lk(tc.outputs["Alpha"], mx.inputs[0]); Lk(tr.outputs[0], mx.inputs[1]); Lk(em.outputs[0], mx.inputs[2])
        Lk(mx.outputs[0], out.inputs[0])
        if hasattr(m, "blend_method"): m.blend_method = "HASHED"
        me = bpy.data.meshes.new("sc04_armcard")
        me.from_pydata([(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], [], [(0, 1, 2, 3)])
        me.uv_layers.new(name="UVMap")
        for i, uv in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): me.uv_layers["UVMap"].data[i].uv = uv
        me.materials.append(m)
        ob = bpy.data.objects.new("sc04_armcard", me); bpy.context.scene.collection.objects.link(ob)
        ob.visible_shadow = False; ob.pass_index = 4
    c = F.cam.location; at = Vector(at)
    nrm = (c - at).normalized(); x = Vector((0, 0, 1)).cross(nrm).normalized(); y = nrm.cross(x).normalized()
    w = CARD_W; h = CARD_W * CH / CW
    for i, p in enumerate((at - x * w / 2 - y * h / 2, at + x * w / 2 - y * h / 2, at + x * w / 2 + y * h / 2, at - x * w / 2 + y * h / 2)):
        ob.data.vertices[i].co = p
    ob.data.update()
    ob.data.materials[0].node_tree.nodes["em"].inputs["Strength"].default_value = 1.0 / max(exposure, 1e-3)
    ob.hide_render = False


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    k = max(0, int(round(tc * 24.0)))
    A = G.x2; tw_ = Vector(A["taxi_window"]); f = Vector(A["truck_fwd"]); r = Vector(A["truck_right"])
    loc = tw_ + r * 0.46 + f * 1.05 + Z(0.12)
    look = tw_ + r * 0.12 - f * 0.02 + Z(LOOK_DZ)
    F.camera(loc, look, F.pick(45, 38), focus=tw_ + r * 0.14, k=6.0, kmax=18, clip=0.02,
             shake=tuple(a + b for a, b in zip(hand_cam(t, 0.05, 1.0), hand_cam(t, 0.6 * max(0.0, 1.0 - abs(k - K_TEAR) / 4.0), 9.0))))
    X = 1.7 * L.LIFT["x"]["expo"]
    card(F, k, tw_ + r * 0.16 + Z(0.02), X)
    return L.post_cab(1.7, lift_kind="x", flat=dict(AMB=0.70, GLOW=0.30))


def late(F, g, t, u):
    if once(F): B.no_lamp(F)
