"""S112 (B)  'ข้างล่างมืด / และเงียบ'  -- EW, locked (camdefs.und_s112): from under the deck looking out at the stair foot;
the four walk out from the foot of the tower toward the lens, one after another, and stop on their marks, very small,
looking round in the dark; rain sheets at the deck edge, drips, the far sodium lamp in the puddles."""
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
WALK = (("d_tost", "tos", -2.6, "evasive"), ("d_praew", "praew", -2.0, "scared"), ("d_james", "james", -1.4, "alarmed"), ("d_kong4", "kong", -0.8, "serious"))


def setup(F):
    L.prep_und(F)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t); tau = max(tau, 0.0)
    import under
    gm = Vector(G.g); z = G.zg
    F.camera(Vector((gm.x + 5.5, gm.y + 0.75, z + 1.75)), Vector((gm.x - 5.3, gm.y - 2.6, z + 3.2)), F.pick(24, 22), focus=gm + Z(1.5), k=1.5, kmax=6)
    under.fill(0.0); under.bounce(under.BOUNCE_W, (gm.x + 3.4, gm.y + 1.5, z + 5.5))
    M = L.marks(G)
    foot = Vector(G.T["anchors"]["foot"]); foot.z = z
    talk_to = dict(kong=M["praew"], praew=M["kong"], tos=M["kong"] + Vector((3.0, 1.0, 0)), james=M["kong"])
    for i, (key, m, t0, ex) in enumerate(WALK):
        a = getattr(F, key)
        st = foot + Vector((0.9, 0.35 * (i - 1.5), 0.0)); end = M[m]
        d = end - st; d.z = 0.0; Ln = d.length
        cyc = B.take_cached(F, "walk_" + key, lambda a=a: L.walk_cyc(a.a.spec))
        x = cyc.root(tau - t0)[0] * a.a.sc
        kw = dict(expr=ex, blink=C.blink(key, t))
        if key == "d_james": kw["visor"] = "up"
        if x < Ln:
            loc, s, p = B.seq_put(F, a, cyc, tau - t0, st, d, view="q", upd=kw, lock=False)
            if key == "d_kong4":
                hc = L.L3.cutter_hand("q", s); p.update(hc); a.set(**p)          # hand audit: his right hand (was hang_cutter: the left)
            elif key == "d_tost":
                hp = L.D9.poses("tos_torn", "tos_cross", view="q", s=s)
                for k in ("view", "s", "expr"): hp.pop(k, None)
                p.update(hp); a.set(**p)
        else:
            fd = facing((talk_to[m] - end).normalized())
            look = dict(head=(18.0 * math.sin(1.7 * tau + i), -6.0, 0.0, 0.0))
            if key == "d_kong4":
                v, s_, dd = L.kong_cut(F, end, fd); kw.update(dd); kw.update(look); L.stand(a, end, face=fd, view=v, s=s_, **kw)
            elif key == "d_tost":
                hp = L.D9.poses("tos_torn", "tos_cross", view="q"); hp.pop("expr", None); hp.pop("view", None); hp.pop("s", None)
                kw.update(hp); L.stand(a, end, face=fd, view="q", **kw)
            else:
                kw.update(look); L.stand(a, end, face=fd, arm_n="down", arm_f="down", arm_r="down", arm_l="down", **kw)
    return L.post_und(2.05, flat=dict(AMB=0.55, GLOW=0.24))


def late(F, g, t, u):
    G = F.d_geo
    L.fin(F, Vector(G.g) + Z(1.2), (F.d_tost, F.d_praew, F.d_james, F.d_kong4), glow=0.26)
