"""DEAD ZONE 09 hook, 3D version: conform of the animated draft and its contact sheets (plain python3 + ffmpeg, no Blender).

  python3 conform3d.py part1            # S01-S06 (g0-302): hook3d_draft_v1_part1.mp4 + draft_v1_part1_sheet.png
  python3 conform3d.py full             # all 1,280 frames: hook3d_draft_v1.mp4 + draft_v1_sheet.png (48 cells, 2 per shot)
  python3 conform3d.py strips           # rev/strip_<shot>.jpg: 8 frames per shot, the 3D draft above the approved puppet film
  options: --src out/draft_v1_360x640   --hold (full only: a frame that is not rendered yet is replaced by the nearest rendered
           frame of the same shot, or by the staging key frame, and listed)

Picture: the draft frames, scaled to 720x1280 with lanczos, the v4 captions burnt in (a copy of v10/film/captions_ohm.ass: spoken
lines only, no title line, no logo). Sound: the audio stream of the approved v4 film copied bit for bit (so the loudness is the
same by construction). 24 fps, H.264 CRF 15, yuv420p, faststart.
"""
import os, sys, json, subprocess, shutil
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
V4 = os.path.join(P, "v10", "film", "DZ09_EP1_hook_916_v4.mp4")
ASS_SRC = os.path.join(P, "v10", "film", "captions_ohm.ass")
PUPPET = os.path.join(P, "v10", "film", "out", "final_720x1280", "comp_notitle", "f_%04d.png")
FONTS = os.path.join(P, "fonts")
FPS = 24
SHOTS = [("S01", 0, 81), ("S02", 81, 138), ("S03", 138, 181), ("S04", 181, 223), ("S05", 223, 266), ("S06", 266, 303), ("S07", 303, 346),
         ("S08", 346, 389), ("S09", 389, 421), ("S10", 421, 457), ("S11", 457, 532), ("S12", 532, 599), ("S13", 599, 656), ("S14", 656, 695),
         ("S15", 695, 728), ("S16", 728, 802), ("S17", 802, 831), ("S18", 831, 903), ("S19", 903, 967), ("S20", 967, 1043), ("S21", 1043, 1087),
         ("S22", 1087, 1114), ("S23", 1114, 1147), ("S24", 1147, 1280)]


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


SRC = os.path.join(HERE, arg("--src", "out/draft_v1_360x640"))


def fpath(g):
    return os.path.join(SRC, "f_%04d.png" % (g + 1))


def ass_copy():
    """the v4 caption file without any Title dialogue line (v4 has none; this guards against a later change of the source)."""
    dst = os.path.join(HERE, "captions_v4_notitle.ass")
    lines = open(ASS_SRC, encoding="utf-8").read().split("\n")
    keep = [l for l in lines if not (l.startswith("Dialogue:") and l.split(",")[3].strip() != "Cap")]
    open(dst, "w", encoding="utf-8").write("\n".join(keep))
    n = sum(1 for l in keep if l.startswith("Dialogue:"))
    print("captions: %d spoken lines, %d lines dropped" % (n, len(lines) - len(keep)))
    return dst


def font(size):
    for nm in ("WorkSans-Black.ttf", "Kanit_900Black.ttf"):
        p = os.path.join(FONTS, nm)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def encode(frames_dir, n, out):
    ass = ass_copy()
    dur = n / FPS
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-start_number", "1", "-i", os.path.join(frames_dir, "f_%04d.png"),
           "-i", V4, "-frames:v", str(n), "-vf", "scale=720:1280:flags=lanczos,ass=%s:fontsdir=%s" % (ass, FONTS),
           "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-tune", "animation", "-pix_fmt", "yuv420p",
           "-c:a", "copy", "-t", "%.4f" % dur, "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    pr = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-show_entries", "stream=codec_name,width,height,r_frame_rate,nb_read_frames,duration",
                         "-of", "compact", out], capture_output=True, text=True).stdout.strip()
    print("wrote", out); print(pr)


def loud(path, t=None):
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-i", path] + (["-t", "%.4f" % t] if t else []) + ["-map", "0:a", "-af", "ebur128=peak=true", "-f", "null", "-"]
    e = subprocess.run(cmd, capture_output=True, text=True).stderr
    tail = e[e.rfind("Summary:"):]
    I = [l for l in tail.split("\n") if l.strip().startswith("I:")]; tp = [l for l in tail.split("\n") if l.strip().startswith("Peak:")]
    return (I[0].strip() if I else "?") + "  " + (tp[0].strip() if tp else "?")


