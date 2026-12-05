"""mix_sc04.py -- the sound of SCENE 04 (film 202.708 .. 256.208 s = scene frames 0..1284), sample 0 = scene frame 0.  DRAFT mix.

    python3 mix_sc04.py            -> mix_sc04.wav (48 kHz stereo float), stems/*.wav, mix_sc04_report.json

Built on ep1/audio/sc03/mix_sc03.py (same voice level, beds, ducking, guarantee, limiter; its helper functions copied).
Voice   ep1/audio/narr_ep1.wav (film clock), unprocessed, centre, +4 dB (the character lines s72-s75 are in it).
Music   Rain_on_the_Concrete (tension)  S098-S104, its 18.03 phrase hit on the flare catching (S104)
        The_Shadows_Pulse (pulse)       S105-S111 (the flare out, the horde gone after it, the escape down the stair)
        no music S112-S118 ('ข้างล่างมืด และเงียบ': drips, the rain curtain, their breathing)
        Unsent_Letter, soft             S119-S120 (the phone, no call from his daughter)
Beds    rain_heavy_road + sirens_city_far (the hook's); rain on metal, louder in the cab (S099-S104); under the deck the road
        rain is a far low-passed curtain, drips close.
Effects scene 02's synthesiser (X), scene 03's (Y), and sfx_synth4.py (Z, this folder): shutter, flare strike / hiss /
        whoosh / landing, steel-stair steps, drips, velcro, radio knob, door latch + hinge, thumb on wet glass.
12-04 (v2, review of the draft; the sc03 v3 fixes): every narration / character take ends in a 50 ms raised-cosine fade at
        its last sample (the takes stopped dead, worst s72 at 41.27 s) and starts with a 4 ms fade-in; the duck follows the
        voice through a 0.7 s hold (no release in the pauses between words; 40 ms attack, 0.3 s release, 20 ms look-ahead);
        the short hits and clicks are on their own bus (HITS: no duck, no guarantee, their 0.3-8 kHz part carved 15 dB only
        while a word sounds); footsteps on the walk cycle's contacts (gait8 walk: a footfall every T/2 = 0.46 s) in S107,
        S110 and S112; the S113 velcro is a soft rustle (the pouch is never opened on screen); the S102 radio static is gone
        (masked anyway); the S107 door bump +5 dB; the limiter's gain is a min-filter plus a box average (no one-sample steps).
"""
import os, sys, json, math, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "sc02"))
import sfx_synth as X
sys.path.insert(0, os.path.join(HERE, "..", "sc03"))
import sfx_synth3 as Y
sys.path.insert(0, HERE)
import sfx_synth4 as Z
PROJ = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
EP1 = os.path.join(PROJ, "ep1")
SR = 48000
FPS = 24
CUT = json.load(open(os.path.join(EP1, "pipe", "cut", "sc04.json"), encoding="utf-8"))
F0 = CUT["film_f0"] / float(FPS)
DUR = CUT["frames"] / float(FPS)
N = int(round(DUR * SR))
FLOOR_DB = 14.0
HOOK_SFX = os.path.join(PROJ, "audio", "ep1_hook", "sfx")
SUNO = os.path.join(PROJ, "audio", "suno")
db = lambda d: 10 ** (d / 20.0)
rms = lambda x: float(np.sqrt(np.mean(np.asarray(x) ** 2)) + 1e-12)
from numpy.lib.stride_tricks import sliding_window_view as swv
TIMING = json.load(open(os.path.join(EP1, "audio", "narr_ep1_timing.json"), encoding="utf-8"))
STEP_T = 0.92 / 2                                           # v2: gait8 walk (sc04_lib.walk_cyc): period 0.92 s, a footfall every T/2
MISSING = ["horde / crowd bodies are scene 02 synth layers (no recording)", "no recorded metal-stair or door sounds: synthesised (sfx_synth4.py)"]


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
    x = load(os.path.join(SUNO, f)); a = int(round(t_src * SR)); n = min(int(round(dur * SR)), len(x) - a)
    y = x[a:a + n].copy()
    k = int(fin * SR)
    if k: y[:k] *= np.linspace(0, 1, k)[:, None]
    k = int(fout * SR)
    if k: y[-k:] *= np.linspace(1, 0, k)[:, None]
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


