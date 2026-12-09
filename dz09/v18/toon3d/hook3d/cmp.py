"""scratch: side-by-side strips (puppet | 3D) of given g for my own review: python3 cmp.py <src dir> <out png> g g g"""
import sys, os
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); PUP = os.path.join(HERE, "..", "..", "..", "v10", "film", "out", "final_720x1280", "comp_notitle")
src, out = sys.argv[1], sys.argv[2]; gs = [int(x) for x in sys.argv[3:]]
w, h = 450, 800; sh = Image.new("RGB", (len(gs) * (2 * w + 10), h))
for i, g in enumerate(gs):
    for j, p in enumerate((os.path.join(PUP, "f_%04d.png" % (g + 1)), os.path.join(src, "f_%04d.png" % (g + 1)))):
        if os.path.exists(p): sh.paste(Image.open(p).convert("RGB").resize((w, h), Image.LANCZOS), (i * (2 * w + 10) + j * w, 0))
sh.save(out)
