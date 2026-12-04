"""finish_hook_v5.py -- the hook conform (v10/film/finish.py, untouched: v4 state = straight cuts, no logo, no title, Ohm
captions, mix_ohm_v3) reading the look-v3 frames from v10/film/out_look2/.  Same modes / options as finish.py:
    python3 finish_hook_v5.py missing --tier final --size 720x1280
    python3 finish_hook_v5.py all --tier final --size 720x1280 --name comp_v5 --out DZ09_EP1_hook_916_v5.mp4 --sheet hook_v5_sheet.png"""
import os, sys
FILM = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "v10", "film"))
sys.path.insert(0, FILM); os.chdir(FILM)
import finish
OUT = os.path.join(FILM, "out_look2")
finish.base_dir = lambda tier, W, H: os.path.join(OUT, "%s_%dx%d" % (tier, W, H))
finish.main()
