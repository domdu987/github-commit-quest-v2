"""run_final.py -- the EP.1 finals launcher: LOOK 3 + the state reset, one log per render process, and one code version
per output tree.  It sets the flags, checks the tree's FINAL_STAMP.json, then hands over to the real runner.

    python3 run_final.py hook <run_hook_v6.py args>     e.g.  hook --all --tier final --size 720x1280 --threads 1 --spawn 2
    python3 run_final.py ep   <run_ep.py args>          e.g.  ep --scene sc02 --tier final --size 720x1280 --spawn 2
    python3 run_final.py check hook   [--tier T --size WxH] [--verify]
    python3 run_final.py check ep     [--scene scNN] [--tier T --size WxH] [--verify]

What it sets (every child process inherits it: run_ep.py's spawned workers and their per-location children, hook workers):
    DZ09_LOOK2=1  DZ09_LOOK3=1  DZ09_STATE_RESET=1
    DZ09_STATE_RESET_LOG=<tree>/logs/reset_<tier>_<WxH>_{proc}.jsonl   DZ09_LOOK3_LOG=<tree>/logs/look3_<tier>_<WxH>_{proc}.jsonl
    ({proc} becomes <scene>_w<i>of<n>_<loc>_p<pid> in each render process, at its first begin(): v10/film/state_reset.py)
    DZ09_LOOK3_CFG / DZ09_LOOK3_DEBUG / DZ09_LOOK3_KEEP_COV (test-only) are removed.
Trees: hook v10/film/out_look3, ep ep1/pipe/out_look3; DZ09_HOOK_OUT / DZ09_EP1_OUT override them (tests).  The tree is
handed to the runner in that same variable (run_ep.py's own default, epcommon.OUT, is the approved ep1/pipe/out).
The runner's own output (stdout + stderr) is copied to <tree>/logs/<mode>_<tier>_<WxH>[_<scene>]_<time>_p<pid>.log; with
run_ep.py --spawn the workers write <tree>/<tier>_<WxH>/<scene>/logs/worker_<i>.log as usual.

FINAL_STAMP.json (<tree>/<tier>_<WxH>/): md5 of look3.py, state_reset.py, stage.py, sedan.py, sc03_lib.py, sc04_lib.py,
sc05_lib.py, sc06_lib.py, the look3 sig and the three flags.  The first run into an empty tier folder writes it; every
later run compares: any differing key -> the keys are printed and nothing starts (exit 3).  --restamp writes the current
values (the old stamp is kept in "history") and goes on.  A tier folder with frames but no stamp is refused too.
--status (ep) is passed through without a stamp check.

Launcher options (removed before the hand-over):
    --restamp          accept the current code for this tree
    --spawn N  (hook)  N workers (--worker i/N, under nice -n 10, in the launcher's process group), started 30 s apart
                       (two Stage builds at once race on v10/film/tex/radio_card.png), a worker that dies is restarted up
                       to 2 times; ep: run_ep.py's own
    --max-frames N     ep: run_ep.py's own (per process); hook: each worker renders only its first N missing frames
check: frames done / missing per shot (--verify opens every PNG), the stamp against the current code, and every line of
the tree's logs with 'STATE_RESET ERROR', 'STATE_RESET WARNING', 'shadow_link failed' or 'Traceback'.
Exit 0 = complete and clean; 1 = frames missing; 2 = error lines in the logs (or a stamp mismatch).
"""
import os, sys, json, time, glob, hashlib, signal, subprocess, re

HERE = os.path.dirname(os.path.abspath(__file__))                     # ep1/pipe
P = os.path.abspath(os.path.join(HERE, "..", ".."))                   # dz09
FILM = os.path.join(P, "v10", "film")
CAST = os.path.join(P, "ep1", "cast")
HOOK_RUNNER = os.path.join(CAST, "look2", "run_hook_v6.py")
EP_RUNNER = os.path.join(HERE, "run_ep.py")
STAMP_FILES = ["ep1/cast/look3.py", "v10/film/state_reset.py", "v10/film/stage.py", "ep1/sets/sedan.py",
               "ep1/shots/sc03/sc03_lib.py", "ep1/shots/sc04/sc04_lib.py", "ep1/shots/sc05/sc05_lib.py", "ep1/shots/sc06/sc06_lib.py"]