def cell(g, w, h, label):
    im = Image.open(fpath(g)).convert("RGB").resize((w, h), Image.LANCZOS)
    d = ImageDraw.Draw(im); f = font(max(14, w // 11))
    d.rectangle((0, 0, w, f.size + 8), fill=(0, 0, 0)); d.text((6, 2), label, font=f, fill=(255, 235, 120))
    return im


def sheet(rows, out, w, h, gap=4):
    """rows: list of lists of (g, label)."""
    ncol = max(len(r) for r in rows)
    S = Image.new("RGB", (ncol * (w + gap) + gap, len(rows) * (h + gap) + gap), (18, 18, 22))
    for j, r in enumerate(rows):
        for i, (g, label) in enumerate(r):
            S.paste(cell(g, w, h, label), (gap + i * (w + gap), gap + j * (h + gap)))
    S.save(out); print("wrote", out, S.size)


def part1():
    n = 303
    miss = [g for g in range(n) if not os.path.exists(fpath(g))]
    if miss:
        print("part1 not ready: %d frames missing" % len(miss), miss[:12]); return 1
    encode(SRC, n, os.path.join(HERE, "hook3d_draft_v1_part1.mp4"))
    print("loudness part1:", loud(os.path.join(HERE, "hook3d_draft_v1_part1.mp4")), "| v4 same span:", loud(V4, n / FPS))
    rows = []
    for nm, a, b in SHOTS[:6]:
        gs = [a + round((b - 1 - a) * k / 3.0) for k in range(4)]
        rows.append([(g, "%s g%d" % (nm, g)) for g in gs])
    sheet(rows, os.path.join(HERE, "draft_v1_part1_sheet.png"), 360, 640)
    return 0


def full():
    hold = "--hold" in sys.argv
    have = [os.path.exists(fpath(g)) for g in range(1280)]
    miss = [g for g in range(1280) if not have[g]]
    src = SRC; held = {}
    if miss:
        if not hold:
            print("full not ready: %d frames missing (use --hold to fill them with held frames)" % len(miss), miss[:12]); return 1
        src = os.path.join(HERE, "out", "_conform_tmp"); shutil.rmtree(src, ignore_errors=True); os.makedirs(src)
        W, Hh = Image.open(fpath(have.index(True))).size
        for nm, a, b in SHOTS:
            ok = [g for g in range(a, b) if have[g]]
            for g in range(a, b):
                dst = os.path.join(src, "f_%04d.png" % (g + 1))
                if have[g]:
                    os.symlink(fpath(g), dst); continue
                if ok:
                    k = min(ok, key=lambda x: abs(x - g)); os.symlink(fpath(k), dst); held.setdefault(nm, []).append(g)
                else:                                       # nothing of this shot is rendered: the staging key frame
                    st = [f for f in sorted(os.listdir(os.path.join(HERE, "out", "staging_720x1280"))) if f.startswith("f_") and f.endswith(".png") and a <= int(f[2:6]) - 1 < b] \
                        if os.path.isdir(os.path.join(HERE, "out", "staging_720x1280")) else []
                    if st:
                        Image.open(os.path.join(HERE, "out", "staging_720x1280", st[0])).convert("RGB").resize((W, Hh), Image.LANCZOS).save(dst)
                    else:
                        Image.new("RGB", (W, Hh), (0, 0, 0)).save(dst)
                    held.setdefault(nm + " (staging only)", []).append(g)
        print("HELD frames:", {k: "%d (g%d-%d)" % (len(v), v[0], v[-1]) for k, v in held.items()})
    out = os.path.join(HERE, "hook3d_draft_v1.mp4")
    encode(src, 1280, out)
    print("loudness draft:", loud(out), "| v4:", loud(V4))
    json.dump({"held": held, "missing": len(miss)}, open(os.path.join(HERE, "draft_v1_conform.json"), "w"))
    rows = []; cells = []
    for nm, a, b in SHOTS:
        n = b - a
        for g in (a + round(n * 0.12), a + round(n * 0.85)):
            if not have[g]:
                ok = [x for x in range(a, b) if have[x]]
                if not ok: continue
                g = min(ok, key=lambda x: abs(x - g))
            cells.append((g, "%s g%d" % (nm, g)))
    for i in range(0, len(cells), 12):
        rows.append(cells[i:i + 12])
    sheet(rows, os.path.join(HERE, "draft_v1_sheet.png"), 176, 313)
    half = (len(rows) + 1) // 2                                # the same cells larger, in two halves (the 2160 px sheet is small)
    sheet([r for r in rows[:half]], os.path.join(HERE, "draft_v1_sheet_a.png"), 176, 313) if False else None
    big = [cells[i:i + 8] for i in range(0, len(cells), 8)]
    sheet(big[:3], os.path.join(HERE, "draft_v1_sheet_a.png"), 266, 473)
    sheet(big[3:], os.path.join(HERE, "draft_v1_sheet_b.png"), 266, 473)
    return 0


def strips():
    os.makedirs(os.path.join(HERE, "rev"), exist_ok=True)
    only = arg("--shots"); only = only.split(",") if only else None
    w, h = 270, 480
    for nm, a, b in SHOTS:
        if only and nm not in only: continue
        gs = [a + round((b - 1 - a) * k / 7.0) for k in range(8)]
        if not all(os.path.exists(fpath(g)) for g in gs): continue
        S = Image.new("RGB", (8 * w, 2 * h), (0, 0, 0))
        for i, g in enumerate(gs):
            S.paste(cell(g, w, h, "%s g%d" % (nm, g)), (i * w, 0))
            S.paste(Image.open(PUPPET % (g + 1)).convert("RGB").resize((w, h), Image.LANCZOS), (i * w, h))
        S.save(os.path.join(HERE, "rev", "strip_%s.jpg" % nm), quality=86)
        print("strip", nm)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "part1"
    sys.exit({"part1": part1, "full": full, "strips": strips}[mode]() or 0)
