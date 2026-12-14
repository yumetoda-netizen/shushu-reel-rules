import numpy as np, wave, sys
SR = 44100
DUR = 26.0
rng = np.random.default_rng(7)
out = np.zeros(int(SR * DUR), np.float32)

def lp(x, k):  # moving-average lowpass
    if k <= 1: return x
    return np.convolve(x, np.ones(k) / k, mode="same")

def env(n, a, r):
    e = np.ones(n, np.float32)
    na, nr = int(a * SR), int(r * SR)
    if na: e[:na] = np.linspace(0, 1, na)
    if nr: e[-nr:] *= np.linspace(1, 0, nr) ** 2
    return e

def add(t, x, g):
    i = int(t * SR); j = min(len(out), i + len(x))
    out[i:j] += g * x[: j - i]

def whoosh(d=0.35):
    n = int(d * SR); x = rng.standard_normal(n).astype(np.float32)
    x = lp(x, 6) - lp(x, 60)
    return x * np.sin(np.linspace(0, np.pi, n)) ** 2

def pop(f0=700, f1=260, d=0.09):
    n = int(d * SR); tt = np.arange(n) / SR
    f = np.linspace(f0, f1, n); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-tt * 40)

def tick():
    n = int(0.012 * SR); x = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 600)
    return x - lp(x, 4)

def brush(d=0.6):
    n = int(d * SR); x = rng.standard_normal(n).astype(np.float32)
    x = lp(x, 3) - lp(x, 25)
    e = np.sin(np.linspace(0, np.pi, n)) ** 1.5 * (1 + 0.3 * np.sin(np.linspace(0, 18, n)))
    return x * e

def slide(d=1.4):
    n = int(d * SR); x = rng.standard_normal(n).astype(np.float32)
    x = lp(x, 40)
    x /= np.abs(x).max() + 1e-6
    return x * env(n, 0.1, 0.5)

def knock():
    n = int(0.35 * SR); tt = np.arange(n) / SR
    x = (np.sin(2 * np.pi * 190 * tt) + 0.5 * np.sin(2 * np.pi * 420 * tt) + 0.25 * np.sin(2 * np.pi * 860 * tt)) * np.exp(-tt * 22)
    return x

def thump():
    n = int(0.3 * SR); tt = np.arange(n) / SR
    f = np.linspace(140, 55, n)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 14)

def bell(f=880, d=1.8):
    n = int(d * SR); tt = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * m * tt) * np.exp(-tt * k) for m, a, k in [(1, 1, 2.2), (2.76, 0.45, 3.5), (5.4, 0.25, 6), (1.5, 0.3, 3)])
    return x * env(n, 0.003, 0.2)

def ping():
    return bell(1760, 0.7)

# --- timeline ---
for t in (1.1, 2.4, 4.1, 6.8, 9.8, 12.0, 17.5, 20.0, 21.5, 23.0):
    add(t - 0.175, whoosh(), 0.10)  # peak lands on the cut
for i in range(10):
    add(2.4 + i * 0.045, tick(), 0.18)
add(2.86, pop(), 0.35)
add(4.15, slide(), 0.18); add(5.55, knock(), 0.30)
add(4.2, pop(900, 500, 0.05), 0.12); add(4.45, pop(900, 500, 0.05), 0.12)
for k in range(0, 12, 2):  # light typing ticks (every 2 chars)
    add(6.9 + k / 20, tick(), 0.05)
for k in range(0, 12, 2):
    add(7.7 + k / 20, tick(), 0.05)
for t in (9.8, 10.5, 11.2):
    add(t, brush(), 0.22)
add(10.0, thump(), 0.40)
add(12.1, pop(500, 300, 0.06), 0.10); add(12.45, pop(500, 300, 0.06), 0.10)
add(14.5, bell(), 0.12); add(14.5, pop(), 0.30); add(14.65, pop(620, 240), 0.30)
add(17.8, ping(), 0.07)
add(22.05, thump(), 0.40)
add(23.75, pop(900, 500, 0.05), 0.12)

pk = np.abs(out).max()
out = out / pk * 10 ** (-12 / 20)  # SE bus peak -12 dB
pcm = (out * 32767).astype(np.int16)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
