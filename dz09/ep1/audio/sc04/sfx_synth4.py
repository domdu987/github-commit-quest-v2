"""sfx_synth4.py -- the scene-04 effects that scenes 02/03's synthesisers do not have, made by code (numpy + ffmpeg filters).
No network, no recordings, no generated audio.  Every function returns float64 (n,) or (n, 2) at 48 kHz, peak about 1;
levels are set in mix_sc04.py.  Deterministic (a fixed seed per call).  Uses ../sc02/sfx_synth.py (imported, unchanged).

    shutter_roll(dur, seed)      the gear locker's roller shutter going up: slats clattering faster, spring whirr, end clunk
    flare_strike(seed)           a road flare struck: cap scrape, the ignition pop, the first roar of the flame
    flare_hiss(dur, seed)        a burning flare: sizzling hiss with crackles, flickering
    stair_step(seed, heavy)      a boot on a steel grating tread: thump, ringing bars, a rattle
    drips(dur, density, seed)    water dripping from the deck into puddles (plinks)
    velcro(dur, seed)            a pouch flap pulled open
    knob_clicks(n, rate, seed)   a radio's detented knob
    whoosh(dur, seed)            an object thrown past (the flare leaving the window)
    clatter(seed)                the flare landing and skittering on asphalt
    squeak(dur, seed)            a gloved thumb dragged over wet glass
    hinge(dur, seed)             a crew door opening: latch, a short hinge groan
"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "sc02"))
import sfx_synth as X

SR = X.SR
ff, st, norm, noise, burst, modes, env_ad = X.ff, X.st, X.norm, X.noise, X.burst, X.modes, X.env_ad


def _t(n):
    return np.arange(n) / SR


def _click(dur, lo, hi, d, seed, curve=5.0):
    return burst(dur, lo, hi, a=0.0002, d=d, seed=seed, curve=curve)


def shutter_roll(dur=0.55, seed=10):
    """slats: a train of metal clicks (each a short ring), rate rising 18 -> 40 /s as it speeds up, a spring whirr under,
    the top clunk at the end."""
    n = int((dur + 0.35) * SR); y = np.zeros(n); rng = np.random.RandomState(seed)
    t = 0.0; k = 0
    while t < dur:
        r = 18 + 22 * (t / dur)
        c = modes(0.06, [1450 + rng.uniform(-200, 200), 2900 + rng.uniform(-300, 300), 4100], [0.012, 0.009, 0.006], [0.6, 0.35, 0.2], seed=seed + k)
        c += 0.5 * _click(0.06, 1500, 7000, 0.004, seed + 100 + k)
        i = int(t * SR); y[i:i + len(c)] += c[: n - i] * rng.uniform(0.55, 1.0); t += 1.0 / r * rng.uniform(0.8, 1.2); k += 1
    tt = _t(n)
    wh = ff(noise(n, seed + 7), "bandpass=f=700:width_type=q:w=0.8") * np.clip(tt / 0.1, 0, 1) * (tt < dur) * 0.25
    y += wh
    i = int(dur * SR); cl = modes(0.35, [140, 260, 610, 1220], [0.08, 0.06, 0.04, 0.03], [1.0, 0.6, 0.4, 0.25], seed=seed + 9)
    cl += 0.6 * burst(0.35, 80, 1500, a=0.0006, d=0.04, seed=seed + 11)
    y[i:i + len(cl)] += cl[: n - i]
    return norm(ff(y, "highpass=f=60"))


def flare_hiss(dur, seed=20, flick=True):
    n = int(dur * SR); t = _t(n); rng = np.random.RandomState(seed)
    h = ff(noise(n, seed), "highpass=f=1800,lowpass=f=9000") * 0.6 + ff(noise(n, seed + 1), "bandpass=f=900:width_type=q:w=0.7") * 0.4
    if flick:
        lfo = 1 + 0.25 * np.sin(2 * np.pi * 7.3 * t + 1) + 0.15 * np.sin(2 * np.pi * 13.1 * t)
        h *= lfo
    for k in range(int(dur * 22)):                          # crackles
        i = rng.randint(0, max(1, n - 2000)); c = _click(0.02, 2000, 9000, 0.0015, seed + 10 + k)
        h[i:i + len(c)] += c * rng.uniform(0.3, 1.0)
    h *= np.minimum(1, t / 0.05) * np.minimum(1, (dur - t) / 0.08)
    return norm(h)


def flare_strike(seed=30):
    """the cap scraped over the striker (0.18 s), the pop of ignition, the flame's first roar decaying into the hiss."""
    n = int(1.4 * SR); t = _t(n); y = np.zeros(n)
    sc = ff(noise(int(0.18 * SR), seed), "bandpass=f=3200:width_type=q:w=0.6") * np.linspace(0.3, 1, int(0.18 * SR))
    y[: len(sc)] += 0.7 * sc
    i = int(0.18 * SR)
    pop = burst(0.25, 100, 5000, a=0.0005, d=0.05, seed=seed + 1)
    y[i:i + len(pop)] += pop
    roar = ff(noise(n - i, seed + 2), "lowpass=f=1800,highpass=f=120") * np.exp(-_t(n - i) / 0.35) * 0.9
    y[i:] += roar
    y[i:] += 0.6 * flare_hiss((n - i) / SR, seed + 3) * np.clip(_t(n - i) / 0.2, 0, 1)
    return norm(y)


