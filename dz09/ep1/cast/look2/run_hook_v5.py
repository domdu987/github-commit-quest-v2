"""run_hook_v5.py -- the hook renderer (v10/film/run.py, untouched) with the approved look ON (DZ09_LOOK2=1), writing to its
OWN output tree v10/film/out_look2/<tier>_<WxH>/ so the approved v4 frames in v10/film/out/ are never touched.
Same options as run.py:   python3 run_hook_v5.py --all --tier final --size 720x1280 --threads 1 --worker 0/2      (resumable)"""
import os, sys
os.environ["DZ09_LOOK2"] = "1"
FILM = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "v10", "film"))
sys.path.insert(0, FILM); os.chdir(FILM)
import run
OUT = os.path.join(FILM, "out_look2")
run.out_dir = lambda tier, W, H: os.path.join(OUT, "%s_%dx%d" % (tier, W, H))
run.main()
