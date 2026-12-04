"""mix_sc03.py -- the sound of SCENE 03 (film 127.333 .. 202.708 s = scene frames 0..1809), sample 0 = scene frame 0.  DRAFT mix.

    python3 mix_sc03.py            -> mix_sc03.wav (48 kHz stereo float), stems/*.wav, mix_sc03_report.json

Built on the pattern of ep1/audio/sc02/mix_sc02.py (same voice level, same beds, same ducking, same guarantee, same limiter); the
effect synthesiser is scene 02's (../sc02/sfx_synth.py, imported, not changed).  Only audio that is already on disk is used.
Voice   ep1/audio/narr_ep1.wav (film clock), unprocessed, centre, +4 dB.
Music   Rain_on_the_Concrete (tension bed)   A  S062-S066, its 42.03 hit on the cut to the horde (S067)
                                             B  S080-S084, its 10.03 hit under the junior's fall, its 18.03 hit on the siren switch
        Brutal_Pursuit (chase)               A  S067-S077, its 47.142 hit on the door closing in the junior's face (S077); out under S078
                                             B  from the first body on the truck (S093, its 33.46 hit) to the end
        No music S078-S079 (the face at the glass: rain and his hands only) and from the siren to S093 (the siren, then only rain).
Beds    rain_heavy_road + sirens_city_far (the hook's), rain on metal (louder inside the cab), the far car alarm of scene 02 until
        the truck leaves, beacon hum until the beacons go off (S092).
Effects scene 02's synthesiser + the hook's recordings hydraulic_cutter, car_door_pry, zombie_lunge, hit_trailer.
        12-04 (v2): the sounds that were missing are made by code in sfx_synth3.py (this folder): the truck's own siren (S084-S089,
        replaces the far-city stand-in), the door slam (S077), starter + diesel + wet tyres (S079 on; the diesel idles to the end),
        the brakes (S082), the wipers (S081 / S090 / S095 / S097, locked to the shots' cab.wipers offsets), the rocker switch
        clicks (S084 / S089 / S092, replace the watch-tick stand-in).
        12-04 (v3, review of v2): the duck follows the voice with a 30 ms attack and a 0.5 s release (it pumped 7-14 dB in every
        pause between words) and is 1 dB shallower; the short hits and clicks are on their own bus (HITS) that skips the duck
        and the guarantee: their lows pass, their 0.3-8 kHz part is carved 15 dB only while a word is sounding; slams and
        thuds get a low body; S070 clanks on the flash frames, S074 push-off / landing on the jump take, footsteps at the
        gait9 cadence (2 / T), one continuous wiper track from S081 on the cab.wipers clock S081 + 0.2 s (the re-rendered cab
        shots use the same clock), the siren's 0.5-4 kHz carved 12 dB under the voice.
"""
import os, sys, json, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "sc02"))
import sfx_synth as X
sys.path.insert(0, HERE)
import sfx_synth3 as Y
PROJ = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
EP1 = os.path.join(PROJ, "ep1")
SR = 48000
FPS = 24
CUT = json.load(open(os.path.join(EP1, "pipe", "cut", "sc03.json"), encoding="utf-8"))
F0 = CUT["film_f0"] / float(FPS)
DUR = CUT["frames"] / float(FPS)
N = int(round(DUR * SR))
FLOOR_DB = 14.0
HOOK_SFX = os.path.join(PROJ, "audio", "ep1_hook", "sfx")
SUNO = os.path.join(PROJ, "audio", "suno")
db = lambda d: 10 ** (d / 20.0)
rms = lambda x: float(np.sqrt(np.mean(np.asarray(x) ** 2)) + 1e-12)
MISSING = []                                                  # v2: everything the v1 list named is synthesised (sfx_synth3.py)


def load(f, ch=2):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ar", str(SR), "-ac", str(ch), "-f", "f64le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float64).reshape(-1, ch).copy()


def W(text, sid=None, end=False):
    c = [c for c in CUT["captions"] if c["text"] == text and (sid is None or c["id"] == sid)][0]
    return F0 + (c["t1"] if end else c["t0"])


def shot(sid):
    s = [s for s in CUT["shots"] if s["id"] == sid][0]
    return F0 + s["f0"] / float(FPS), F0 + s["f1"] / float(FPS)


def I(t):
    return int(round((t - F0) * SR))


def put(buf, x, t, gain_db=0.0, pan=None, fin=0.0, fout=0.0):
    x = np.asarray(x, np.float64)
    if x.ndim == 1: x = X.st(x, 0.0 if pan is None else pan)
    elif pan is not None: x = X.st(x.mean(1), pan)
    x = x * db(gain_db)
    if fin: k = min(len(x), int(fin * SR)); x[:k] *= np.linspace(0, 1, k)[:, None]
    if fout: k = min(len(x), int(fout * SR)); x[-k:] *= np.linspace(1, 0, k)[:, None]
    i = I(t)
    if i < 0: x = x[-i:]; i = 0
    j = min(N, i + len(x))
    if j > i: buf[i:j] += x[:j - i]


