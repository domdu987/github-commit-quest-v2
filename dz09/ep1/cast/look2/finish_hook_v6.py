"""finish_hook_v6.py -- the hook conform (v10/film/finish.py, untouched: v4 state = straight cuts, no logo, no title, Ohm
captions, mix_ohm_v3) reading the LOOK 3 frames from v10/film/out_look3/ (written by run_hook_v6.py). Copy of
finish_hook_v5.py with only the frame tree changed. Same modes / options as finish.py:
    python3 finish_hook_v6.py missing --tier final --size 720x1280
    python3 finish_hook_v6.py all --tier final --size 720x1280 --name comp_v6 --out DZ09_EP1_hook_916_v6.mp4 --sheet hook_v6_sheet.png
DZ09_HOOK_OUT=<dir> (tests) reads <dir>/<tier>_<WxH>/ instead, like run_hook_v6.py."""
import os, sys
FILM = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "v10", "film"))
sys.path.insert(0, FILM); os.chdir(FILM)
import finish
OUT = os.environ.get("DZ09_HOOK_OUT") or os.path.join(FILM, "out_look3")
finish.base_dir = lambda tier, W, H: os.path.join(OUT, "%s_%dx%d" % (tier, W, H))
finish.main()
