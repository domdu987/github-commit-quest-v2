"""Sound of the 10 s toon-3D test, cut only from the approved hook's audio (audio/hook.wav).

  bed   rain + far sirens: the hook's two cleanest voice gaps (32.60-33.38 s and 10.72-11.08 s), level-matched, laid as
        overlapping grains with equal-power crossfades at random offsets (a crossfaded loop that never repeats exactly)
  line  hook 24.94-27.34 s ("พ่อมีเคสด่วนลูก รออีกแป๊บเดียว"), 25 ms fades, placed at clip 4.80 s (shot B)
  mix   bed 9 dB under the line and 6.5 dB lower while the line plays (the line's cut carries the hook's own bed),
        one static gain to -14 LUFS, a slow (30 ms) look-ahead limiter to -1.2 dBFS sample peak

Writes audio/mix18.wav and audio/mix18.json (measured numbers).  No network, no other source files."""
import os, json, subprocess, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "audio")
SR = 48000
DUR = 10.0
LINE = (24.94, 27.34)
T_LINE = 4.80
GAPS = [(32.60, 33.38), (10.72, 11.08)]
BED_UNDER = 9.0         # dB under the line's RMS between the lines (rain carries 76 % of this clip)
BED_DUCK = 6.5          # extra dB down while the line plays (rule: voice at least 12 dB over the bed)
TARGET = -14.0


def load(p):
    w = wave.open(p)
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).reshape(-1, w.getnchannels())
    assert w.getframerate() == SR
    return x.astype(np.float64) / 32768.0


def rms(x):
    return float(np.sqrt((x ** 2).mean()) + 1e-12)


def db(v):
    return 20 * np.log10(v + 1e-12)


def loud(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    tail = r[r.rfind("Summary:"):]
    I = float(tail.split("I:")[1].split("LUFS")[0])
    LRA = float(tail.split("LRA:")[1].split("LU")[0])
    TP = float(tail.split("Peak:")[1].split("dBFS")[0])
    return I, LRA, TP


def save(path, x):
    w = wave.open(path, "wb")
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(x, -1, 1) * 32767.0).astype(np.int16).tobytes())
    w.close()