FLAGS = {"DZ09_LOOK2": "1", "DZ09_LOOK3": "1", "DZ09_STATE_RESET": "1"}
TEST_ONLY = ("DZ09_LOOK3_CFG", "DZ09_LOOK3_DEBUG", "DZ09_LOOK3_KEEP_COV")
GREP = ("STATE_RESET ERROR", "STATE_RESET WARNING", "shadow_link failed", "Traceback")


def tree_of(mode):
    if mode == "hook":
        return os.path.abspath(os.environ.get("DZ09_HOOK_OUT") or os.path.join(FILM, "out_look3"))
    return os.path.abspath(os.environ.get("DZ09_EP1_OUT") or os.path.join(HERE, "out_look3"))


def opt(args, k, d=None):
    for i, x in enumerate(args):
        if x == k and i + 1 < len(args): return args[i + 1]
        if x.startswith(k + "="): return x.split("=", 1)[1]
    return d


def drop(args, k, has_value=True):
    out, skip = [], False
    for x in args:
        if skip: skip = False; continue
        if x == k: skip = has_value; continue
        if x.startswith(k + "="): continue
        out.append(x)
    return out


def md5(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()


# ------------------------------------------------------------------------------------------------ stamp
def current_stamp():
    files = {}
    for rel in STAMP_FILES:
        p = os.path.join(P, rel)
        files[rel] = md5(p) if os.path.exists(p) else None
    env = {k: v for k, v in os.environ.items() if k not in TEST_ONLY}
    r = subprocess.run([sys.executable, "-I", "-c", "import sys; sys.path.insert(0, %r); import look3; print(look3.VERSION, look3._sig())" % CAST],
                       capture_output=True, text=True, env=env)
    v, sig = (r.stdout.split() + [None, None])[:2] if r.returncode == 0 else (None, "ERROR " + r.stderr.strip()[-200:])
    return dict(files=files, look3_version=v, look3_sig=sig, flags=dict(FLAGS))


def stamp_keys(st):
    k = {"file:" + f: v for f, v in st.get("files", {}).items()}
    k["look3_sig"] = st.get("look3_sig"); k["look3_version"] = st.get("look3_version")
    k.update({"flag:" + f: v for f, v in st.get("flags", {}).items()})
    return k


def stamp_diff(old, new):
    a, b = stamp_keys(old), stamp_keys(new)
    return [(k, a.get(k), b.get(k)) for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]


def has_frames(tier_dir):
    for root, dirs, files in os.walk(tier_dir):
        if any(f.startswith("f_") and f.endswith(".png") for f in files): return True
    return False


def check_stamp(tier_dir, restamp, write=True):
    """None when the run may go on; an exit code otherwise."""
    sp = os.path.join(tier_dir, "FINAL_STAMP.json")
    now = current_stamp()
    if now["look3_sig"] is None or str(now["look3_sig"]).startswith("ERROR"):
        print("run_final: cannot compute the look3 sig: %s" % now["look3_sig"], flush=True); return 3
    if os.path.exists(sp):
        old = json.load(open(sp))
        d = stamp_diff(old, now)
        if not d:
            print("run_final: FINAL_STAMP.json matches the current code (%s, look3 sig %s)" % (sp, now["look3_sig"]), flush=True)
            return None
        print("run_final: %s differs from the current code in %d key(s):" % (sp, len(d)), flush=True)
        for k, a, b in d: print("   %-34s stamp %s   now %s" % (k, a, b), flush=True)
        if not restamp:
            print("run_final: REFUSED -- frames of different code would mix in one tree.  Render into another tree "
                  "(DZ09_HOOK_OUT / DZ09_EP1_OUT) or accept the new code here with --restamp.", flush=True)
            return 3
        hist = old.get("history", []) + [{k: old.get(k) for k in ("files", "look3_version", "look3_sig", "flags", "created")}]
    else:
        if os.path.isdir(tier_dir) and has_frames(tier_dir) and not restamp:
            print("run_final: REFUSED -- %s has frames but no FINAL_STAMP.json (rendered without run_final.py?); "
                  "--restamp accepts them as the current code." % tier_dir, flush=True)
            return 3
        hist = []
    if not write:
        return None
    os.makedirs(tier_dir, exist_ok=True)
    now.update(created=time.strftime("%Y-%m-%d %H:%M:%S"), by="ep1/pipe/run_final.py", history=hist)
    tmp = sp + ".%d.tmp" % os.getpid()
    json.dump(now, open(tmp, "w"), indent=1); os.replace(tmp, sp)
    print("run_final: %s %s (look3 sig %s)" % ("RESTAMPED" if hist else "stamped", sp, now["look3_sig"]), flush=True)
    return None


# ------------------------------------------------------------------------------------------------ environment, logs
def env_for(tree, tier, size):
    env = dict(os.environ)
    for k in TEST_ONLY:
        if env.pop(k, None) is not None: print("run_final: %s removed (test-only)" % k, flush=True)
    env.update(FLAGS)
    logs = os.path.join(tree, "logs"); os.makedirs(logs, exist_ok=True)
    env["DZ09_STATE_RESET_LOG"] = os.path.join(logs, "reset_%s_%s_{proc}.jsonl" % (tier, size))
    env["DZ09_LOOK3_LOG"] = os.path.join(logs, "look3_%s_%s_{proc}.jsonl" % (tier, size))
    return env


def tee(cmd, cwd, env, log_p, quiet=False):
    """run cmd, copying its output to log_p (and the terminal); SIGTERM / SIGINT are passed on."""
    with open(log_p, "a") as lf:
        lf.write("# run_final %s cwd %s\n# cmd %s\n# env %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), cwd, cmd,
                 {k: env[k] for k in sorted(env) if k.startswith("DZ09")}))
        lf.flush()
        p = subprocess.Popen(cmd, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1,
                             encoding="utf-8", errors="replace")

        def fwd(sig, _):
            try: p.send_signal(sig)
            except Exception: pass
        old = {s: signal.signal(s, fwd) for s in (signal.SIGTERM, signal.SIGINT)}
        try:
            for line in p.stdout:
                lf.write(line); lf.flush()
                if not quiet: sys.stdout.write(line); sys.stdout.flush()
            rc = p.wait()
        finally:
            for s, h in old.items(): signal.signal(s, h)
        lf.write("# exit %s %s\n" % (rc, time.strftime("%Y-%m-%d %H:%M:%S")))
    return rc


