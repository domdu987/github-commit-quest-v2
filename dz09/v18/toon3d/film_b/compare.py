# builds ../compare_light.png : rows A,B,C x columns hook / current violet look / variant H
from PIL import Image, ImageDraw, ImageFont
import os
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.dirname(os.path.dirname(T))
F = os.path.join(T, "film", "out", "final_720x1280")
H = os.path.join(T, "film_b", "out")
CUR_C = F + "/f_0221.png"
if not os.path.exists(CUR_C): CUR_C = F + "_C_before_cyanfix/f_0221.png"   # shot C was being re-rendered by the other agent
print("C current:", CUR_C)
cols = [("1  HOOK", "approved, paper puppet", [H + "/hook/h_13.3.png", H + "/hook/h_26.6.png", H + "/hook/h_38.2.png"]),
        ("2  NEW LOOK", "violet / neon (current clip)", [F + "/f_0039.png", F + "/f_0135.png", CUR_C]),
        ("3  H", "hook light + 3D Kong", [H + "/H_A.png", H + "/H_B.png", H + "/H_C.png"])]
CW, CH, G, M, HD = 720, 1280, 14, 14, 210
W = 2 * M + 3 * CW + 2 * G
Hh = HD + 3 * CH + 2 * G + M
im = Image.new("RGB", (W, Hh), (12, 12, 16))
d = ImageDraw.Draw(im)
f1 = ImageFont.truetype(P + "/fonts/Kanit_900Black.ttf", 104)
f2 = ImageFont.truetype(P + "/fonts/Kanit_900Black.ttf", 50)
f3 = ImageFont.truetype(P + "/fonts/Kanit_900Black.ttf", 46)
tint = [(255, 255, 255), (230, 150, 255), (120, 200, 255)]
rows = ["A  walk + cutter", "B  phone", "C  to the wreck"]
for c, (t1, t2, files) in enumerate(cols):
    x = M + c * (CW + G)
    d.text((x + 8, -8), t1, font=f1, fill=tint[c])
    d.text((x + 10, 128), t2, font=f2, fill=(235, 235, 235))
    for r, fn in enumerate(files):
        y = HD + r * (CH + G)
        cell = Image.open(fn).convert("RGB")
        if cell.size != (CW, CH): cell = cell.resize((CW, CH), Image.LANCZOS)
        im.paste(cell, (x, y))
        if c == 0:
            tw = d.textlength(rows[r], font=f3)
            d.rectangle((x, y, x + tw + 28, y + 66), fill=(0, 0, 0))
            d.text((x + 14, y + 2), rows[r], font=f3, fill=(255, 220, 60))
im.save(os.path.join(T, "compare_light.png"), optimize=True)
print(im.size)