def stair_step(seed=0, heavy=1.0):
    """a boot on a steel grating: low thump, ringing bars (several modes 300-2200 Hz), a short rattle; wet."""
    n = int(0.45 * SR); t = _t(n); rng = np.random.RandomState(seed)
    th = np.sin(2 * np.pi * (70 + 30 * np.exp(-t / 0.02)) * t) * np.exp(-t / 0.05) * heavy
    ring = modes(0.45, [310 * rng.uniform(0.9, 1.1), 620 * rng.uniform(0.9, 1.1), 1130 * rng.uniform(0.9, 1.1), 1720, 2240],
                 [0.12, 0.10, 0.08, 0.06, 0.05], [0.5, 0.45, 0.35, 0.25, 0.2], seed=seed, jitter=0.03)
    rat = np.zeros(n)
    for k in range(4):
        i = int((0.012 + 0.017 * k + rng.uniform(0, 0.006)) * SR); c = _click(0.03, 1500, 6000, 0.002, seed + 20 + k)
        rat[i:i + len(c)] += c[: n - i] * (0.6 - 0.12 * k)
    sp = ff(noise(n, seed + 40), "bandpass=f=2500:width_type=q:w=0.9") * np.exp(-t / 0.03) * 0.25
    return norm(ff(0.8 * th + 0.6 * ring + 0.5 * rat + sp, "highpass=f=45"))


def drips(dur, density=3.0, seed=50):
    """plinks into puddles: short upward chirps (700-1600 Hz) with a little splash noise; `density` per second."""
    n = int(dur * SR); y = np.zeros((n, 2)); rng = np.random.RandomState(seed); t = 0.0; k = 0
    while True:
        t += rng.exponential(1.0 / density)
        if t >= dur - 0.2: break
        m = int(0.12 * SR); tt = _t(m); f0 = rng.uniform(700, 1600)
        d = np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.8 * tt / 0.12)) / SR) * np.exp(-tt / 0.025)
        d += 0.3 * ff(noise(m, seed + k), "bandpass=f=3000:width_type=q:w=1") * np.exp(-tt / 0.01)
        i = int(t * SR); y[i:i + m] += st(d * rng.uniform(0.3, 1.0), rng.uniform(-0.8, 0.8))[: n - i]; k += 1
    return y / max(np.abs(y).max(), 1e-9)


def velcro(dur=0.35, seed=60):
    n = int(dur * SR); t = _t(n); rng = np.random.RandomState(seed)
    g = (rng.rand(n // 120 + 1) > 0.35).astype(float).repeat(120)[:n]
    y = ff(noise(n, seed), "bandpass=f=2200:width_type=q:w=0.5") * g
    y *= np.minimum(1, t / 0.01) * (0.6 + 0.4 * np.sin(np.pi * t / dur))
    return norm(y)


def knob_clicks(count=6, rate=14.0, seed=70):
    n = int((count / rate + 0.1) * SR); y = np.zeros(n)
    for k in range(count):
        i = int(k / rate * SR); c = _click(0.02, 2500, 8000, 0.0012, seed + k) + 0.3 * modes(0.02, [3400], [0.004], [1.0], seed=seed + k)
        y[i:i + len(c)] += c[: n - i] * (0.7 + 0.3 * (k % 2))
    return norm(y)


def whoosh(dur=0.6, seed=80):
    n = int(dur * SR); t = _t(n)
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 2
    lo = ff(noise(n, seed), "bandpass=f=600:width_type=q:w=0.7"); hi = ff(noise(n, seed + 1), "bandpass=f=2400:width_type=q:w=0.9")
    y = (lo * (1 - t / dur) + hi * (t / dur)) * env
    return norm(y)


def clatter(seed=90):
    """the flare hits the asphalt: a hollow plastic knock, two bounces, a skid."""
    n = int(0.9 * SR); y = np.zeros(n)
    for k, (dt, g) in enumerate(((0.0, 1.0), (0.16, 0.55), (0.27, 0.35))):
        i = int(dt * SR); c = modes(0.2, [420, 980, 1700], [0.03, 0.02, 0.012], [1.0, 0.5, 0.3], seed=seed + k) + 0.5 * burst(0.2, 300, 5000, a=0.0003, d=0.01, seed=seed + 10 + k)
        y[i:i + len(c)] += g * c[: n - i]
    i = int(0.30 * SR); m = n - i; tt = _t(m)
    y[i:] += 0.35 * ff(noise(m, seed + 20), "bandpass=f=1800:width_type=q:w=0.6") * np.exp(-tt / 0.18)
    return norm(y)


def squeak(dur=0.35, seed=100):
    n = int(dur * SR); t = _t(n)
    f = 900 + 500 * np.sin(np.pi * t / dur)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.5 + 0.5 * np.sin(2 * np.pi * 37 * t)) * np.sin(np.pi * t / dur)
    y += 0.4 * ff(noise(n, seed), "bandpass=f=2000:width_type=q:w=1") * np.sin(np.pi * t / dur)
    return norm(y)


def hinge(dur=0.6, seed=110):
    """the latch's clack, then a short metal groan (a rubbing friction tone 180-260 Hz with a rough edge)."""
    n = int(dur * SR); t = _t(n); y = np.zeros(n)
    c = _click(0.05, 1200, 7000, 0.004, seed); y[: len(c)] += c
    c2 = modes(0.15, [520, 1240], [0.03, 0.02], [0.7, 0.4], seed=seed + 1); y[: len(c2)] += c2
    i = int(0.05 * SR); m = n - i; tt = _t(m)
    f = 180 + 80 * tt / (dur - 0.05)
    g = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    g *= (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 23 * tt))) * np.sin(np.pi * np.clip(tt / (dur - 0.05), 0, 1))
    y[i:] += 0.5 * ff(g, "bandpass=f=400:width_type=q:w=0.6")
    return norm(y)
