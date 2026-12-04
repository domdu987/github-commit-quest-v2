"""S133 (B)  'แล้วเดินตามเจมส์ไป'  -- EW long view along the piers (from the south-east, 35 mm): the four in single file
on the dark east side under the deck, James leading, then Praew, Tos, Kong last, walking away to the right toward the
pale glow at the street's far end (piers 250 and 300 between).  Walk cadence 2 steps per 0.92 s (the mix's footsteps
use the same); 3/4-back drawings.  Slow track right.
v2 (review): the camera pitched ~11 deg down (aim z ZG-0.8, was ZG+1.7; the camera itself unchanged): the four sit in
the upper two thirds, the caption band on empty wet floor instead of their legs, the hot sign and the moon off the top;
the track starts 0.15 further south and the aim is 2.5 deg further left (Kong's hair clear of the left edge).  Kong's hands follow sc05_lib's anatomical
keys (the cutter in his right hand, the dark phone in his left).
v3 (review item b): the orange glints on the wet street at the walkers' feet are not a lamp: they are the mirror image
of the lit uni-pole billboard high above the far end (unipole_panel_2, v1's 'hot orange sign', above the top of the
frame since v2), seen between the walkers' own reflections (rays traced in wk6/sc05v3/probe_s133.py; the far sodium
lamp mirrors behind them and is left as it is).  The billboard is left out of glossy rays for this shot only
(NO_GLOSSY).  The flags are set before each render and come back after it (a render_post handler), so nothing leaks
into the next shot on the worker: sc05_lib.rig() does not set them."""
import os, sys, math, importlib.util
import bpy
from epbase import *


def _lib():
    m = sys.modules.get("sc05_lib")
    if m is None:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sc05_lib.py")
        sp = importlib.util.spec_from_file_location("sc05_lib", p); m = importlib.util.module_from_spec(sp)
        sys.modules["sc05_lib"] = m; sp.loader.exec_module(m)
    return m


L = _lib(); B = L.B
DEPS = L.DEPS
LOC = "UND"; CLASS = "B"; CAST = ["d_james", "d_praew", "d_tost", "d_kong5"]
WALKERS = (("d_james", 212.0, 0.00, "serious"), ("d_praew", 210.0, 0.23, "worried"), ("d_tost", 208.0, 0.51, "evasive"),
        ("d_kong5", 206.0, 0.37, "grief"))
X_FILE = 7.0
NO_GLOSSY = ("unipole_panel_2",)                    # v3: the lit billboard, kept out of the wet street (review item b)
_OFF = []                                            # the names this module turned off, until the render is done


def _glossy_back(*_a):
    """render_post / render_cancel: give back the glossy flags S133 took (only the ones it took)."""
    back = []
    while _OFF:
        ob = bpy.data.objects.get(_OFF.pop())
        if ob is not None: ob.visible_glossy = True; back.append(ob.name)
    if back: print("S133 glossy back on:", ", ".join(sorted(back)), flush=True)


def _glossy_off(names):
    for n in names:
        ob = bpy.data.objects.get(n)
        if ob is not None and ob.visible_glossy:
            ob.visible_glossy = False; _OFF.append(n)
    for hl in (bpy.app.handlers.render_post, bpy.app.handlers.render_cancel):
        if _glossy_back not in hl: hl.append(_glossy_back)


def setup(F):
    L.prep(F)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t); tau = max(tau, 0.0)
    tr = 0.75 * u - 0.15                   # a slow track after them; Kong (last) starts 7 D away (camdefs v2: >= 35 % frame height)
    # v2: the aim 2.5 deg further left than v1's (X_FILE - 1.8, 213.0): pitched down, the near Kong spread toward the left edge
    F.camera(Vector((X_FILE + 5.0, 201.0 + tr, L.ZG + 2.6)), Vector((X_FILE - 2.317, 212.692 + tr, L.ZG - 0.8)), F.pick(35, 28),          # Kong fully in frame from the first frame
             focus=Vector((X_FILE, 207.5 + tr, L.ZG + 1.6)), k=3.0, kmax=10)
    for key, s0, ph, ex in WALKERS:
        a = getattr(F, key)
        cyc = B.take_cached(F, "w133_" + key, lambda a=a: L.walk_cyc(a.a.spec))
        st = Vector((X_FILE, s0, L.ZG))
        kw = dict(expr=ex, blink=C.blink(key, t))
        if key == "d_james": kw["visor"] = "up"
        loc, s, p = B.seq_put(F, a, cyc, tau + ph, st, L.NORTH_V, view="qb", upd=kw, lock=False)
        if key == "d_kong5":
            p.update(L.kong_hands("qb", s, "fist", glow=0.0)); a.set(**p)
        elif key == "d_tost":
            hp = L.D9.poses("tos_torn", "tos_cross", view="q", s=s)
            for k_ in ("view", "s", "expr"): hp.pop(k_, None)
            p.update(hp); a.set(**p)
    return L.post(2.05, flat=dict(AMB=0.55, GLOW=0.24))


def late(F, g, t, u):
    L.fin(F, Vector((X_FILE, 209.0, L.ZG)) + Z(1.2), (F.d_james, F.d_praew, F.d_tost, F.d_kong5), glow=0.24)
    _glossy_off(NO_GLOSSY)                                # last thing before the render
