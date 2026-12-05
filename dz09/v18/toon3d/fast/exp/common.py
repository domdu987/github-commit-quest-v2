import json, os
RES = {}
def strip(recs): return {str(g): {k_: v for k_, v in r.items() if not k_.startswith("raw_")} for g, r in recs.items()}
def save(name):
    json.dump(RES, open(os.path.join(OUT, name + ".json"), "w"), indent=1)
BASE = {}
def base(g, profile=True):
    d = os.path.join(OUT, "base"); os.makedirs(d, exist_ok=True)
    sc.render.use_persistent_data = False
    r = render_chunk([g], persist=False, keep=True, profile=profile, out=d)
    fp = os.path.join(d, "f_%04d.tmp%d" % (g + 1, wi))
    BASE[g] = dict(set={k_: fp + "_set_%s.exr" % k_ for k_ in ("rgb", "z", "idx", "env")}, kong={k_: fp + "_kong_%s.exr" % k_ for k_ in ("rgb", "z", "idx", "env")})
    RES["base_%d" % g] = strip(r); RES["base_%d_raw" % g] = {"set": r[g].get("raw_set"), "kong": r[g].get("raw_kong")}
    return r
def kong_variant(g, name, shutter=0.5, **cyo):
    d = os.path.join(OUT, name); os.makedirs(d, exist_ok=True); sc.render.use_persistent_data = False
    f, post = stage(g); F.make_info(f, post); tight = cyo.pop('tight', False); F.tight = tight
    old = dict(F.kong_cy); F.kong_cy.update(cyo); SF.profile_take()
    fp = os.path.join(d, "f_%04d" % (g + 1))
    rk, rec = F.kong_pass(fp, f, shutter=shutter); rec["prof_kong"], _ = SF.profile_take(); F.kong_cy = old
    F.kong_leave(); rec.update(F.comp(fp, BASE[g]["set"], rk, f, keep=True)); F.tight = False
    RES["%s_%d" % (name, g)] = rec; print(name, g, rec, flush=True); return rec
def set_variant(g, name, pct=100, pre=None, post_fn=None, **cyo):
    d = os.path.join(OUT, name); os.makedirs(d, exist_ok=True); sc.render.use_persistent_data = False
    f, post = stage(g); old = dict(F.set_cy); F.set_cy.update(cyo); oldp = F.set_pct; F.set_pct = pct; SF.profile_take()
    if pre: pre()
    fp = os.path.join(d, "f_%04d" % (g + 1))
    r, rec = F.set_pass(fp, f, post=post); rec["prof_set"], _ = SF.profile_take(); F.set_cy = old; F.set_pct = oldp
    if post_fn: post_fn()
    F.comp(fp, r, BASE[g]["kong"], f, keep=True)
    RES["%s_%d" % (name, g)] = rec; print(name, g, rec, flush=True); return rec

def use_base(g, n):
    fp = os.path.join(HERE, "exp", "out%d" % n, "base", "f_%04d.tmp0" % (g + 1))
    BASE[g] = dict(set={k_: fp + "_set_%s.exr" % k_ for k_ in ("rgb", "z", "idx", "env")}, kong={k_: fp + "_kong_%s.exr" % k_ for k_ in ("rgb", "z", "idx", "env")})
