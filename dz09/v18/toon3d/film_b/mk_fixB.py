"""film_b/mk_fixB.py -- the two still sheets of the shot-B fix from the final-tier look-H frames:
  ../fixB_strip.png          g = 92, 100, 108, 116, 124, 134, 146, 158, 168 (labelled, 2700 px wide)
  ../fixB_before_after.png   g = 116, 134, 146, 158: the user's note crops (violet clip, frame crop 60,200-700,960) over the same crop after the fix"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); PROJ = os.path.dirname(os.path.dirname(ROOT))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out", "final_720x1280_H")
font = ImageFont.truetype(os.path.join(PROJ, "fonts", "WorkSans-Black.ttf"), 26)
def fr(g): return Image.open(os.path.join(SRC, "f_%04d.png" % (g + 1))).convert("RGB")
GS = [92, 100, 108, 116, 124, 134, 146, 158, 168]; NOTE = {92: "hand on the pouch", 100: "reads the screen", 108: "starts the raise", 116: "at the ear, line starts", 124: "talk", 134: "talk", 146: "talk", 158: "glance back (eyes)", 168: "end of line, still at the ear"}
tw, th, lab = 540, 960, 40
sh = Image.new("RGB", (5 * tw, 2 * (th + lab)), (16, 16, 20)); d = ImageDraw.Draw(sh)
for i, g in enumerate(GS):
    x, y = (i % 5) * tw, (i // 5) * (th + lab)
    sh.paste(fr(g).resize((tw, th), Image.LANCZOS), (x, y + lab)); d.text((x + 8, y + 5), "g%d  %.2f s  %s" % (g, g / 24.0, NOTE[g]), font=font, fill=(255, 255, 255))
d.text((4 * tw + 12, th + lab + 60), "DEAD ZONE 09 - shot B fix\nlook H, final tier 720x1280\n(shown at 75 %)", font=font, fill=(200, 200, 200))
sh.save(os.path.join(ROOT, "fixB_strip.png")); print("fixB_strip", sh.size)
note = Image.open(os.path.join(ROOT, "notes", "user_note_shotB_zoom.png")).convert("RGB"); cw, ch = 640, 760
ba = Image.new("RGB", (4 * cw, 2 * (ch + lab)), (16, 16, 20)); d = ImageDraw.Draw(ba)
for i, g in enumerate((116, 134, 146, 158)):
    ba.paste(note.crop((i * cw, 0, (i + 1) * cw, ch)), (i * cw, lab)); d.text((i * cw + 8, 5), "BEFORE  g%d  (violet clip)" % g, font=font, fill=(255, 170, 170))
    ba.paste(fr(g).crop((60, 200, 700, 960)), (i * cw, ch + 2 * lab)); d.text((i * cw + 8, ch + lab + 5), "AFTER  g%d  (look H, same crop 1:1)" % g, font=font, fill=(170, 255, 170))
ba.save(os.path.join(ROOT, "fixB_before_after.png")); print("fixB_before_after", ba.size)
