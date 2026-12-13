# Sound for the reel, synthesized with numpy (no downloads). Cue times match code/index.html.
# Usage: python tools/gen_audio.py <out.wav> [gain_db]
import sys, wave, numpy as np
SR, LOOP = 48000, 14.0
N = int(SR * LOOP)
rng = np.random.default_rng(11)
L = np.zeros(N); R = np.zeros(N)

def tt(d): return np.arange(int(d * SR)) / SR
def env(d, a, r):                              # attack / exponential release
    t = tt(d); e = np.minimum(1, t / max(a, 1e-4)); return e * np.exp(-t / r)
def band(x, lo, hi):                            # FFT band-pass with soft edges
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    m = 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * m, len(x))
def add(x, t0, g=1.0, pan=0.0):
    i = int(t0 * SR); x = x * g
    j = min(N, i + len(x)); x = x[: j - i]
    L[i:j] += x * np.sqrt(0.5 * (1 - pan)); R[i:j] += x * np.sqrt(0.5 * (1 + pan))

def tick():
    t = tt(0.05); return (np.sin(2 * np.pi * 2600 * t) * 0.5 + band(rng.standard_normal(len(t)), 2000, 9000) * 0.25) * np.exp(-t / 0.008)
def pop(f0=520, f1=300):
    t = tt(0.12); f = f1 + (f0 - f1) * np.exp(-t / 0.02)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(0.12, 0.003, 0.035)
def whoosh(d=0.55):
    t = tt(d); n = rng.standard_normal(len(t)); out = np.zeros(len(t)); seg = 2048
    for s in range(0, len(t), seg):            # band rises with the sheet
        p = s / len(t); out[s:s + seg] = band(n[s:s + seg], 200 + 500 * p, 900 + 1800 * p)
    e = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2
    return out * e
def bell(f, d=0.9, r=0.35):
    t = tt(d); return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2.01 * f * t) * np.exp(-t / 0.12)) * env(d, 0.004, r)
def proc_tone(d=1.1):
    t = tt(d); x = 0.6 * np.sin(2 * np.pi * 392 * t) + 0.4 * np.sin(2 * np.pi * 587.3 * t)
    x *= 0.75 + 0.25 * np.sin(2 * np.pi * 3 * t)
    return x * np.minimum(1, t / 0.15) * np.minimum(1, (d - t) / 0.3)
def paper(d=0.28):
    t = tt(d); n = band(rng.standard_normal(len(t)), 700, 5000)
    crackle = (rng.random(len(t)) < 0.004).astype(float); crackle = np.convolve(crackle, np.exp(-tt(0.004) / 0.001), 'same')
    return (n * 0.5 + band(crackle * rng.standard_normal(len(t)), 1500, 7000) * 4) * np.sin(np.pi * t / d) ** 1.5
def zip_tape(d=0.26):
    t = tt(d); n = band(rng.standard_normal(len(t)), 1500, 6500)
    am = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * np.cumsum(50 + 160 * t / d) / SR))
    return n * am * np.sin(np.pi * t / d) ** 0.8
def thump():
    t = tt(0.22); f = 70 + 60 * np.exp(-t / 0.03)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(0.22, 0.004, 0.06) + band(rng.standard_normal(len(t)), 300, 1800) * env(0.22, 0.002, 0.03) * 0.15
def creak(d=0.3):
    t = tt(d); f = 300 + 140 * t / d + 18 * np.sin(2 * np.pi * 23 * t)
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5
    return band(x, 500, 2400) * np.sin(np.pi * t / d) ** 2

# engine: follows the truck inside the pill (same curves as the page)
def eo(p): return 1 - (1 - p) ** 3
T = np.arange(N) / SR
def truckx(t):
    p1 = np.clip((t - 8.35) / 0.6, 0, 1); p2 = np.clip((t - 9.55) / 1.35, 0, 1)
    return np.where(t < 9.55, 1130 - 720 * eo(p1), 410 + 740 * p2 ** 2.2)
