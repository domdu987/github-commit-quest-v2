"""sfx_synth3.py -- the scene-03 effects that scene 02's synthesiser does not have, made by code (numpy + ffmpeg filters).
No network, no recordings, no generated audio.  Every function returns float64 (n, 2) or (n,) at 48 kHz, peak about 1;
levels are set in mix_sc03.py.  Deterministic (a fixed seed per call).  Uses ../sc02/sfx_synth.py (imported, unchanged).

    siren(dur, inside=0..1)          the rescue truck's own electronic siren, close: spin-up wail then yelp (horn speaker model)
    door_slam(seed)                  a pickup crew door slammed shut: panel thump, latch, glass rattle
    starter(dur)                     starter motor cranking (compression pulses) until the diesel catches
    diesel(rpm_curve, dur, inside)   a 4-cylinder diesel: firing knock train + rumble, following an rpm curve (array per sample)
    tyres_wet(speed_curve, seed)     tyres on a wet road: hiss and road roar that follow a 0..1 speed curve, with splashes
    wipers(dur, t_offset, inside)    the wiper motor and the blades, locked to cab.wipers() (0.9 s there and back)
    brake_stop(dur, seed)            brake squeal and the tyres' last squish
    switch_click(seed, hard)         a rocker switch: soft press, sharp snap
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


def siren(dur, inside=0.0, seed=0, spin=0.55, yelp_hz=3.1, lo=640.0, hi=1520.0):
    """electronic siren: the amplifier ramps up a wail (lo -> hi over `spin` s), then a yelp (saw-like up-sweeps
    lo..hi at yelp_hz).  Square-ish wave through a horn speaker (band 380-5k, two horn resonances, light clipping),
    a street slap-back.  inside=1: heard from the cab under the light bar (body low-pass, the roof's thump)."""
    n = int(dur * SR); t = _t(n)
    ph_y = (t - spin) * yelp_hz
    up = np.clip(t / spin, 0, 1)
    saw = ph_y - np.floor(ph_y)
    sweep = np.where(t < spin, lo * 0.75 + (hi - lo * 0.75) * up ** 1.4, lo + (hi - lo) * (1 - (1 - saw) ** 1.6))
    f = sweep * (1 + 0.004 * np.sin(2 * np.pi * 5.3 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.tanh(3.2 * np.sin(ph)) + 0.18 * np.tanh(2.0 * np.sin(2 * ph + 0.3))
    y *= np.minimum(1, t / 0.03) * np.minimum(1, (dur - t) / 0.05)
    af = "highpass=f=380:poles=2,lowpass=f=5200,equalizer=f=1150:t=q:w=1.4:g=5,equalizer=f=2500:t=q:w=2.0:g=3"
    y = ff(y, af)
    y = np.tanh(1.6 * norm(y)) / np.tanh(1.6)
    wet = ff(y, "aecho=0.8:0.55:70|160|290:0.30|0.20|0.12")
    y = 0.8 * y + 0.4 * wet
    if inside > 0:
        y_in = ff(y, "lowpass=f=2600,lowpass=f=3400,equalizer=f=230:t=q:w=1.2:g=4")
        y = (1 - inside) * y + inside * y_in
    return st(norm(y), 0.0, 0.5, seed)


def door_slam(seed=40):
    """crew door slammed: a low panel thump with a falling pitch, the latch's double click 6 ms on, glass and trim rattle."""
    n = int(0.9 * SR); t = _t(n)
    f = 62 + 40 * np.exp(-t / 0.025)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 - np.exp(-t / 0.002)) * np.exp(-t / 0.11)
    y += 0.55 * modes(0.9, [118, 171, 236, 318], [0.09, 0.07, 0.05, 0.04], [0.6, 0.45, 0.3, 0.2], seed=seed, jitter=0.05)
    y += 0.45 * burst(0.9, 60, 900, a=0.0006, d=0.05, seed=seed + 1)
    for k, (dt, g) in enumerate(((0.006, 0.55), (0.019, 0.35))):
        i = int(dt * SR); c = burst(0.05, 1800, 7500, a=0.0002, d=0.003, seed=seed + 2 + k, curve=5)
        y[i:i + len(c)] += g * c[: n - i]
    r = modes(0.9, [890, 1340, 2170, 3050], [0.12, 0.09, 0.07, 0.05], [0.10, 0.08, 0.06, 0.04], seed=seed + 5, jitter=0.1)
    tr = ff(noise(n, seed + 6), "bandpass=f=2600:width_type=q:w=1.2") * np.exp(-t / 0.07) * 0.08
    y += np.where(t > 0.012, r + tr, 0.0)
    return norm(ff(y, "highpass=f=35"))


def starter(dur=0.75, seed=50):
    """starter motor: a geared whine (~190 Hz and harmonics) cut into 6.5 Hz compression strokes, a solenoid clack at 0."""
    n = int(dur * SR); t = _t(n)
    rate = 6.0 + 1.5 * np.clip(t / dur, 0, 1)
    phc = np.cumsum(rate) / SR
    comp = 0.55 + 0.45 * np.cos(2 * np.pi * phc) ** 2
    f = 175 + 30 * comp
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = (np.sin(ph) + 0.6 * np.sin(2 * ph) + 0.4 * np.sin(3 * ph + 1) + 0.25 * np.sign(np.sin(ph))) * comp
    y += 0.5 * ff(noise(n, seed), "bandpass=f=900:width_type=q:w=1") * comp
    y *= np.minimum(1, t / 0.02) * np.minimum(1, (dur - t) / 0.04)
    y = ff(y, "lowpass=f=3500,highpass=f=70")
    c = burst(0.08, 1200, 6000, a=0.0003, d=0.006, seed=seed + 1)
    y[: len(c)] += 1.2 * c
    return norm(y)


def diesel(rpm, inside=0.6, seed=60):
    """a 4-cylinder 4-stroke diesel following rpm (array, one value per sample): firing rate = rpm / 30 Hz.  Each firing
    is a short broadband knock (the diesel clatter) on a low exhaust pulse; the rumble is the pulse train low-passed.
    inside: the cab hears less clatter, more boom."""
    rpm = np.asarray(rpm, np.float64); n = len(rpm); t = _t(n)
    fr = rpm / 30.0
    ph = np.cumsum(fr) / SR
    k = np.floor(ph).astype(np.int64)
    fire = np.flatnonzero(np.diff(k, prepend=k[0]) > 0)
    r = X.rng(seed)
    pulse = np.zeros(n); knock = np.zeros(n)
    kl = int(0.010 * SR); kenv = np.exp(-np.arange(kl) / (0.0018 * SR))
    pl = int(0.030 * SR); penv = np.sin(np.pi * np.arange(pl) / pl) ** 2
    cyl = np.array([1.0, 0.86, 0.95, 0.80])
    for j, i in enumerate(fire):
        a = cyl[j % 4] * (0.9 + 0.2 * r.random())
        e = min(n, i + pl); pulse[i:e] += a * penv[: e - i]
        e = min(n, i + kl); knock[i:e] += a * kenv[: e - i] * r.standard_normal(e - i)
    knock = ff(knock, "highpass=f=900,lowpass=f=6500")
    boom = ff(pulse - pulse.mean(), "lowpass=f=240,lowpass=f=240")
    hum = 0.25 * np.sin(2 * np.pi * np.cumsum(fr * 2.0) / SR) * ff(noise(n, seed + 3), "lowpass=f=3") * 8
    load = np.clip((rpm - 750) / 1500.0, 0, 1)
    y = (1.0 + 0.6 * load) * norm(boom) + (0.55 - 0.3 * inside) * (0.7 + 0.6 * load) * norm(knock) + 0.15 * hum
    y += (0.10 + 0.25 * load) * ff(noise(n, seed + 4), "bandpass=f=420:width_type=q:w=0.8")
    if inside > 0:
        y = ff(y, "lowpass=f=%d" % int(4500 - 2500 * inside))
    return norm(y)


def tyres_wet(speed, seed=70):
    """tyres on a wet road: a hiss (spray) and the road roar, both following speed (array 0..1 per sample), plus a few
    splashes through standing water."""
    speed = np.clip(np.asarray(speed, np.float64), 0, 1); n = len(speed); t = _t(n)
    hiss = ff(noise(n, seed), "highpass=f=900,lowpass=f=7000") * speed ** 1.3
    roar = ff(noise(n, seed + 1), "lowpass=f=160,lowpass=f=200") * speed * 3.0
    y = 0.7 * norm(hiss) + 0.6 * norm(roar)
    r = X.rng(seed + 2); tt = 0.15
    while tt < n / SR - 0.3:
        i = int(tt * SR)
        if speed[i] > 0.15:
            s = burst(0.35, 500, 6000, a=0.01, d=0.12, seed=int(r.integers(1e6))) * speed[i]
            e = min(n, i + len(s)); y[i:e] += 0.6 * s[: e - i]
        tt += r.uniform(0.35, 0.9)
    return norm(y)


def wipers(dur, t_offset, inside=1.0, seed=80, period=0.9):
    """wipers locked to cab.wipers(tc + t_offset): ph = 0.5 - 0.5 cos(2 pi t / 0.9).  Per stroke a rubber swish that peaks
    where the blades move fastest, a squeak on some strokes, a soft knock at each reversal; the motor's whine under it."""
    n = int(dur * SR); t = _t(n) + t_offset
    v = np.abs(np.sin(2 * np.pi * t / period))                 # blade speed 0..1
    sw = ff(noise(n, seed), "bandpass=f=2300:width_type=q:w=0.9") * v ** 1.5
    y = 0.8 * norm(sw)
    r = X.rng(seed + 1)
    first = int(np.ceil(t_offset / (period / 2)))
    k = first
    while True:
        tr = k * period / 2 - t_offset
        if tr > dur: break
        i = int(tr * SR)
        th = modes(0.12, [95, 160, 410], [0.03, 0.02, 0.01], [0.7, 0.4, 0.15], seed=seed + 10 + k)
        e = min(n, i + len(th)); y[i:e] += 0.5 * th[: e - i]
        if r.random() < 0.45:                                    # a squeak mid-stroke
            j = i + int(0.12 * SR); m = int(0.16 * SR); tt = np.arange(m) / SR
            f0 = r.uniform(1500, 2300)
            sq = np.sin(2 * np.pi * (f0 * tt + 40 * np.sin(2 * np.pi * 23 * tt) / (2 * np.pi * 23))) * np.sin(np.pi * tt / tt[-1]) ** 2
            e = min(n, j + m)
            if e > j: y[j:e] += 0.22 * sq[: e - j]
        k += 1
    mot = 0.06 * (np.sin(2 * np.pi * 118 * t) + 0.5 * np.sin(2 * np.pi * 236 * t)) * (0.6 + 0.4 * v)
    y += mot
    y *= np.minimum(1, (t - t_offset) / 0.05)
    if inside < 1:
        y = ff(y, "lowpass=f=%d" % int(7000 - 3000 * (1 - inside)))
    return norm(y)


def brake_stop(dur=1.2, seed=90):
    """brakes: a squeal (about 3.1 kHz, wavering) that swells and dies as the truck stops, tyre squish, a low lurch."""
    n = int(dur * SR); t = _t(n)
    e = np.sin(np.pi * np.clip(t / (0.75 * dur), 0, 1)) ** 1.5
    f = 3100 + 60 * np.sin(2 * np.pi * 7.0 * t) - 250 * t / dur
    sq = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    y = 0.35 * sq * e
    y += 0.6 * ff(noise(n, seed), "bandpass=f=1400:width_type=q:w=0.7") * np.clip(1 - t / (0.8 * dur), 0, 1) ** 2
    lurch = np.sin(2 * np.pi * (55 + 20 * np.exp(-(t - 0.78 * dur).clip(0) / 0.05)) * t) * np.exp(-(t - 0.78 * dur).clip(0) / 0.18) * (t > 0.78 * dur)
    y += 0.5 * lurch
    return norm(ff(y, "highpass=f=40"))


def switch_click(seed=100, hard=1.0):
    """a rocker switch: the rocker's soft press, then the snap 22 ms later (plastic body modes, a tiny low tick)."""
    n = int(0.12 * SR); y = np.zeros(n)
    for dt, g, lo, hi in ((0.0, 0.35, 900, 5000), (0.022, 1.0 * hard, 1800, 9000)):
        i = int(dt * SR)
        c = burst(0.05, lo, hi, a=0.0002, d=0.0035, seed=seed + int(dt * 1000), curve=5)
        c += 0.5 * modes(0.05, [1850, 3150, 4700], [0.012, 0.008, 0.005], [0.6, 0.4, 0.25], seed=seed + 7)
        c += 0.25 * modes(0.05, [210], [0.008], [1.0], seed=seed + 9)
        y[i:i + len(c)] += g * c[: n - i]
    return norm(y)


if __name__ == "__main__":                                       # quick self-test: every sound once, peaks and lengths
    out = dict(siren=siren(2.0, 0.6), door=door_slam(), starter=starter(), diesel=diesel(np.linspace(800, 1800, 2 * SR)),
               tyres=tyres_wet(np.linspace(0, 1, 2 * SR)), wipers=wipers(2.0, 0.2), brakes=brake_stop(), click=switch_click())
    for k, v in out.items():
        print(k, v.shape, round(float(np.abs(v).max()), 3), round(float(np.sqrt((v ** 2).mean())), 3))
