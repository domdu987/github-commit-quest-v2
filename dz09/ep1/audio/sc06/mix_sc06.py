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
v2 (review of the draft; mix only unless noted):
  * the JOIN from scene 05 (mix_sc05 v2's head handling): the duck is held down from sample 0 to the first word (JOIN_HOLD)
    and released over 0.5 s; the rain loop starts 0.2 s into its file (its quiet head made a hole at the cut).  The
    letter needs no head ramp (sample-contiguous with scene 05 at the same gain).
  * every scene-06 take ends in a 60 ms raised-cosine fade at its last sample and starts with a 4 ms fade-in (mix_sc05
    v2's take_fades: Tos's 'ไม่มีอะไร!' stopped dead at 35.9 s).
  * KEY story effects leave the stacked cuts: a bed-side KEY buffer (no effects duck, inside the 14 dB guarantee: the S135
    shakes, the S138 whoosh, the S143 chain, the S145 hinge and scrape, the S152 heartbeat's 150-600 Hz copy, the S157
    whoosh, the S159 riser) and a hits-side KEYH buffer (carved KEY_CARVE dB under words instead of 15: the S138 / S143
    clinks, the S154 creaks); each at its own gain (KEY_DB), set from the per-event margins in the report.  Where a key
    effect would break the 14 dB guarantee under a word, the KEY buffer alone gives way (KEY_YIELD_DB), so the guarantee
    does not pull the rain and the music down under it (that was an 11 dB dip under the S143 chain).
  * S147 / S148 drops on their own buffer (+6 dB, carve 5 dB); S155's walla on its own buffer outside the effects duck
    (+8 dB under the lines) plus one muffled burst of 'ขอดูเดี๋ยวนี้!' in the pause, cut hard on the S156 cut; S156-S159
    runners on their own buffer: high-passed 200 Hz, a 1-3 kHz wet slap per step, +20 dB, carved 5 dB, their steps on
    the frames S156 draws each runner's foot down (sc06_lib.runners6: gait9.Sprint phase 0.23 i, period 0.50 x
    Random(31 + i).uniform(0.94, 1.08), image floor(8 tau / T) % 8 on the twos clock), the music and the rain dipped
    under the line 'มีเสียงฝีเท้า' (RUN_DIP), trimmed per stretch (RUN_TRIM) to stay 12 dB under the voice.
  * S150 thump on the new jerk's end (k 5); S154 creaks on the grip's frames (k 17, 21); S145 hinge / scrape when Praew
    and James slip through the bent panel; S160's trailer hit gets a saturated 150-600 Hz copy 10 dB under it (no new
    impact: the blow must not land).
  * limiter: scene 04 v2's +-4 ms min-filter and box, with an 80 ms release between them (no one-sample steps, less
    gain movement inside a voice period).
  * the gains (KEY_DB, DROPS_DB, the runners' RUN_OTHERS_DB / RUN_NEAR_DB, the walla and burst) were set by measuring
    the stems (wk6/sc06v2/mix_check.py, ev_delta.py) against the review's targets.
v3 (v2 verify, S160): the black's trailer hit was ducked 9 dB under 'ใคร' (which ends 0.25 s into the black) and came out
    at -27.5 dBFS over its first 0.15 s, too weak to land the black.  The effects duck is released from the black on and
    the hit and its harmonics copy go up from -4.0 to STING_DB (the verify's simulation: about -12 dBFS full band over the
    black's first 0.15 s, sample peak after the black about -4.6 dBFS).
"""
import os, sys, json, math, subprocess, random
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
TIMING = json.load(open(os.path.join(EP1, "audio", "narr_ep1_timing.json"), encoding="utf-8"))
db = lambda d: 10 ** (d / 20.0)
rms = lambda x: float(np.sqrt(np.mean(np.asarray(x) ** 2)) + 1e-12)
G04 = 0.15584651677649083          # scene 04 / 05's ambience gain: the same absolute bed level
LETTER_SRC0_05 = 256.2083333 - 253.0416667       # Unsent_Letter's source second at scene 05's frame 0 (mix_sc05.py)
LETTER_SRC0 = LETTER_SRC0_05 + 629 / 24.0        # ... at this scene's frame 0 (scene 05 is 629 frames)
PULSE_AT = 13.2                                   # scene second of The_Shadows_Pulse's own 0 s
CHASE_SRC = 40.0                                  # Brutal_Pursuit's source second at S156's start - 0.3 s
WALK_T = 0.80                                     # S134 / S145 gait (sc06 shots: GAIT T)
SPRINT_T = tuple(0.50 * random.Random(31 + i).uniform(0.94, 1.08) for i in range(6))   # gait9.Sprint periods of runners6
SPRINT_PH = tuple((0.23 * i) % 1.0 for i in range(6))                                   # ... and their phases
JOIN_HOLD = 0.50        # v2: scene seconds the duck is held down across the cut from scene 05 (first word at 0.505 s)
KEY_CARVE = 6.0         # v2: the KEYH buffer's 0.3-8 kHz carve under words (the HITS bus: 15)
# v2: the key effects' gains (dB, at their put(); KEY is a bed buffer at the effects bus's -7 dB with no duck, KEYH a hits
# buffer at the hits bus's -13 dB with KEY_CARVE)
KEY_DB = dict(shake=7.0, chain135=0.0, whoosh138=6.0, clink138=2.0, clink143=9.0, chain143=8.0, hinge=-3.0, scrape=0.0,
              heart=-5.0, creak154=14.0, whoosh157=6.0, riser159=-8.0, walla=-14.0, burst155=-3.5, runner=17.0)
DROPS_DB = 12.0         # v2: the drops buffer over the hits bus (-13 dB), carved 5 dB
RUN_OTHERS_DB, RUN_NEAR_DB = -6.0, 3.0      # v2: the five behind the lit runner; the approach (dB over the S156-S159 span)
RUN_DIP = (46.3, 46.5, 47.8, 48.1, -5.0)          # v2: the music and the rain dipped (scene s: in, down, out, up, dB)
# v2: the runners' trim per stretch (dB): under S156's 'มีเสียงฝีเท้า', S157, S158, S159 (the loudest 1-4 kHz steps <= 10 dB over
# the bed and >= 12 dB under the voice where the two fit; S157 / S159's chase bed sits only 14-16 dB under the voice)
RUN_TRIM = dict(line156=-2.0, s157=0.0, s158=-3.8, s159=-0.5)
KEY_YIELD_DB = 0.5      # v2: the KEY buffer alone gives way where it would take a voiced window under FLOOR_DB + this
STING_DB = 2.0          # v3: the black's trailer hit and its harmonics copy (v2: -4.0, and ducked 9 dB: -27.5 dBFS, too quiet)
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


def take_fades(v, fout=0.060, fin=0.004):
    """v2 (mix_sc05 v2's): each scene-06 take ends in a raised-cosine fade at its last sample (the TTS takes stop dead)
    and starts with a short fade-in.  Returns the voice and the take ends (film seconds)."""
    v = v.copy(); ends = []
    for s in TIMING["sentences"]:
        if s.get("scene") != "06": continue
        e = I(s["voice_end"]); a = max(0, e - int(0.15 * SR)); b = min(len(v), e + int(0.15 * SR))
        nz = np.nonzero(np.abs(v[a:b]) > 1e-4)[0]
        if len(nz) == 0: continue
        e2 = a + int(nz[-1]) + 1; i0 = max(0, e2 - int(fout * SR))
        v[i0:e2] *= 0.5 * (1.0 + np.cos(np.pi * np.arange(e2 - i0) / max(e2 - i0, 1)))
        st = I(s["start"]); n_ = int(fin * SR)
        if 0 <= st < len(v) - n_: v[st:st + n_] *= np.linspace(0.0, 1.0, n_)
        ends.append(F0 + e2 / SR)
    return v, ends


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


def carve(x, envf, depth):
    """the hits bus's treatment at `depth` dB: the 0.3-8 kHz part pulled down while a word sounds."""
    hb = fband(x, 300.0, 8000.0)
    return (x - hb) + hb * db(-depth * np.clip(envf / 0.015, 0, 1))[:, None]


def runner_steps(i, f_s156, t_from, t_to):
    """v2: film times of runner i's heel strikes AS DRAWN: S156 shows image floor(8 tau / T) % 8 of its sprint (tau =
    the twos clock from S156's first frame; g_base is even), image k = the cycle at k / 8 + phase; the near foot lands
    at cycle 0, the far at 0.5, so a step sounds on the frame its first planted image appears (continued past S156)."""
    T_ = SPRINT_T[i]; fl = math.floor(SPRINT_PH[i] * 8.0)
    land = {(-fl) % 8, (4 - fl) % 8}
    out = []; prev = None
    for k in range(0, int((t_to - F0) * FPS) - f_s156 + 2):
        f = f_s156 + k
        tau = (2 * math.floor(f / 2) - f_s156) / FPS
        img = int(math.floor(8.0 * tau / T_)) % 8
        t = F0 + f / FPS
        if img != prev and img in land and t_from <= t < t_to: out.append(t)
        prev = img
    return out


def main():
    T = {}
    rnd = np.random.RandomState(606)
    # ================================================================== voice
    v = load(os.path.join(EP1, "audio", "narr_ep1.wav"), 1)[:, 0]
    vfull = v
    a = int(round(F0 * SR)); v = v[a:a + N]; v = np.concatenate([v, np.zeros(N - len(v))])
    v, T["take_ends"] = take_fades(v)                       # v2
    voice = X.st(v) * db(4.0)
    t_black = shot("S160")[0]
    # ================================================================== beds
    amb = np.zeros((N, 2)); fx = np.zeros((N, 2)); mus = np.zeros((N, 2)); hits = np.zeros((N, 2))
    key = np.zeros((N, 2)); keyh = np.zeros((N, 2)); drops = np.zeros((N, 2)); runb = np.zeros((N, 2)); wal = np.zeros((N, 2))
    envs = follower(v, 0.03, 0.5); envf = follower(v, 0.005, 0.12)
    t_site = shot("S146")[0]; s156a, s156b = shot("S156")
    # v2 (JOIN): the loop starts 0.2 s into the file (its quiet head made a hole in the rain at the cut from scene 05)
    rain = loop_bed(os.path.join(HOOK_SFX, "rain_heavy_road.wav"), F0 - 0.2, F0 + DUR)[int(round(0.2 * SR)):]
    sir = loop_bed(os.path.join(HOOK_SFX, "sirens_city_far.wav"), F0, F0 + DUR, 1.0)
    street = lowpass(rain, 3200) * db(-6.0) + 0.35 * sir * db(-6.0) * 0.4
    inside = lowpass(rain, 1000) * db(-6.0) + 0.12 * Z.drips(DUR, 2.2, seed=61)
    gap_view = lowpass(rain, 2200) * db(-6.0)
    g_st = gate(F0 - 1.0, t_site + 0.06, 0.12)
    g_gap = gate(s156a - 0.06, s156b + 0.06, 0.12)
    g_in = gate(t_site - 0.06, t_black, 0.12) * (1.0 - g_gap)
    amb += street * g_st[:, None] + inside * g_in[:, None] + gap_view * g_gap[:, None]
    amb *= G04
    d0, d1, d2, d3, ddb = RUN_DIP                            # v2: the steps' line: the rain dipped
    dip = curve([(F0, 0.0), (F0 + d0, 0.0), (F0 + d1, ddb), (F0 + d2, ddb), (F0 + d3, 0.0), (F0 + DUR, 0.0)])
    amb *= dip[:, None]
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
    mus *= dip[:, None]                                      # v2
    T["music"] = dict(letter_src0=round(LETTER_SRC0, 3), letter_out_by=shot("S136")[0] - 0.2, pulse_at=F0 + PULSE_AT,
                      chase_in=s156a - 0.3, chase_src0=CHASE_SRC, all_out=t_black, run_dip=list(RUN_DIP))
    # ================================================================== effects
    ev = {}                                                  # v2: the key events (name -> (film time, seconds, stem))
    # S134: the four arrive along the footpath (far), each on its own phase (s134 WALKERS), Kong stops at the gate
    a_, b_ = shot("S134")
    for j_, (ph_, pan_, hv, t_end) in enumerate(((0.00, 0.05, 1.0, 3.62), (0.23, -0.10, 0.65, 3.40), (0.51, -0.25, 0.8, 3.30), (0.37, -0.35, 0.75, 3.20))):
        for k_, t_ in enumerate(footfalls(a_, WALK_T, a_ + t_end, offset=(-ph_) % (WALK_T / 2.0))):
            put(hits, X.far(X.st(X.footstep(seed=600 + 20 * j_ + k_, wet=1.0, heavy=hv), pan_), 0.45), t_, -9.0 + rnd.uniform(-1.5, 0.5))
    # S135: the gate shaken twice (s135 BURSTS), the chain rings down after each.  v2: the shakes are KEY (no duck)
    a_ = shot("S135")[0]
    put(key, Y.gate_shake(0.85, 4, seed=1), a_ + 0.15, -4.0 + KEY_DB["shake"])
    put(key, Y.chain_rattle(1.0, seed=2, rate=16.0, decay=0.35), a_ + 1.0, -8.0 + KEY_DB["chain135"])
    put(key, Y.gate_shake(0.75, 3, seed=3), a_ + 1.35, -4.0 + KEY_DB["shake"])
    put(key, Y.chain_rattle(1.2, seed=4, rate=16.0, decay=0.40), a_ + 2.10, -8.0 + KEY_DB["chain135"])
    T["gate_shakes"] = [a_ + 0.15, a_ + 1.35]; ev["S135 shake 1"] = (a_ + 0.15, 0.85, "key"); ev["S135 shake 2"] = (a_ + 1.35, 0.75, "key")
    # S138: the cutter swung up two-handed (k 2-22), the jaws shut on the link (k 26-32)
    a_ = shot("S138")[0]
    put(key, Z.whoosh(0.55, seed=81), a_ + 2 / 24.0, -12.0 + KEY_DB["whoosh138"]); ev["S138 whoosh"] = (a_ + 2 / 24.0, 0.55, "key")
    put(keyh, Y.clink(31, f=2300), a_ + 30 / 24.0, -4.0 + KEY_DB["clink138"]); ev["S138 clink"] = (a_ + 30 / 24.0, 0.25, "keyh")
    put(fx, Y.chain_rattle(0.6, seed=32, rate=14.0, decay=0.25), a_ + 30 / 24.0, -12.0)
    T["jaws_on_link"] = a_ + 30 / 24.0
    # S139: the cutter's electronics, close (the macro)
    a_, b_ = shot("S139")
    put(fx, V.tone(b_ - a_, 118.0, seed=40) * 0.5 + V.tone(b_ - a_, 236.0, seed=41) * 0.2, a_, -26.0, fin=0.15, fout=0.15)
    # S143: the jaws let the link go (k 3), the chain swings and rings down (s143 T_REL)
    a_ = shot("S143")[0]
    put(keyh, Y.clink(43, f=2100), a_ + 3 / 24.0, -6.0 + KEY_DB["clink143"]); ev["S143 clink"] = (a_ + 3 / 24.0, 0.25, "keyh")
    put(key, Y.chain_rattle(1.6, seed=44, rate=20.0, decay=0.55), a_ + 0.22, -7.0 + KEY_DB["chain143"]); ev["S143 chain"] = (a_ + 0.22, 1.6, "key")
    put(fx, X.cloth_press(0.4, 45), a_ + 10 / 24.0, -16.0)
    # S145: the four through the gap (s145 WALKERS phases), Kong stops.  v2: the three start 4 D further along and slip
    # in behind the hoarding (Praew about k 15-20, James about k 27-33: their steps stop there); the bent panel's hinge
    # creaks as Praew squeezes through, its edge scrapes James's pack (KEY, in the pause after 'มืดสนิท')
    a_, b_ = shot("S145")
    for j_, (ph_, pan_, hv, t_end) in enumerate(((0.10, 0.20, 0.65, 0.80), (0.42, 0.10, 0.8, 1.30), (0.27, 0.0, 0.75, 1.50), (0.00, -0.10, 1.0, 1.00))):
        for k_, t_ in enumerate(footfalls(a_, WALK_T, a_ + t_end, offset=(-ph_) % (WALK_T / 2.0))):
            put(hits, X.footstep(seed=650 + 20 * j_ + k_, wet=1.0, heavy=hv), t_, -7.0 + rnd.uniform(-1.5, 0.5), pan=pan_)
    put(key, Z.hinge(0.6, seed=111), a_ + 16 / 24.0, -15.0 + KEY_DB["hinge"]); ev["S145 hinge"] = (a_ + 16 / 24.0, 0.6, "key")
    put(key, X.scrape(0.3, 112), a_ + 29 / 24.0, -20.0 + KEY_DB["scrape"]); ev["S145 scrape"] = (a_ + 29 / 24.0, 0.3, "key")
    # S146: the cutter set down at the column, Kong getting his breath
    a_ = shot("S146")[0]
    put(fx, Y.metal_set_down(46), a_ + 2 / 24.0, -6.0)
    for k_, tb in enumerate((0.45, 1.20)):
        put(fx, X.breath(0.6, "out", 460 + k_, f=700), a_ + tb, -10.0)
    # S147 / S148: the drops land (s147 drop_hits((6, 17, 29)); s148 the fourth at k 26).  v2: their own buffer (DROPS)
    a_ = shot("S147")[0]
    for k_, kf in enumerate((6, 17, 29)):
        put(drops, Y.plip(470 + k_), a_ + kf / 24.0, -3.0 + rnd.uniform(-1.0, 0.0))
        ev["S147 drop %d" % (k_ + 1)] = (a_ + kf / 24.0, 0.04, "drops")
    put(drops, Y.plip(480), shot("S148")[0] + 26 / 24.0, -4.0); ev["S148 drop 4"] = (shot("S148")[0] + 26 / 24.0, 0.04, "drops")
    T["drops"] = [a_ + kf / 24.0 for kf in (6, 17, 29)] + [shot("S148")[0] + 26 / 24.0]
    # S149: Praew steps in (k 0-12); S150: Tos's back hits the column (v2: k 5); S151: her step, his twist, James's step back
    a_ = shot("S149")[0]
    put(hits, X.footstep(seed=490, wet=0.3, heavy=0.6), a_ + 1 / 24.0, -9.0); put(hits, X.footstep(seed=491, wet=0.3, heavy=0.6), a_ + 10 / 24.0, -10.0)
    a_ = shot("S150")[0]
    put(fx, X.cloth_press(0.3, 500), a_, -12.0); put(hits, Y.thump(501), a_ + 5 / 24.0, -3.0); T["tos_back_on_column"] = a_ + 5 / 24.0
    a_ = shot("S151")[0]
    put(hits, X.footstep(seed=510, wet=0.3, heavy=0.6), a_ + 0.15, -9.0); put(fx, X.cloth_press(0.35, 511), a_ + 0.30, -13.0)
    put(hits, X.footstep(seed=512, wet=0.3, heavy=0.7), a_ + 0.55, -10.0)
    # S152-S154: his heart under the memory; S153 the eye-open sting of S048, again.  v2: a 150-600 Hz copy of the beat
    # (KEY: phones play none of the original's sub)
    a_ = shot("S152")[0]
    hb = load(os.path.join(HOOK_SFX, "heartbeat_low.wav"))
    put(fx, hb[:int(4.6 * SR)], a_ + 0.1, -10.0, fin=0.3, fout=0.8)
    hbk = fband(hb[:int(4.6 * SR)], 150.0, 600.0)
    hbk = np.tanh(3.0 * hbk / (np.abs(hbk).max() + 1e-9)); hbk = fband(hbk, 150.0, 600.0); hbk /= np.abs(hbk).max() + 1e-9
    put(key, hbk, a_ + 0.1, KEY_DB["heart"], fin=0.3, fout=0.8); ev["S152 heartbeat (150-600 Hz)"] = (a_ + 0.1, 4.6, "key")
    put(hits, X.open_hit(), shot("S153")[0], -3.0); T["memory_sting"] = shot("S153")[0]
    a_ = shot("S154")[0]                                     # v2: on the grip's frames (s154: it shuts k 14-19, squeezes k 19-27)
    put(keyh, V.creak(0.45, seed=540), a_ + 17 / 24.0, -6.0 + KEY_DB["creak154"]); ev["S154 creak 1"] = (a_ + 17 / 24.0, 0.45, "keyh")
    put(keyh, V.creak(0.35, seed=541), a_ + 21 / 24.0, -7.0 + KEY_DB["creak154"]); ev["S154 creak 2"] = (a_ + 21 / 24.0, 0.35, "keyh")
    # S155: the argument, muffled (the three's own lines from the narration track).  v2: its own buffer (WALLA: no effects
    # duck, inside the guarantee), cut on the S156 cut; one burst of 'ขอดูเดี๋ยวนี้!' in the pause after 'ดังเกินไป'
    a_, b_ = shot("S155")
    spans = []
    for txt in ("แผลอะไร?", "ไม่มีอะไร!", "ขอดูเดี๋ยวนี้!"):
        spans.append((int(round(W(txt) * SR)), int(round(W(txt, end=True) * SR))))
    put(wal, Y.walla(vfull, SR, spans, b_ - a_ + 0.4, seed=550), a_ - 0.1, KEY_DB["walla"], fin=0.25)
    i0, i1 = spans[2]
    bu = X.ff(vfull[i0:i1].copy(), "lowpass=f=850,lowpass=f=850,highpass=f=160,aecho=0.7:0.5:35|60:0.4|0.25")
    t_bu = [s for s in TIMING["sentences"] if s["id"] == "s98"][0]["voice_end"] + 0.01     # the pause after 'ดังเกินไป'
    put(wal, X.st(X.norm(bu), 0.15, 0.4, 557), t_bu, KEY_DB["burst155"], fin=0.01)
    k_ = int(0.008 * SR); wal[I(b_):] = 0.0; wal[I(b_) - k_:I(b_)] *= np.linspace(1, 0, k_)[:, None]
    ev["S155 walla"] = (a_ + 0.1, b_ - a_ - 0.6, "walla"); ev["S155 burst"] = (t_bu, b_ - t_bu, "walla")
    put(fx, X.cloth_press(0.5, 551), a_ + 0.8, -16.0); put(fx, X.cloth_press(0.5, 552), a_ + 1.9, -16.0)
    # S156-S159: the runners (one, then five), far through the gap, nearer by the end; all stop on the black.  v2: their
    # own buffer (RUNB), each step on the frame its drawing plants a foot, high-passed, with a wet slap, louder
    tr0 = s156a; f156 = int(round((s156a - F0) * FPS))
    steps = []
    for i_, (tm, start) in enumerate(((1.00, 0.0), (1.92, 1.0), (2.02, 1.1), (2.14, 1.2), (2.22, 1.25), (2.34, 1.35))):
        for n_, t_ in enumerate(runner_steps(i_, f156, tr0 + start, t_black - 0.01)):
            near = np.clip((t_ - tr0) / (t_black - tr0), 0.0, 1.0)
            if i_ == 0 and t_ > tr0 + 2.3: near = max(near, 0.6)
            amount = 0.9 - 0.6 * near
            g_ = KEY_DB["runner"] - 15.0 + RUN_NEAR_DB * near + (RUN_OTHERS_DB if i_ else 0.0) + rnd.uniform(-1.5, 0.5)
            pan_ = (0.6 - 1.2 * np.clip((t_ - tr0 - tm + 0.8) / 1.6, 0, 1)) if t_ < shot("S157")[0] else 0.25
            st_ = X.footstep(seed=5600 + 50 * i_ + n_, wet=1.0, heavy=0.7)
            st_ = X.ff(st_, "highpass=f=200,highpass=f=200")
            sl_ = X.norm(X.burst(0.12, 1000, 3000, a=0.0005, d=0.014, seed=5900 + 50 * i_ + n_))
            st_ = X.norm(st_); st_[:len(sl_)] += 0.6 * sl_[:len(st_)]               # the wet slap on the heel strike
            put(runb, X.far(X.st(X.norm(st_), pan_), amount), t_, g_)
            steps.append(t_)
    t_l = W("มีเสียงฝีเท้า"); a7, a8, a9 = shot("S157")[0], shot("S158")[0], shot("S159")[0]; R_ = RUN_TRIM
    runb *= curve([(F0, 0.0), (t_l - 0.05, 0.0), (t_l + 0.05, R_["line156"]), (a7 - 0.02, R_["line156"]), (a7 + 0.02, R_["s157"]),
                   (a8 - 0.02, R_["s157"]), (a8 + 0.02, R_["s158"]), (a9 - 0.02, R_["s158"]), (a9 + 0.02, R_["s159"]),
                   (F0 + DUR, R_["s159"])])[:, None]
    T["runner_steps"] = dict(first=round(min(steps) - F0, 3), n=len(steps), lit_runner_k=[int(round((t_ - s156a) * FPS)) for t_ in sorted(steps)
                                                                                          if t_ < s156a + 1.7 and t_ >= s156a + 0.9][:8])
    put(key, Z.whoosh(0.25, seed=570), shot("S157")[0] + 6 / 24.0, -14.0 + KEY_DB["whoosh157"]); ev["S157 whoosh"] = (shot("S157")[0] + 6 / 24.0, 0.25, "key")
    a_ = shot("S158")[0]
    put(fx, Y.bar_lift(580), a_ + 6 / 24.0, -8.0); put(hits, V.creak(0.4, seed=581), a_ + 20 / 24.0, -8.0)
    put(fx, X.breath(0.5, "in", 582, f=900), a_ + 0.2, -13.0)
    # S159: the bar starts down (k 35 on).  v2: a riser that grows about 15 dB into the cut, cut by the black (KEY)
    a_ = shot("S159")[0]
    t_r0 = a_ + 34 / 24.0; dur_r = t_black - t_r0
    nr = int(dur_r * SR); tt_ = np.arange(nr) / SR
    rs = X.ff(X.noise(nr, 591), "bandpass=f=900:width_type=q:w=0.7") + 0.6 * (tt_ / dur_r) * X.ff(X.noise(nr, 592), "bandpass=f=2600:width_type=q:w=0.9")
    rs = X.norm(rs * db(-15.0 * (1.0 - tt_ / dur_r)))
    put(key, rs, t_r0, KEY_DB["riser159"], fin=0.05); ev["S159 riser"] = (t_r0, dur_r, "key")
    # the black: everything stops on the cut but one trailer hit (fx, under the guarantee: 'ใคร' ends 0.25 s into it)
    cut = (F0 + np.arange(N) / SR < t_black).astype(float)
    k = int(0.004 * SR); cut[I(t_black):I(t_black) + k] = np.linspace(1, 0, k)[:len(cut[I(t_black):I(t_black) + k])]
    for b in (fx, hits, mus, key, keyh, drops, runb, wal): b *= cut[:, None]
    hit = load(os.path.join(HOOK_SFX, "hit_trailer.wav"))
    put(fx, hit, t_black, STING_DB, fout=0.6); T["black_hit"] = t_black
    hh = fband(hit, 150.0, 600.0)                            # v2: its upper harmonics, saturated, 10 dB under it (phones)
    hh = np.tanh(4.0 * hh / (np.abs(hh).max() + 1e-9)); hh = fband(hh, 150.0, 600.0)
    hh *= rms(fband(hit, 0.0, 150.0)) / (rms(hh) + 1e-12) * db(-10.0)
    put(fx, hh, t_black, STING_DB, fout=0.6); ev["S160 hit harmonics"] = (t_black, 0.6, "fx")
    fx *= db(-7.0); key *= db(-7.0)
    # ================================================================== ducking + the guarantee
    env = np.convolve(np.abs(v), np.ones(int(0.12 * SR)) / int(0.12 * SR), "same")
    duck = db(-8.0 * np.clip(envs / 0.02, 0, 1)); fxduck = db(-9.0 * np.clip(envs / 0.02, 0, 1))
    # v2 JOIN (mix_sc05 v2): scene 05 holds its duck to its last sample; this scene's first word is at 0.505 s, so the
    # duck is held down across the cut and released like the follower after it
    hw = np.zeros(N); i_h = I(F0 + JOIN_HOLD); r_ = int(0.5 * SR)
    hw[:i_h] = 1.0; hw[i_h:i_h + r_] = np.linspace(1.0, 0.0, r_)[:max(0, min(r_, N - i_h))]
    duck = np.minimum(duck, db(-8.0 * hw)); fxduck = np.minimum(fxduck, db(-9.0 * hw))
    fxduck[I(t_black):] = 1.0                                # v3: the black's hit is not ducked under 'ใคร' (v2: -9 dB to 54.1 s)
    T["join"] = dict(duck_hold_s=JOIN_HOLD, rain_file_offset_s=0.2)
    speak = env > 0.012
    win = int(0.4 * SR); hop = int(0.1 * SR); vv = voice.mean(1)
    # v2: the KEY buffer yields first: where a key effect would take a voiced window under FLOOR_DB + KEY_YIELD_DB, the
    # key buffer alone is pulled down (smoothed like the guarantee), so the rain and the music do not dip under it
    bed0 = amb * duck[:, None] + mus * duck[:, None] + fx * fxduck[:, None] + wal
    gk = np.ones(N); kb = key.mean(1); b0m = bed0.mean(1)
    for i in range(0, N - win, hop):
        m = speak[i:i + win]
        if m.mean() < 0.5: continue
        tv2 = (rms(vv[i:i + win][m]) * db(-(FLOOR_DB + KEY_YIELD_DB))) ** 2
        b2 = rms(b0m[i:i + win][m]) ** 2; k2 = rms(kb[i:i + win][m]) ** 2
        if k2 < 1e-12 or b2 + k2 <= tv2: continue
        gk[i:i + win] = np.minimum(gk[i:i + win], math.sqrt((tv2 - b2) / k2) if tv2 > b2 else db(-30.0))
    gks = smooth_gain(gk)
    key = key * gks[:, None]
    kdb = 20 * np.log10(gks[::4800] + 1e-9)
    T["key_yield_over_3db"] = [(round(i * 0.1, 1), round(float(c), 1)) for i, c in enumerate(kdb) if c < -3.0]
    bed = bed0 + key
    hits *= db(-13.0)
    hb_ = fband(hits, 300.0, 8000.0)
    hits = (hits - hb_) + hb_ * db(-15.0 * np.clip(envf / 0.015, 0, 1))[:, None]
    keyh = carve(keyh * db(-13.0), envf, KEY_CARVE)
    drops = carve(drops * db(-13.0 + DROPS_DB), envf, 5.0)
    runb = carve(runb * db(-13.0), envf, 5.0)
    hits_all = hits + keyh + drops + runb
    gfix = np.ones(N)
    for i in range(0, N - win, hop):
        m = speak[i:i + win]
        if m.mean() < 0.5: continue
        r = 20 * np.log10(rms(vv[i:i + win][m]) / rms(bed[i:i + win].mean(1)[m]))
        if r < FLOOR_DB: gfix[i:i + win] = np.minimum(gfix[i:i + win], db(r - FLOOR_DB))
    gs = smooth_gain(gfix)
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
    rep["with_hits"] = {k_: v_ for k_, v_ in measure(voice, bed + hits_all, speak).items() if k_ in ("overall_db", "window_min_db", "window_p5_db", "sentence_min")}
    pump = []
    bl = 20 * np.log10(np.convolve(np.abs(bed.mean(1)), np.ones(4800) / 4800, "same")[::480] + 1e-9)
    sp = speak[::480]
    for i in range(10, len(sp) - 10):
        if not sp[i] and sp[i - 10:i].any() and sp[i + 1:i + 11].any(): pump.append(bl[i] - np.median(bl[max(0, i - 10):i][sp[max(0, i - 10):i]]))
    rep["bed_rise_in_word_gaps_db"] = dict(median=round(float(np.median(pump)), 1), p95=round(float(np.percentile(pump, 95)), 1)) if pump else None
    stems = dict(key=key * gs[:, None], keyh=keyh, drops=drops, runners=runb, walla=wal * gs[:, None], fx=fx * fxduck[:, None] * gs[:, None])
    rep["key_events"] = key_report(ev, stems, voice, bed, hits_all)
    mix0 = voice + bed + hits_all
    mix, g = limit(mix0)
    rep["limiter_max_db"] = round(float(20 * np.log10(g.min())), 2)
    rep["limiter"] = lim_report(mix0, mix, g)
    os.makedirs(os.path.join(HERE, "stems"), exist_ok=True)
    write(os.path.join(HERE, "mix_sc06.wav"), mix)
    for nm, x in (("voice", voice), ("bed", bed), ("music", mus * duck[:, None] * gs[:, None]), ("amb", amb * duck[:, None] * gs[:, None]),
                  ("fx", stems["fx"]), ("hits", hits_all), ("key", stems["key"]), ("walla", stems["walla"]), ("keyh", keyh), ("drops", drops), ("runners", runb)):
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


def smooth_gain(g):
    """the guarantee's gain smoothing: per 10 ms, the min over +-150 ms, then a 310 ms box."""
    from numpy.lib.stride_tricks import sliding_window_view as swv
    D = 480; gd = g[::D]; k = 15
    gm = swv(np.pad(gd, (k, k), mode="edge"), 2 * k + 1).min(1)
    gd2 = np.convolve(np.pad(gm, (k, k), mode="edge"), np.ones(2 * k + 1) / (2 * k + 1), "valid")
    return np.interp(np.arange(N), np.arange(len(gd2)) * D, gd2)


def limit(mix, ceil_db=-1.5, look=0.004, rel=0.080):
    """v2: a look-ahead limiter without one-sample steps: the needed gain's min over +-look (the attack; scene 04 v2's
    +-4 ms min-filter), an exponential release of `rel` s (per 0.5 ms block), then a box of 2 * look (scene 04's box);
    the result never passes the ceiling."""
    from numpy.lib.stride_tricks import sliding_window_view as swv
    k = int(look * SR)
    need = np.minimum(1.0, db(ceil_db) / np.maximum(np.abs(mix).max(1), 1e-9))
    gmin = swv(np.pad(need, (k, k), mode="edge"), 2 * k + 1).min(1)
    blk = 24; nb = len(gmin) // blk + 1
    gb = np.pad(gmin, (0, nb * blk - len(gmin)), mode="edge").reshape(nb, blk).min(1)
    a = math.exp(-blk / (rel * SR)); y = np.empty(nb); c = 1.0
    for i in range(nb):
        x = gb[i]
        c = x if x < c else x + (c - x) * a                 # down at once (the look-ahead is the attack), up with the release
        y[i] = c
    g = np.interp(np.arange(len(gmin)), np.arange(nb) * blk + blk / 2, y)
    g = np.minimum(g, gmin)
    g = np.convolve(np.pad(g, (k, k), mode="edge"), np.ones(2 * k + 1) / (2 * k + 1), "valid")   # <= need (same width)
    over = np.abs(mix * g[:, None]).max(1) > db(ceil_db) * 1.0001
    if over.any():                                          # the box can lift a sample a hair over: clamp those
        g[over] = np.minimum(g[over], need[over])
    return mix * g[:, None], g


def lim_report(mix0, mix, g):
    """how much the limiter takes: per 100 ms window, the RMS lost (dB)."""
    w = int(0.1 * SR); n = len(g) // w
    a = np.sqrt(np.mean((mix0[:n * w] ** 2).mean(1).reshape(n, w), 1)) + 1e-12
    b = np.sqrt(np.mean((mix[:n * w] ** 2).mean(1).reshape(n, w), 1)) + 1e-12
    loss = 20 * np.log10(b / a)
    return dict(windows=int(n), over_3db=int((loss < -3.0).sum()), over_1db=int((loss < -1.0).sum()), worst_db=round(float(loss.min()), 2),
                gain_min_db=round(float(20 * np.log10(g.min())), 2))


def key_report(ev, stems, voice, bed, hits_all):
    """v2: each key event's loudest 30 ms (0.3-4 kHz) against the voice's RMS over the event (0.3-4 kHz, if it speaks)
    and against the bed without it."""
    out = {}
    vb = fband(voice, 300.0, 4000.0).mean(1)
    for nm, (t, d, stem) in sorted(ev.items(), key=lambda kv: kv[1][0]):
        x = stems[stem]
        i0, i1 = max(0, I(t)), min(N, I(t + max(d, 0.04)) + int(0.03 * SR))
        if i1 - i0 < int(0.03 * SR): continue
        xb = fband(x[i0:i1], 300.0, 4000.0).mean(1)
        w = int(0.03 * SR); n = len(xb) // w
        pk = max(rms(xb[j * w:(j + 1) * w]) for j in range(max(n, 1)))
        vr = rms(vb[i0:i1])
        rest = fband((bed + hits_all)[i0:i1] - x[i0:i1], 300.0, 4000.0).mean(1)       # (every stem is part of bed + hits)
        out[nm] = dict(t=round(t - F0, 3), peak30ms_dbfs=round(20 * np.log10(pk), 1),
                       under_voice_db=(round(20 * np.log10(vr / pk), 1) if vr > 1e-4 else None),
                       over_rest_db=round(20 * np.log10(pk / rms(rest)), 1))
    return out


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
