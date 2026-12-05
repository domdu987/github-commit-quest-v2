"""quick: the ear pose with different elbow poles / stretch through a film-like camera (30 deg left, low)."""
import sys, os, math
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); T3DIR = os.path.dirname(HERE)
sys.path.insert(0, T3DIR); sys.path.insert(0, HERE)
import bpy
from mathutils import Vector
from PIL import Image, ImageDraw
import t3_studio as S, toon3d as T3, t3_motion as M, t3_face as FACE
W, H = 380, 480
S.reset(); sc = S.setup(res=(W, H), spp=32, blur=False, threads=4, denoise=True, noise=0.03); S.studio(); T3.set_env(size=0.86)
FACE.EXPR.setdefault("soft", dict(brow=(0.36, 0.30), eyes="oval", mouth="flat", brow_th=0.08))
k = T3.Kong("kong"); k.give("cutter", "R"); k.give("phone", "L")
def goff(prop, c):
    return tuple(Vector(c) - T3.E3(*prop) @ Vector(T3.PHONE_C))
def g2(p, d, e, **kw):
    a = T3.E3(p, 0, 0) @ Vector((0, 0, -1)); c = Vector((T3.PHONE_C[0], 0, 0)) + a * d + Vector((0, 0, -e))
    return dict(prop=(p, 0, 0), off=goff((p, 0, 0), c), shrug=-0.02, head=(1.5, 8, 0), **kw)
VAR = eval(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv else [dict()]
tiles = []
for i, v in enumerate(VAR):
    P = T3.rest_pose(); P["armR"] = T3.arm_fk(4, 12, 12, side=-1); P["face"] = dict(expr="soft", mouth=3, blink=0, gaze=(0.0, 0.0))
    P["head"] = v.get("head", (1.5, 8.0, 0.0)); P["neck"] = (0, 4.0, 0); P["shrugL"] = v.get("shrug", M.EAR_SHRUG)
    kw = {a: b for a, b in v.items() if a in ("az", "el", "tilt", "touch", "gap", "pole", "prop", "off", "open_")}
    P["armL"] = M.ear_phone(P, 1, **kw); P["stretchL"] = v.get("stretch", M.EAR_STRETCH); P["propL"] = v.get("prop", M.grip_of(1)); P["fingL"] = v.get("fing", M.FING_EAR)
    P["propoffL"] = v.get("off", M.grip_off(1))
    D = k.solve(P); r = k.rest
    print(i, "elbow", tuple(round(x, 3) for x in D["forearm.L"] @ r["forearm.L"]), "wrist", tuple(round(x, 3) for x in D["hand.L"] @ r["hand.L"]), flush=True)
    k.pose(P, frame=i + 1)
    for az in (13, 30, -12):
        A = math.radians(az); L = Vector((0.06, 0, 1.36)); S.camera(tuple(L + Vector((math.sin(A), -math.cos(A), -0.12)) * 5.0), tuple(L), 135)
        fp = os.path.join(HERE, "out", "_fx_tile.png"); S.render(fp, [k], frame=i + 1, border=True)
        im = Image.open(fp).convert("RGB"); ImageDraw.Draw(im).text((4, 4), str(v)[:60], fill=(0, 0, 0)); tiles.append(im)
sh = Image.new("RGB", (len(VAR) * W, 3 * H), (255, 255, 255))
for i, im in enumerate(tiles): sh.paste(im, ((i // 3) * W, (i % 3) * H))
sh.save(os.path.join(HERE, "out", "fx_pole.png")); print(sh.size)