def follower(x, att, rel, hold=0.0, lead=0.0, rate=1000):
    """v2 (sc03 v3): mean |x| per 1 ms block, held for `hold` s (running max), `lead` s early, through a one-pole attack /
    release follower, back at the sample rate."""
    hop = SR // rate; n = len(x) // hop
    e = np.abs(np.asarray(x[:n * hop])).reshape(n, hop).mean(1)
    if hold > 0:
        h = int(hold * rate); e = swv(np.pad(e, (h, 0), mode="edge"), h + 1).max(1)
    if lead > 0:
        l_ = int(lead * rate); e = np.concatenate([e[l_:], np.full(l_, e[-1])])
    a, r = np.exp(-1.0 / (att * rate)), np.exp(-1.0 / (rel * rate))
    y = np.zeros(n); c = 0.0
    for i in range(n):
        xi = e[i]; k = a if xi > c else r; c = k * c + (1 - k) * xi; y[i] = c
    return np.interp(np.arange(N), np.arange(n) * hop + hop / 2, y)


def fband(x, lo, hi):
    """v2 (sc03 v3): the lo..hi Hz part of x (n, 2) by an FFT mask with soft skirts."""
    Xf = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1.0 / SR)
    up = np.ones_like(f) if lo <= 0 else np.clip((f - 0.75 * lo) / (0.5 * lo), 0, 1)
    m = np.minimum(up, np.clip((1.25 * hi - f) / (0.5 * hi), 0, 1))
    return np.fft.irfft(Xf * m[:, None], n=len(x), axis=0)


def thump(x, f=62.0, dur=0.22, g=0.9):
    """v2 (sc03 v3): a hit with a low body: a decaying sine (f falling 25 %) at g x the hit's peak, under it."""
    x = np.asarray(x, np.float64)
    if x.ndim == 1: x = X.st(x, 0.0)
    n = int(dur * SR); t = np.arange(n) / SR
    th = np.sin(2 * np.pi * f * t * (1 - 0.125 * t / dur)) * np.exp(-t / (dur / 4)) * (1 - np.exp(-t / 0.002))
    y = np.zeros((max(len(x), n), 2)); y[:len(x)] += x; y[:n] += (g * np.abs(x).max() * th)[:, None]
    return y


def take_fades(v, fout=0.050, fin=0.004):
    """v2: each scene-04 take ends in a raised-cosine fade at its last sample (the TTS takes stop dead) and starts with a
    short fade-in.  Returns the voice and the take ends (scene seconds)."""
    v = v.copy(); ends = []
    for s in TIMING["sentences"]:
        if s.get("scene") != "04": continue
        e = I(s["voice_end"]); a = max(0, e - int(0.15 * SR)); b = min(len(v), e + int(0.15 * SR))
        nz = np.nonzero(np.abs(v[a:b]) > 1e-4)[0]
        if len(nz) == 0: continue
        e2 = a + int(nz[-1]) + 1; i0 = max(0, e2 - int(fout * SR))
        v[i0:e2] *= 0.5 * (1.0 + np.cos(np.pi * np.arange(e2 - i0) / max(e2 - i0, 1)))
        st = I(s["start"]); n_ = int(fin * SR)
        if 0 <= st < len(v) - n_: v[st:st + n_] *= np.linspace(0.0, 1.0, n_)
        ends.append(round(e2 / SR + F0, 3))
    return v, ends


