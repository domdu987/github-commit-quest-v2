import sys, os, math
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); FB = os.path.join(HERE, "..", "..", "film_b"); sys.path.insert(0, FB)
import numpy as np, bpy
import perf
tk = perf.Take(); fpx = 28.0 / 36.0 * 1280
def cam(g):
    loc, look, lens, foc = perf.camera_of(tk, "C", g / 24.0); d = look - loc
    return loc, math.atan2(d.y, d.x), math.atan2(d.z, math.hypot(d.x, d.y)), lens
for a, b in ((173, 239), (200, 201), (173, 174), (238, 239)):
    la, ya, pa, _ = cam(a); lb, yb, pb, _ = cam(b)
    print("shot C camera g%d->g%d: position moves %.3f units, pan %.3f deg = about %.1f px, tilt %.3f deg = about %.1f px" % (a, b, (lb - la).length, math.degrees(yb - ya), abs(yb - ya) * fpx, math.degrees(pb - pa), abs(pb - pa) * fpx))
def exr(g):
    im = bpy.data.images.load(os.path.join(HERE, "out1", "pers", "f_%04d.tmp0_set_rgb.exr" % (g + 1))); w, h = im.size
    a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h, w, 4)[::-1, :, :3]
E_ = {g: exr(g) for g in (200, 201, 202, 203)}
for a, b in ((200, 201), (201, 202), (202, 203)):
    A, B_ = E_[a], E_[b]; d = np.abs(A - B_).max(-1); ref = np.maximum(np.maximum(A, B_).max(-1), 0.02); rel = d / ref
    print("set pass (linear, denoised, before post) g%d vs g%d: pixels changing by >10 %%: %.1f %%, >25 %%: %.1f %%, >50 %%: %.1f %%; per 160-row band, top to bottom, >10 %%:" % (a, b, (rel > 0.10).mean() * 100, (rel > 0.25).mean() * 100, (rel > 0.5).mean() * 100), [round(float((rel[i * 160:(i + 1) * 160] > 0.10).mean() * 100)) for i in range(8)])
# animated set lights: energies at g200..203 are not readable without the scene; listed from the code instead (expressway.py: fire_light, beacons 2.5 Hz, hazards 1.5 Hz; beauty6.py: rain-ripple driver frame * 0.37 on the road)
