import sys, os
from PIL import Image, ImageDraw
d = sys.argv[1]; names = sys.argv[2].split(","); cols = int(sys.argv[3]) if len(sys.argv) > 3 else 4; out = sys.argv[4] if len(sys.argv) > 4 else os.path.join(d, "_sheet.png")
ims = [Image.open(os.path.join(d, n + ".png")).convert("RGB") for n in names]
w, h = ims[0].size; rows = (len(ims) + cols - 1) // cols
sh = Image.new("RGB", (cols * w, rows * h))
for i, (n, im) in enumerate(zip(names, ims)):
    if im.size != (w, h): im = im.resize((w, h))
    sh.paste(im, ((i % cols) * w, (i // cols) * h)); ImageDraw.Draw(sh).text(((i % cols) * w + 6, (i // cols) * h + 6), n, fill=(255, 255, 0))
sh.save(out); print(out, sh.size)
