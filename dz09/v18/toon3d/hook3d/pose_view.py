"""hook3d/pose_view.py -- quick studio proofs of the key poses in poses3d.py (no set; seconds per view): out/poses/<name>.png

    python3 pose_view.py kong_cutter kong_gauge crew_pry ...      # names of POSES below; no argument = all
Each sheet: front-left 3/4, side, front-right 3/4.
"""
import sys, os, math, time
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.dirname(HERE)
for p in (T, os.path.join(T, "cast"), os.path.join(T, "film_b"), HERE): sys.path.insert(0, p)
sys.path.append(os.path.abspath(os.path.join(T, "..", "..", "v10", "film")))
import bpy
from mathutils import Vector
from PIL import Image
import t3_studio as S, toon3d as T3, cast3d as C3, t3_face as FACE
import poses3d as PZ

OUT = os.path.join(HERE, "out", "poses"); os.makedirs(OUT, exist_ok=True)
POSES = {
    "kong_cutter": ("kong", lambda a: PZ.kong_cutter(10, 1.0), "cutter"),
    "kong_cutter_lo": ("kong", lambda a: PZ.kong_cutter(6, 0.3), "cutter"),
    "kong_gauge": ("kong", lambda a: PZ.kong_gauge(), "cutter"),
    "kong_idle": ("kong", lambda a: PZ.kong_phone_front(PZ.kong_idle_cutter("neutral", 1.0), 1.0), "cutter+phoneL"),
    "kong_call": ("kong", lambda a: PZ.kong_call("guilty"), "phoneR"),
    "kong_call_hand": ("kong", lambda a: PZ.open_hand(PZ.kong_call("guilty"), "L", 1.0), "phoneR"),
    "kong_pocket": ("kong", lambda a: PZ.kong_pocket(), "phoneL"),
    "kong_alarm": ("kong", lambda a: PZ.kong_alarm(100.0), ""),
    "kong_guard": ("kong", lambda a: PZ.kong_guard_step(1.0), ""),
    "crew_ready": ("crew", lambda a: PZ.crew_ready(a), ""),
    "crew_pry": ("crew", lambda a: PZ.crew_pry(a), ""),
    "crew_call": ("crew", lambda a: PZ.crew_call(a), ""),
    "crew_lean": ("crew", lambda a: PZ.crew_lean_in(a), ""),
    "crew_bitten": ("crew", lambda a: PZ.crew_bitten(a), ""),
    "drv_seated": ("driver", lambda a: PZ.drv_seated(a, 0.0), ""),
    "drv_lift": ("driver", lambda a: PZ.drv_seated(a, 1.0, 1.0), ""),
    "drv_bite": ("driver", lambda a: PZ.drv_bite(a), ""),
}
names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
names = [n for n in names if n in POSES] or list(POSES)
RES = (300, 480)
S.reset(); sc = S.setup(res=RES, spp=12, blur=False, denoise=False, noise=0.05); S.studio(); T3.set_env(size=0.85)
FACE.EXPR.setdefault("serious", dict(brow=(0.235, 0.39), eyes="oval", mouth="flat"))
acts = {}
def actor(nm):
    if nm not in acts:
        acts[nm] = T3.Kong("kong") if nm == "kong" else C3.Figure(nm, nm)
    return acts[nm]
for n in names:
    who, fn, props = POSES[n]; a = actor(who)
    for o in acts.values(): o.hide(o is not a)
    if who == "kong":
        a.give("cutter", "R", on="cutter" in props); a.give("phone", "R" if "phoneR" in props else "L", on="phone" in props)
    P = fn(a); P["root"] = (0.0, 0.0, 0.0, 0.0); P.setdefault("foot_space", "root")
    a.pose(P, frame=1); bpy.context.view_layer.update()
    ims = []
    for ang in (-40, -90, 40, 0):
        r = math.radians(ang); d = 14.0
        S.camera((d * math.sin(r), -d * math.cos(r), 1.15), (0.0, -0.1, 0.92), 200)
        path = os.path.join(OUT, "_tmp.png"); S.render(path, [a], frame=1); ims.append(Image.open(path).convert("RGB"))
    sh = Image.new("RGB", (RES[0] * len(ims), RES[1]))
    for i, im in enumerate(ims): sh.paste(im, (i * RES[0], 0))
    sh.save(os.path.join(OUT, n + ".png")); print("pose", n, flush=True)
