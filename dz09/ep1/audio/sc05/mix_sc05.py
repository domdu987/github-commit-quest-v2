"""mix_sc05.py -- the sound of SCENE 05 (film 256.208 .. 282.417 s = scene frames 0..629), sample 0 = scene frame 0.  DRAFT mix.

    python3 mix_sc05.py            -> mix_sc05.wav (48 kHz stereo float), stems/*.wav, mix_sc05_report.json

The v3 pattern of ep1/audio/sc03/mix_sc03.py (its helpers copied here, nothing of it changed): voice +4 dB, a slow duck
(30 ms attack, 0.5 s release, -8 dB beds / -9 dB effects), the 14 dB voice-over-bed guarantee, short hits on their own
bus (HITS, -13 dB) that skips the duck (their 0.3-8 kHz part carved 15 dB only while a word sounds), limiter -1.5 dB,
one true-peak trim, the per-sentence margins and the pump metric in the report.
Voice   ep1/audio/narr_ep1.wav (film clock), centre, +4 dB.  The daughter's lines (s78-s80, scene 4.54-12.82 s) are the
        same track through a phone's small speaker (340-3400 Hz, soft clip) and break up on the last words of s80.
Music   Unsent_Letter, soft, CONTINUED from scene 04 (it starts at S119 there: here from its source 3.167 s, the same gain
        scene 04 measured), a 3 dB dip under the lost call (S128), on to the end at full source (scene 06 fades it).
Beds    scene 04's under-the-deck recipe and its absolute gain (G04): the road rain low-passed, the far sirens, drips.
Effects (this folder's sfx_synth5.py + scene 02's synthesiser) the vibration buzzes on S121's / S123's buzz frames, the
        answer tick, the cupped-phone cloth, the call-dropped crackle and tone, the turn, footsteps at the gait cadence
        (Kong 2 / 0.92 s, Praew 2 / 0.62 s, the file in S133 2 / 0.92 s each on its own phase), the strap, the glove creak.
v2 (review): every scene-05 take ends in a 60 ms raised-cosine fade at its last sample (the TTS takes stop dead: a click
at the end of s83 'ไปไม่ถึงลูก' and s79 'ท่าเรือ'), as mix_sc04.py v2 does; S122 / S123 cues follow the v2 cut (S123 leads
'พ่อ!' by 0.70 s, its card buzzes k 0-8, the answer drag ends on 'พ่อ!'); the JOIN from scene 04: the letter crosses the
cut without a dip (see join_head below; scene 04's side is a change for main).
"""
import os, sys, json, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "sc02"))
import sfx_synth as X
sys.path.insert(0, os.path.join(HERE, "..", "sc04"))
import sfx_synth4 as Z
sys.path.insert(0, HERE)
import sfx_synth5 as V
PROJ = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
EP1 = os.path.join(PROJ, "ep1")
SR = 48000
FPS = 24
CUT = json.load(open(os.path.join(EP1, "pipe", "cut", "sc05.json"), encoding="utf-8"))
F0 = CUT["film_f0"] / float(FPS)
DUR = CUT["frames"] / float(FPS)
N = int(round(DUR * SR))
FLOOR_DB = 14.0
HOOK_SFX = os.path.join(PROJ, "audio", "ep1_hook", "sfx")
SUNO = os.path.join(PROJ, "audio", "suno")
db = lambda d: 10 ** (d / 20.0)
rms = lambda x: float(np.sqrt(np.mean(np.asarray(x) ** 2)) + 1e-12)
G04 = 0.15584651677649083          # scene 04's ambience gain (its first 15 s to -36 dB RMS): the same absolute bed level here
LETTER_SRC0 = 256.2083333 - 253.0416667   # Unsent_Letter's source second at this scene's frame 0 (scene 04 starts it at S119)
MISSING = ["no recorded phone sounds: the vibration, the tones and the break-up are synthesised (sfx_synth5.py)",
           "the daughter's voice is the narration track itself through a phone filter (no separate recording)"]
WALK_T = 0.92; P_T = 0.62                                  # the gait periods of S129 / S133 (sc05_lib: walk preset, P_GAIT)
TIMING = json.load(open(os.path.join(EP1, "audio", "narr_ep1_timing.json"), encoding="utf-8"))
JOIN_HOLD = 0.55        # v2: scene seconds the duck is held down across the cut from scene 04 (its first word is at 0.50 s)
JOIN_RAMP = 0.30        # v2: the letter's head eases from scene 04's last level to this scene's own over this many seconds
MUS04 = os.path.join(EP1, "audio", "sc04", "stems", "music.wav")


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


