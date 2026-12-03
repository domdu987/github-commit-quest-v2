exec(open(os.path.join(HERE, "exp", "common.py")).read())
g = 60
base(g); save("p3")
kong_variant(g, "k32", samples=32); save("p3")
kong_variant(g, "k16", samples=16); save("p3")
set_variant(g, "s75", pct=75); save("p3")
set_variant(g, "s3", samples=3, adaptive_min_samples=3); save("p3")
def _tl(): sc.render.use_simplify = True; sc.cycles.texture_limit_render = "512"
def _tl0(): sc.render.use_simplify = False
set_variant(g, "tex512", pre=_tl, post_fn=_tl0); save("p3")
set_variant(g, "s_noadapt", use_adaptive_sampling=False); save("p3")
