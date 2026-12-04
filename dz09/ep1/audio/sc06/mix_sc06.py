"""mix_sc06.py -- the sound of SCENE 06 (film 282.417 .. 339.875 s = scene frames 0..1378), sample 0 = scene frame 0.  DRAFT mix.

    python3 mix_sc06.py            -> mix_sc06.wav (48 kHz stereo float), stems/*.wav, mix_sc06_report.json

The v3 pattern of ep1/audio/sc05/mix_sc05.py (its helpers copied here, nothing of it changed): voice +4 dB, a slow duck
(30 ms attack, 0.5 s release, -8 dB beds / -9 dB effects), the 14 dB voice-over-bed guarantee, short hits on their own
bus (HITS, -13 dB) that skips the duck (their 0.3-8 kHz part carved 15 dB only while a word sounds), limiter -1.5 dB,
one true-peak trim, the per-sentence margins and the pump metric in the report.
Voice   ep1/audio/narr_ep1.wav (film clock), centre, +4 dB (the guard's, Praew's and Tos's lines are on it).
Music   Unsent_Letter CONTINUED from scene 05 (its source second there + 26.208 s, scene 05's gain), faded out under
        S134-S135, gone before the guard shouts.  The_Shadows_Pulse (unused so far) from scene 13.2 s, so its pulse is
        up on 'จะเรียกพวกมัน', -3 dB under Kong's memory (S152-S154), out into Brutal_Pursuit (the series' infected-chase
        theme) under S156's footsteps, climbing; everything stops dead on the cut to black (S160) but one trailer hit.
Beds    the hook's road rain: open on the riverside street (S134-S145), through the hoarding inside the site (low-passed,
        with drips under the slab, S146 on; brighter in S156 that looks out of the gap); far sirens on the street; from
        the black a low room tone only.
Effects (sfx_synth6.py + scenes 02 / 04 / 05's synthesisers) the gate shaken twice and its chain, the cutter's swing and
        bite on the link, its release and the chain swinging down, footsteps at the gait cadence (S134 / S145: 2 per 0.80 s
        each walker on its own phase), the hoarding panel, the cutter set down at the column, breath, three drops and a
        fourth (on their landing frames), Tos's back on the column, the S048 eye-open sting on the memory flash, the
        glove's creak on the crowbar, a muffled argument (the narration's own lines of the three, filtered), the runners'
        footsteps (gait9.Sprint cadence, far, then nearer), James's head whip, the crowbar off the shoulder.
"""
import os, sys, json, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "sc02"))
import sfx_synth as X
sys.path.insert(0, os.path.join(HERE, "..", "sc04"))
import sfx_synth4 as Z
sys.path.insert(0, os.path.join(HERE, "..", "sc05"))
import sfx_synth5 as V
sys.path.insert(0, HERE)
import sfx_synth6 as Y
PROJ = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
EP1 = os.path.join(PROJ, "ep1")
SR = 48000
FPS = 24
CUT = json.load(open(os.path.join(EP1, "pipe", "cut", "sc06.json"), encoding="utf-8"))
F0 = CUT["film_f0"] / float(FPS)
DUR = CUT["frames"] / float(FPS)
N = int(round(DUR * SR))
FLOOR_DB = 14.0
HOOK_SFX = os.path.join(PROJ, "audio", "ep1_hook", "sfx")
SUNO = os.path.join(PROJ, "audio", "suno")
db = lambda d: 10 ** (d / 20.0)
rms = lambda x: float(np.sqrt(np.mean(np.asarray(x) ** 2)) + 1e-12)
G04 = 0.15584651677649083          # scene 04 / 05's ambience gain: the same absolute bed level
LETTER_SRC0_05 = 256.2083333 - 253.0416667       # Unsent_Letter's source second at scene 05's frame 0 (mix_sc05.py)
LETTER_SRC0 = LETTER_SRC0_05 + 629 / 24.0        # ... at this scene's frame 0 (scene 05 is 629 frames)
PULSE_AT = 13.2                                   # scene second of The_Shadows_Pulse's own 0 s
CHASE_SRC = 40.0                                  # Brutal_Pursuit's source second at S156's start - 0.3 s
WALK_T = 0.80                                     # S134 / S145 gait (sc06 shots: GAIT T)
SPRINT_T = (0.471, 0.475, 0.51, 0.507, 0.508, 0.493)   # gait9.Sprint periods of sc06_lib.runners6 (printed offline)
MISSING = ["no recorded gate, chain, crowbar, blood-drop or body sounds: all synthesised (sfx_synth6.py and scenes 02-05's synths)",
           "the argument under S155 is the narration track's own lines of the three, filtered (no separate recording)",
           "no forecourt crowd murmur, river water or hospital sounds: none recorded, none synthesised"]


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


