"""Hook variants for reel 03: new 0-~3s, then v12 from the 名乗り scene onward."""
import subprocess, sys, numpy as np, wave, os, math
VAR = sys.argv[1]  # A / B / C
sys.argv = [sys.argv[0], "/dev/null"]
import render as R
from PIL import Image, ImageDraw, ImageFont

SR = 44100; SPEED = 1.15
TAKE = "/home/claude/vo/take.mp3"
SEG = {"S2": (3.62, 6.85), "S3": (7.37, 12.09), "S4": (12.52, 14.24), "S5": (14.64, 17.40),
       "S6": (17.74, 19.99), "S7": (20.47, 22.84), "S8": (23.30, 25.44), "S9": (25.75, 28.17), "S10": (28.53, 32.71),
       "H": (1.77, 3.03)}  # 「築200年なんです！」
BEATS = [(4.1, 6.8, "S2", 0), (6.8, 9.8, "S3", 0), (9.8, 12.0, "S4", 1.6),
         (12.0, 14.5, "S5", 0), (14.5, 17.5, "S6", 2.4), (17.5, 20.0, "S7", 1.7),
         (20.0, 21.5, "S8", 0), (21.5, 23.0, "S9", 0), (23.0, 26.0, "S10", 0)]
H1 = 1.6                     # hook card
H2 = H1 + (SEG["H"][1] - SEG["H"][0]) / SPEED + 0.12 + 0.2   # 築200年 beat
HD = H2
new = []; t = HD
for os_, oe, v, mn in BEATS:
    L = max(mn, (SEG[v][1] - SEG[v][0]) / SPEED + 0.32)
    new.append((os_, oe, t, t + L, v)); t += L
TOTAL = t
print(VAR, "total", round(TOTAL, 2), "hook", round(HD, 2))

def to_old(tn):
    for os_, oe, ns, ne, v in new:
        if tn < ne: return os_ + (tn - ns) / (ne - ns) * (oe - os_)
    return 25.999
def to_new(to):
    for os_, oe, ns, ne, v in new:
        if to < oe: return ns + (to - os_) / (oe - os_) * (ne - ns)
    return TOTAL

SERIF, SANS, SHU, W = R.SERIF, R.SANS, R.SHU, 1080
def foot(d, frac):
    dd = "/home/claude/foot/" + d; n = len(os.listdir(dd))
    return Image.open(f"{dd}/{min(n, int(frac * n) + 1):04d}.jpg").convert("RGB")

def hook_frame(tn):
    if tn < H1:
        lt = tn
        if VAR == "A":
            img = Image.new("RGB", (1080, 1920), SHU); d = ImageDraw.Draw(img, "RGBA")
            R.title_block(d, ["この2文字、", "読めますか？"], 540, size=112, back=False)
            p = R.ease((lt - 0.25) / 0.25)
            if p > 0:
                sc = 1.25 - 0.25 * p; sz = int(300 * sc); f = ImageFont.truetype(SERIF, sz)
                w = d.textlength("朱々", font=f)
                d.text(((W - w) / 2, 860 - (sz - 300) / 2), "朱々", font=f, fill=(255, 255, 255, int(255 * p)), stroke_width=5, stroke_fill=(0, 0, 0, int(255 * p)))
            return img
        if VAR == "B":
            img = foot("sc1", lt / H1); d = ImageDraw.Draw(img, "RGBA")
            R.title_block(d, ["築200年の古民家", "カフェになります"], 760, tn, [None, 0.35])
            return img
        if VAR == "C":
            img = foot("sc2", lt / H1); d = ImageDraw.Draw(img, "RGBA")
            R.band(d, "看護師をやめて", 640, size=50)
            R.title_block(d, ["200年前の家で", "カフェを始めます"], 760, tn, [None, 0.35])
            return img
    lt = tn - H1
    img = foot("sc3" if VAR != "C" else "sc1", lt / (H2 - H1)); d = ImageDraw.Draw(img, "RGBA")
    R.band(d, "和歌山県岩出市で", 640, size=44)
    if VAR == "A":
        R.title_block(d, ["答えは", "この家にあります"], 760, tn, [H1, H1 + 0.2])
    else:
        R.title_block(d, ["築200年の古民家"], 760)
    n = int(min(1.0, lt / 0.45) * 200)
    R.band(d, f"築{n}年", 1060, size=110, color=SHU, op=1.0, pad=24)
    return img

# ---- voice ----
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", TAKE, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
vo = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
voice = np.zeros(int(SR * (TOTAL + 0.5)), np.float32)
def place(k, start):
    a, b = SEG[k]; seg = vo[int(a * SR): int(b * SR)].copy()
    f = int(0.05 * SR); seg[-f:] *= np.linspace(1, 0, f); seg[:220] *= np.linspace(0, 1, 220)
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"atempo={SPEED}", "-f", "f32le", "-"],
                       input=seg.tobytes(), capture_output=True).stdout
    s2 = np.frombuffer(p, np.float32); st = int(start * SR)
    voice[st: st + len(s2)] += s2[: len(voice) - st]
place("H", H1 + 0.12)
for os_, oe, ns, ne, v in new: place(v, ns + 0.12)

# ---- SFX ----
src = open("/home/claude/build/sfx.py").read()
src = src.replace("def add(t, x, g):\n    i = int(t * SR)", "def add(t, x, g, raw=False):\n    if not raw:\n        if t < 4.0: return\n        t = MAP(t)\n    i = int(t * SR)")
src = src.replace("DUR = 26.0", "DUR = TOT").split("pk = np.abs(out).max()")[0]
g = {"MAP": to_new, "TOT": TOTAL + 0.5}
exec(src, g)
add = g["add"]
add(0.0, g["pop"](), 0.35, raw=True)
if VAR == "A": add(0.25, g["pop"](620, 240), 0.35, raw=True); add(0.28, g["ping"](), 0.07, raw=True)
else: add(0.35, g["pop"](900, 500, 0.05), 0.15, raw=True)
add(H1 - 0.175, g["whoosh"](), 0.10, raw=True)
for i in range(10): add(H1 + i * 0.045, g["tick"](), 0.18, raw=True)
add(H1 + 0.46, g["pop"](), 0.30, raw=True)
add(HD - 0.175, g["whoosh"](), 0.10, raw=True)
sfx = g["out"]; sfx = sfx / (np.abs(sfx).max() + 1e-9) * 10 ** (-15 / 20)
voice = voice / (np.abs(voice).max() + 1e-9) * 10 ** (-3 / 20)
mix = np.clip(voice + sfx[: len(voice)], -0.98, 0.98)
with wave.open(f"/home/claude/build/mix_{VAR}.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())

# ---- video ----
OUT = f"/home/claude/build/hook{VAR}_silent.mp4"
pp = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-",
                       "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-an", OUT], stdin=subprocess.PIPE)
for i in range(int(TOTAL * 30)):
    tn = i / 30
    if tn < HD: img = hook_frame(tn)
    else:
        to = to_old(tn); img = R.draw_text(R.bg_at(to).convert("RGB"), to)
    pp.stdin.write(img.convert("RGB").tobytes())
pp.stdin.close(); pp.wait()
