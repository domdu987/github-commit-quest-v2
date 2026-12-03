"""cast_proof.py -> cast_sheet.png, lineup.png (studio proofs of the cast, the settings of ../turnaround.py).

    python3 cast_proof.py sheet [crew driver extra_rider]     # one row per character: puppet crops | front | 3/4 | side | action | 4 faces
    python3 cast_proof.py lineup                               # Kong + cast side by side, true relative scale
"""
import sys, os, math, time, json
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, T)
import bpy
import numpy as np
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
import t3_studio as S, toon3d as T3, cast3d as C3, cast_face as CF

OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
FR = os.path.join(HERE, "ref", "frames")
FONT = lambda s: ImageFont.truetype(T3.FONT, s)
BGC = S.BG
ROWS = {
    "crew": dict(title="YOUNG RESCUE WORKER (\"crew\" / junior; calls \"Phi Kong!\" in S17, is bitten in S21)", action=("action: S17 call + wave", C3.pose_call, 20),
                 crops=[("hook_17_S17_1.png", (150, 430, 510, 1110), "puppet, S17"), ("hook_23_S23_1.png", (150, 150, 700, 900), "puppet, S23")],
                 faces=[("neutral", "neutral", 0, 0), ("call (S17)", "call", 3, 0), ("worried", "worried", 0, 25), ("scared (S21-24)", "scared", 3, -25)]),
    "driver": dict(title="ZOMBIE DRIVER (seated behind the windscreen S18 / S20; out of the car with fangs S21-S24: one character)", action=("action: S21 lunge + bite", C3.pose_lunge, 55), aim=(0.0, -0.22),
                   crops=[("hook_18_S18_1.png", (110, 380, 530, 830), "puppet, S18"), ("hook_21_S21_0.png", (20, 200, 660, 1280), "puppet, S21")],
                   faces=[("slack (S18)", "slack", 0, 0), ("head lift (S20)", "lift", 0, 0), ("snarl (S21 lunge)", "snarl", 0, 25), ("bite (S21-24)", "bite", 0, -25)]),
    "extra_rider": dict(title="EXTRA, low-detail build (sample: the delivery rider of S04; 9 more colour / hair variants in cast3d.EXTRAS)", action=("pose: startled (guard)", C3.pose_scared, 25),
                        crops=[("hook_04_S04_2.png", (150, 560, 380, 1000), "puppet, S04"), ("hook_05_S05_1.png", (330, 780, 720, 1280), "puppets, S05")],
                        faces=[("neutral", "neutral", 0, 0), ("worried", "worried", 0, 0), ("scared", "scared", 0, 25), ("neutral, 3/4", "neutral", 0, -35)]),
}
PW, AW, PH, CW, FT = 330, 400, 700, 300, 235          # body panel, action panel, row height, crop column, face tile
LENS, DIST = 220.0, 14.0


def setup(res):
    S.reset(); sc = S.setup(res=res, spp=96, blur=False, denoise=True, noise=0.01); S.studio(); T3.set_env(size=0.85)
    return sc


def body_shot(a, f, ang, res, path, zc=0.90, aim=(0.0, 0.0)):
    sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = res
    r = math.radians(ang)
    S.camera((aim[0] + DIST * math.sin(r), aim[1] - DIST * math.cos(r), zc + 0.25), (aim[0], aim[1], zc), LENS)
    c0 = time.process_time(); t0 = time.time(); S.render(path, [a], frame=f)
    return time.time() - t0, time.process_time() - c0


def face_shot(a, f, ang, path):
    sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = FT, FT
    hc = a.world("head", T3.HEAD_C, f) + Vector((0, 0, 0.035 * a.scale)); r = math.radians(ang); d = 6.0
    S.camera((hc.x + d * math.sin(r), hc.y - d * math.cos(r), hc.z + 0.2), tuple(hc), 335)
    c0 = time.process_time(); t0 = time.time(); S.render(path, [a], frame=f)
    return time.time() - t0, time.process_time() - c0


