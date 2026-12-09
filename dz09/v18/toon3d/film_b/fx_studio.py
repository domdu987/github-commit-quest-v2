"""film_b/fx_studio.py -- studio proofs for the shot-B fixes (no set; seconds per tile).

    python3 fx_studio.py arm    [--tag x]     sleeve: left arm raised 0 / 45 / 90 / 135 deg forward and sideways + the phone pose, front and 3/4
    python3 fx_studio.py phone  [--tag x]     the phone-at-the-ear pose from 6 cameras + numbers (elbow, wrist bend, gap)
    python3 fx_studio.py head   [--tag x]     head turned 0 .. 60 deg from the lens to both sides, talking mouths (hair shape, face in the disc)
-> out/fx_<mode>_<tag>.png
"""
import sys, os, math, argparse
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); T3DIR = os.path.dirname(HERE)
sys.path.insert(0, T3DIR); sys.path.insert(0, HERE)
ap = argparse.ArgumentParser(); ap.add_argument("mode"); ap.add_argument("--tag", default="a"); ap.add_argument("--size", default="400x520"); ap.add_argument("--spp", type=int, default=48)
a = ap.parse_args()
import bpy
from mathutils import Vector, Matrix
from PIL import Image, ImageDraw, ImageFont
import t3_studio as S, toon3d as T3, t3_motion as M, t3_face as FACE
W, H = [int(x) for x in a.size.split("x")]
S.reset(); sc = S.setup(res=(W, H), spp=a.spp, blur=False, threads=4, denoise=True, noise=0.02); S.studio(); T3.set_env(size=0.86)
FACE.EXPR.setdefault("serious", dict(brow=(0.235, 0.39), eyes="oval", mouth="flat"))
FACE.EXPR.setdefault("soft", dict(brow=(0.36, 0.30), eyes="oval", mouth="flat", brow_th=0.08))
k = T3.Kong("kong"); k.give("cutter", "R"); ph = k.give("phone", "L", on=(a.mode != "arm"))
font = ImageFont.truetype(os.path.join(T3.PROJ, "fonts", "WorkSans-Black.ttf"), 17)
OUT = os.path.join(HERE, "out"); tiles = []; fno = [0]


def cam(az, el=4.0, d=5.2, look=(0.0, 0.0, 1.28), lens=85):
    """camera az degrees to the character's LEFT of straight in front, el degrees above the look point."""
    A = math.radians(az); E = math.radians(el); L = Vector(look)
    S.camera(tuple(L + Vector((math.sin(A) * math.cos(E), -math.cos(A) * math.cos(E), math.sin(E))) * d), tuple(L), lens)


def shot(label, P):
    fno[0] += 1; f = fno[0]; k.pose(P, frame=f)
    fp = os.path.join(OUT, "_fx_tile.png"); S.render(fp, [k], frame=f, border=True)
    im = Image.open(fp).convert("RGB"); d = ImageDraw.Draw(im); d.rectangle([0, 0, W, 24], fill=(255, 255, 255)); d.text((6, 2), label, font=font, fill=(20, 20, 20)); tiles.append(im)


