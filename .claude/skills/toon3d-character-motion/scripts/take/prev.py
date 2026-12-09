"""prev.py -- studio preview of the take through the three film cameras (no set): fast check of poses, arcs and framing.
    python3 prev.py --step 4 [--a 0 --b 240] [--size 270x480] [--spp 16] [--tag x]  -> out/prev_<tag>.png (contact sheet)
"""
import sys, os, math, argparse
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); T3DIR = os.path.dirname(HERE)
sys.path.insert(0, T3DIR); sys.path.insert(0, HERE)
ap = argparse.ArgumentParser(); ap.add_argument("--step", type=int, default=4); ap.add_argument("--a", type=int, default=0); ap.add_argument("--b", type=int, default=240)
ap.add_argument("--size", default="270x480"); ap.add_argument("--spp", type=int, default=16); ap.add_argument("--tag", default="x"); ap.add_argument("--cols", type=int, default=10)
ap.add_argument("--cam", default=""); ap.add_argument("--frames", default=""); ap.add_argument("--threads", type=int, default=4)
a = ap.parse_args()
import bpy
from mathutils import Vector
import t3_studio as S, toon3d as T3, t3_motion as M, t3_face as FACE
import perf
W, H = [int(x) for x in a.size.split("x")]
S.reset(); sc = S.setup(res=(W, H), spp=a.spp, blur=False, threads=a.threads, denoise=False, noise=0.05); S.studio(); T3.set_env(size=0.86)
FACE.EXPR.setdefault("serious", dict(brow=(0.235, 0.39), eyes="oval", mouth="flat"))
FACE.EXPR.setdefault("soft", dict(brow=(0.36, 0.30), eyes="oval", mouth="flat", brow_th=0.08))
k = T3.Kong("kong", height=perf.KONG_H); k.give("cutter", "R"); k.give("phone", "L", on=False)
extra = perf.dress(k, None)
tk = perf.Take()
k.bake(lambda t: tk.pose(t), 1, perf.NF, fps=perf.FPS)
frames = [int(x) for x in a.frames.split(",")] if a.frames else list(range(a.a, a.b, a.step))
out = os.path.join(HERE, "out", "prev_" + a.tag); os.makedirs(out, exist_ok=True)
from PIL import Image, ImageDraw
tiles = []
for g in frames:
    f = g + 1; t = g / perf.FPS; sc.frame_set(f)
    shot = a.cam or perf.shot_of(t)
    loc, look, lens, foc = perf.camera_of(tk, shot, t)
    S.camera(tuple(loc), tuple(look), lens)
    perf.apply_props(k, extra, tk.props(t))
    fp = os.path.join(out, "g_%03d.png" % g)
    S.render(fp, [k], frame=f, border=True)
    im = Image.open(fp).convert("RGB"); ImageDraw.Draw(im).text((4, 4), "%s g%d t%.2f" % (shot, g, t), fill=(0, 0, 0)); tiles.append(im)
cols = a.cols; rows = (len(tiles) + cols - 1) // cols
sh = Image.new("RGB", (cols * W, rows * H), (255, 255, 255))
for i, im in enumerate(tiles): sh.paste(im, ((i % cols) * W, (i // cols) * H))
p = os.path.join(HERE, "out", "prev_%s.png" % a.tag); sh.save(p); print(p, sh.size)
