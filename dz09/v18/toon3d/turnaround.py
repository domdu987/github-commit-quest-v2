"""turnaround.py -> turnaround.png: the sheet's Kong beside our 3D Kong at front / 45 / side / back / back-45, same height."""
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import t3_studio as S, toon3d as T3

HERE = os.path.dirname(os.path.abspath(__file__))
PW, PH = 620, 1100
VIEWS = [("front", 0), ("45", 45), ("side", 90), ("back", 180), ("back-45", 225)]


def sheet_pose():
    P = T3.rest_pose()
    P["armR"] = T3.arm_fk(6, 13, 16, side=-1); P["armL"] = T3.arm_fk(-2, 10, 14, side=1)
    P["propR"] = (-4.0, 0.0, 0.0)
    return P


def main():
    S.reset(); sc = S.setup(res=(PW, PH), spp=96, blur=False, denoise=True, noise=0.01); S.studio(); T3.set_env(size=0.85)
    k = T3.Kong("kong"); k.give("cutter", "R"); k.pose(sheet_pose(), frame=1)
    out = []; cost = []
    d = 14.0; lens = 250.0; zc = 0.90
    def shot(ang, path):
        a = math.radians(ang)
        S.camera((d * math.sin(a), -d * math.cos(a), zc + 0.25), (0, 0, zc), lens)
        return S.render(path, [k], frame=1)
    for nm, ang in VIEWS:
        fp = os.path.join(HERE, "out", "turn_%s.png" % nm); cost.append(shot(ang, fp)); out.append(Image.open(fp).convert("RGB"))
    # variant: the brief's black long sleeves, front
    k.hide(True)
    k2 = T3.Kong("kong_b", sleeves="black"); k2.give("cutter", "R"); k2.pose(sheet_pose(), frame=1)
    fp = os.path.join(HERE, "out", "turn_black.png")
    a = 0.0; S.camera((0, -d, zc + 0.25), (0, 0, zc), lens); S.render(fp, [k2], frame=1); var = Image.open(fp).convert("RGB")
    # pixel rows of z = 0 and z = 1.80 at the figure (for the same-height sheet crop)
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    y0 = (1 - world_to_camera_view(sc, sc.camera, Vector((0, 0, 0))).y) * PH; y1 = (1 - world_to_camera_view(sc, sc.camera, Vector((0, 0, T3.H_TOTAL))).y) * PH
    ref = Image.open(os.path.join(HERE, "ref", "kong_sheet.png")).convert("RGB")
    arr = np.asarray(ref).astype(int); dm = np.abs(arr - arr[2, 2]).sum(2) > 60
    ys = np.where(dm[:, :190].any(1))[0]; top, bot = ys.min(), ys.max()
    sc_ = (y0 - y1) / float(bot - top)
    r2 = ref.resize((int(ref.size[0] * sc_), int(ref.size[1] * sc_)), Image.LANCZOS)
    pan = Image.new("RGB", (PW, PH), S.BG); pan.paste(r2, ((PW - r2.size[0]) // 2 - 10, int(round(y1 - top * sc_))))
    font = ImageFont.truetype(os.path.join(T3.PROJ, "fonts", "WorkSans-Black.ttf"), 30)
    small = ImageFont.truetype(os.path.join(T3.PROJ, "fonts", "WorkSans-Black.ttf"), 20)
    panels = [("sheet (uploads/character_sheet.webp)", pan)] + [("3D " + nm, im) for (nm, a), im in zip(VIEWS, out)] + [("variant: black long sleeves", var)]
    W = PW * len(panels); sheet = Image.new("RGB", (W, PH + 90), (255, 255, 255)); dr = ImageDraw.Draw(sheet)
    for i, (lab, im) in enumerate(panels):
        sheet.paste(im, (i * PW, 90)); dr.text((i * PW + 16, 46), lab, font=small, fill=(20, 20, 20))
        dr.line([(i * PW, 90 + y1), ((i + 1) * PW, 90 + y1)], fill=(210, 60, 60), width=1); dr.line([(i * PW, 90 + y0), ((i + 1) * PW, 90 + y0)], fill=(210, 60, 60), width=1)
    dr.text((16, 6), "DEAD ZONE 09 - Kong, true-3D toon model (v18/toon3d) vs the sheet, same height (red lines: soles and hair top, 1.80 m)", font=font, fill=(20, 20, 20))
    sheet.save(os.path.join(HERE, "turnaround.png")); print("turnaround", sheet.size, "render s", [round(c, 1) for c in cost])


if __name__ == "__main__":
    main()
