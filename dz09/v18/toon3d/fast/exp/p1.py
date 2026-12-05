exec(open(os.path.join(HERE, "exp", "common.py")).read())
base(200); save("p1")
r = render_chunk([200, 201, 202, 203], persist=True, keep=True, profile=True, out=os.path.join(OUT, "pers")); RES["pers_C"] = strip(r); save("p1")
