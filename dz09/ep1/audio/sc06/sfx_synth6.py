"""sfx_synth6.py -- the scene-06 effects that scenes 02-05 have no recipe for, synthesised by code (numpy + ffmpeg
filters, scene 02's sfx_synth helpers).  No network, no generated audio, nothing read from a file except where a function
says so (walla() takes the narration track's own samples).  Each returns float64 (n, 2) at 48 kHz, peak about 1.
"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "sc02"))
import sfx_synth as X

SR = X.SR


def _rng(seed):
    return np.random.default_rng(seed)


def clink(seed=0, f=2600.0):
    """one small steel link against another: a bright short ring."""
    r = _rng(seed)
    fs = [f * k * (1 + 0.04 * (r.random() - 0.5)) for k in (1.0, 1.47, 2.09, 2.83)]
    y = X.modes(0.25, fs, [0.045, 0.03, 0.022, 0.015], [1.0, 0.7, 0.45, 0.3], seed, 0.1)
    y += 0.25 * X.burst(0.25, 2500, 9000, a=0.0002, d=0.004, seed=seed + 1)
    return X.norm(y)


def chain_rattle(dur, seed=0, rate=22.0, decay=None):
    """a hanging chain and padlock shaken: clinks at a random rate (falling off with `decay` s if given) and the
    padlock's duller knock every few clinks."""
    r = _rng(seed); n = int(dur * SR); y = np.zeros(n)
    t = 0.0; i = 0
    while t < dur:
        g = np.exp(-t / decay) if decay else 1.0
        if g < 0.03: break
        c = clink(seed * 100 + i, f=r.uniform(1900, 3400)) * r.uniform(0.35, 1.0) * g
        if i % 5 == 4:
            c = c * 0.6 + 0.8 * g * X.modes(0.25, [620, 940, 1430], [0.05, 0.035, 0.025], [1, 0.6, 0.4], seed + i)
        a = int(t * SR); b = min(n, a + len(c)); y[a:b] += c[:b - a]
        t += r.exponential(1.0 / rate); i += 1
    return X.st(X.norm(y), 0.0, 0.3, seed)


def gate_shake(dur=1.2, shakes=4, seed=0):
    """the steel gate leaf shaken against its stops: a low metal boom per shake under the chain's rattle."""
    n = int(dur * SR); y = np.zeros(n)
    for k in range(shakes):
        tk = (k + 0.15) * dur / (shakes + 0.3)
        b = X.modes(0.8, [92, 141, 233, 377, 611], [0.35, 0.25, 0.16, 0.10, 0.06], [1, 0.8, 0.5, 0.35, 0.2], seed + k, 0.08)
        b += 0.4 * X.burst(0.8, 300, 3000, a=0.0005, d=0.02, seed=seed + 10 + k)
        a = int(tk * SR); e = min(n, a + len(b)); y[a:e] += b[:e - a] * (0.75 + 0.25 * (k % 2))
    out = X.st(X.norm(y), 0.0, 0.25, seed) * 0.9
    out += 0.55 * chain_rattle(dur, seed + 50, rate=26.0)
    return out / np.abs(out).max()


def plip(seed=0):
    """one thick drop on dusty concrete: a dull wet tap and a few grains of spatter."""
    n = int(0.25 * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * (520 + 300 * np.exp(-t / 0.004)) * t) * np.exp(-t / 0.012)
    y += 0.6 * X.burst(0.25, 900, 5000, a=0.0003, d=0.008, seed=seed)
    y += 0.15 * X.burst(0.25, 3000, 9000, a=0.002, d=0.03, seed=seed + 1)
    return X.st(X.norm(y))


def thump(seed=0, f=70.0):
    """a body knocked against a concrete column: a short low thud with a cloth slap."""
    n = int(0.4 * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * (f + 50 * np.exp(-t / 0.01)) * t) * np.exp(-t / 0.05)
    y += 0.35 * X.burst(0.4, 200, 2500, a=0.001, d=0.03, seed=seed)
    return X.st(X.norm(y))


def metal_set_down(seed=0):
    """the cutter's steel set down on concrete and leaned on a column: a knock, a short scrape, a settle."""
    a = X.modes(0.7, [210, 335, 780, 1210, 2240], [0.18, 0.12, 0.08, 0.05, 0.03], [1, 0.7, 0.5, 0.35, 0.2], seed, 0.1)
    a = np.concatenate([a, np.zeros(int(0.5 * SR))])
    s = X.scrape(0.22, seed + 1) * 0.35
    i = int(0.25 * SR); a[i:i + len(s)] += s
    k = X.modes(0.3, [260, 540, 1500], [0.06, 0.04, 0.02], [1, 0.6, 0.3], seed + 2) * 0.5
    i = int(0.62 * SR); a[i:i + len(k)] += k
    return X.st(X.norm(a))


def bar_lift(seed=0, dur=0.7):
    """the crowbar's steel coming off the shoulder strap and up: a dry slide on fabric and a faint ring."""
    n = int(dur * SR); t = np.arange(n) / SR
    y = X.ff(X.noise(n, seed), "bandpass=f=1400:width_type=q:w=0.9") * np.sin(np.pi * t / dur) ** 1.2
    y += 0.25 * X.modes(dur, [1730, 2650, 3980], [0.25, 0.18, 0.12], [1, 0.6, 0.4], seed + 1) * np.minimum(1, t / 0.2)
    return X.st(X.norm(y))


def room_tone(dur, seed=0):
    """an empty concrete space at night: low rumble and air, no events."""
    n = int(dur * SR)
    y = X.ff(X.noise(n, seed), "lowpass=f=220,lowpass=f=220") + 0.25 * X.ff(X.noise(n, seed + 1), "bandpass=f=1800:width_type=q:w=0.5")
    return X.st(X.norm(y), 0.0, 0.6, seed) * 0.7


def walla(v, sr, spans, dur, seed=0):
    """a muffled argument heard through the narration: the narration track's own voiced spans (the three's lines),
    low-passed, slightly re-pitched, layered three times with offsets, a short room smear.  v = mono float, spans =
    [(i0, i1)] samples of v; returns (n, 2) of length dur."""
    r = _rng(seed); n = int(dur * sr); out = np.zeros(n)
    segs = [v[a:b] for a, b in spans if b > a]
    if not segs: return np.zeros((n, 2))
    for layer in range(3):
        pos = int(r.uniform(0.0, 0.25) * sr)
        while pos < n:
            s = segs[r.integers(len(segs))]
            rate = r.uniform(0.92, 1.08)
            idx = np.arange(0, len(s) - 1, rate)
            s2 = np.interp(idx, np.arange(len(s)), s) * r.uniform(0.6, 1.0)
            e = min(n, pos + len(s2)); out[pos:e] += s2[:e - pos]
            pos = e + int(r.uniform(0.05, 0.3) * sr)
    out = X.ff(out, "lowpass=f=850,lowpass=f=850,highpass=f=160,aecho=0.7:0.5:35|60:0.4|0.25")
    return X.st(X.norm(out), 0.0, 0.5, seed)
