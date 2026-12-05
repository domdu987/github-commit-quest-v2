import sys, os
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import perf
tk = perf.Take(); st = tk.st
print("events", {k: round(v, 3) for k, v in st.ev.items()})
for g in list(range(24, 50, 3)) + list(range(110, 172, 4)) + list(range(204, 240, 3)):
    t = g / 24.0; p = tk.pel_world(t); P = tk.pose(t)
    print(g, round(t, 2), perf.shot_of(t), "pel %.2f %.2f" % (p.x, p.y), "yaw %.0f" % st.yaw(t + perf.T0), "face", P["face"], "head", tuple(round(x, 1) for x in P["head"]))
