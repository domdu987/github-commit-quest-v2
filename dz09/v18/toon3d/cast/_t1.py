import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import bpy
import t3_studio as S, toon3d as T3, cast3d as C3
from PIL import Image
S.reset(); sc = S.setup(res=(420, 740), spp=32, blur=False, denoise=True, noise=0.03); S.studio(); T3.set_env(size=0.85)
names = sys.argv[1:] or ["crew", "driver"]
acts = [C3.Figure(n, n) for n in names]
ims = []
for a in acts:
    print(a.name, "h_model %.4f scale %.4f height %.3f" % (a.h_model, a.scale, a.height))
    for o in acts: o.hide(o is not a)
    for i, (P, ang) in enumerate(((C3.neutral_pose(a), 0), (C3.neutral_pose(a), 50), (C3.neutral_pose(a), 90), (C3.ACTION.get(a.spec_name, C3.pose_scared)(a), 30))):
        f = i + 1; a.pose(P, frame=f)
        r = math.radians(ang); d = 14.0
        S.camera((d * math.sin(r), -d * math.cos(r), 1.15), (0, 0, 0.90), 250)
        fp = os.path.join(HERE, "out", "_t1.png"); t = time.time(); S.render(fp, [a], frame=f); print("render s", round(time.time() - t, 1))
        ims.append(Image.open(fp).convert("RGB"))
W = sum(i.size[0] for i in ims); sh = Image.new("RGB", (W, 740)); x = 0
for i in ims: sh.paste(i, (x, 0)); x += i.size[0]
sh.save(os.path.join(HERE, "out", "_t1_sheet.png")); print(sh.size)