def loop_bed(f, t0, t1, xf=0.5):
    x = load(f); n = I(t1) - I(t0); k = int(xf * SR); out = np.zeros((n + len(x), 2)); i = 0
    ramp_in = np.linspace(0, 1, k)[:, None]; ramp_out = 1 - ramp_in
    while i < n:
        y = x.copy()
        if i > 0: y[:k] *= ramp_in
        y[-k:] *= ramp_out
        out[i:i + len(y)] += y; i += len(x) - k
    return out[:n]


def music_seg(f, t_film, t_src, dur, fin=0.05, fout=0.05):
    x = load(os.path.join(SUNO, f)); a = int(round(t_src * SR)); n = min(int(dur * SR), len(x) - a)
    y = x[a:a + n].copy()
    k = int(fin * SR); y[:k] *= np.linspace(0, 1, k)[:, None]
    k = int(fout * SR); y[-k:] *= np.linspace(1, 0, k)[:, None]
    out = np.zeros((N, 2)); i = I(t_film); j = min(N, i + n); out[i:j] += y[:j - i]
    return out


def curve(pts):
    t = F0 + np.arange(N) / SR
    return db(np.interp(t, [p[0] for p in pts], [p[1] for p in pts]))


def steps(sids, on, off, ramp=0.08):
    """a gain curve (linear) that is `on` dB inside the listed shots and `off` dB elsewhere, with short ramps."""
    m = np.zeros(N)
    for sid in sids:
        a, b = shot(sid); m[max(0, I(a)):min(N, I(b))] = 1.0
    k = int(ramp * SR); m = np.convolve(np.pad(m, (k, k), mode="edge"), np.ones(k) / k, "same")[k:-k]
    return db(off + (on - off) * m)


def mask(sids, ramp=0.08):
    """0..1 inside the listed shots, short ramps."""
    m = np.zeros(N)
    for sid in sids:
        a, b = shot(sid); m[max(0, I(a)):min(N, I(b))] = 1.0
    k = int(ramp * SR)
    return np.convolve(np.pad(m, (k, k), mode="edge"), np.ones(k) / k, "same")[k:-k]


def follower(x, att, rel, rate=1000):
    """v3: mean |x| per 1 ms block through a one-pole attack / release follower, back at the sample rate."""
    hop = SR // rate; n = len(x) // hop
    e = np.abs(np.asarray(x[:n * hop])).reshape(n, hop).mean(1)
    a, r = np.exp(-1.0 / (att * rate)), np.exp(-1.0 / (rel * rate))
    y = np.zeros(n); c = 0.0
    for i in range(n):
        xi = e[i]; k = a if xi > c else r; c = k * c + (1 - k) * xi; y[i] = c
    return np.interp(np.arange(N), np.arange(n) * hop + hop / 2, y)


def fband(x, lo, hi):
    """v3: the lo..hi Hz part of x (n, 2) by an FFT mask with soft skirts (lo = 0: a low-pass)."""
    Xf = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1.0 / SR)
    up = np.ones_like(f) if lo <= 0 else np.clip((f - 0.75 * lo) / (0.5 * lo), 0, 1)
    m = np.minimum(up, np.clip((1.25 * hi - f) / (0.5 * hi), 0, 1))
    return np.fft.irfft(Xf * m[:, None], n=len(x), axis=0)


def thump(x, f=62.0, dur=0.22, g=0.9):
    """v3: a hit with a low body: a decaying sine (f falling 25 %) at g x the hit's peak, under it."""
    x = np.asarray(x, np.float64)
    if x.ndim == 1: x = X.st(x, 0.0)
    n = int(dur * SR); t = np.arange(n) / SR
    th = np.sin(2 * np.pi * f * t * (1 - 0.125 * t / dur)) * np.exp(-t / (dur / 4)) * (1 - np.exp(-t / 0.002))
    y = np.zeros((max(len(x), n), 2)); y[:len(x)] += x; y[:n] += (g * np.abs(x).max() * th)[:, None]
    return y


