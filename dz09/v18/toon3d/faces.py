"""faces.py -> faces.png: every expression, blink, lip-sync mouths, gaze and the decal under head turns, rendered on the 3D head."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from PIL import Image, ImageDraw, ImageFont
import t3_studio as S, toon3d as T3, t3_face as FACE

HERE = os.path.dirname(os.path.abspath(__file__))
T = 330


def main():
    S.reset(); sc = S.setup(res=(T, T), spp=96, blur=False, denoise=True, noise=0.01); S.studio(); T3.set_env(size=0.85)
    k = T3.Kong("kong")
    rows = []
    rows.append(("expressions", [(e, dict(face=dict(expr=e))) for e in FACE.EXPRS]))
    rows.append(("blink / gaze", [("open", dict(face=dict(expr="determined"))), ("blink half", dict(face=dict(expr="determined", blink=1))), ("blink shut", dict(face=dict(expr="determined", blink=2))),
                                  ("gaze left", dict(face=dict(expr="neutral", gaze=(1, 0)))), ("gaze right", dict(face=dict(expr="neutral", gaze=(-1, 0)))), ("gaze down", dict(face=dict(expr="neutral", gaze=(0, -1))))]))
    rows.append(("lip sync 0-4 (neutral), shouting + 4", [("mouth %d" % m, dict(face=dict(expr="neutral", mouth=m))) for m in range(5)] + [("shouting, mouth 4", dict(face=dict(expr="shouting", mouth=4)))]))
    rows.append(("head yaw (decal with the face cheat)", [("yaw %d" % y, dict(face=dict(expr="determined"), head=(0, y, 0))) for y in (20, 40, 60, 90, 130, 180)]))
    rows.append(("head pitch / tilt, 3/4 camera", [("nod down 25", dict(face=dict(expr="neutral"), head=(25, 0, 0))), ("look up 25", dict(face=dict(expr="neutral"), head=(-25, 0, 0))), ("tilt 20", dict(face=dict(expr="guilty"), head=(8, 0, 20))),
                                                   ("cam 35 left", dict(face=dict(expr="alarmed"), cam=35)), ("cam 60 right", dict(face=dict(expr="tired"), cam=-60)), ("cam high 30", dict(face=dict(expr="shouting"), camz=1.4))]))
    font = ImageFont.truetype(os.path.join(T3.PROJ, "fonts", "WorkSans-Black.ttf"), 20)
    sheet = Image.new("RGB", (T * 6, (T + 34) * len(rows) + 50), (255, 255, 255)); dr = ImageDraw.Draw(sheet)
    dr.text((12, 10), "Kong face decal on the 3D head: expressions, blink, gaze, lip sync, head turns", font=font, fill=(20, 20, 20))
    hz = T3.HEAD_C[2] + 0.03
    for r, (title, tiles) in enumerate(rows):
        for c, (lab, pd) in enumerate(tiles):
            P = T3.rest_pose(); P["face"] = dict(P["face"], **pd.get("face", {}))
            if "head" in pd: P["head"] = pd["head"]
            f = r * 10 + c + 1; k.pose(P, frame=f)
            a = math.radians(pd.get("cam", 0)); d = 6.0
            S.camera((d * math.sin(a), -d * math.cos(a), hz + pd.get("camz", 0.0) * 2.5), (0, 0, hz), 300)
            fp = os.path.join(HERE, "out", "_face.png"); S.render(fp, [k], frame=f)
            y = 50 + r * (T + 34); sheet.paste(Image.open(fp).convert("RGB"), (c * T, y + 30)); dr.text((c * T + 8, y + 4), lab, font=font, fill=(20, 20, 20))
    sheet.save(os.path.join(HERE, "faces.png")); print("faces", sheet.size)


if __name__ == "__main__":
    main()