def take_fades(v, fout=0.060, fin=0.004):
    """v2: each scene-05 take ends in a raised-cosine fade at its last sample (the TTS takes stop dead) and starts with a
    short fade-in (mix_sc04.py v2's take_fades).  Returns the voice and the take ends (film seconds)."""
    v = v.copy(); ends = []
    for s in TIMING["sentences"]:
        if s.get("scene") != "05": continue
        e = I(s["voice_end"]); a = max(0, e - int(0.15 * SR)); b = min(len(v), e + int(0.15 * SR))
        nz = np.nonzero(np.abs(v[a:b]) > 1e-4)[0]
        if len(nz) == 0: continue
        e2 = a + int(nz[-1]) + 1; i0 = max(0, e2 - int(fout * SR))
        v[i0:e2] *= 0.5 * (1.0 + np.cos(np.pi * np.arange(e2 - i0) / max(e2 - i0, 1)))
        st = I(s["start"]); n_ = int(fin * SR)
        if 0 <= st < len(v) - n_: v[st:st + n_] *= np.linspace(0.0, 1.0, n_)
        ends.append(F0 + e2 / SR)
    return v, ends


def tail04(src, i_seam):
    """v2: scene 04's letter gain at its last 20 ms (its music stem against the Suno source at the same source samples:
    scene 05's first sample is the source sample right after scene 04's last), or None without the stem."""
    if not os.path.exists(MUS04): return None
    m4 = load(MUS04)
    n = int(0.02 * SR)
    if len(m4) < n or i_seam < n: return None
    x = m4[-n:].ravel(); y = src[i_seam - n:i_seam].ravel()
    return float(np.dot(x, y) / (np.dot(y, y) + 1e-12))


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
    """heel strikes of a gait8 walk whose clock is 0 at t_start: every period / 2 (both feet), up to t_end."""
    out = []; n = 0
    while True:
        t = t_start + offset + n * period / 2.0
        if t > t_end: break
        if t >= t_start: out.append(t)
        n += 1
    return out