spd = np.abs(np.gradient(truckx(T), 1 / SR)); sp = np.clip(spd / 1400, 0, 1)
sm = np.convolve(sp, np.ones(4800) / 4800, 'same')
f = 48 + 30 * sm
ph = 2 * np.pi * np.cumsum(f) / SR
eng = sum(np.sin(k * ph) / k for k in range(1, 9)) + 0.25 * band(rng.standard_normal(N), 60, 400)
eng = band(eng, 35, 560) * (0.2 + 0.8 * sm) * np.clip((T - 8.3) / 0.25, 0, 1) * np.clip((11.0 - T) / 0.3, 0, 1)
L += eng * 0.09; R += eng * 0.09

def key():
    t = tt(0.04); return (np.sin(2 * np.pi * 1700 * t) * 0.4 + band(rng.standard_normal(len(t)), 1500, 7000) * 0.35) * np.exp(-t / 0.006)
def beep(f=1250, d=0.11):
    t = tt(d); return np.sin(2 * np.pi * f * t) * np.minimum(1, t / 0.005) * np.minimum(1, (d - t) / 0.02)

numT = lambda k: 3.1 + k * 0.068 + (k // 4) * 0.05
expT = lambda k: 4.48 + k * 0.1
cvvT = lambda k: 5.3 + k * 0.1
# cue sheet
add(tick(), 1.9, 0.55, 0.15); add(tick(), 6.55, 0.55, 0.15)
add(whoosh(), 2.05, 0.22)
for k in range(16): add(key(), numT(k), 0.16, 0.2 * np.sin(k))
for k in range(4): add(key(), expT(k), 0.16, -0.2)
for k in range(3): add(key(), cvvT(k), 0.16, 0.2)
add(whoosh(0.4), 4.94, 0.13, -0.3); add(whoosh(0.4), 5.73, 0.13, 0.3)
for t0, g in [(2.3, .28), (6.62, .3), (6.88, .28), (12.62, .3), (12.95, .25)]: add(pop(), t0, g)
add(proc_tone(0.75), 6.9, 0.05)
for i, fr in enumerate([659.25, 830.61, 987.77]): add(bell(fr), 7.55 + i * 0.09, 0.2, -0.2 + 0.2 * i)
add(thump(), 8.1, 0.32)
add(beep(), 8.42, 0.05, 0.4); add(beep(), 8.66, 0.05, 0.3)
add(thump(), 8.93, 0.25)
add(zip_tape(0.18), 8.9, 0.14); add(paper(0.3), 9.05, 0.22); add(zip_tape(0.16), 9.38, 0.14)
for i, fr in enumerate([880.0, 1318.5]): add(bell(fr, 1.0, 0.4), 11.08 + i * 0.1, 0.2, 0.25)

x = np.stack([L, R], 1)
fade = int(0.01 * SR); x[:fade] *= np.linspace(0, 1, fade)[:, None]; x[-fade:] *= np.linspace(1, 0, fade)[:, None]
gain = 10 ** (float(sys.argv[2]) / 20) if len(sys.argv) > 2 else 1.0
x *= gain
# soft peak limiter at -2 dBFS (gain envelope with short release)
thr = 10 ** (-2.4 / 20)
pk = np.abs(x).max(1); g = np.minimum(1, thr / np.maximum(pk, 1e-9))
rel = np.exp(-1 / (0.05 * SR)); out = np.empty_like(g); cur = 1.0
# lookahead: min over 3 ms window, then smooth release
from numpy.lib.stride_tricks import sliding_window_view
win = int(0.003 * SR)
pad = np.pad(g, (0, win), constant_values=1); look = sliding_window_view(pad, win + 1).min(1)[:len(g)]
for i in range(len(look)):
    cur = look[i] if look[i] < cur else look[i] + (cur - look[i]) * rel
    out[i] = cur
x *= out[:, None]
pcm = (np.clip(x, -1, 1) * 32767).astype('<i2')
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('peak dBFS', 20 * np.log10(np.abs(x).max()))
