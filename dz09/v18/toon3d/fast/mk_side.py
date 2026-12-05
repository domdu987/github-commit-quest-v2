"""fast/mk_side.py -- fast_vs_final.png: reference | fast | difference x8 for g200 (C), g60 (A), g134 (B)."""
import os, cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REF = os.path.join(HERE, "..", "film_b", "out", "final_720x1280_H_v2"); FAST = os.path.join(HERE, "out")
rows = []
for g, shot in ((200, "C"), (60, "A"), (134, "B")):
    n = "f_%04d.png" % (g + 1); a = cv2.imread(os.path.join(REF, n)); b = cv2.imread(os.path.join(FAST, n))
    d = np.abs(a.astype(np.float32) - b.astype(np.float32)); mad = d.mean()
    panels = [a.copy(), b.copy(), np.clip(d * 8, 0, 255).astype(np.uint8)]
    for im, t in zip(panels, ("REFERENCE (approved)  g%d shot %s" % (g, shot), "FAST PATH  g%d shot %s" % (g, shot), "DIFFERENCE x8   mean abs diff %.2f / 255" % mad)):
        cv2.rectangle(im, (0, 0), (720, 44), (0, 0, 0), -1); cv2.putText(im, t, (12, 31), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2, cv2.LINE_AA)
    rows.append(np.hstack(panels))
out = np.vstack(rows); cv2.imwrite(os.path.join(HERE, "fast_vs_final.png"), out); print(out.shape)