def main():
    T = {}
    rnd = np.random.RandomState(505)
    # ================================================================== voice (the daughter through the phone)
    v = load(os.path.join(EP1, "audio", "narr_ep1.wav"), 1)[:, 0]
    a = int(round(F0 * SR)); v = v[a:a + N]; v = np.concatenate([v, np.zeros(N - len(v))])
    v, T["take_ends"] = take_fades(v)                           # v2
    p0, p1 = W("พ่อ!") - 0.06, W("พ่ออย่าผิดสัญญานะ", end=True) + 0.12
    i0, i1 = I(p0), I(p1)
    seg = v[i0:i1].copy()
    ph = V.phone_voice(seg)
    ph *= rms(seg) / rms(ph) * db(-1.0)                          # a phone voice a little smaller than in the room
    tb = W("พ่ออย่าผิดสัญญานะ") - p0                             # break-up: light from the start of the line, heavy on its end
    te = W("พ่ออย่าผิดสัญญานะ", end=True) - p0
    ph = V.breakup(ph, tb + 0.55, te - 0.40, seed=81, depth=0.35)
    ph = V.breakup(ph, te - 0.40, te + 0.05, seed=82, depth=1.0)
    k = int(0.02 * SR); w = np.ones(len(seg)); w[:k] = np.linspace(0, 1, k); w[-k:] = np.linspace(1, 0, k)
    v2 = v.copy(); v2[i0:i1] = seg * (1 - w) + ph * w
    T["phone_voice"] = [p0, p1]; T["breakup_heavy"] = p0 + te - 0.40
    voice = X.st(v2) * db(4.0)
    # ================================================================== beds (scene 04's under-the-deck recipe, its gain)
    amb = np.zeros((N, 2)); fx = np.zeros((N, 2)); mus = np.zeros((N, 2)); hits = np.zeros((N, 2))
    envs = follower(v2, 0.03, 0.5); envf = follower(v2, 0.005, 0.12)
    # v2 (JOIN): the loop starts 0.2 s into the file -- its quiet head made a 10 dB, 50 ms hole in the rain at the cut from scene 04
    rain = loop_bed(os.path.join(HOOK_SFX, "rain_heavy_road.wav"), F0 - 0.2, F0 + DUR)[int(round(0.2 * SR)):]
    sir = loop_bed(os.path.join(HOOK_SFX, "sirens_city_far.wav"), F0, F0 + DUR, 1.0)
    amb += lowpass(rain, 1300) * db(-4.0)
    amb += 0.35 * sir * db(-6.0) * 0.3
    amb += 0.10 * Z.drips(DUR, 2.6, seed=53)
    amb *= G04
    # ================================================================== music: Unsent_Letter continued from scene 04
    let = load(os.path.join(SUNO, "Unsent_Letter.mp3"))
    g_let = db(-31.0) / rms(let[int(1.2 * SR): int((LETTER_SRC0 - 0.3) * SR)])           # scene 04's own normalisation window
    a_ = int(round(LETTER_SRC0 * SR)); y = let[a_:a_ + N].copy() * g_let
    mus[:len(y)] += y                                            # v2: no fade-in of its own (join_head, after the duck)
    t128 = shot("S128")[0]
    mus *= curve([(F0, 0.0), (t128 - 0.3, 0.0), (t128 + 0.2, -3.0), (shot("S129")[0] + 0.4, -3.0), (shot("S129")[0] + 1.6, 0.0), (F0 + DUR, 0.0)])[:, None]
    T["music"] = dict(unsent_letter_src0=round(LETTER_SRC0, 3), gain_db=round(20 * np.log10(g_let), 2))
    # ================================================================== effects
    # S121: two buzzes in the glove (shot frames 8-17 and 25-34)
    for k_, (f0_, f1_) in enumerate(((8, 17), (25, 34))):
        tz = F0 + f0_ / 24.0
        put(hits, V.buzz((f1_ - f0_) / 24.0, seed=10 + k_), tz, -6.0, pan=0.0)
        put(fx, X.cloth_press(0.25, 12 + k_), tz + 0.02, -18.0)
        T.setdefault("buzz", []).append(tz)
    # S122: the screen turned into his chest (s122.K_CUP 31-43, v2)
    a_ = shot("S122")[0]; put(fx, X.cloth_press(0.5, 20), a_ + 31 / 24.0, -12.0)
    put(fx, X.breath(0.8, "out", 21, f=900), a_ + 0.9, -17.0)
    # S123: the card buzzes (s123.BUZZ k 0-8), the answer drag ends on 'พ่อ!' (s123.K_SW 12-17, v2)
    a_ = shot("S123")[0]; put(hits, V.buzz(9 / 24.0, seed=30), a_, -7.0)
    put(hits, X.tick(31), a_ + 16.5 / 24.0, -10.0); T["answer"] = a_ + 17 / 24.0
    # S124: the phone up to his ear
    a_ = shot("S124")[0]; put(fx, X.cloth_press(0.35, 40), a_ + 0.05, -14.0)
    # S127: the breath for the word that does not come
    a_ = shot("S127")[0]; put(fx, X.breath(0.35, "in", 50, f=1400), a_ + 9 / 24.0, -12.0)
    # the line dies: a drop-out crackle when the break-up ends, then the call-ended tone in the gap before 'ก้องหันหลัง'
    put(hits, V.dropout(0.20, seed=60), p0 + te + 0.02, -6.0); T["line_dead"] = p0 + te + 0.02
    t_beep = W("สัญญาณก็ขาด", end=True) + 0.04
    put(fx, V.beeps(2, 425.0, 0.10, 0.10), t_beep, -9.0, fout=0.02); T["call_ended_tone"] = t_beep
    # S129: the turn, Kong's walk, Praew's quick steps, the strap (sc05_lib: Kong walks from k 12, she from k 6)
    a_, b_ = shot("S129")
    put(fx, X.cloth_press(0.45, 70), a_ + 0.05, -12.0)
    t_k = footfalls(a_ + 12 / 24.0, WALK_T, a_ + 12 / 24.0 + 1.40)
    for k_, t_ in enumerate(t_k): put(hits, X.footstep(seed=700 + k_, wet=1.0, heavy=1.0), t_, -4.0 + rnd.uniform(-1.0, 0.5), pan=0.05)
    t_p = footfalls(a_ + 6 / 24.0, P_T, a_ + 6 / 24.0 + 1.55)
    for k_, t_ in enumerate(t_p): put(hits, X.footstep(seed=740 + k_, wet=1.0, heavy=0.65), t_, -6.0 + rnd.uniform(-1.0, 0.5), pan=-0.25)
    t_grab = a_ + 41 / 24.0
    put(hits, V.strap(seed=77), t_grab, -2.0, pan=0.0); put(fx, X.cloth_press(0.5, 78), t_grab + 0.03, -11.0)
    put(fx, X.breath(0.5, "out", 79, f=800), t_grab + 0.3, -14.0)
    T["kong_steps"] = t_k; T["praew_steps"] = t_p; T["strap"] = t_grab
    # S131: the breath goes out of him as the words land
    a_ = shot("S131")[0]; put(fx, X.breath(1.0, "out", 90, f=700), a_ + 1.75, -13.0)
    # S132: the glove closes on the phone and tightens
    a_ = shot("S132")[0]; put(hits, V.creak(0.50, seed=95), a_ + 2 / 24.0, -6.0); put(hits, V.creak(0.35, seed=96), a_ + 14 / 24.0, -8.0)
    # S133: the four walking away, far (each walker's own phase, as the shot's FILE)
    a_, b_ = shot("S133")
    for j_, (ph_, pan_, hv) in enumerate(((0.00, 0.25, 0.8), (0.23, 0.15, 0.6), (0.51, 0.05, 0.8), (0.37, -0.05, 1.0))):
        for k_, t_ in enumerate(footfalls(a_ - ph_, WALK_T, b_ + 0.2)):
            if t_ < a_ - 0.01: continue
            put(hits, X.far(X.st(X.footstep(seed=800 + 20 * j_ + k_, wet=1.0, heavy=hv), pan_), 0.55), t_, -12.0 + rnd.uniform(-1.5, 0.5))
    fx *= db(-7.0)
    # ================================================================== ducking + the guarantee
    env = np.convolve(np.abs(v2), np.ones(int(0.12 * SR)) / int(0.12 * SR), "same")
    duck = db(-8.0 * np.clip(envs / 0.02, 0, 1)); fxduck = db(-9.0 * np.clip(envs / 0.02, 0, 1))
    # JOIN (v2): scene 04's last words duck its beds to its last sample (its follower holds 0.7 s) and this scene's first
    # word comes 0.50 s after the cut, so the duck is held down across the cut and released like the follower after it
    hw = np.zeros(N); i_h = I(F0 + JOIN_HOLD); r_ = int(0.5 * SR)
    hw[:i_h] = 1.0; hw[i_h:i_h + r_] = np.linspace(1.0, 0.0, r_)[:max(0, min(r_, N - i_h))]
    duck = np.minimum(duck, db(-8.0 * hw)); fxduck = np.minimum(fxduck, db(-9.0 * hw))
    # ... and the letter's first sample continues scene 04's last at scene 04's level (read from its music stem), easing to
    # this scene's own over JOIN_RAMP: with scene 04 un-faded (main's mix_sc04.py change) the two are the same level and
    # nothing moves; while scene 04 still fades out its last 0.3 s, this starts from that faded level (v1's fade-in)
    g5 = g_let * float(duck[0]); g4 = tail04(let, int(round(LETTER_SRC0 * SR)))
    r0 = 0.0 if g4 is None else min(max(g4 / max(g5, 1e-9), 0.0), 4.0)
    n_ = int(JOIN_RAMP * SR); hj = np.ones(N)
    hj[:n_] = r0 + (1.0 - r0) * 0.5 * (1.0 - np.cos(np.pi * np.arange(n_) / n_))
    mus *= hj[:, None]
    T["join"] = dict(sc04_tail_gain_db=(None if g4 is None else round(20 * np.log10(max(abs(g4), 1e-9)), 1)),
                     sc05_head_gain_db=round(20 * np.log10(g5), 1), start_ratio=round(r0, 3), ramp_s=JOIN_RAMP, duck_hold_s=JOIN_HOLD)
    bed = amb * duck[:, None] + mus * duck[:, None] + fx * fxduck[:, None]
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
    def sc(v_):
        if isinstance(v_, dict): return v_
        if isinstance(v_, float): return round(v_ - F0, 3)
        if isinstance(v_, list) and v_ and isinstance(v_[0], float): return [round(x_ - F0, 3) for x_ in v_]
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
    write(os.path.join(HERE, "mix_sc05.wav"), mix)
    for nm, x in (("voice", voice), ("bed", bed), ("music", mus * duck[:, None] * gs[:, None]), ("amb", amb * duck[:, None] * gs[:, None]),
                  ("fx", fx * fxduck[:, None] * gs[:, None]), ("hits", hits)):
        write(os.path.join(HERE, "stems", nm + ".wav"), x)
    I_, tp = loud(os.path.join(HERE, "mix_sc05.wav"))
    if tp > -1.0:
        trim = -1.2 - tp; mix *= db(trim); rep["true_peak_trim_db"] = round(trim, 2)
        write(os.path.join(HERE, "mix_sc05.wav"), mix); I_, tp = loud(os.path.join(HERE, "mix_sc05.wav"))
    rep.update(mix_lufs=I_, mix_true_peak=tp, voice_lufs=loud(os.path.join(HERE, "stems", "voice.wav"))[0], bed_lufs=loud(os.path.join(HERE, "stems", "bed.wav"))[0],
               seconds=round(N / SR, 3))
    rep["per_5s_db"] = [dict(t=i * 5, voice=round(20 * np.log10(rms(voice[i * 5 * SR:(i + 1) * 5 * SR])), 1), bed=round(20 * np.log10(rms(bed[i * 5 * SR:(i + 1) * 5 * SR])), 1))
                        for i in range(int(DUR // 5) + 1) if i * 5 * SR < N]
    json.dump(rep, open(os.path.join(HERE, "mix_sc05_report.json"), "w"), indent=1, ensure_ascii=False)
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
