import sys, os
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
import t3_studio as S, toon3d as T3, perf
S.reset(); sc = S.setup(res=(270, 480), spp=8, blur=False, threads=4); S.studio()
k = T3.Kong("kong", height=perf.KONG_H); tk = perf.Take(); k.bake(lambda t: tk.pose(t), 1, 60)
for g in (10, 40):
    f = g + 1; t = g / 24.0; sc.frame_set(f)
    loc, look, lens, foc = perf.camera_of(tk, "A", t); cam = S.camera(tuple(loc), tuple(look), lens); bpy.context.view_layer.update()
    hd = k.world("head", T3.HEAD_C, f); ft = k.world("foot.L", (0.086, 0, 0), f)
    print(g, "cam", tuple(round(x, 2) for x in loc), "look", tuple(round(x, 2) for x in look), "head", tuple(round(x, 2) for x in hd), "foot", tuple(round(x, 2) for x in ft),
          "pel", tuple(round(x, 2) for x in tk.pel_world(t)), "scr head", tuple(round(x, 3) for x in w2c(sc, cam, hd)), "scr foot", tuple(round(x, 3) for x in w2c(sc, cam, ft)), "arm scale", tuple(k.arm.scale), k.scale)