def follower(x, att, rel, rate=1000):
    """mean |x| per 1 ms block through a one-pole attack / release follower, back at the sample rate."""
    hop = SR // rate; n = len(x) // hop
    e = np.abs(np.asarray(x[:n * hop])).reshape(n, hop).mean(1)
    a, r = np.exp(-1.0 / (att * rate)), np.exp(-1.0 / (rel * rate))
    y = np.zeros(n); c = 0.0
    for i in range(n):
        xi = e[i]; k = a if xi > c else r; c = k * c + (1 - k) * xi; y[i] = c
    return np.interp(np.arange(N), np.arange(n) * hop + hop / 2, y)


def fband(x, lo, hi):
    Xf = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1.0 / SR)
    up = np.ones_like(f) if lo <= 0 else np.clip((f - 0.75 * lo) / (0.5 * lo), 0, 1)
    m = np.minimum(up, np.clip((1.25 * hi - f) / (0.5 * hi), 0, 1))
    return np.fft.irfft(Xf * m[:, None], n=len(x), axis=0)


def lowpass(x, f):
    out = np.zeros_like(x)
    for c in range(2): out[:, c] = X.ff(x[:, c], "lowpass=f=%d,lowpass=f=%d" % (f, f))
    return out


def footfalls(t_start, period, t_end, offset=0.0):
    """heel strikes of a gait whose clock is 0 at t_start: every period / 2 (both feet), up to t_end."""
    out = []; n = 0
    while True:
        t = t_start + offset + n * period / 2.0
        if t > t_end: break
        if t >= t_start: out.append(t)
        n += 1
    return out


def gate(t0, t1, fade=0.15):
    """1 inside [t0, t1], 0 outside, linear fades of `fade` s (inside the span)."""
    t = F0 + np.arange(N) / SR
    return np.clip(np.minimum((t - t0) / fade, (t1 - t) / fade), 0.0, 1.0)