def main():
    T = {}
    rnd = np.random.RandomState(303)
    # ================================================================== voice
    v = load(os.path.join(EP1, "audio", "narr_ep1.wav"), 1)[:, 0]
    a = int(round(F0 * SR)); v = v[a:a + N]; v = np.concatenate([v, np.zeros(N - len(v))])
    voice = X.st(v) * db(4.0)
    # ================================================================== beds
    amb = np.zeros((N, 2)); fx = np.zeros((N, 2)); mus = np.zeros((N, 2))
    hits = np.zeros((N, 2))                                       # v3: short hits and clicks, no duck, no guarantee (see HITS below)
    envs = follower(v, 0.03, 0.5); envf = follower(v, 0.005, 0.12)    # v3: slow (duck, siren carve) / fast (hits carve) voice envelopes
    INSIDE = ["S078", "S081", "S083", "S084", "S088", "S089", "S090", "S092", "S094", "S095", "S096", "S097"]
    rain = loop_bed(os.path.join(HOOK_SFX, "rain_heavy_road.wav"), F0, F0 + DUR)
    sir = loop_bed(os.path.join(HOOK_SFX, "sirens_city_far.wav"), F0, F0 + DUR, 1.0)
    inside = steps(INSIDE, -3.0, 0.0)
    amb += (rain + 0.35 * sir) * inside[:, None]
    rm = X.st(X.rain_metal(DUR, 70, seed=31), 0.2, 0.6)
    amb += 0.25 * rm * steps(INSIDE, 0.0, -9.0)[:, None]
    t_boff = shot("S092")[0] + 1.0; T["beacons_off"] = t_boff
    bh = X.st(X.beacon_hum(DUR, F0), 0.0, 0.5)
    amb += 0.05 * bh * curve([(F0, 0), (t_boff, 0), (t_boff + 0.05, -60), (F0 + DUR, -60)])[:, None]
    amb *= db(-36.0) / rms(amb[: int(30 * SR)])
    # ================================================================== music
    t67 = shot("S067")[0]; t77 = shot("S077")[0]; t78 = shot("S078")[0]; t80 = shot("S080")[0]
    t_slam = t77 + 5 / 24.0; T["door_shut"] = t_slam
    t_sw = shot("S084")[0] + 0.71; T["siren_on"] = t_sw
    t_off = shot("S089")[0] + 0.25; T["siren_off"] = t_off
    t_hit1 = shot("S093")[0] + 0.70; t_hit2 = shot("S093")[0] + 1.02; T["S093_hits"] = (t_hit1, t_hit2)
    mus += music_seg("Rain_on_the_Concrete.mp3", F0, 42.03 - (t67 - F0), t67 - F0 + 0.6, fin=0.4, fout=0.6)
    offA = 47.142 - t_slam
    chaseA = music_seg("Brutal_Pursuit.mp3", t67 - 0.05, t67 - 0.05 + offA, t78 + 1.5 - t67, fin=0.25, fout=1.5)
    mus += chaseA * curve([(F0, -3), (shot("S069")[0], -3), (shot("S069")[0] + 0.3, 0), (t_slam + 1.2, 0), (t78, -8), (F0 + DUR, -8)])[:, None]
    offB = 18.032 - t_sw
    mus += music_seg("Rain_on_the_Concrete.mp3", t80, t80 + offB, t_sw + 0.45 - t80, fin=0.5, fout=0.45)
    chaseB = music_seg("Brutal_Pursuit.mp3", t_hit1 - 0.06, 33.46 - 0.06, F0 + DUR - t_hit1 + 0.06, fin=0.02, fout=1.2)
    mus += chaseB
    T["music"] = dict(bedA_src0=round(42.03 - (t67 - F0), 3), chaseA_src0=round(t67 - 0.05 + offA, 3), bedB_src0=round(t80 + offB, 3), chaseB_src0=33.40)
    mus *= db(-27.5) / rms(mus[I(F0 + 1): I(t67)])
    # ================================================================== effects
    def steps_run(t0, t1, rate, g, pan=0.0, seed=0, heavy=1.0, jit=0.02):
        t = t0; k = 0
        while t < t1:
            put(fx, X.footstep(seed=seed + k, heavy=heavy), t + rnd.uniform(-jit, jit), g + rnd.uniform(-1.5, 1.0), pan=pan + rnd.uniform(-0.15, 0.15)); t += 1.0 / rate; k += 1
    def horde(t0, t1, g0, g1, seed, rate=11.0):
        """many feet and throats: a roar left and right and a rain of footsteps, from g0 to g1 dB."""
        d = t1 - t0
        for pn, sd in ((-0.6, seed), (0.6, seed + 7)):
            x = X.st(X.crowd_roar(d + 0.4, sd), pn, 0.8); n = len(x)
            x *= db(np.linspace(g0, g1, n))[:, None]; put(fx, x, t0, -8.0, fin=0.15, fout=0.3)
        t = t0; k = 0
        while t < t1:
            g = g0 + (g1 - g0) * (t - t0) / d
            put(fx, X.footstep(seed=seed + 100 + k, heavy=0.9), t, g - 12.0 + rnd.uniform(-2, 1), pan=rnd.uniform(-0.8, 0.8)); t += rnd.exponential(1.0 / rate); k += 1
    lunge = load(os.path.join(HOOK_SFX, "zombie_lunge.wav")); cutter = load(os.path.join(HOOK_SFX, "hydraulic_cutter.wav"))
    pry = load(os.path.join(HOOK_SFX, "car_door_pry.wav")); trailer = load(os.path.join(HOOK_SFX, "hit_trailer.wav"))
    # the car alarm of scene 02, far, until they are in the truck
    al = X.st(X.car_alarm(t77 + 1.0 - F0, F0), -0.5, 0.3)
    alarm = np.zeros((N, 2)); put(alarm, X.far(al, 0.8), F0, -6.0, fout=1.5)
    fx += alarm * db(-17.0)
    # S062-S066: Praew hauling at the wreck: breath, cloth, the frame creaking
    for k, (sid, dt) in enumerate((("S062", 0.5), ("S063", 0.25), ("S063", 0.95), ("S064", 0.4), ("S064", 1.5), ("S065", 0.5), ("S065", 1.6))):
        a_ = shot(sid)[0]
        put(fx, X.breath(0.42, "out" if k % 2 else "in", 200 + k, f=1250), a_ + dt, -14.0, pan=-0.1)
        put(fx, X.cloth_press(0.5, 210 + k), a_ + dt + 0.1, -15.0, pan=-0.1)
    a_, b_ = shot("S065"); put(fx, X.scrape(0.8, 221), a_ + 0.9, -12.0, pan=0.2)
    a_, b_ = shot("S066"); put(fx, X.scrape(0.7, 222), a_ + 0.5, -13.0, pan=0.1); put(fx, X.breath(0.5, "out", 223, f=850), a_ + 1.4, -13.0)
    # S067: the horde far down the road
    a_, b_ = shot("S067"); horde(a_, b_ + 0.3, -9.0, -3.0, 230)
    put(fx, X.far(X.growl(1.4, 80, seed=231, hard=0.9, rise=0.2), 0.5), a_ + 0.6, -10.0, pan=-0.3)
    # S068: Kong stops: breath, the horde behind him
    a_, b_ = shot("S068"); horde(a_, b_, -12.0, -10.0, 240, rate=6.0)
    for k, dt in enumerate((0.2, 0.9, 1.7, 2.5)): put(fx, X.breath(0.45, "in" if k % 2 == 0 else "out", 241 + k, f=950), a_ + dt, -12.0)
    # S069: he runs back
    CAD = dict(kong=2 / 0.62, james=2 / 0.56, praew=2 / 0.54, tos=2 / 0.60, sprint=2 / 0.50)    # v3: footfalls / s of gait9's cycles
    a_, b_ = shot("S069"); steps_run(a_ + 0.08, b_, CAD["kong"], -6.0, seed=250, heavy=1.1)
    # S070: the cutter in the door gap (the hook's recordings), three pushes
    a_, b_ = shot("S070"); T["cutter"] = a_
    put(fx, cutter[: int((b_ - a_ + 0.5) * SR)], a_ + 0.02, -6.0, pan=0.1, fout=0.3)
    for k in range(3): put(hits, X.clank(260 + k), a_ + (8, 21, 34)[k] / 24.0, -8.0, pan=0.15)     # v3: on the first flash frames
    T["S070_clanks"] = [a_ + (8, 21, 34)[k] / 24.0 for k in range(3)]
    # S071: the door gives, Tos comes out
    a_, b_ = shot("S071"); put(fx, pry, a_ - 0.12, -5.0, pan=0.1, fout=0.3); put(fx, X.cloth_press(0.8, 263), a_ + 0.5, -12.0)
    put(fx, X.breath(0.6, "in", 264, f=800), a_ + 0.9, -11.0)
    # S072-S074: James on the car roofs
    a_, b_ = shot("S072"); put(hits, X.roof_bang(270), a_ + 0.3, -12.0, pan=0.4); put(hits, X.roof_bang(271), a_ + 1.2, -13.0, pan=0.4)
    a_, b_ = shot("S073")
    for k in range(4): put(hits, X.roof_bang(272 + k), a_ + 0.06 + 0.25 * k, -7.0, pan=0.5 - 0.25 * k)
    # v3: on the jump take (jump_take): push-off sc656 (a_+0.417), landing sc662 (a_+0.667), steps sc674 / sc680
    a_, b_ = shot("S074"); put(hits, thump(X.roof_bang(277), 70.0, 0.18, 0.7), a_ + 0.417, -5.0, pan=0.2)
    put(hits, thump(X.footstep(seed=278, heavy=1.4), 58.0, 0.24, 1.0), a_ + 0.667, -4.0, pan=-0.1)
    put(fx, X.footstep(seed=279, heavy=1.0), a_ + 1.167, -8.0, pan=-0.2); put(fx, X.footstep(seed=276, heavy=1.0), a_ + 1.417, -9.0, pan=-0.25)
    T["S074_pushoff_landing"] = [a_ + 0.417, a_ + 0.667]
    # S075: the junior on the roof behind him
    a_, b_ = shot("S075"); put(hits, X.roof_bang(280), a_ + 0.15, -6.0, pan=0.3)
    put(fx, X.growl(1.5, 92, seed=281, hard=1.1, rise=0.2), a_ + 0.9, -6.0, pan=0.25, fout=0.3); put(fx, lunge, a_ + 1.7, -8.0, pan=0.25)
    # S076: four run for the truck, the pack behind
    a_, b_ = shot("S076")
    for k, who in enumerate(("james", "tos", "praew", "kong")):     # v3: gait9 cadence (Praew's clock runs at Tos's speed: x0.86)
        steps_run(a_ + 0.05 * k, b_, CAD[who] * (0.86 if who == "praew" else 1.0), -9.0, pan=-0.3 + 0.2 * k, seed=290 + 20 * k)
    horde(a_ + 0.6, b_ + 0.3, -8.0, -4.0, 300, rate=7.0)
    # S077: the junior sprints in, the door shuts (no door sound on disk), his body on the panel, then his hands
    a_, b_ = shot("S077"); t_arr = a_ + 0.46; T["junior_at_door"] = t_arr
    steps_run(a_ + 0.02, t_arr, CAD["sprint"], -7.0, pan=0.2, seed=310, heavy=1.1)
    put(hits, thump(Y.door_slam(seed=40), 55.0, 0.26, 1.0), t_slam - 0.01, -3.0, pan=0.05)   # v2: the door itself; v3: hits bus,
                                                                                  # its body passes, its mids are carved under the word
    put(hits, thump(X.body_panel(seed=311, big=1.0), 60.0, 0.2, 0.8), t_arr, -2.0, pan=0.1); put(fx, X.car_rock(), t_arr + 0.05, -12.0)
    put(fx, X.growl(b_ - t_arr, 96, seed=312, hard=1.1), t_arr + 0.1, -9.0, pan=0.15, fout=0.2)
    t = t_arr + 0.42; k = 0
    while t < b_: put(fx, X.hand_slap(313 + k), t, -7.0, pan=0.2 if k % 2 else -0.05); t += 0.31; k += 1
    # S078-S079: inside: his hands and his voice through the glass
    a_ = shot("S078")[0]; b_ = shot("S079")[1]; t = a_ + 0.1; k = 0
    while t < b_ - 0.2:
        put(fx, X.far(X.hand_slap(330 + k), 0.45), t, -5.0 - 0.5 * (k % 3), pan=0.35); t += 0.34 + 0.08 * (k % 2); k += 1
    put(fx, X.far(X.growl(b_ - a_, 90, seed=350, hard=0.9), 0.5), a_, -11.0, pan=0.35, fout=0.4)
    put(fx, X.breath(0.6, "in", 351, f=900), shot("S079")[0] + 1.2, -12.0, pan=-0.1); put(fx, X.breath(0.7, "out", 352, f=850), shot("S079")[0] + 2.2, -12.0, pan=-0.1)
    # v2: the engine.  Starter under Kong's reach for the key (S079), the diesel catches on the cut to S080, pulls away, drives
    # (S081), stops behind the lorry (S082) and idles to the end of the scene; tyres while it moves; inside shots hear it muffled
    t79, t81, t82 = shot("S079")[0], shot("S081")[0], shot("S082")[0]
    t_crank = t79 + 3.25; t_catch = t_crank + 0.62; T["engine_start"] = t_crank; T["engine_catch"] = t_catch
    put(fx, Y.starter(0.70, seed=51), t_crank, -9.0, pan=0.1)
    put(hits, Y.switch_click(seed=52, hard=0.6), t_crank - 0.05, -10.0, pan=0.1)
    tt_ = F0 + np.arange(N) / SR
    rpm = np.interp(tt_, [t_catch, t_catch + 0.18, t_catch + 0.6, t80 + 0.1, t80 + 1.3, t81, t81 + 1.6, t82 - 0.2, t82 + 0.55, t82 + 1.2, F0 + DUR],
                    [0, 1150, 800, 820, 1750, 1650, 1600, 1150, 760, 740, 740])
    run_ = (tt_ >= t_catch).astype(np.float64)
    spd = np.interp(tt_, [t80 + 0.1, t80 + 1.3, t81, t81 + 1.6, t82 - 0.2, t82 + 0.55], [0.0, 0.6, 0.7, 0.68, 0.45, 0.0], left=0.0, right=0.0)
    i0 = I(t_catch)
    m_in = mask(INSIDE)
    d_out = Y.diesel(np.maximum(rpm[i0:], 600.0), inside=0.0, seed=61); d_in = Y.diesel(np.maximum(rpm[i0:], 600.0), inside=0.9, seed=61)
    if d_out.ndim == 1: d_out, d_in = X.st(d_out, 0.0), X.st(d_in, 0.0)
    mi = m_in[i0:][:, None]
    eng = np.zeros((N, 2)); eng[i0:] = (d_out * (1 - mi) + d_in * mi * db(-3.0)) * run_[i0:, None]
    eng[i0:i0 + int(0.05 * SR)] *= np.linspace(0, 1, int(0.05 * SR))[:, None]
    load_ = db(np.interp(rpm, [700, 1800], [0.0, 6.0]))           # louder under load
    eng *= load_[:, None] * db(-29.0) / rms(eng[I(t82 + 1.5):I(t82 + 4.5)])
    fx += eng
    ty = Y.tyres_wet(spd, seed=71)
    if ty.ndim == 1: ty = X.st(ty, 0.0)
    fx += ty * (1 - 0.6 * m_in)[:, None] * db(-22.0) / max(rms(ty[I(t81):I(t81 + 1.5)]), 1e-9)
    put(fx, Y.brake_stop(1.0, seed=91), t82 - 0.35, -10.0, pan=0.0)
    # v3: one wiper track from S081 to the end on the clock cab.wipers(scene time - S081 + 0.2); the re-rendered cab shots
    # (S084 S088 S090 S094 S095 S096 S097) are driven by the same clock; quieter on the outside shots
    wp = Y.wipers(F0 + DUR - t81 + 0.06, 0.2, inside=1.0, seed=80)
    if wp.ndim == 1: wp = X.st(wp, 0.0)
    wbuf = np.zeros((N, 2)); put(wbuf, wp, t81, -13.0, fin=0.04)
    fx += wbuf * (db(-10.0) + (1 - db(-10.0)) * m_in)[:, None]
    # S080: the truck pulls out; the junior runs with it and falls
    a_, b_ = shot("S080"); steps_run(a_ + 0.05, a_ + 1.4, CAD["sprint"], -7.0, pan=-0.1, seed=360)
    put(hits, thump(X.body_panel(seed=361, big=0.6), 60.0, 0.2, 0.8), a_ + 1.62, -6.0, pan=-0.1)
    put(hits, thump(X.footstep(seed=362, heavy=1.5), 55.0, 0.22, 0.9), a_ + 1.66, -6.0, pan=-0.1)
    put(fx, X.far(X.growl(1.0, 88, seed=363, hard=1.0), 0.4), a_ + 1.7, -10.0, pan=-0.2, fout=0.4)
    # S082: the stop behind the lorry (brakes above)
    a_, b_ = shot("S082"); put(fx, X.car_rock(), a_ + 0.55, -8.0)
    # S083-S084: the hand goes by itself; the switch; the siren
    a_, b_ = shot("S083"); put(fx, X.cloth_press(0.6, 370), a_ + 1.2, -15.0)
    put(hits, Y.switch_click(seed=101, hard=1.0), t_sw - 0.02, 0.0, pan=-0.1)     # v2: the rocker (was the watch tick)
    s_o = Y.siren(t_off - t_sw, inside=0.0, seed=7); s_i = Y.siren(t_off - t_sw, inside=1.0, seed=7)   # v2: the truck's own siren
    mi = m_in[I(t_sw):I(t_sw) + len(s_o)][:, None]
    s = s_o * (1 - mi) + s_i * mi * db(-4.0)
    s *= db(-19.0) / rms(s)                                                      # the scene's loudest sustained sound (before ducking)
    sb = fband(s, 500.0, 4000.0); ev = envs[I(t_sw):I(t_sw) + len(s)]           # v3: its 0.5-4 kHz carved 12 dB under the voice
    s = (s - sb) + sb * db(-12.0 * np.clip(ev / 0.02, 0, 1))[:, None]            # ('หยุดวิ่ง' had 6.9 dB in that band)
    sirbuf = np.zeros((N, 2)); put(sirbuf, s, t_sw, 0.0, fin=0.02, fout=0.03)
    fx += sirbuf / db(-7.0)                                                      # not trimmed with the small effects
    # S085-S087: the horde on the lanes runs, stops (S086, 1.2 s in), turns
    a_, b_ = shot("S086"); t_stop = a_ + 1.20; T["horde_stops"] = t_stop
    horde(shot("S085")[0], t_stop, -8.0, -6.0, 380, rate=9.0)
    steps_run(t_stop, b_, CAD["praew"], -11.0, pan=0.5, seed=390); steps_run(t_stop + 0.1, b_, CAD["tos"], -12.0, pan=-0.4, seed=400)
    a_, b_ = shot("S087")
    for k in range(3): put(fx, X.growl(0.7, 70 + 6 * k, seed=410 + k, hard=0.6, rise=0.3), a_ + 0.30 + 0.48 * k, -8.0, pan=-0.3 + 0.3 * k, fout=0.2)
    # S089: the flat of his hand on the switch: the siren is gone
    put(fx, X.cloth_press(0.3, 420), t_off - 0.08, -9.0, pan=-0.1); put(hits, Y.switch_click(seed=102, hard=1.0), t_off - 0.02, 0.0, pan=-0.1)
    # S090-S092: too late: they come. Far, then close; the beacons off
    a_ = shot("S090")[0]; put(fx, X.breath(0.5, "in", 430, f=900), a_ + 0.3, -11.0)
    horde(a_ + 0.4, shot("S091")[0], -16.0, -9.0, 440, rate=6.0)
    horde(shot("S091")[0], shot("S092")[0], -6.0, -1.0, 450, rate=13.0)
    horde(shot("S092")[0], t_hit1, -7.0, -3.0, 460, rate=11.0)
    put(hits, Y.switch_click(seed=103, hard=0.8), t_boff - 0.02, -1.0, pan=-0.1)
    # S093: two bodies on the truck's side, then hands
    for k, th in enumerate((t_hit1, t_hit2)):
        put(hits, thump(X.body_panel(seed=470 + k, big=1.0), 58.0 - 4 * k, 0.24, 1.0), th, 0.0, pan=0.3 - 0.2 * k); put(fx, X.car_rock(seed=472 + k), th + 0.04, -9.0)
    put(fx, trailer, t_hit1 - 0.02, -9.0, fout=0.6); put(fx, lunge, t_hit1 + 0.1, -8.0, pan=0.3)
    put(fx, X.growl(1.2, 98, seed=474, hard=1.2), t_hit2 + 0.05, -6.0, pan=0.1, fout=0.2)
    # S094-S097: the truck surrounded: hands and bodies on the panels, the pack around it
    a_ = shot("S094")[0]; b_ = F0 + DUR; t = a_ - 0.25; k = 0
    while t < b_ - 0.1:
        x = X.roof_bang(480 + k) if k % 3 == 0 else X.hand_slap(480 + k)
        put(fx, X.far(X.st(x, rnd.uniform(-0.6, 0.6)), 0.3), t, -6.0 + rnd.uniform(-3, 0)); t += rnd.uniform(0.22, 0.42); k += 1
    horde(a_, b_, -9.0, -6.0, 520, rate=5.0)
    for k, (dt, f0) in enumerate(((0.4, 86), (2.7, 94), (5.1, 80), (7.0, 100))):
        put(fx, X.far(X.growl(1.3, f0, seed=530 + k, hard=1.0, rise=0.15), 0.35), a_ + dt, -9.0, pan=(-0.5, 0.5, -0.2, 0.4)[k], fout=0.3)
    fx *= db(-7.0)
    # ================================================================== ducking + the guarantee (as scene 02)
    env = np.convolve(np.abs(v), np.ones(int(0.12 * SR)) / int(0.12 * SR), "same")      # (measurement: which samples are voiced)
    duck = db(-8.0 * np.clip(envs / 0.02, 0, 1)); fxduck = db(-9.0 * np.clip(envs / 0.02, 0, 1))   # v3: slow release, 1 dB shallower
    bed = amb * duck[:, None] + mus * duck[:, None] + fx * fxduck[:, None]
    # v3: HITS: no duck, no guarantee; the lows (< 300 Hz) always pass, the 0.3-8 kHz part dips 15 dB only while a word sounds
    hits *= db(-13.0)                                             # (first try -7 dB: the S093 hits masked a word, limiter -6 dB)
    hb = fband(hits, 300.0, 8000.0)
    hits = (hits - hb) + hb * db(-15.0 * np.clip(envf / 0.015, 0, 1))[:, None]
    speak = env > 0.012
    win = int(0.4 * SR); hop = int(0.1 * SR)
    gfix = np.ones(N); vv = voice.mean(1)
    for i in range(0, N - win, hop):
        m = speak[i:i + win]
        if m.mean() < 0.5: continue
        r = 20 * np.log10(rms(vv[i:i + win][m]) / rms(bed[i:i + win].mean(1)[m]))
        if r < FLOOR_DB: gfix[i:i + win] = np.minimum(gfix[i:i + win], db(r - FLOOR_DB))
    from numpy.lib.stride_tricks import sliding_window_view as swv
    D = 480; gd = gfix[::D]; k = 15
    gm = swv(np.pad(gd, (k, k), mode="edge"), 2 * k + 1).min(1)
    gd2 = np.convolve(np.pad(gm, (k, k), mode="edge"), np.ones(2 * k + 1) / (2 * k + 1), "valid")
    gs = np.interp(np.arange(N), np.arange(len(gd2)) * D, gd2)
    bed *= gs[:, None]
    cut = 20 * np.log10(gs[::4800] + 1e-9)
    T["guarantee_cuts_over_3db"] = [(round(i * 0.1, 1), round(float(c), 1)) for i, c in enumerate(cut) if c < -3.0]
    T["guarantee_max_cut_db"] = round(float(20 * np.log10(gs.min())), 1)
    # ================================================================== measure, limit, write
    rep = measure(voice, bed, speak)
    rep["cues"] = {k_: (round(v_ - F0, 3) if isinstance(v_, float) and not k_.startswith("guarantee") else
                        [round(x_ - F0, 3) for x_ in v_] if k_ in ("S093_hits", "S070_clanks", "S074_pushoff_landing") else v_) for k_, v_ in T.items()}
    rep["cue_clock"] = "scene seconds"
    rep["missing_sounds"] = MISSING
    rep["with_hits"] = {k_: v_ for k_, v_ in measure(voice, bed + hits, speak).items() if k_ in ("overall_db", "window_min_db", "window_p5_db", "sentence_min")}
    pump = []                                                     # v3: how far the bed rises in the pauses inside a sentence
    bl = 20 * np.log10(np.convolve(np.abs(bed.mean(1)), np.ones(4800) / 4800, "same")[::480] + 1e-9)
    sp = speak[::480]
    for i in range(10, len(sp) - 10):
        if not sp[i] and sp[i - 10:i].any() and sp[i + 1:i + 11].any(): pump.append(bl[i] - np.median(bl[max(0, i - 10):i][sp[max(0, i - 10):i]]))
    rep["bed_rise_in_word_gaps_db"] = dict(median=round(float(np.median(pump)), 1), p95=round(float(np.percentile(pump, 95)), 1)) if pump else None
    mix = voice + bed + hits
    k = int(0.004 * SR)
    g = np.minimum(1, db(-1.5) / np.maximum(np.abs(mix).max(1), 1e-9)); g = swv(np.pad(g, (k, k), mode="edge"), 2 * k + 1).min(1)
    mix *= g[:, None]
    rep["limiter_max_db"] = round(float(20 * np.log10(g.min())), 2)
    write(os.path.join(HERE, "mix_sc03.wav"), mix)
    for nm, x in (("voice", voice), ("bed", bed), ("music", mus * duck[:, None] * gs[:, None]), ("amb", amb * duck[:, None] * gs[:, None]), ("fx", fx * fxduck[:, None] * gs[:, None]),
                  ("hits", hits)):
        write(os.path.join(HERE, "stems", nm + ".wav"), x)
    I_, tp = loud(os.path.join(HERE, "mix_sc03.wav"))
    if tp > -1.0:                                                # inter-sample peaks over the ceiling: one plain trim of the whole mix
        trim = -1.2 - tp; mix *= db(trim); rep["true_peak_trim_db"] = round(trim, 2)
        write(os.path.join(HERE, "mix_sc03.wav"), mix); I_, tp = loud(os.path.join(HERE, "mix_sc03.wav"))
    rep.update(mix_lufs=I_, mix_true_peak=tp, voice_lufs=loud(os.path.join(HERE, "stems", "voice.wav"))[0], bed_lufs=loud(os.path.join(HERE, "stems", "bed.wav"))[0],
               seconds=round(N / SR, 3))
    # the level of each layer per 5 s (dB RMS), to see that nothing is empty or runaway
    rep["per_5s_db"] = [dict(t=i * 5, voice=round(20 * np.log10(rms(voice[i * 5 * SR:(i + 1) * 5 * SR])), 1), bed=round(20 * np.log10(rms(bed[i * 5 * SR:(i + 1) * 5 * SR])), 1))
                        for i in range(int(DUR // 5) + 1) if i * 5 * SR < N]
    json.dump(rep, open(os.path.join(HERE, "mix_sc03_report.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps({k: v for k, v in rep.items() if k not in ("windows", "sentences", "missing_sounds")}, indent=1, ensure_ascii=False))


def measure(voice, bed, speak):
    vv = voice.mean(1); bb = bed.mean(1)
    out = dict(rule="voice RMS over bed RMS on the voiced samples; windows 0.4 s, hop 0.1 s, counted when the voice is active in >= 50 % of the window")
    out["overall_db"] = round(20 * np.log10(rms(vv[speak]) / rms(bb[speak])), 1)
    win = int(0.4 * SR); hop = int(0.1 * SR); W_ = []
    for i in range(0, N - win, hop):
        m = speak[i:i + win]
        if m.mean() < 0.5: continue
        W_.append((round(i / SR, 2), round(20 * np.log10(rms(vv[i:i + win][m]) / rms(bb[i:i + win][m])), 1)))
    r = np.array([w[1] for w in W_])
    out.update(windows_n=len(W_), window_min_db=float(r.min()), window_p5_db=round(float(np.percentile(r, 5)), 1), window_mean_db=round(float(r.mean()), 1),
               window_median_db=round(float(np.median(r)), 1), worst_windows=sorted(W_, key=lambda w: w[1])[:8])
    sents = {}
    for c in CUT["captions"]:
        s = sents.setdefault(c["id"], [F0 + c["t0"], F0 + c["t1"]]); s[1] = F0 + c["t1"]
    per = []
    for sid, (a, b) in sents.items():
        i, j = I(a), I(b); m = speak[i:j]
        if m.sum() < SR * 0.05: continue
        per.append((sid, round(20 * np.log10(rms(vv[i:j][m]) / rms(bb[i:j][m])), 1)))
    out["sentences"] = per
    out["sentence_min"] = min(per, key=lambda p: p[1])
    out["windows"] = W_
    return out


def write(p, x):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f64le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_f32le", p], input=np.asarray(x, np.float64).tobytes(), check=True)


def loud(p):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    tail = r[r.rindex("Summary:"):]
    I_ = float(tail.split("I:")[1].split("LUFS")[0]); tp = tail.split("Peak:")[1].split("dBFS")[0].strip()
    return I_, (float(tp) if tp not in ("-inf", "inf") else -120.0)


if __name__ == "__main__":
    main()
