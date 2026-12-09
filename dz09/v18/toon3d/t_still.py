import sys, os, time, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import t3_studio as S, toon3d as T3
S.reset(); sc = S.setup(res=(720, 1280), spp=int(os.environ.get("SPP","24")), blur=False, denoise=os.environ.get("DN","1")=="1"); S.studio()
t = time.time(); k = T3.Kong("kong"); k.give("cutter", "R"); print("build", time.time() - t)
import turnaround as TA
P = TA.sheet_pose()
k.pose(P, frame=1)
ang = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
a = math.radians(ang); d = 4.2
S.camera((d * math.sin(a), -d * math.cos(a), 1.0), (0, 0, 0.93), 50)
T3.set_env(size=0.85)
print("render", S.render("out/_still_%03d.png" % int(ang), [k], frame=1))