# ------------------------------------------------------------------------------------------------ hook frames (as run.py)
def hook_frames(args):
    sys.path.insert(0, FILM)
    import common as C
    frames = []
    if "--all" in args: frames = list(range(C.NF))
    sh = opt(args, "--shots", "")
    if sh:
        for sid in sh.upper().split(","):
            g0, g1 = C.shot_range(sid); frames += list(range(g0, g1))
    fr = opt(args, "--frames", "")
    if fr:
        for part in fr.split(","):
            if ":" in part:
                x, y = part.split(":"); frames += list(range(int(x), int(y)))
            else:
                frames.append(int(part))
    return C, sorted(set(frames))[::int(opt(args, "--every", "1"))]


def hook_missing(args, tree, tier, size, wi, wn):
    C, frames = hook_frames(args)
    base = os.path.join(tree, "%s_%s" % (tier, size))
    return [g for g in frames if (g // 6) % wn == wi and not os.path.exists(os.path.join(base, C.shot_of(g), "f_%04d.png" % (g + 1)))]


def run_hook(args, tree, tier, size, env):
    spawn = int(opt(args, "--spawn", "0") or 0); maxf = int(opt(args, "--max-frames", "0") or 0)
    args = drop(drop(args, "--spawn"), "--max-frames")
    if maxf and (opt(args, "--at") or opt(args, "--tag")):
        print("run_final: --max-frames is for frame runs, not stills (--at / --tag)", flush=True); return 2
    logs = os.path.join(tree, "logs"); ts = time.strftime("%Y%m%d-%H%M%S")
    n = spawn or 1
    if spawn and opt(args, "--worker"):
        print("run_final: --spawn N sets --worker i/N itself; drop --worker", flush=True); return 2
    wl = [(i, n) for i in range(n)] if spawn else [tuple(int(x) for x in (opt(args, "--worker", "0/1")).split("/"))]

    def cmd_for(wi, wn):
        a = list(args) if not spawn else drop(args, "--worker") + ["--worker", "%d/%d" % (wi, wn)]
        if maxf:
            miss = hook_missing(args, tree, tier, size, wi, wn)[:maxf]
            if not miss: return None
            a = drop(drop(drop(drop(a, "--all", False), "--shots"), "--frames"), "--every") + ["--frames", ",".join(str(g) for g in miss)]
        return [sys.executable, HOOK_RUNNER] + a
    if not spawn:
        c = cmd_for(*wl[0])
        if c is None: print("run_final: nothing missing for this worker", flush=True); return 0
        return tee(c, os.path.dirname(HOOK_RUNNER), env, os.path.join(logs, "hook_%s_%s_w%dof%d_%s_p%d.log" % (tier, size, wl[0][0], wl[0][1], ts, os.getpid())))
    procs, rest, fails = {}, {i: 0 for i, _ in wl}, 0

    def start(i):
        """True when a worker process was started (False: nothing missing for it)."""
        c = cmd_for(i, n)
        if c is None:
            print("run_final: worker %d/%d has nothing missing" % (i, n), flush=True); return False
        lp = os.path.join(logs, "hook_%s_%s_w%dof%d_%s.log" % (tier, size, i, n, ts))
        lf = open(lp, "a"); lf.write("# run_final %s cmd %s\n" % (time.strftime("%H:%M:%S"), c)); lf.flush()
        # nice -n 10 as run_ep.py's workers; same process group as the launcher (no new session), so nothing outlives it
        procs[i] = subprocess.Popen(["nice", "-n", "10"] + c, cwd=os.path.dirname(HOOK_RUNNER), env=env, stdout=lf, stderr=subprocess.STDOUT)
        print("run_final: hook worker %d/%d pid %d%s -> %s" % (i, n, procs[i].pid, " (restart %d)" % rest[i] if rest[i] else "", lp), flush=True)
        return True

    def stop(*_):
        for p in procs.values():
            try: p.terminate()
            except Exception: pass
        for p in procs.values():
            try: p.wait(timeout=20)
            except Exception: pass
        sys.exit(1)
    signal.signal(signal.SIGTERM, stop); signal.signal(signal.SIGINT, stop)
    alive = set()
    for k, (i, _) in enumerate(wl):
        if k and alive: time.sleep(30.0)                          # two Stage builds at once race on tex/radio_card.png
        if start(i): alive.add(i)
    while alive:
        time.sleep(2.0)
        for i in list(alive):
            rc = procs[i].poll()
            if rc is None: continue
            if rc != 0 and rest[i] < 2:
                rest[i] += 1; print("run_final: hook worker %d died (rc %s): restart %d" % (i, rc, rest[i]), flush=True)
                time.sleep(30.0)
                if start(i): continue
                rc = 0                                            # nothing missing any more: its frames are all there
            alive.discard(i); fails += rc != 0
            print("run_final: hook worker %d ended rc %s" % (i, rc), flush=True)
    return 0 if not fails else 2


# ------------------------------------------------------------------------------------------------ check
def ranges(ks):
    out, s = [], None
    for k in ks:
        if s is None: s = p = k; continue
        if k == p + 1: p = k; continue
        out.append("%d" % s if s == p else "%d-%d" % (s, p)); s = p = k
    if s is not None: out.append("%d" % s if s == p else "%d-%d" % (s, p))
    return ",".join(out)


def png_ok(p, W, H, verify):
    if not os.path.exists(p) or os.path.getsize(p) == 0: return False
    if not verify: return True
    try:
        from PIL import Image
        im = Image.open(p)
        if im.size != (W, H): return False
        im.verify(); return True
    except Exception:
        return False


def grep_logs(tree):
    hits = {g: [] for g in GREP}
    pats = [os.path.join(tree, "logs", "*"), os.path.join(tree, "*", "*", "logs", "*.log"), os.path.join(tree, "*", "*", "log_*.jsonl"),
            os.path.join(tree, "*", "log_*.jsonl")]
    files = sorted(set(f for pt in pats for f in glob.glob(pt) if os.path.isfile(f)))
    for f in files:
        try:
            for n, line in enumerate(open(f, errors="replace"), 1):
                for g in GREP:
                    if g in line: hits[g].append("%s:%d: %s" % (os.path.relpath(f, tree), n, line.strip()[:200]))
        except OSError:
            continue
    return files, hits


def check(mode, args):
    tree = tree_of(mode); tier = opt(args, "--tier", "draft"); size = opt(args, "--size", "360x640").lower()   # as the runners: 720X1280 = 720x1280
    W, H = [int(x) for x in size.split("x")]; verify = "--verify" in args
    tier_dir = os.path.join(tree, "%s_%s" % (tier, size))
    print("check %s tree %s (%s)" % (mode, tree, tier_dir))
    missing_any = False
    if mode == "hook":
        sys.path.insert(0, FILM)
        import common as C
        shots = sorted(set(C.shot_of(g) for g in range(C.NF)), key=lambda s: C.shot_range(s)[0])
        for sid in shots:
            g0, g1 = C.shot_range(sid)
            miss = [g + 1 for g in range(g0, g1) if not png_ok(os.path.join(tier_dir, sid, "f_%04d.png" % (g + 1)), W, H, verify)]
            missing_any |= bool(miss)
            print("  %-5s %4d/%-4d %s" % (sid, g1 - g0 - len(miss), g1 - g0, "done" if not miss else "missing f_ %s" % ranges(miss)[:150]))
    else:
        sys.path.insert(0, HERE)
        import epcommon as E
        scenes = [opt(args, "--scene")] if opt(args, "--scene") else sorted(d for d in os.listdir(tier_dir) if d.startswith("sc") and os.path.isdir(os.path.join(tier_dir, d))) if os.path.isdir(tier_dir) else []
        for scn in scenes:
            S = E.activate(scn); base = os.path.join(tier_dir, S.name); tot = done = 0
            print(" %s" % S.name)
            for row in S.shots:
                n = row["f1"] - row["f0"]
                miss = [k + 1 for k in range(n) if not png_ok(os.path.join(base, row["id"], E.frame_name(k) + ".png"), W, H, verify)]
                tot += n; done += n - len(miss); missing_any |= bool(miss)
                print("  %-5s %-2s %4d/%-4d %s" % (row["id"], row["cls"], n - len(miss), n, "done" if not miss else "missing f_ %s" % ranges(miss)[:150]))
            print("  %s: %d / %d frames" % (S.name, done, tot))
    sp = os.path.join(tier_dir, "FINAL_STAMP.json"); bad_stamp = False
    if os.path.exists(sp):
        d = stamp_diff(json.load(open(sp)), current_stamp())
        bad_stamp = bool(d)
        print("stamp %s: %s" % (sp, "matches the current code" if not d else "DIFFERS: " + "; ".join("%s %s -> %s" % x for x in d)))
    else:
        print("stamp %s: none" % sp)
    files, hits = grep_logs(tree)
    nerr = sum(len(v) for v in hits.values())
    print("logs: %d files under %s" % (len(files), tree))
    for g, v in hits.items():
        print("  %-20s %d" % ("'%s'" % g, len(v)))
        for x in v[:8]: print("     " + x)
    return 2 if (nerr or bad_stamp) else (1 if missing_any else 0)


# ------------------------------------------------------------------------------------------------ main
def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("hook", "ep", "check"):
        print(__doc__); return 2
    mode, args = sys.argv[1], sys.argv[2:]
    if mode == "check":
        if not args or args[0] not in ("hook", "ep"):
            print("run_final: check hook|ep [--scene scNN] [--tier T --size WxH] [--verify]"); return 2
        return check(args[0], args[1:])
    restamp = "--restamp" in args
    args = [a for a in args if a != "--restamp"]
    tree = tree_of(mode); tier = opt(args, "--tier", "draft"); size = opt(args, "--size", "360x640").lower()
    tier_dir = os.path.join(tree, "%s_%s" % (tier, size))
    env = env_for(tree, tier, size)
    env["DZ09_HOOK_OUT" if mode == "hook" else "DZ09_EP1_OUT"] = tree   # the frames go where the stamp is (epcommon.OUT: ep1/pipe/out)
    print("run_final: %s into %s; DZ09_LOOK2=1 DZ09_LOOK3=1 DZ09_STATE_RESET=1; logs %s/logs" % (mode, tier_dir, tree), flush=True)
    if mode == "ep" and "--status" in args:
        return tee([sys.executable, EP_RUNNER] + args, HERE, env, os.path.join(tree, "logs", "ep_status_%s_%s_p%d.log" % (tier, size, os.getpid())))
    rc = check_stamp(tier_dir, restamp)
    if rc is not None: return rc
    if mode == "hook":
        return run_hook(args, tree, tier, size, env)
    scene = opt(args, "--scene", "x")
    return tee([sys.executable, EP_RUNNER] + args, HERE, env,
               os.path.join(tree, "logs", "ep_%s_%s_%s_%s_p%d.log" % (tier, size, scene, time.strftime("%Y%m%d-%H%M%S"), os.getpid())))


if __name__ == "__main__":
    sys.exit(main())
