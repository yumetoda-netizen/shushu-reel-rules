"""Fit the visual template (render.py, 26s) to the narration take, mix voice + SFX."""
import subprocess, sys, numpy as np, wave
sys.argv = [sys.argv[0], "/dev/null"]
import render as R

SR = 44100
SPEED = 1.15
HOOK_SPEED = 1.2
TAKE = "/home/claude/vo/take.mp3"
# sentence spans in the raw take (from silencedetect), None = no voice for that beat
SEG = {"S1": (0.00, 3.03), "S2": (3.62, 6.85), "S3": (7.37, 12.09), "S4": (12.52, 14.24), "S5": (14.64, 17.40),
       "S6": (17.74, 19.99), "S7": (20.47, 22.84), "S8": (23.30, 25.44), "S9": (25.75, 28.17), "S10": (28.53, 32.71)}
# old template beats: (old_start, old_end, voice, min_len)
BEATS = [(0.0, 4.1, "S1", 3.4), (4.1, 6.8, "S2", 0), (6.8, 9.8, "S3", 0), (9.8, 12.0, "S4", 1.6),
         (12.0, 14.5, "S5", 0), (14.5, 17.5, "S6", 2.4), (17.5, 20.0, "S7", 1.7),
         (20.0, 21.5, "S8", 0), (21.5, 23.0, "S9", 0), (23.0, 26.0, "S10", 0)]

def vlen(k, sp):
    a, b = SEG[k]; return (b - a) / sp

new = []; t = 0.0
for os_, oe, v, mn in BEATS:
    sp = HOOK_SPEED if v == "S1" else SPEED
    L = max(mn, (vlen(v, sp) + 0.12 + 0.2) if v else mn)
    new.append((os_, oe, t, t + L, v, sp)); t += L
TOTAL = t
print("total", round(TOTAL, 2)); [print(b[4], round(b[2], 2), round(b[3], 2)) for b in new]

def to_old(tn):
    for os_, oe, ns, ne, v, sp in new:
        if tn < ne: return os_ + (tn - ns) / (ne - ns) * (oe - os_)
    return 25.999
def to_new(to):
    for os_, oe, ns, ne, v, sp in new:
        if to < oe: return ns + (to - os_) / (oe - os_) * (ne - ns)
    return TOTAL

# ---- voice track ----
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", TAKE, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
vo = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
voice = np.zeros(int(SR * (TOTAL + 0.5)), np.float32)
for os_, oe, ns, ne, v, sp in new:
    if not v: continue
    a, b = SEG[v]
    seg = vo[int(a * SR): int(b * SR)].copy()
    f = int(0.05 * SR); seg[-f:] *= np.linspace(1, 0, f); seg[:int(0.005 * SR)] *= np.linspace(0, 1, int(0.005 * SR))
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"atempo={sp}", "-f", "f32le", "-"],
                       input=seg.tobytes(), capture_output=True).stdout
    s2 = np.frombuffer(p, np.float32)
    st = int((ns + (0.03 if v == "S1" else 0.12)) * SR)
    voice[st: st + len(s2)] += s2[: len(voice) - st]

# ---- SFX with remapped times ----
import importlib.util
src = open("/home/claude/build/sfx.py").read()
src = src.replace("def add(t, x, g):\n    i = int(t * SR)", "def add(t, x, g):\n    t = MAP(t)\n    i = int(t * SR)")
src = src.replace("DUR = 26.0", "DUR = TOT")
src = src.split("pk = np.abs(out).max()")[0]
g = {"MAP": to_new, "TOT": TOTAL + 0.5}
exec(src, g)
sfx = g["out"]; sfx = sfx / (np.abs(sfx).max() + 1e-9) * 10 ** (-15 / 20)  # SE under the voice

voice = voice / (np.abs(voice).max() + 1e-9) * 10 ** (-3 / 20)
mix = voice + sfx[: len(voice)]
mix = np.clip(mix, -0.98, 0.98)
with wave.open("/home/claude/build/mix.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())

# ---- video ----
OUT = "/home/claude/build/v12_silent.mp4"
pp = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-",
                       "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-an", OUT], stdin=subprocess.PIPE)
for i in range(int(TOTAL * 30)):
    to = to_old(i / 30)
    pp.stdin.write(R.draw_text(R.bg_at(to).convert("RGB"), to).convert("RGB").tobytes())
pp.stdin.close(); pp.wait()
