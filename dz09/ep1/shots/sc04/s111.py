"""S111 (B)  'ทุกคนวิ่งลง / บันไดเหล็ก / ข้างทางด่วน'  -- W side from the next pier (camdefs.stair_s111, crane down 1 D): the
deck edge, the gate landing and the top two flights bolted to the pier, rain falling past.  The four come off the gate
landing one after another and run down, left to right on flight 0, then back right to left on flight 1 (nearer), out of
the bottom of the frame; the flare's red glow sits over the deck behind them.  Planted on the treads (stair_step).
v3: a lit way-down sign (code-drawn, no logo: white 'ทางลง' and an arrow down the flight on green) on two posts on the
slab-edge ledge outside the barrier, over the lower half of flight 0; sc04_ objects, hidden in every other shot."""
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

LOC = "UND"; CLASS = "B"; CAST = ["d_tost", "d_praew", "d_james", "d_kong4"]
ORDER = (("d_tost", 3.2, "evasive"), ("d_praew", 0.6, "scared"), ("d_james", -1.9, "terrified"), ("d_kong4", -4.4, "serious"))
CAM_Z, LOOK_Z, CRANE = 1.3, -0.8, 1.0                       # v2 (review: was 0.1 / -0.8 / 1.5, level with the flights)
RATE = 5.0                                                  # route points per second (a tread is 0.45 D along, 0.30 D down)
WAYDOWN = (-23.33, 203.85, 1.72)                            # v3: the sign's centre (on the ledge between the slab edge -23.5 and the
WAYDOWN_WH, WAYDOWN_EMIT = (1.5, 0.6), 1.5                  # barrier foot -23.14); heads on flight 0 pass under it (tread 5: top ~z 1.15)
ARROW = 31.0                                                # the arrow's slope (deg below level): flight 0 runs ~30 deg on screen


def setup(F):
    L.prep_und(F)


def _waydown():
    """the way-down sign: a green lightbox with a white 'ทางลง' and an arrow pointing down the flight, on two dark posts."""
    K = L.K
    x, y, z = WAYDOWN; w, h = WAYDOWN_WH
    def fn(d, im):
        W, H = im.size
        d.rounded_rectangle((0, 0, W - 1, H - 1), 22, fill=(10, 140, 76, 255))
        d.rounded_rectangle((12, 12, W - 13, H - 13), 14, outline=(240, 250, 242, 255), width=8)
        txt = "ทางลง"; k = 170
        while True:
            fo = K.font(k); bb = d.textbbox((0, 0), txt, font=fo)
            if (bb[2] - bb[0] <= W * 0.58 and bb[3] - bb[1] <= H * 0.70) or k <= 40: break
            k -= 4
        d.text((W * 0.35 - (bb[0] + bb[2]) / 2, H * 0.50 - (bb[1] + bb[3]) / 2), txt, font=fo, fill=(240, 250, 242, 255))
        a = math.radians(ARROW); ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux      # along the arrow, and across it
        cx, cy, L_, hw, hl, sw = W * 0.82, H * 0.50, H * 0.80, H * 0.25, H * 0.30, H * 0.075
        tx, ty = cx + ux * L_ / 2, cy + uy * L_ / 2                                      # the tip, down and to the right
        bx, by = tx - ux * hl, ty - uy * hl
        sx, sy = cx - ux * L_ / 2, cy - uy * L_ / 2
        d.polygon([(sx + nx * sw, sy + ny * sw), (bx + nx * sw, by + ny * sw), (bx + nx * hw, by + ny * hw), (tx, ty),
                   (bx - nx * hw, by - ny * hw), (bx - nx * sw, by - ny * sw), (sx - nx * sw, sy - ny * sw)], fill=(240, 250, 242, 255))
    face = bpy.data.objects.get("sc04_waydown_face")
    if face is None:
        m = K.image_mat("sc04_waydown", K.draw_tex("sc04_waydown_v1", (640, 256), fn), rough=0.4, emit_strength=WAYDOWN_EMIT)
        dk = K.simple("sc04_waydown_dark", "#1b1d20", 0.45, 0.6)
        K.box("sc04_waydown_box", (0.06, w + 0.08, h + 0.08), (0, 0, 0), dk)
        for i in range(2):
            K.box("sc04_waydown_post_%d" % i, (0.06, 0.06, 1.0), (0, 0, 0), dk)
        face = K.quad("sc04_waydown_face", w, h, (0, 0, 0), "-X", m)
    m = bpy.data.materials.get("ep1_sc04_waydown")
    if m is not None:
        for nd in m.node_tree.nodes:
            if nd.type == "BSDF_PRINCIPLED": nd.inputs["Emission Strength"].default_value = WAYDOWN_EMIT
    face.location = (x, y, z)
    bpy.data.objects["sc04_waydown_box"].location = (x + 0.035, y, z)
    zb = z - h / 2 - 0.04                                   # the posts: from the ledge (z 0) to the box
    for i, dy in enumerate((-0.55, 0.55)):
        po = bpy.data.objects["sc04_waydown_post_%d" % i]
        po.location = (x + 0.035, y + dy, zb / 2); po.scale = (1.0, 1.0, zb)
    for ob in bpy.data.objects:
        if ob.name.startswith("sc04_waydown"): ob.hide_render = False


def _tos(s):
    p = L.D9.poses("tos_torn", "tos_cross", view="side", s=s)
    for k in ("view", "s", "expr"): p.pop(k, None)
    return p


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    import stair, under
    A = G.T["anchors"]
    p0 = Vector(stair.tread(0, 5)); cy = (A["s_a"] + A["s_b"]) / 2
    F.camera(Vector((p0.x - 6.2, cy + 0.5, CAM_Z - CRANE * u)), Vector((A["x_in"] + 0.6, cy, LOOK_Z - CRANE * u)), F.pick(28, 24),
             focus=p0 + Z(0.5), k=2.5, kmax=10)              # v2: higher, ~17 deg down: deck edge, gate, treads; crane 1.0 D
    under.fill(0.0); under.bounce(260.0, (p0.x - 3.2, cy + 0.6, 1.2))
    _waydown()
    pts = L.stair_route(G, 2)
    for key, n0, ex in ORDER:
        a = getattr(F, key); n = n0 + RATE * tau
        if n < 0.0: a.hide(); continue
        kw = dict(expr=ex, blink=C.blink(key, t), lean=10.0)
        if key == "d_kong4": kw["posefn"] = lambda s: L.L3.cutter_hand("side", s)      # hand audit: his right hand (was hang_cutter: the left)
        elif key == "d_tost": kw["posefn"] = _tos
        elif key == "d_james": kw["visor"] = "up"
        L.stair_step(F, a, pts, min(n, len(pts) - 1.01), **kw)
    return L.post_und(2.05, flat=dict(AMB=0.55, GLOW=0.24), RAIN=0.2)


def late(F, g, t, u):
    G = F.d_geo
    L.fin(F, Vector(G.T["landings"][1]) + Z(1.0), (F.d_tost, F.d_praew, F.d_james, F.d_kong4), glow=0.26)
