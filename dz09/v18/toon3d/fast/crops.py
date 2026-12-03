"""fast/crops.py g x0 y0 x1 y1 scale out.png -- reference | fast | diff x8 crop at full resolution (nearest-neighbour zoom)."""
import sys, os, cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REF = os.path.join(HERE, "..", "film_b", "out", "final_720x1280_H_v2"); FAST = os.path.join(HERE, "out")
g, x0, y0, x1, y1 = [int(v) for v in sys.argv[1:6]]; sc = float(sys.argv[6]); out = sys.argv[7]
n = "f_%04d.png" % (g + 1); a = cv2.imread(os.path.join(REF, n))[y0:y1, x0:x1]; b = cv2.imread(os.path.join(FAST, n))[y0:y1, x0:x1]
d = np.clip(np.abs(a.astype(np.float32) - b.astype(np.float32)) * 8, 0, 255).astype(np.uint8)
ims = [cv2.resize(i, None, fx=sc, fy=sc, interpolation=cv2.INTER_NEAREST) for i in (a, b, d)]
for im, t in zip(ims, ("ref g%d" % g, "fast", "diff x8")): cv2.putText(im, t, (6, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
cv2.imwrite(out, np.hstack(ims))