def fit(im, w, h, bg=(32, 34, 44)):
    k = min(w / im.size[0], h / im.size[1]); im = im.resize((max(1, int(im.size[0] * k)), max(1, int(im.size[1] * k))), Image.LANCZOS)
    p = Image.new("RGB", (w, h), bg); p.paste(im, ((w - im.size[0]) // 2, (h - im.size[1]) // 2)); return p


def sheet(names):
    setup((PW, PH)); cost = []
    acts = {n: C3.Figure(n.replace("extra_", ""), n) for n in names}
    W = CW + 3 * PW + AW + 2 * FT; HEAD = 64; RH = PH + 40
    sh = Image.new("RGB", (W, HEAD + RH * len(names)), (255, 255, 255)); dr = ImageDraw.Draw(sh)
    dr.text((14, 8), "DEAD ZONE 09 - hook cast in the true-3D toon style (v18/toon3d/cast): the 2.5D puppet of the approved hook | 3D front | 3/4 | side | action pose | expressions", font=FONT(21), fill=(20, 20, 20))
    dr.text((14, 36), "studio light and render settings of Kong's turnaround; every figure framed alone (not to relative scale: see lineup.png)", font=FONT(16), fill=(90, 90, 90))
    for ri, n in enumerate(names):
        a = acts[n]; R = ROWS[n]; y0 = HEAD + ri * RH
        for o in acts.values(): o.hide(o is not a)
        dr.rectangle([0, y0, W, y0 + 38], fill=(30, 30, 34)); dr.text((12, y0 + 8), R["title"] + "   [%.3f m; Kong 1.793 m]" % a.height, font=FONT(19), fill=(255, 255, 255))
        y = y0 + 40
        ch = (PH - 6) // 2
        for ci, (fn, box, lab) in enumerate(R["crops"]):
            im = fit(Image.open(os.path.join(FR, fn)).convert("RGB").crop(box), CW - 6, ch); sh.paste(im, (3, y + ci * (ch + 6)))
            dr.text((10, y + ci * (ch + 6) + 6), lab, font=FONT(15), fill=(255, 230, 90))
        zc = 0.90 * a.height / 1.80 + 0.03
        f = 1; a.pose(C3.neutral_pose(a), frame=f)
        for vi, (lab, ang) in enumerate((("3D front", 0), ("3D 3/4", 40), ("3D side", 90))):
            fp = os.path.join(OUT, "sheet_%s_%s.png" % (n, lab.split()[-1].replace("/", ""))); cost.append((n, lab) + body_shot(a, f, ang, (PW, PH), fp, zc))
            x = CW + vi * PW; sh.paste(Image.open(fp).convert("RGB"), (x, y)); dr.text((x + 10, y + 6), lab, font=FONT(16), fill=(20, 20, 20))
        lab, pf, ang = R["action"]; f = 2; a.pose(pf(a), frame=f)
        fp = os.path.join(OUT, "sheet_%s_action.png" % n); cost.append((n, "action") + body_shot(a, f, ang, (AW, PH), fp, zc, R.get("aim", (0.0, 0.0))))
        x = CW + 3 * PW; sh.paste(Image.open(fp).convert("RGB"), (x, y)); dr.text((x + 10, y + 6), lab, font=FONT(16), fill=(20, 20, 20))
        for fi, (lab, ex, mo, ang) in enumerate(R["faces"]):
            f = 10 + fi; P = C3.neutral_pose(a, ex); P["face"]["mouth"] = mo
            if ex == "slack": P = C3.pose_slumped(a)
            a.pose(P, frame=f)
            fp = os.path.join(OUT, "sheet_%s_face%d.png" % (n, fi)); cost.append((n, "face " + ex) + face_shot(a, f, ang, fp))
            x = CW + 3 * PW + AW + (fi % 2) * FT; yy = y + (fi // 2) * (PH // 2)
            dr.rectangle([x, yy, x + FT, yy + PH // 2], fill=BGC); sh.paste(Image.open(fp).convert("RGB"), (x, yy + 70)); dr.text((x + 8, yy + 34), lab, font=FONT(17), fill=(20, 20, 20))
    sh.save(os.path.join(HERE, "cast_sheet.png"))
    json.dump([dict(char=c[0], view=c[1], wall_s=round(c[2], 2), cpu_s=round(c[3], 2)) for c in cost], open(os.path.join(OUT, "sheet_cost.json"), "w"), indent=1)
    print("cast_sheet", sh.size, "mean wall s %.1f, mean CPU s %.1f over %d stills" % (np.mean([c[2] for c in cost]), np.mean([c[3] for c in cost]), len(cost)))


LINE = [("kong", None, "KONG"), ("crew", "crew", "YOUNG RESCUE WORKER"), ("driver", "driver", "ZOMBIE DRIVER"), ("rider", "extra_rider", "EXTRA (rider)"), ("woman", "extra_office_woman", "EXTRA (office woman)")]


def lineup():
    RW, RH = 2160, 1180; setup((RW, RH)); sc = bpy.context.scene
    acts = []; dx = 0.80; x0 = -dx * (len(LINE) - 1) / 2
    for i, (nm, spec, lab) in enumerate(LINE):
        a = T3.Kong("kong") if spec is None else C3.Figure(nm, spec)
        a.place((x0 + i * dx, 0, 0)); a.pose(T3.rest_pose() if spec is None else C3.neutral_pose(a), frame=1); acts.append(a)
    width = dx * len(LINE) + 0.25; d = 24.0
    S.camera((0, -d, 1.15), (0, 0, 0.95), 36.0 * d / width)
    fp = os.path.join(OUT, "lineup_raw.png"); c0 = time.process_time(); t0 = time.time(); S.render(fp, acts, frame=1); wall, cpu = time.time() - t0, time.process_time() - c0
    from bpy_extras.object_utils import world_to_camera_view as w2c
    dg = bpy.context.evaluated_depsgraph_get(); info = []
    im = Image.open(fp).convert("RGB"); dr = ImageDraw.Draw(im)
    Y = lambda z, x=0.0: (1 - w2c(sc, sc.camera, Vector((x, 0, z))).y) * RH
    Xp = lambda x, z=0.0: w2c(sc, sc.camera, Vector((x, 0, z))).x * RW
    for i, ((nm, spec, lab), a) in enumerate(zip(LINE, acts)):
        zmax = 0.0
        for o in [a.body, a.hair] + ([a.pack] if getattr(a, "pack", None) else []):
            oe = o.evaluated_get(dg); me = oe.to_mesh(); zmax = max(zmax, max((oe.matrix_world @ v.co).z for v in me.vertices)); oe.to_mesh_clear()
        x = x0 + i * dx; hcz = (a.arm.matrix_world @ (a.Dlog[1]["head"] @ Vector(T3.HEAD_C)))
        info.append(dict(name=nm, spec=spec or "T3.Kong", height_m=round(zmax, 4), head_c_px=[round(Xp(x, hcz.z), 2), round(Y(hcz.z, x), 2)],
                         head_r_px=round((getattr(a, "R", T3.HEAD_R) * a.scale) * RW / width, 2), px_per_m=round(RW / width, 2)))
        xa, xb = Xp(x - 0.36), Xp(x + 0.36); yt = Y(zmax, x)
        dr.line([(xa, yt), (xb, yt)], fill=(210, 60, 60), width=2)
        dr.text((xa, yt - 44), "%.2f m" % zmax, font=FONT(22), fill=(190, 40, 40)); dr.text((xa + 108, yt - 40), "(%.1f %% of Kong)" % (100 * zmax / info[0]["height_m"]), font=FONT(17), fill=(120, 80, 80))
        tw = dr.textlength(lab, font=FONT(22)); dr.text((Xp(x) - tw / 2, RH - 62), lab, font=FONT(22), fill=(20, 20, 20))
    yk = Y(info[0]["height_m"]); dr.line([(0, yk), (RW, yk)], fill=(230, 170, 170), width=1)
    dr.text((14, 10), "DEAD ZONE 09 - hook cast, true-3D toon, neutral pose, true relative scale (model metres; red: soles to the top of the hair; faint line = Kong, 1.793 m in his A-stance)", font=FONT(22), fill=(20, 20, 20))
    im.save(os.path.join(HERE, "lineup.png"))
    json.dump(dict(actors=info, wall_s=round(wall, 2), cpu_s=round(cpu, 2), res=[RW, RH]), open(os.path.join(OUT, "lineup.json"), "w"), indent=1)
    print("lineup", im.size, "wall %.1f s, CPU %.1f s" % (wall, cpu), [(i["name"], i["height_m"]) for i in info])


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "sheet"
    if cmd == "sheet": sheet(sys.argv[2:] or ["crew", "driver", "extra_rider"])
    elif cmd == "lineup": lineup()
