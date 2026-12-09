"""kong_regress.py <tag> -> cast/regress_<tag>/turnaround.png: Kong's turnaround re-rendered by the unmodified turnaround.py
into a NEW folder (the original turnaround.png and out/turn_*.png are not touched)."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.dirname(HERE)
sys.path.insert(0, T)
tag = sys.argv[1] if len(sys.argv) > 1 else "after"
D = os.path.join(HERE, "regress_" + tag); os.makedirs(os.path.join(D, "out"), exist_ok=True)
if not os.path.exists(os.path.join(D, "ref")): os.symlink(os.path.join(T, "ref"), os.path.join(D, "ref"))
import turnaround as TA
TA.HERE = D
TA.main()