def main():
    hook = load(os.path.join(A, "hook.wav"))
    N = int(SR * DUR)
    rng = np.random.default_rng(1809)

    # ---- bed: grains from the rain-only gaps
    src = [hook[int(a * SR):int(b * SR)].copy() for a, b in GAPS]
    ref = rms(src[0])
    src = [s * (ref / rms(s)) for s in src]
    G = int(0.30 * SR); H = G // 2
    win = np.sin(np.pi * (np.arange(G) + 0.5) / G)[:, None]       # sqrt-Hann: constant power at 50 % overlap
    bed = np.zeros((N + G, 2))
    i = -H; last = -1
    while i < N:
        k = 0 if rng.random() < 0.72 else 1
        s = src[k]
        o = int(rng.integers(0, len(s) - G))
        if k == 0 and abs(o - last) < H:
            o = (o + len(s) // 2) % (len(s) - G)
        last = o if k == 0 else last
        g = s[o:o + G] * win
        a = max(i, 0)
        bed[a:i + G] += g[a - i:]
        i += H
    bed = bed[:N]

    # ---- the line
    a, b = int(LINE[0] * SR), int(LINE[1] * SR)
    line = hook[a:b].copy()
    k = int(0.025 * SR)
    line[:k] *= np.linspace(0, 1, k)[:, None]; line[-k:] *= np.linspace(1, 0, k)[:, None]
    env = np.convolve(np.abs(line.mean(1)), np.ones(int(0.05 * SR)) / int(0.05 * SR), "same")
    sp = env > 0.25 * np.percentile(env, 95)
    line_rms = rms(line[sp])
    bed *= (line_rms * 10 ** (-BED_UNDER / 20)) / rms(bed)

    i0 = int(T_LINE * SR)
    t = np.arange(N) / SR
    duck = np.interp(t, [T_LINE - 0.12, T_LINE, T_LINE + (b - a) / SR, T_LINE + (b - a) / SR + 0.12],
                     [0.0, 1.0, 1.0, 0.0])
    bed_d = bed * (10 ** (-BED_DUCK * duck / 20))[:, None]
    voice = np.zeros((N, 2)); voice[i0:i0 + len(line)] = line[:N - i0]
    mix = bed_d + voice
    fi = int(0.06 * SR); fo = int(0.10 * SR)
    mix[:fi] *= np.linspace(0, 1, fi)[:, None]; mix[-fo:] *= np.linspace(1, 0, fo)[:, None]

    # ---- loudness: one static gain, then a 4 ms look-ahead limiter at -1.2 dBFS; repeat once to land on target
    tmp = os.path.join(A, "_m.wav")
    gain = 1.0
    for _ in range(8):
        y = mix * gain
        import cv2
        kk = int(0.030 * SR)                                   # 30 ms look-ahead and hold: the gain moves at syllable
        g = np.minimum(1.0, 10 ** (-1.2 / 20) / np.maximum(np.abs(y).max(1), 1e-9))   # speed, not at the voice's pitch
        g = cv2.erode(g.reshape(1, -1).astype(np.float32), np.ones((1, 2 * kk + 1), np.uint8), borderType=cv2.BORDER_REPLICATE)
        g = cv2.blur(g, (2 * kk + 1, 1), borderType=cv2.BORDER_REPLICATE).reshape(-1).astype(np.float64)
        y = y * g[:, None]
        save(tmp, y)
        I, LRA, TP = loud(tmp)
        if abs(I - TARGET) < 0.1:
            break
        gain *= 10 ** ((TARGET - I) / 20)
    out = os.path.join(A, "mix18.wav")
    os.replace(tmp, out)
    I, LRA, TP = loud(out)

    # ---- measured margins
    yv = voice * gain; yb = bed_d * gain
    per = []
    for s in np.arange(0, DUR, 0.5):
        m = (t >= s) & (t < s + 0.5)
        spm = np.zeros(N, bool); spm[i0:i0 + len(line)] = sp[:N - i0]
        mm = m & spm
        per.append(dict(t=float(s), bed_db=round(db(rms(yb[m])), 1),
                        voice_db=(round(db(rms(yv[mm])), 1) if mm.sum() > SR // 20 else None)))
    spm = np.zeros(N, bool); spm[i0:i0 + len(line)] = sp[:N - i0]
    margin = db(rms(yv[spm])) - db(rms(yb[spm]))
    worst = min(p["voice_db"] - p["bed_db"] for p in per if p["voice_db"] is not None)
    # periodicity of the bed (autocorrelation of its 20 ms envelope; a loop would show a strong peak)
    e = np.array([rms(bed[j:j + 960]) for j in range(0, N - 960, 960)]); e = e - e.mean()
    ac = np.correlate(e, e, "full")[len(e) - 1:]; ac = ac / ac[0]
    info = dict(lufs=I, lra=LRA, true_peak=TP, gain_db=round(db(gain), 2), limiter_min_gain_db=round(db(float(g.min())), 2),
                line=LINE, t_line=T_LINE, gaps=GAPS, voice_over_bed_db=round(margin, 1), worst_half_second_db=round(worst, 1),
                bed_only_db=round(db(rms((bed * gain)[:int(4.5 * SR)])), 1), voice_db=round(db(rms(yv[spm])), 1),
                bed_env_autocorr_max_lag_0p2_to_3s=round(float(ac[10:150].max()), 3),
                bed_env_autocorr_lag_s=round(float((10 + ac[10:150].argmax()) * 0.02), 2), per_half_second=per)
    json.dump(info, open(os.path.join(A, "mix18.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in info.items() if k != "per_half_second"}, ensure_ascii=False))
    for p in per:
        print(p)


if __name__ == "__main__":
    main()