def main():
    T = {}
    rnd = np.random.RandomState(606)
    # ================================================================== voice
    v = load(os.path.join(EP1, "audio", "narr_ep1.wav"), 1)[:, 0]
    vfull = v
    a = int(round(F0 * SR)); v = v[a:a + N]; v = np.concatenate([v, np.zeros(N - len(v))])
    voice = X.st(v) * db(4.0)
    t_black = shot("S160")[0]
    # ================================================================== beds
    amb = np.zeros((N, 2)); fx = np.zeros((N, 2)); mus = np.zeros((N, 2)); hits = np.zeros((N, 2))
    envs = follower(v, 0.03, 0.5); envf = follower(v, 0.005, 0.12)
    t_site = shot("S146")[0]; s156a, s156b = shot("S156")
    rain = loop_bed(os.path.join(HOOK_SFX, "rain_heavy_road.wav"), F0, F0 + DUR)
    sir = loop_bed(os.path.join(HOOK_SFX, "sirens_city_far.wav"), F0, F0 + DUR, 1.0)
    street = lowpass(rain, 3200) * db(-6.0) + 0.35 * sir * db(-6.0) * 0.4
    inside = lowpass(rain, 1000) * db(-6.0) + 0.12 * Z.drips(DUR, 2.2, seed=61)
    gap_view = lowpass(rain, 2200) * db(-6.0)
    g_st = gate(F0 - 1.0, t_site + 0.06, 0.12)
    g_gap = gate(s156a - 0.06, s156b + 0.06, 0.12)
    g_in = gate(t_site - 0.06, t_black, 0.12) * (1.0 - g_gap)
    amb += street * g_st[:, None] + inside * g_in[:, None] + gap_view * g_gap[:, None]
    amb *= G04
    amb += Y.room_tone(DUR, 66)[:N] * db(-52.0) * (F0 + np.arange(N) / SR >= t_black - 0.02)[:, None]
    T["site_inside_from"] = t_site; T["black"] = t_black
    # ================================================================== music
    let = load(os.path.join(SUNO, "Unsent_Letter.mp3"))
    g_let = db(-31.0) / rms(let[int(1.2 * SR): int((LETTER_SRC0_05 - 0.3) * SR)])     # scene 04 / 05's normalisation
    a_ = int(round(LETTER_SRC0 * SR)); y = let[a_:a_ + int(7.0 * SR)].copy() * g_let
    mus[:len(y)] += y
    mus *= curve([(F0, 0.0), (F0 + 2.0, 0.0), (shot("S136")[0] - 0.2, -40.0), (F0 + DUR, -80.0)])[:, None]
    pulse = music_seg("The_Shadows_Pulse.mp3", F0 + PULSE_AT, 0.0, s156a + 0.6 - (F0 + PULSE_AT), fin=0.02, fout=0.8)
    pulse *= db(-28.0) / rms(pulse[I(F0 + PULSE_AT + 3.0): I(F0 + PULSE_AT + 9.0)])
    t152, t155 = shot("S152")[0], shot("S155")[0]
    pulse *= curve([(F0, 0.0), (t152 - 0.3, 0.0), (t152 + 0.4, -3.0), (t155 - 0.4, -3.0), (t155 + 0.3, 0.0), (F0 + DUR, 0.0)])[:, None]
    chase = music_seg("Brutal_Pursuit.mp3", s156a - 0.3, CHASE_SRC, t_black - (s156a - 0.3), fin=0.6, fout=0.02)
    chase *= db(-29.0) / rms(chase[I(s156a + 0.4): I(t_black - 0.1)])
    chase *= curve([(F0, -4.0), (s156a + 0.4, -4.0), (shot("S158")[0], -1.0), (t_black, 1.5), (F0 + DUR, 1.5)])[:, None]
    mus += pulse + chase
    T["music"] = dict(letter_src0=round(LETTER_SRC0, 3), letter_out_by=shot("S136")[0] - 0.2, pulse_at=F0 + PULSE_AT,
                      chase_in=s156a - 0.3, chase_src0=CHASE_SRC, all_out=t_black)
    # ================================================================== effects
    # S134: the four arrive along the footpath (far), each on its own phase (s134 WALKERS), Kong stops at the gate
    a_, b_ = shot("S134")
    for j_, (ph_, pan_, hv, t_end) in enumerate(((0.00, 0.05, 1.0, 3.62), (0.23, -0.10, 0.65, 3.40), (0.51, -0.25, 0.8, 3.30), (0.37, -0.35, 0.75, 3.20))):
        for k_, t_ in enumerate(footfalls(a_, WALK_T, a_ + t_end, offset=(-ph_) % (WALK_T / 2.0))):
            put(hits, X.far(X.st(X.footstep(seed=600 + 20 * j_ + k_, wet=1.0, heavy=hv), pan_), 0.45), t_, -9.0 + rnd.uniform(-1.5, 0.5))
    # S135: the gate shaken twice (s135 BURSTS), the chain rings down after each
    a_ = shot("S135")[0]
    put(fx, Y.gate_shake(0.85, 4, seed=1), a_ + 0.15, -4.0)
    put(fx, Y.chain_rattle(1.0, seed=2, rate=16.0, decay=0.35), a_ + 1.0, -8.0)
    put(fx, Y.gate_shake(0.75, 3, seed=3), a_ + 1.35, -4.0)
    put(fx, Y.chain_rattle(1.2, seed=4, rate=16.0, decay=0.40), a_ + 2.10, -8.0)
    T["gate_shakes"] = [a_ + 0.15, a_ + 1.35]
    # S138: the cutter swung up two-handed (k 2-22), the jaws shut on the link (k 26-32)
    a_ = shot("S138")[0]
    put(fx, Z.whoosh(0.55, seed=81), a_ + 2 / 24.0, -12.0)
    put(hits, Y.clink(31, f=2300), a_ + 30 / 24.0, -4.0); put(fx, Y.chain_rattle(0.6, seed=32, rate=14.0, decay=0.25), a_ + 30 / 24.0, -12.0)
    T["jaws_on_link"] = a_ + 30 / 24.0
    # S139: the cutter's electronics, close (the macro)
    a_, b_ = shot("S139")
    put(fx, V.tone(b_ - a_, 118.0, seed=40) * 0.5 + V.tone(b_ - a_, 236.0, seed=41) * 0.2, a_, -26.0, fin=0.15, fout=0.15)
    # S143: the jaws let the link go (k 3), the chain swings and rings down (s143 T_REL)
    a_ = shot("S143")[0]
    put(hits, Y.clink(43, f=2100), a_ + 3 / 24.0, -6.0)
    put(fx, Y.chain_rattle(1.6, seed=44, rate=20.0, decay=0.55), a_ + 0.22, -7.0)
    put(fx, X.cloth_press(0.4, 45), a_ + 10 / 24.0, -16.0)
    # S145: the four through the gap (s145 WALKERS phases), Kong stops; the bent panel touched
    a_, b_ = shot("S145")
    for j_, (ph_, pan_, hv, t_end) in enumerate(((0.10, 0.20, 0.65, 1.50), (0.42, 0.10, 0.8, 1.50), (0.27, 0.0, 0.75, 1.50), (0.00, -0.10, 1.0, 1.00))):
        for k_, t_ in enumerate(footfalls(a_, WALK_T, a_ + t_end, offset=(-ph_) % (WALK_T / 2.0))):
            put(hits, X.footstep(seed=650 + 20 * j_ + k_, wet=1.0, heavy=hv), t_, -7.0 + rnd.uniform(-1.5, 0.5), pan=pan_)
    put(fx, Z.hinge(0.6, seed=111), a_ + 0.35, -15.0); put(fx, X.scrape(0.3, 112), a_ + 0.9, -20.0)
    # S146: the cutter set down at the column, Kong getting his breath
    a_ = shot("S146")[0]
    put(fx, Y.metal_set_down(46), a_ + 2 / 24.0, -6.0)
    for k_, tb in enumerate((0.45, 1.20)):
        put(fx, X.breath(0.6, "out", 460 + k_, f=700), a_ + tb, -10.0)
    # S147 / S148: the drops land (s147 drop_hits((6, 17, 29)); s148 the fourth at k 26)
    a_ = shot("S147")[0]
    for k_, kf in enumerate((6, 17, 29)):
        put(hits, Y.plip(470 + k_), a_ + kf / 24.0, -3.0 + rnd.uniform(-1.0, 0.0))
    put(hits, Y.plip(480), shot("S148")[0] + 26 / 24.0, -4.0)
    T["drops"] = [a_ + kf / 24.0 for kf in (6, 17, 29)] + [shot("S148")[0] + 26 / 24.0]
    # S149: Praew steps in (k 0-10); S150: Tos's back hits the column (k 7); S151: her step, his twist, James's step back
    a_ = shot("S149")[0]
    put(hits, X.footstep(seed=490, wet=0.3, heavy=0.6), a_ + 1 / 24.0, -9.0); put(hits, X.footstep(seed=491, wet=0.3, heavy=0.6), a_ + 9 / 24.0, -10.0)
    a_ = shot("S150")[0]
    put(fx, X.cloth_press(0.3, 500), a_, -12.0); put(hits, Y.thump(501), a_ + 7 / 24.0, -3.0)
    a_ = shot("S151")[0]
    put(hits, X.footstep(seed=510, wet=0.3, heavy=0.6), a_ + 0.15, -9.0); put(fx, X.cloth_press(0.35, 511), a_ + 0.30, -13.0)
    put(hits, X.footstep(seed=512, wet=0.3, heavy=0.7), a_ + 0.55, -10.0)
    # S152-S154: his heart under the memory; S153 the eye-open sting of S048, again
    a_ = shot("S152")[0]
    hb = load(os.path.join(HOOK_SFX, "heartbeat_low.wav"))
    put(fx, hb[:int(4.6 * SR)], a_ + 0.1, -10.0, fin=0.3, fout=0.8)
    put(hits, X.open_hit(), shot("S153")[0], -3.0); T["memory_sting"] = shot("S153")[0]
    a_ = shot("S154")[0]
    put(hits, V.creak(0.45, seed=540), a_ + 14 / 24.0, -6.0); put(hits, V.creak(0.35, seed=541), a_ + 19 / 24.0, -7.0)
    # S155: the argument, muffled (the three's own lines from the narration track)
    a_, b_ = shot("S155")
    spans = []
    for txt in ("แผลอะไร?", "ไม่มีอะไร!", "ขอดูเดี๋ยวนี้!"):
        spans.append((int(round(W(txt) * SR)), int(round(W(txt, end=True) * SR))))
    put(fx, Y.walla(vfull, SR, spans, b_ - a_ + 0.4, seed=550), a_ - 0.1, -8.0, fin=0.25, fout=0.5)
    put(fx, X.cloth_press(0.5, 551), a_ + 0.8, -16.0); put(fx, X.cloth_press(0.5, 552), a_ + 1.9, -16.0)
    # S156-S159: the runners (one, then five), far through the gap, nearer by the end; all stop on the black
    tr0 = s156a
    steps = []
    for i_, (tm, start) in enumerate(((1.00, 0.0), (1.92, 1.0), (2.02, 1.1), (2.14, 1.2), (2.22, 1.25), (2.34, 1.35))):
        T_ = SPRINT_T[i_]
        t_ = tr0 + start + rnd.uniform(0, T_ / 2.0)
        n_ = 0
        while t_ < t_black - 0.01:
            near = np.clip((t_ - tr0) / (t_black - tr0), 0.0, 1.0)
            if i_ == 0 and t_ > tr0 + 2.3: near = max(near, 0.6)
            amount = 0.9 - 0.6 * near
            g_ = -15.0 + 9.0 * near + rnd.uniform(-1.5, 0.5)
            pan_ = (0.6 - 1.2 * np.clip((t_ - tr0 - tm + 0.8) / 1.6, 0, 1)) if t_ < shot("S157")[0] else 0.25
            put(hits, X.far(X.st(X.footstep(seed=5600 + 50 * i_ + n_, wet=1.0, heavy=0.7), pan_), amount), t_, g_)
            steps.append(t_); t_ += T_ / 2.0 * rnd.uniform(0.96, 1.04); n_ += 1
    T["runner_steps"] = dict(first=round(min(steps) - F0, 3), n=len(steps))
    put(fx, Z.whoosh(0.25, seed=570), shot("S157")[0] + 6 / 24.0, -14.0)
    a_ = shot("S158")[0]
    put(fx, Y.bar_lift(580), a_ + 6 / 24.0, -8.0); put(hits, V.creak(0.4, seed=581), a_ + 20 / 24.0, -8.0)
    put(fx, X.breath(0.5, "in", 582, f=900), a_ + 0.2, -13.0)
    a_ = shot("S159")[0]
    put(fx, Z.whoosh(0.9, seed=590), a_ + 36 / 24.0, -6.0)
    # the black: everything stops on the cut but one trailer hit (fx, under the guarantee: 'ใคร' ends 0.25 s into it)
    cut = (F0 + np.arange(N) / SR < t_black).astype(float)
    k = int(0.004 * SR); cut[I(t_black):I(t_black) + k] = np.linspace(1, 0, k)[:len(cut[I(t_black):I(t_black) + k])]
    fx *= cut[:, None]; hits *= cut[:, None]; mus *= cut[:, None]
    hit = load(os.path.join(HOOK_SFX, "hit_trailer.wav"))
    put(fx, hit, t_black, -4.0, fout=0.6); T["black_hit"] = t_black
    fx *= db(-7.0)
    # ================================================================== ducking + the guarantee
    env = np.convolve(np.abs(v), np.ones(int(0.12 * SR)) / int(0.12 * SR), "same")
    duck = db(-8.0 * np.clip(envs / 0.02, 0, 1)); fxduck = db(-9.0 * np.clip(envs / 0.02, 0, 1))
    bed = amb * duck[:, None] + mus * duck[:, None] + fx * fxduck[:, None]
    hits *= db(-13.0)
    hb_ = fband(hits, 300.0, 8000.0)
    hits = (hits - hb_) + hb_ * db(-15.0 * np.clip(envf / 0.015, 0, 1))[:, None]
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
    cutdb = 20 * np.log10(gs[::4800] + 1e-9)
    T["guarantee_cuts_over_3db"] = [(round(i * 0.1, 1), round(float(c), 1)) for i, c in enumerate(cutdb) if c < -3.0]
    T["guarantee_max_cut_db"] = round(float(20 * np.log10(gs.min())), 1)
    # ================================================================== measure, limit, write
    rep = measure(voice, bed, speak)
    def sc(v_):
        if isinstance(v_, float): return round(v_ - F0, 3)
        if isinstance(v_, list) and v_ and isinstance(v_[0], float): return [round(x_ - F0, 3) for x_ in v_]
        if isinstance(v_, dict): return {kk: (round(vv_ - F0, 3) if isinstance(vv_, float) and vv_ > F0 - 5 else vv_) for kk, vv_ in v_.items()}
        return v_
    rep["cues"] = {k_: (v_ if k_.startswith("guarantee") else sc(v_)) for k_, v_ in T.items()}
    rep["cue_clock"] = "scene seconds"
    rep["missing_sounds"] = MISSING
    rep["with_hits"] = {k_: v_ for k_, v_ in measure(voice, bed + hits, speak).items() if k_ in ("overall_db", "window_min_db", "window_p5_db", "sentence_min")}
    pump = []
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
    os.makedirs(os.path.join(HERE, "stems"), exist_ok=True)
    write(os.path.join(HERE, "mix_sc06.wav"), mix)
    for nm, x in (("voice", voice), ("bed", bed), ("music", mus * duck[:, None] * gs[:, None]), ("amb", amb * duck[:, None] * gs[:, None]),
                  ("fx", fx * fxduck[:, None] * gs[:, None]), ("hits", hits)):
        write(os.path.join(HERE, "stems", nm + ".wav"), x)
    I_, tp = loud(os.path.join(HERE, "mix_sc06.wav"))
    if tp > -1.0:
        trim = -1.2 - tp; mix *= db(trim); rep["true_peak_trim_db"] = round(trim, 2)
        write(os.path.join(HERE, "mix_sc06.wav"), mix); I_, tp = loud(os.path.join(HERE, "mix_sc06.wav"))
    rep.update(mix_lufs=I_, mix_true_peak=tp, voice_lufs=loud(os.path.join(HERE, "stems", "voice.wav"))[0], bed_lufs=loud(os.path.join(HERE, "stems", "bed.wav"))[0],
               seconds=round(N / SR, 3))
    rep["per_5s_db"] = [dict(t=i * 5, voice=round(20 * np.log10(rms(voice[i * 5 * SR:(i + 1) * 5 * SR])), 1), bed=round(20 * np.log10(rms(bed[i * 5 * SR:(i + 1) * 5 * SR])), 1))
                        for i in range(int(DUR // 5) + 1) if i * 5 * SR < N]
    json.dump(rep, open(os.path.join(HERE, "mix_sc06_report.json"), "w"), indent=1, ensure_ascii=False)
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
