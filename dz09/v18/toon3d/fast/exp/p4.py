exec(open(os.path.join(HERE, "exp", "common.py")).read())
r = render_chunk([60, 61, 62, 63], persist=True, keep=True, profile=True, out=os.path.join(OUT, "pers")); RES["pers_A"] = strip(r); save("p4")
r = render_chunk([134, 135, 136], persist=True, keep=True, profile=True, out=os.path.join(OUT, "pers")); RES["pers_B"] = strip(r); save("p4")
