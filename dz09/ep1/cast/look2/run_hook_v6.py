"""run_hook_v6.py -- the hook renderer (v10/film/run.py, untouched) with LOOK 3 ON (DZ09_LOOK3=1: look2 + no card glow halo
+ the lower-right crescent, ep1/cast/look3.py), writing to its OWN output tree v10/film/out_look3/<tier>_<WxH>/ so the
approved frames in v10/film/out/ and out_look2/ are never touched.  Copy of run_hook_v5.py.
Same options as run.py:   python3 run_hook_v6.py --all --tier final --size 720x1280 --threads 1 --worker 0/2      (resumable)
DZ09_HOOK_OUT=<dir> (tests) writes under <dir>/<tier>_<WxH>/ instead."""
import os, sys
os.environ["DZ09_LOOK3"] = "1"
os.environ["DZ09_LOOK2"] = "1"
FILM = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "v10", "film"))
sys.path.insert(0, FILM); os.chdir(FILM)
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")))      # ep1/cast: look3
import look3
look3.install()
import run
OUT = os.environ.get("DZ09_HOOK_OUT") or os.path.join(FILM, "out_look3")
run.out_dir = lambda tier, W, H: os.path.join(OUT, "%s_%dx%d" % (tier, W, H))
run.main()
