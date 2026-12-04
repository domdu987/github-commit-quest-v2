"""mouth5.py -- one more lip-sync mouth for the scene 05 / 06 puppets, added at run time (draw8 / draw9 are not edited).

    import mouth5; mouth5.install(D9)          D9 = the draw9 module (sc03_lib's B.D9)
    pose["mouth"] = ("firm", level)            talk(actor, g, "firm")

The lip-sync mouth of draw8 is a D (flat top, round bottom): at low and middle levels it reads as a grin, which is wrong
for a firm order (Praew, S130) or a shout (the guard, Tos).  "firm" is the D turned over: a rounded top lip over a
nearly flat lower lip, narrower, the upper teeth showing only on loud syllables.  Every other mouth kind and shape goes to
draw9's own function unchanged, so nothing drawn before this changes.
"""
import math

_STATE = {}


def _f(v):
    return "%.4f" % v


def install(D9):
    if getattr(D9, "_mouth5_installed", False):
        return
    m9 = D9._mouth9
    D8 = D9.D

    def mouth(kind, amt, x, y, fs, sp, level=None, shape="a", ink=None, s=1):
        if shape == "firm" and level is not None and level > 0.06:
            ink_ = ink if ink is not None else D8.INK
            lvl = min(max(level, 0.0), 1.0)
            w = (0.12 + 0.09 * lvl) * max(fs, 0.45)
            h = 0.028 + 0.13 * lvl
            hw = w / 2.0
            yb = y + h * 0.55                                  # the lower lip: almost straight, a hair lower in the middle
            yt = yb - h                                        # the top of the upper lip's arc
            d = "M%s %s C%s %s %s %s %s %s Q%s %s %s %s Z" % (
                _f(x - hw), _f(yb), _f(x - hw * 0.92), _f(yt - h * 0.18), _f(x + hw * 0.92), _f(yt - h * 0.18), _f(x + hw), _f(yb),
                _f(x), _f(yb + h * 0.10), _f(x - hw), _f(yb))
            cid = "m5c%d" % ((int(round(abs(x) * 1000)) * 7919 + int(round(abs(y) * 1000)) * 104729 + int(round(w * 1000))) % 999983)
            o = '<clipPath id="%s"><path d="%s"/></clipPath>' % (cid, d)
            o += '<path d="%s" fill="#6e1a20"/>' % d
            body = '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="#c86a74"/>' % (_f(x), _f(yb - h * 0.12), _f(hw * 0.45), _f(h * 0.20))
            if lvl > 0.5:                                      # upper teeth on loud syllables: a band under the upper lip
                body += '<rect x="%s" y="%s" width="%s" height="%s" fill="#fbfbf6"/>' % (_f(x - hw), _f(yt - h * 0.3), _f(w), _f(h * 0.62))
            o += '<g clip-path="url(#%s)">%s</g>' % (cid, body)
            o += '<path d="%s" fill="none" stroke="%s" stroke-width="0.030" stroke-linejoin="round"/>' % (d, ink_)
            return o
        return m9(kind, amt, x, y, fs, sp, level=level, shape=shape, ink=ink, s=s) if ink is not None else \
            m9(kind, amt, x, y, fs, sp, level=level, shape=shape, s=s)

    D9._mouth9 = mouth
    D9._mouth5_installed = True