def sheet(cols):
    rows = (len(tiles) + cols - 1) // cols; sh = Image.new("RGB", (cols * W, rows * H), (255, 255, 255))
    for i, im in enumerate(tiles): sh.paste(im, ((i % cols) * W, (i // cols) * H))
    p = os.path.join(OUT, "fx_%s_%s.png" % (a.mode, a.tag)); sh.save(p); print(p, sh.size)


def base():
    P = T3.rest_pose(); P["armR"] = T3.arm_fk(4, 12, 12, side=-1); P["face"] = dict(expr="soft", mouth=0, blink=0, gaze=(0.0, 0.0)); return P


def phone_pose(mouth=3, head=(0.0, 0.0, 0.0)):
    P = base(); P["head"] = head; P["face"]["mouth"] = mouth
    M.phone_to_ear(P, 10.0, t0=0.0, up=0.5, hold=None, side="L")
    return P


if a.mode == "arm":
    for view, az in (("front", 0.0), ("3/4", 40.0)):
        for kind in ("fwd", "side"):
            for ang in (0, 45, 90, 135):
                P = base(); P["armL"] = T3.arm_fk(fwd=ang, out=6, elbow=8, side=1) if kind == "fwd" else T3.arm_fk(fwd=0, out=max(ang, 6), elbow=8, side=1)
                cam(az, 4.0, 5.2, (0.10, 0.0, 1.30), 105); shot("%s  arm %s %d" % (view, kind, ang), P)
        k.give("phone", "L", on=True); cam(az, 4.0, 5.2, (0.10, 0.0, 1.30), 105); shot("%s  phone at ear" % view, phone_pose()); k.give("phone", "L", on=False)
    sheet(9)
elif a.mode == "phone":
    P = phone_pose()
    D = k.solve(P); r = k.rest
    def wp(b): return D[b] @ r[b]
    S_, E_, W_ = wp("upper_arm.L"), wp("forearm.L"), wp("hand.L")
    fa = (W_ - E_).normalized(); hz = -(D["hand.L"].to_3x3() @ Vector((0, 0, 1)))
    print("shoulder", tuple(round(x, 3) for x in S_), "elbow", tuple(round(x, 3) for x in E_), "wrist", tuple(round(x, 3) for x in W_))
    print("upper arm below horizontal %.1f deg, forearm from vertical %.1f deg, forearm length %.3f, wrist bend %.1f deg, reach err %s" % (
        math.degrees(math.asin(-(E_ - S_).normalized().z)), math.degrees(math.acos(fa.z)), (W_ - E_).length, math.degrees(fa.angle(hz)), k.reach))
    for lab, az, el, d, look, lens in (("front", 0, 3, 5.2, (0.05, 0, 1.30), 85), ("3/4 left 30", 30, 3, 5.2, (0.05, 0, 1.30), 85), ("3/4 left 45", 45, 3, 5.2, (0.05, 0, 1.30), 85),
                                        ("side 90", 90, 3, 5.2, (0, 0, 1.30), 85), ("back 3/4 135", 135, 3, 5.2, (0, 0, 1.30), 85), ("right 3/4 -40", -40, 3, 5.2, (0, 0, 1.30), 85),
                                        ("close 30", 30, 2, 5.2, (0.08, 0, 1.46), 150), ("close 45", 45, 2, 5.2, (0.08, 0, 1.46), 150), ("close 70", 70, 2, 5.2, (0.08, 0, 1.46), 150),
                                        ("close 30, head +14", 30, 2, 5.2, (0.08, 0, 1.46), 150), ("close 45, head +14", 45, 2, 5.2, (0.08, 0, 1.46), 150), ("close 45, head +40", 45, 2, 5.2, (0.08, 0, 1.46), 150)):
        Pq = P
        if "head +14" in lab: Pq = phone_pose(head=(0.0, 14.0, 0.0))
        if "head +40" in lab: Pq = phone_pose(head=(0.0, 40.0, 0.0), mouth=2)
        cam(az, el, d, look, lens); shot(lab, Pq)
    sheet(6)
elif a.mode == "head":
    k.give("phone", "L", on=False)
    for row, (mouth, expr) in enumerate(((0, "serious"), (4, "soft"))):
        for yaw in (-60, -45, -30, -15, 0, 15, 30, 45, 60):
            P = base(); P["head"] = (4.0, yaw, 0.0); P["face"] = dict(expr=expr, mouth=mouth, blink=0, gaze=(0.0, 0.0))
            cam(0, 2, 5.2, (0, 0, 1.52), 200); shot("head yaw %+d  m%d" % (yaw, mouth), P)
    for yaw, pitch, roll in ((-45, 18, -3), (-30, 18, -3), (30, 0, 6), (45, 0, 6), (45, -8, 0), (-45, -8, 0), (0, 20, 0), (0, -15, 0), (20, 10, 8)):
        P = base(); P["head"] = (pitch, yaw, roll); P["face"] = dict(expr="soft", mouth=2, blink=0, gaze=(0.6 if yaw > 0 else -0.6, 0.0))
        cam(0, 2, 5.2, (0, 0, 1.52), 200); shot("yaw %+d pitch %+d roll %+d" % (yaw, pitch, roll), P)
    sheet(9)
