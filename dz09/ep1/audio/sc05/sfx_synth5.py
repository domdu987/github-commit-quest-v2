"""sfx_synth5.py -- the sounds scene 05 needs that no earlier synthesiser makes (pure numpy, deterministic per seed):
the phone's vibration motor in a glove, the small-speaker phone voice and its signal break-up, the digital drop-out
crackle, the call-ended tone, a strap snatched taut, a glove creaking on a phone.  48 kHz mono float arrays."""
import numpy as np

SR = 48000


def _t(n):
    return np.arange(n) / SR


def _rng(seed):
    return np.random.RandomState(seed)


def _band(x, lo, hi):
    """lo..hi Hz of a mono signal by an FFT mask with soft skirts (lo = 0: low-pass)."""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1.0 / SR)
    up = np.ones_like(f) if lo <= 0 else np.clip((f - 0.75 * lo) / (0.5 * lo), 0, 1)
    m = np.minimum(up, np.clip((1.25 * hi - f) / (0.5 * hi), 0, 1))
    return np.fft.irfft(X * m, n=len(x))


def buzz(dur=0.38, seed=1, f=168.0):
    """a phone's vibration motor against a glove: a rough ~168 Hz buzz (odd harmonics), a fast attack, a short tail,
    the case rattling a little on the glove."""
    r = _rng(seed); n = int(dur * SR); t = _t(n)
    ph = 2 * np.pi * f * t + 0.6 * np.sin(2 * np.pi * 23.0 * t)
    x = np.sin(ph) + 0.33 * np.sin(3 * ph) + 0.16 * np.sin(5 * ph)
    x = np.tanh(1.8 * x)
    rat = _band(r.randn(n), 900, 3200) * (0.5 + 0.5 * np.sign(np.sin(ph)))      # the rattle rides the motor
    x = 0.8 * _band(x, 60, 1400) + 0.12 * rat
    e = np.minimum(1.0, t / 0.012) * np.minimum(1.0, (dur - t) / 0.03)
    return (x * np.clip(e, 0, 1) * 0.6).astype(np.float64)


def tone(dur, f, seed=0):
    """a call tone through the phone's speaker (band 400-3000 Hz, 5 ms ramps)."""
    n = int(dur * SR); t = _t(n)
    x = np.sin(2 * np.pi * f * t) + 0.08 * np.sin(2 * np.pi * 2 * f * t)
    e = np.minimum(1.0, np.minimum(t, dur - t) / 0.005)
    return _band(x * e, 380, 3000) * 0.5


def beeps(count=2, f=425.0, on=0.11, off=0.12):
    out = np.zeros(int((count * (on + off)) * SR) + 10)
    for k in range(count):
        y = tone(on, f); i = int(k * (on + off) * SR); out[i:i + len(y)] += y
    return out


def dropout(dur=0.22, seed=3):
    """the digital break of a lost call: short bursts of crushed noise and two clicks."""
    r = _rng(seed); n = int(dur * SR); x = np.zeros(n)
    t = 0
    while t < n:
        L = int(r.uniform(0.004, 0.018) * SR); a = r.uniform(0.2, 0.8)
        seg = np.round(r.randn(L) * 3) / 3.0                      # crushed
        x[t:t + L] += a * seg[:max(0, min(L, n - t))]
        t += L + int(r.uniform(0.006, 0.03) * SR)
    for c in (0.0, dur * 0.7):
        i = int(c * SR); x[i:i + 24] += np.linspace(1, 0, min(24, n - i))
    return _band(x, 500, 5000) * 0.5


def phone_voice(v, gain=1.0):
    """the voice as heard from a phone held at someone's ear, faintly: 340-3400 Hz, a soft clip, a small-speaker bump."""
    y = _band(v, 340, 3400)
    y += 0.35 * _band(y, 1500, 2400)
    pk = np.abs(y).max() + 1e-9
    y = np.tanh(2.2 * y / pk) * pk / np.tanh(2.2)
    return y * gain


def breakup(v, t0, t1, seed=5, depth=1.0):
    """signal break-up on v (mono, sample 0 = t 0 s) between t0 and t1 s: holes (8-60 ms), 20 ms stutters, crackle;
    depth 0..1 scales how much of the span is lost."""
    r = _rng(seed); y = v.copy(); i0, i1 = int(t0 * SR), min(len(v), int(t1 * SR))
    i = i0
    while i < i1:
        L = int(r.uniform(0.010, 0.060) * SR)
        roll = r.uniform()
        if roll < 0.42 * depth:                                   # a hole, with soft 2 ms edges
            j = min(i1, i + L); m = j - i
            if m > 0:
                k = min(int(0.002 * SR), m // 2); w = np.ones(m)
                if k > 0: w[:k] = np.linspace(0, 1, k); w[-k:] = np.linspace(1, 0, k)
                y[i:j] *= (1.0 - 0.95 * w)
        elif roll < 0.62 * depth:                                 # a stutter: the last 20 ms again
            c = int(0.02 * SR)
            if i - c > 0 and i + c < len(y): y[i:i + c] = y[i - c:i]
        elif roll < 0.78 * depth:                                 # crackle
            j = min(i1, i + int(0.006 * SR)); y[i:j] += 0.25 * np.abs(v[i0:i1]).max() * np.round(r.randn(j - i) * 2) / 2
        i += L + int(r.uniform(0.02, 0.09) * SR * (1.4 - depth))
    return y


def strap(seed=7):
    """nylon webbing snatched taut: a short zip of friction and a low thump of the pack."""
    r = _rng(seed); n = int(0.22 * SR); t = _t(n)
    z = _band(r.randn(n), 1200, 6000) * np.exp(-t / 0.035) * np.minimum(1, t / 0.003)
    th = np.sin(2 * np.pi * 95 * t * (1 - 0.2 * t)) * np.exp(-t / 0.05)
    return (0.6 * z + 0.5 * th) * 0.7


def creak(dur=0.45, seed=9):
    """a gloved hand closing on a phone: a slow stick-slip creak (rubbed leather / nylon)."""
    r = _rng(seed); n = int(dur * SR); t = _t(n)
    rate = 38 + 22 * np.sin(np.pi * t / dur)
    ph = 2 * np.pi * np.cumsum(rate) / SR
    pulses = np.maximum(0, np.sin(ph)) ** 8
    x = _band(r.randn(n), 700, 3500) * pulses
    e = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 0.7
    return x * e * 0.5