def contacts(a_, t_walk0, dur, t_from=0.0, t_to=1e9):
    """v2: footfalls (film s) of a gait8 walk that starts t_walk0 s after the shot start a_ and lasts dur s: one every STEP_T,
    the first on its start, each on the first on-twos frame that shows it (the pose clock runs on twos from the shot's
    first frame, which is an even film frame in S107 / S110 / S112), kept when t_from <= shot time < t_to."""
    out = []; j = 0
    while j * STEP_T <= dur + 1e-6:
        tw = t_walk0 + j * STEP_T; j += 1
        tq = math.ceil(tw * 12.0 - 1e-6) / 12.0
        if t_from <= tq < t_to: out.append(a_ + tq)
    return out


def main():
    T = {}
    rnd = np.random.RandomState(404)
    # ================================================================== voice
    v = load(os.path.join(EP1, "audio", "narr_ep1.wav"), 1)[:, 0]
    a = int(round(F0 * SR)); v = v[a:a + N]; v = np.concatenate([v, np.zeros(N - len(v))])
    v, T["take_ends"] = take_fades(v)                           # v2
    voice = X.st(v) * db(4.0)
    envs = follower(v, 0.04, 0.30, hold=0.7, lead=0.02)          # v2: the duck's envelope: no release in the pauses between words
    envf = follower(v, 0.005, 0.12)                              # v2: fast, for the hits carve
    hits = np.zeros((N, 2))                                       # v2: short hits and clicks, no duck, no guarantee (see HITS below)
    # ================================================================== beds
    amb = np.zeros((N, 2)); fx = np.zeros((N, 2)); mus = np.zeros((N, 2))
    INSIDE = ["S099", "S100", "S101", "S102", "S103", "S104"]
    UNDER = ["S112", "S113", "S114", "S115", "S116", "S117", "S118", "S119", "S120"]
    rain = loop_bed(os.path.join(HOOK_SFX, "rain_heavy_road.wav"), F0, F0 + DUR)
    sir = loop_bed(os.path.join(HOOK_SFX, "sirens_city_far.wav"), F0, F0 + DUR, 1.0)
    m_in = mask(INSIDE); m_un = mask(UNDER, 0.15)
    def lowpass(x, f):
        out = np.zeros_like(x)
        for c in range(2): out[:, c] = X.ff(x[:, c], "lowpass=f=%d,lowpass=f=%d" % (f, f))
        return out
    rain_lp = lowpass(rain, 1300)
    amb += (rain * (1 - m_un)[:, None] * db(0.0) + rain_lp * m_un[:, None] * db(-4.0)) * steps(INSIDE, -3.0, 0.0)[:, None]
    amb += 0.35 * sir * db(-6.0 * 1.0) * (1 - 0.7 * m_un)[:, None]
    rm = X.st(X.rain_metal(DUR, 70, seed=41), 0.2, 0.6)
    amb += 0.25 * rm * steps(INSIDE, 0.0, -9.0)[:, None] * (1 - m_un)[:, None]
    dr = Z.drips(DUR, 2.6, seed=51)
    amb += 0.10 * dr * m_un[:, None]
    amb *= db(-36.0) / rms(amb[: int(15 * SR)])
    # ================================================================== music
    t104 = shot("S104")[0]; t_catch = t104 + 0.42; T["flare_lit"] = t_catch
    t105 = shot("S105")[0]; t112 = shot("S112")[0]; t119 = shot("S119")[0]
    s0 = 18.03 - (t_catch - F0)                                  # Rain_on_the_Concrete: its 18.03 phrase hit on the flare
    mus += music_seg("Rain_on_the_Concrete.mp3", F0, s0, t105 - F0 + 0.5, fin=0.3, fout=0.6)
    mus += music_seg("The_Shadows_Pulse.mp3", t105 - 0.05, 2.0, t112 - t105 + 0.6, fin=0.25, fout=0.9) * db(-1.0)
    let = music_seg("Unsent_Letter.mp3", t119, 0.0, F0 + DUR - t119, fin=1.2, fout=0.0)   # no fade at the cut: scene 05 continues the letter
    mus *= db(-27.5) / rms(mus[I(F0 + 1): I(t105)])
    mus += let * db(-31.0) / max(rms(let[I(t119 + 1.2): I(F0 + DUR - 0.3)]), 1e-9)
    T["music"] = dict(rain_on_concrete_src0=round(s0, 3), shadows_pulse_src0=2.0, unsent_letter_src0=0.0)
    # ================================================================== effects
    lunge = load(os.path.join(HOOK_SFX, "zombie_lunge.wav"))
    def steps_run(t0, t1, rate, g, pan=0.0, seed=0, heavy=1.0, jit=0.02, fn=None):
        t = t0; k = 0
        while t < t1:
            x = fn(seed + k) if fn else X.footstep(seed=seed + k, heavy=heavy)
            put(fx, x, t + rnd.uniform(-jit, jit), g + rnd.uniform(-1.5, 1.0), pan=pan + rnd.uniform(-0.15, 0.15)); t += 1.0 / rate; k += 1
    def horde(t0, t1, g0, g1, seed, rate=11.0):
        d = t1 - t0
        for pn, sd in ((-0.6, seed), (0.6, seed + 7)):
            x = X.st(X.crowd_roar(d + 0.4, sd), pn, 0.8); n = len(x)
            x *= db(np.linspace(g0, g1, n))[:, None]; put(fx, x, t0, -8.0, fin=0.15, fout=0.3)
        t = t0; k = 0
        while t < t1:
            g = g0 + (g1 - g0) * (t - t0) / d
            put(fx, X.footstep(seed=seed + 100 + k, heavy=0.9), t, g - 12.0 + rnd.uniform(-2, 1), pan=rnd.uniform(-0.8, 0.8)); t += rnd.exponential(1.0 / rate); k += 1
    def hammer(t0, t1, g, seed, rate=9.0, muffle=0.0, pan=0.4):
        """hands and bodies on the truck's panels and glass"""
        t = t0; k = 0
        while t < t1:
            x = X.roof_bang(seed + k) if k % 4 == 0 else X.hand_slap(seed + k)
            x = X.st(x, pan + rnd.uniform(-0.5, 0.5))
            if muffle: x = X.far(x, muffle)
            put(fx, x, t, g + rnd.uniform(-3, 0)); t += rnd.exponential(1.0 / rate); k += 1
    # S098: the horde beats on the truck (the shot's HITS rock it)
    a_, b_ = shot("S098")
    for k, h in enumerate((0.06, 0.29, 0.47, 0.71, 0.90, 1.13, 1.36, 1.55, 1.78)):
        x_ = X.body_panel(seed=500 + k, big=0.7 + 0.3 * (k % 2))          # v2: HITS (put +6 dB: the fx bus is -7, the hits bus -13)
        put(hits, thump(x_, 60.0, 0.20, 0.7) if k % 2 else x_, a_ + h, -3.0, pan=rnd.uniform(-0.4, 0.6))   # (0.0: masked words at 1-2 s)
    hammer(a_, b_, -7.0, 520, rate=12.0)
    for k in range(3): put(fx, X.growl(1.0, 84 + 7 * k, seed=540 + k, hard=1.0, rise=0.1), a_ + 0.2 + 0.5 * k, -10.0, pan=(-0.5, 0.5, 0.1)[k], fout=0.2)
    # S099-S104 inside the cab: the beating goes on, muffled; the rear-right glass cracks on the two slams
    t_in0, t_in1 = shot("S099")[0], shot("S104")[1]
    hammer(t_in0, t_in1, -9.0, 560, rate=7.0, muffle=0.45, pan=0.5)
    horde(t_in0, t_in1, -17.0, -15.0, 600, rate=3.0)
    a_ = shot("S099")[0]
    for k, dt in enumerate((0.30, 1.00)):
        put(hits, thump(X.body_panel(seed=620 + k, big=1.0), 58.0, 0.24, 0.9), a_ + dt, -1.0, pan=0.45)       # v2: HITS (+3: limiter -5.6 dB,
        put(hits, X.windscreen_crack(seed=622 + k), a_ + dt + 0.01, -1.0 + 2.0 * k, pan=0.5)                    # a word at 2.8 s masked)
    T["glass_cracks"] = [a_ + 0.30, a_ + 1.00]
    # S100: Kong to the back, the shutter up
    a_ = shot("S100")[0]
    put(fx, X.cloth_press(0.6, 640), a_ + 0.45, -13.0); put(fx, X.breath(0.5, "out", 641, f=900), a_ + 0.7, -14.0)   # v2: the turn, the climb
    put(hits, X.clank(642), a_ + 1.38, -4.0, pan=0.1)                       # v2: s100 T_GRAB 1.38 (v1 1.05); HITS
    put(fx, Z.shutter_roll(0.45, seed=643), a_ + 1.38, -6.0, pan=0.05); T["shutter"] = a_ + 1.38
    # S101: the gear wall (no new sound: the cab, the beating)
    # S102: the four takes: cutter, crowbar, radio, pouch
    a_ = shot("S102")[0]; c = [a_ + f / 24.0 for f in (0, 22, 37, 64)]; T["takes"] = c
    put(hits, X.clank(650), c[0] + 0.15, -1.0, pan=-0.2); put(hits, X.thud_ram(651), c[0] + 0.35, -8.0, pan=-0.2)     # v2: HITS
    put(fx, X.scrape(0.55, 652), c[1] + 0.05, -8.0, pan=0.2); put(hits, X.clank(653), c[1] + 0.55, -5.0, pan=0.2)
    put(hits, Z.knob_clicks(9, 13.0, seed=654), c[2] + 4 / 24.0, -4.0, pan=0.1)   # v2: the turn runs k4-k20 of the insert
    # (v2: the radio static is gone: it was masked anyway and the radio is never switched on)
    put(fx, Z.velcro(0.30, seed=655), c[3] + 0.20, -11.0, pan=0.0); put(fx, X.cloth_press(0.5, 656), c[3] + 0.6, -14.0)
    # S103: Kong leaves the rest
    a_ = shot("S103")[0]; put(fx, X.breath(0.7, "out", 660, f=800), a_ + 1.6, -12.0); put(fx, X.cloth_press(0.4, 661), a_ + 1.85, -14.0)
    nb_ = int(0.11 * SR); tb_ = np.arange(nb_) / SR                       # v2 (review: planned, missing): one soft monitor beep in the cab
    beep = np.sin(2 * np.pi * 1180.0 * tb_) * np.minimum(1.0, tb_ / 0.006) * np.minimum(1.0, (0.11 - tb_) / 0.03)
    put(hits, X.far(X.st(beep, 0.3), 0.3), a_ + 0.55, -16.0)
    # S104: the flare struck in the cab
    a_ = shot("S104")[0]
    put(fx, Z.flare_strike(seed=670), t_catch - 0.18, -3.0, pan=0.0)
    put(fx, Z.flare_hiss(shot("S104")[1] - t_catch + 0.6, seed=671), t_catch + 0.4, -9.0, fout=0.2)
    # S105: the flare out of the window, over the horde, onto the far lanes
    a_ = shot("S105")[0]; T["flare_out"] = a_ + 0.50; T["flare_lands"] = a_ + 1.18
    put(hits, X.hand_slap(680), a_ + 0.12, -3.0, pan=0.3)                  # v2: HITS
    put(fx, Z.whoosh(0.7, seed=681), a_ + 0.48, -7.0, pan=0.2)
    hs = Z.flare_hiss(1.2, seed=682); hs = X.st(hs, 0.0) * np.linspace(1, 0.4, len(hs))[:, None]; put(fx, hs, a_ + 0.45, -12.0, pan=None)
    put(hits, X.far(X.st(Z.clatter(seed=683), -0.4), 0.45), a_ + 1.18, -1.0)   # v2: HITS
    put(fx, X.far(X.st(Z.flare_hiss(F0 + DUR - a_, seed=684), -0.4), 0.6), a_ + 1.25, -16.0, fin=0.2)
    for k in range(3): put(fx, X.growl(0.9, 78 + 8 * k, seed=685 + k, hard=0.8, rise=0.4), a_ + 1.25 + 0.2 * k, -9.0, pan=(-0.3, 0.3, 0.0)[k], fout=0.2)
    hammer(a_, a_ + 1.3, -10.0, 690, rate=6.0)
    # S106: almost the whole pack runs after the light; three stay and beat
    a_, b_ = shot("S106"); horde(a_ - 0.2, b_, -4.0, -9.0, 700, rate=14.0)
    hammer(a_, shot("S110")[1], -13.0, 740, rate=3.5, pan=0.2)
    # S107: the crew door opens on the barrier side, bumps the taxi; Tos squeezes out
    a_ = shot("S107")[0]
    put(fx, Z.hinge(0.5, seed=760), a_ + 0.06, -8.0, pan=-0.1)
    put(hits, thump(X.body_panel(seed=761, big=0.35), 64.0, 0.18, 0.8), a_ + 0.30, 1.0, pan=-0.2)   # v2: HITS, +5 dB, a body under it
    T["S107_steps"] = contacts(a_, 1.30, 1.20 / (1.52 * 0.64))          # v2: s107 T_WALK 1.30, WALK_MAX 1.20 D; d_tos sc 0.64, gait8 v 1.52
    for k, t_ in enumerate(T["S107_steps"]): put(fx, X.footstep(seed=765 + k, heavy=0.8), t_, -12.0 + rnd.uniform(-1.0, 0.5), pan=rnd.uniform(-0.1, 0.1))
    put(fx, X.footstep(seed=769, heavy=0.5), a_ + 1.30 + 1.20 / (1.52 * 0.64) + 0.04, -17.0)   # the stop
    put(fx, X.windscreen_crack(seed=768), T["S107_steps"][1] + 0.01, -18.0, pan=0.05)          # v2 (review: planned, missing): glass under his boot
    put(fx, X.cloth_press(0.8, 762), a_ + 0.6, -12.0); put(fx, X.breath(0.5, "in", 763, f=900), a_ + 1.2, -13.0)
    # S108: the sleeve on the glass tooth: tension, the tear, his hiss
    a_ = shot("S108")[0]; t_tear = a_ + 30 / 24.0; t_blood = a_ + 56 / 24.0; T["sleeve_tears"] = t_tear
    put(fx, X.cloth_press(1.0, 770), a_ + 0.3, -12.0)
    put(fx, X.cloth_tear(0.45, 771), t_tear - 0.02, -7.0, pan=0.05)
    put(fx, X.scrape(0.25, 772), t_tear, -14.0, pan=0.1)
    put(fx, X.breath(0.6, "in", 773, f=1400), t_tear + 0.15, -10.0)
    put(fx, X.breath(0.9, "out", 774, f=700), t_blood + 0.2, -13.0)
    # S109: he pulls the sleeve down over it
    a_ = shot("S109")[0]; put(fx, X.cloth_press(0.6, 780), a_ + 0.88, -11.0); put(fx, X.shiver_cloth(0.5, 781), a_ + 1.3, -14.0)
    # S110: the others out of the door, steps on the wet deck
    a_, b_ = shot("S110")
    T["S110_steps"] = contacts(a_, 0.0, b_ - a_ + 0.3, 0.0, b_ - a_)       # v2: Tos walks the whole shot (s110 seq_put from tau 0)
    for k, t_ in enumerate(T["S110_steps"]): put(fx, X.footstep(seed=790 + k, heavy=0.8), t_, -13.0 + rnd.uniform(-1.0, 0.5), pan=rnd.uniform(-0.1, 0.1))
    for k, t0_ in enumerate((-0.25, 0.40, 1.05)):                        # Praew, James, Kong step out of the gap (s110 k1 ends t0 + 0.55)
        for j, dt_ in enumerate((0.55, 0.55 + STEP_T)):
            if 0.0 <= t0_ + dt_ < b_ - a_: put(fx, X.footstep(seed=810 + 10 * k + j, heavy=0.6), a_ + t0_ + dt_, -18.0 - 2.0 * j, pan=-0.3 + 0.3 * k)
    put(hits, X.clank(850), a_ + 1.35, -9.0, pan=0.2)                       # v2: HITS
    # S111: the steel stair: four sets of boots, 5 treads a second each, flight 0 left to right then flight 1 back
    a_, b_ = shot("S111")
    for k, n0 in enumerate((3.2, 0.6, -1.9, -4.4)):
        t0_ = a_ + max(0.0, -n0 / 5.0)
        pan0 = -0.6 if n0 < 11 else 0.4
        steps_run(t0_, b_ + 0.3, 5.0, -10.0 - 1.0 * k, pan=-0.4 + 0.25 * k, seed=860 + 40 * k, fn=lambda s: Z.stair_step(s, 1.0))
    # S112: off the stair onto the ground, slowing, stopping
    a_, b_ = shot("S112")
    T["S112_steps"] = []                                                 # v2: each walker on its own walk cycle (gait8: a footfall every 0.46 s);
    for k, (t0_, ln_, sc_) in enumerate(((-2.6, 5.09, 0.64), (-2.0, 5.47, 0.60), (-1.4, 5.59, 0.61), (-0.8, 4.45, 0.67))):   # (s112 t0, Ln, sc: probed)
        ts_ = contacts(a_, t0_, ln_ / (1.52 * sc_), 0.0, b_ - a_); T["S112_steps"] += ts_
        for j, t_ in enumerate(ts_): put(fx, X.footstep(seed=1000 + 20 * k + j, heavy=0.8), t_, -16.0 + rnd.uniform(-1.5, 0.5), pan=-0.3 + 0.2 * k)
    put(fx, X.breath(0.8, "out", 1100, f=800), a_ + 1.6, -15.0)
    # S113-S117: quiet: the pouch opened, breathing, far growls from the deck above
    a_ = shot("S113")[0]; put(fx, X.cloth_press(0.35, 1110), a_ + 0.15, -20.0)   # v2: a rustle (the pouch is never opened on screen)
    put(fx, X.breath(0.9, "out", 1111, f=700), shot("S114")[0] + 1.6, -16.0)
    put(fx, X.far(X.growl(1.6, 76, seed=1112, hard=0.7, rise=0.1), 0.75), shot("S115")[0] + 0.2, -15.0, pan=-0.4, fout=0.4)
    put(fx, X.breath(0.6, "in", 1113, f=1000), shot("S116")[0] + 0.3, -15.0)
    put(fx, X.far(X.growl(1.4, 82, seed=1114, hard=0.6, rise=0.2), 0.8), shot("S118")[0] + 0.4, -16.0, pan=0.4, fout=0.4)
    # S119: the phone out of the thigh pouch; S120: drops on the glass, the thumb's wipe
    a_ = shot("S119")[0]; put(fx, Z.velcro(0.22, seed=1120), a_ + 0.05, -15.0); put(fx, X.cloth_press(0.4, 1121), a_ + 0.9, -16.0)
    a_ = shot("S120")[0]
    for k, kk in enumerate((5, 11)): put(hits, X.tick(1130 + k), a_ + kk / 24.0, -14.0)      # v2: HITS
    put(fx, Z.squeak(0.35, seed=1132), a_ + 17 / 24.0, -19.0)
    fx *= db(-7.0)
    # ================================================================== ducking + the guarantee (as scene 02)
    env = np.convolve(np.abs(v), np.ones(int(0.12 * SR)) / int(0.12 * SR), "same")      # (measurement: which samples are voiced)
    duck = db(-8.0 * np.clip(envs / 0.02, 0, 1)); fxduck = db(-9.0 * np.clip(envs / 0.02, 0, 1))   # v2: held envelope, 1 dB shallower
    bed = amb * duck[:, None] + mus * duck[:, None] + fx * fxduck[:, None]
    # v2 HITS (sc03 v3): no duck, no guarantee; the lows (< 300 Hz) always pass, the 0.3-8 kHz part dips 15 dB only while a word sounds
    hits *= db(-13.0)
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
                        [round(x_ - F0, 3) for x_ in v_] if isinstance(v_, list) and k_ != "guarantee_cuts_over_3db" else v_) for k_, v_ in T.items()}
    rep["cue_clock"] = "scene seconds"
    rep["missing_sounds"] = MISSING
    rep["with_hits"] = {k_: v_ for k_, v_ in measure(voice, bed + hits, speak).items() if k_ in ("overall_db", "window_min_db", "window_p5_db", "sentence_min")}
    pump = []                                                     # v2: how far the bed rises in the pauses inside a sentence
    bl = 20 * np.log10(np.convolve(np.abs(bed.mean(1)), np.ones(4800) / 4800, "same")[::480] + 1e-9)
    sp = speak[::480]
    for i in range(10, len(sp) - 10):
        if not sp[i] and sp[i - 10:i].any() and sp[i + 1:i + 11].any(): pump.append(bl[i] - np.median(bl[max(0, i - 10):i][sp[max(0, i - 10):i]]))
    rep["bed_rise_in_word_gaps_db"] = dict(median=round(float(np.median(pump)), 1), p95=round(float(np.percentile(pump, 95)), 1)) if pump else None
    mix = voice + bed + hits
    k = int(0.004 * SR)                                           # v2: min-filter, then a box average of the same width: no one-sample steps
    g = np.minimum(1, db(-1.5) / np.maximum(np.abs(mix).max(1), 1e-9)); g = swv(np.pad(g, (k, k), mode="edge"), 2 * k + 1).min(1)
    g = np.convolve(np.pad(g, (k, k), mode="edge"), np.ones(2 * k + 1) / (2 * k + 1), "valid")
    mix *= g[:, None]
    rep["limiter_max_db"] = round(float(20 * np.log10(g.min())), 2)
    write(os.path.join(HERE, "mix_sc04.wav"), mix)
    for nm, x in (("voice", voice), ("bed", bed), ("music", mus * duck[:, None] * gs[:, None]), ("amb", amb * duck[:, None] * gs[:, None]), ("fx", fx * fxduck[:, None] * gs[:, None]),
                  ("hits", hits)):
        write(os.path.join(HERE, "stems", nm + ".wav"), x)
    I_, tp = loud(os.path.join(HERE, "mix_sc04.wav"))
    if tp > -1.0:                                                # inter-sample peaks over the ceiling: one plain trim of the whole mix
        trim = -1.2 - tp; mix *= db(trim); rep["true_peak_trim_db"] = round(trim, 2)
        write(os.path.join(HERE, "mix_sc04.wav"), mix); I_, tp = loud(os.path.join(HERE, "mix_sc04.wav"))
    rep.update(mix_lufs=I_, mix_true_peak=tp, voice_lufs=loud(os.path.join(HERE, "stems", "voice.wav"))[0], bed_lufs=loud(os.path.join(HERE, "stems", "bed.wav"))[0],
               seconds=round(N / SR, 3))
    # the level of each layer per 5 s (dB RMS), to see that nothing is empty or runaway
    rep["per_5s_db"] = [dict(t=i * 5, voice=round(20 * np.log10(rms(voice[i * 5 * SR:(i + 1) * 5 * SR])), 1), bed=round(20 * np.log10(rms(bed[i * 5 * SR:(i + 1) * 5 * SR])), 1))
                        for i in range(int(DUR // 5) + 1) if i * 5 * SR < N]
    json.dump(rep, open(os.path.join(HERE, "mix_sc04_report.json"), "w"), indent=1, ensure_ascii=False)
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
