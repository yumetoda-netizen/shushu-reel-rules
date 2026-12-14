# 開店ミッション 第1話 イメージ動画
# usage: python3 mission_01_render.py OUT.mp4 FRAMES_DIR FONT_SERIF FONT_SANS
import subprocess, sys, math, os, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
DUR = 23.0
OUT, FR, SERIF, SANS = sys.argv[1:5]
SHU = (217, 69, 43)
BG = (14, 13, 13)
fc = {}
def F(p, s):
    if (p, s) not in fc: fc[(p, s)] = ImageFont.truetype(p, s)
    return fc[(p, s)]

def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3

def footage(prefix, t, t0, dim):
    n = int((t - t0) * FPS) + 1
    path = f"{FR}/{prefix}_{n:04d}.jpg"
    if not os.path.exists(path):
        files = sorted(f for f in os.listdir(FR) if f.startswith(prefix)); path = f"{FR}/{files[-1]}"
    im = Image.open(path).convert("RGB")
    if dim: im = Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), dim)
    return im

# ---------- text helpers ----------
def mincho(d, img, lines, y0, t, t0, size=92, color=(255, 255, 255)):
    f = F(SERIF, size)
    for i, s in enumerate(lines):
        p = ease((t - t0 - i * 0.25) / 0.3)
        if p <= 0: continue
        tw = d.textlength(s, font=f)
        y = y0 + i * int(size * 1.22) + (1 - p) * 36
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
        ld.text(((W - tw) / 2, y), s, font=f, fill=color + (255,), stroke_width=5, stroke_fill=(0, 0, 0, 255))
        a = np.array(layer); a[..., 3] = (a[..., 3] * p).astype(np.uint8)
        img.alpha_composite(Image.fromarray(a))

def band(img, lines, cy, t, t0, size=60, fill=(0, 0, 0, 140), mode="grow", txtcol=(255, 255, 255)):
    d = ImageDraw.Draw(img)
    f = F(SANS, size); lh = int(size * 1.4)
    tw = max(d.textlength(s, font=f) for s in lines)
    bh = lh * len(lines) - (lh - size) + 56
    bw = tw + 56
    if mode == "grow":
        p = ease((t - t0) / 0.3)
        if p <= 0: return
        cw = bw * p
        d.rectangle([(W - cw) / 2, cy - bh / 2, (W + cw) / 2, cy + bh / 2], fill=fill)
        if t - t0 < 0.3: return
        nchars = None
    elif mode == "type":
        if t < t0: return
        d.rectangle([(W - bw) / 2, cy - bh / 2, (W + bw) / 2, cy + bh / 2], fill=fill)
        nchars = int((t - t0) * 20)
    else:  # cut
        if t < t0: return
        d.rectangle([(W - bw) / 2, cy - bh / 2, (W + bw) / 2, cy + bh / 2], fill=fill)
        nchars = None
    y = cy - bh / 2 + 28 - size * 0.12
    used = 0
    for s in lines:
        if nchars is not None:
            s = s[:max(0, nchars - used)]; used += len(s)
        d.text(((W - tw) / 2, y), s, font=f, fill=txtcol)
        y += lh

def stamp(img, s, cy, t, t0, size=120):
    if t < t0: return
    p = min(1, (t - t0) / 0.22); sc = 1.3 - 0.3 * ease(p)
    f = F(SANS, size)
    tmp = Image.new("RGBA", (W, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(tmp)
    tw = d.textlength(s, font=f); bw, bh = tw + 80, size + 60
    d.rectangle([(W - bw) / 2, 200 - bh / 2, (W + bw) / 2, 200 + bh / 2], fill=SHU + (255,))
    d.text(((W - tw) / 2, 200 - size * 0.62), s, font=f, fill=(255, 255, 255))
    tmp = tmp.resize((int(W * sc), int(400 * sc)), Image.LANCZOS)
    img.alpha_composite(tmp, (int((W - W * sc) / 2), int(cy - 200 * sc)))

# ---------- HUD (progress bar) ----------
def cleared_at(t):
    c = 0
    for tc in (7.7, 8.7, 9.7):
        if t >= tc: c += 1
    return c

def hud(img, t):
    d = ImageDraw.Draw(img)
    c = cleared_at(t)
    f = F(SANS, 36); f2 = F(SANS, 44)
    d.text((70, 292), "開店まで", font=f, fill=(255, 255, 255))
    x0, x1, y0, y1 = 240, 830, 304, 330
    d.rectangle([x0, y0, x1, y1], outline=(255, 255, 255), width=3)
    # smooth fill
    prev = cleared_at(t - 0.25)
    frac = (prev + (c - prev) * ease((t - max([tc for tc in (7.7, 8.7, 9.7) if tc <= t] or [0])) / 0.25)) / 20 if c else 0
    if frac > 0: d.rectangle([x0 + 5, y0 + 5, x0 + 5 + (x1 - x0 - 10) * frac, y1 - 5], fill=SHU)
    s = f"{c}/20"
    d.text((1010 - d.textlength(s, font=f2), 284), s, font=f2, fill=SHU if c else (255, 255, 255))

# ---------- mission grid (hook bg) ----------
def grid(img, filled, alpha):
    d = ImageDraw.Draw(img, "RGBA")
    s, g = 72, 18
    x0 = (W - (10 * s + 9 * g)) / 2; y0 = 400
    for i in range(20):
        r, c = divmod(i, 10)
        x, y = x0 + c * (s + g), y0 + r * (s + 18)
        if i < filled:
            d.rectangle([x, y, x + s, y + s], fill=SHU)
            d.line([(x + 16, y + 38), (x + 31, y + 53), (x + 57, y + 20)], fill=(255, 255, 255), width=8)
        else:
            d.rectangle([x, y, x + s, y + s], outline=(255, 255, 255), width=4)

MISSIONS = ["物件を決める", "店の形を決める", "店名を決める"]
REST = ["食品衛生責任者になる", "保健所に事前相談", "消防署に相談", "古民家の水回りを調べる", "厨房をつくる",
        "客席をととのえる", "ランチを決める", "スイーツを決める", "仕入れ先を見つける", "値段を決める",
        "器と家具をそろえる", "飲食店営業許可をとる", "衛生管理の計画を書く", "消防に使い始めを届ける",
        "開業届を出す", "お店を見つけてもらう", "オープン！"]

def check(d, x, y, s, p):
    d.rectangle([x, y, x + s, y + s], fill=SHU)
    pts = [(x + s * .22, y + s * .52), (x + s * .43, y + s * .74), (x + s * .80, y + s * .28)]
    if p > 0:
        L1 = min(1, p * 2); a, b = pts[0], pts[1]
        d.line([a, (a[0] + (b[0] - a[0]) * L1, a[1] + (b[1] - a[1]) * L1)], fill=(255, 255, 255), width=10)
        if p > .5:
            L2 = (p - .5) * 2; c = pts[2]
            d.line([b, (b[0] + (c[0] - b[0]) * L2, b[1] + (c[1] - b[1]) * L2)], fill=(255, 255, 255), width=10)

def frame(t):
    # ----- background -----
    if t < 1.1:
        img = footage("a", t, 0, 0.55).convert("RGBA")
    elif t < 4.1:
        img = Image.new("RGBA", (W, H), BG + (255,))
        grid(img, 3 if t >= 2.4 else 0, 0.2)
    elif t < 7.0:
        img = footage("b", t, 4.1, 0.15).convert("RGBA")
    else:
        img = Image.new("RGBA", (W, H), BG + (255,))
    d = ImageDraw.Draw(img)

    if t < 4.1:  # hook
        band(img, ["古民家カフェを開くまでに"], 640, t, 0.0, size=46, mode="cut")
        mincho(d, img, ["クリアする", "ミッションは"], 730, t, 0.0 if t < 1.1 else -1, size=100)
        if t >= 2.4: stamp(img, "全20個", 1090, t, 2.4, size=130)
    elif t < 7.0:
        band(img, ["和歌山県岩出市で古民家カフェを", "オープンする元看護師です"], 1080, t, 4.2, size=58)
    elif t < 12.5:
        mincho(d, img, ["ステージ1"], 430, t, 7.05, size=84)
        f = F(SANS, 54)
        for i, m in enumerate(MISSIONS):
            y = 600 + i * 130
            p = ease((t - 7.15 - i * 0.12) / 0.3)
            if p <= 0: continue
            x = 110 - (1 - p) * 60
            tc = 7.7 + i
            if t >= tc: check(d, x, y, 80, min(1, (t - tc) / 0.25))
            else: d.rectangle([x, y, x + 80, y + 80], outline=(255, 255, 255), width=5)
            d.text((x + 120, y + 6), f"{i+1:02d}  {m}", font=f, fill=(255, 255, 255))
            if t >= tc + 0.2:
                sp = min(1, (t - tc - 0.2) / 0.22); sc = 1.3 - 0.3 * ease(sp)
                fs = F(SANS, int(34 * sc)); s = "クリア"
                d.rectangle([900 - 70 * sc, y + 40 - 26 * sc, 900 + 70 * sc, y + 40 + 26 * sc], outline=SHU, width=4)
                d.text((900 - d.textlength(s, font=fs) / 2, y + 40 - 22 * sc), s, font=fs, fill=SHU)
        band(img, ["ここまでクリアしたのは3つ"], 1080, t, 10.3)
    elif t < 15.5:
        # faint scrolling list of remaining missions
        f = F(SANS, 40); off = (t - 12.5) * 70
        for i, m in enumerate(REST * 2):
            y = 420 + i * 64 - off
            if 380 < y < 1230:
                d.text((120, y), f"□ {m}", font=f, fill=(48, 46, 45))
        mincho(d, img, ["残りのミッション"], 640, t, 12.55, size=88)
        if t >= 13.0:
            n = min(17, int(17 * ease((t - 13.0) / 0.45)))
            stamp(img, f"{n}個", 850, t, 13.0, size=130)
        band(img, ["オープンは2027年6月ごろ"], 1080, t, 13.6)
    elif t < 19.5:
        blink = (int((t - 15.5) * 3) % 2 == 0) or t > 16.4
        if blink: band(img, ["次のミッション"], 560, t, 15.55, size=46, fill=SHU + (255,), mode="cut")
        d.text((W / 2 - d.textlength("04", font=F(SANS, 40)) / 2, 640), "04", font=F(SANS, 40), fill=(170, 168, 166))
        mincho(d, img, ["食品衛生責任者", "になる"], 720, t, 15.9, size=96)
        band(img, ["看護師の資格では代わりにならない"], 1080, t, 16.9, size=56, mode="type")
    else:
        mincho(d, img, ["一番むずかしいのは", "どっちだと思う？"], 520, t, 19.55, size=84)
        f = F(SERIF, 96)
        for i, s in enumerate(["工事", "メニュー"]):
            p = ease((t - 20.2 - i * 0.2) / 0.22)
            if p <= 0: continue
            cx = 290 + i * 500; sc = 1.3 - 0.3 * p
            bw, bh = 420 * sc, 190 * sc
            d.rectangle([cx - bw / 2, 860 - bh / 2 + 40, cx + bw / 2, 860 + bh / 2 + 40], outline=(255, 255, 255), width=5)
            fs = F(SERIF, int((96 if len(s) < 3 else 80) * sc))
            d.text((cx - d.textlength(s, font=fs) / 2, 900 - 64 * sc), s, font=fs, fill=(255, 255, 255))
        d.text((W / 2 - 20, 900), "or", font=F(SANS, 40), fill=SHU)
        band(img, ["コメントで教えてください"], 1140, t, 20.9, size=56)
    if t >= 4.1: hud(img, t)
    return img.convert("RGB")

# ---------- sfx ----------
SR = 44100
rng = np.random.default_rng(7)
au = np.zeros(int(SR * DUR), np.float32)
def lp(x, k): return np.convolve(x, np.ones(k) / k, mode="same") if k > 1 else x
def add(t, x, g):
    i = int(t * SR); j = min(len(au), i + len(x)); au[i:j] += g * x[:j - i]
def whoosh(d=0.35):
    n = int(d * SR); x = rng.standard_normal(n).astype(np.float32); x = lp(x, 6) - lp(x, 60)
    return x * np.sin(np.linspace(0, np.pi, n)) ** 2
def pop(f0=700, f1=260, d=0.09):
    n = int(d * SR); tt = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(np.linspace(f0, f1, n)) / SR
    return np.sin(ph) * np.exp(-tt * 40)
def thump():
    n = int(0.3 * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * np.cumsum(np.linspace(140, 55, n)) / SR) * np.exp(-tt * 14)
def tick():
    n = int(0.012 * SR); x = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 600); return x - lp(x, 4)
def chime(f=1320, d=0.5):  # game-like "clear" (two quick notes)
    n = int(d * SR); tt = np.arange(n) / SR
    a = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 9)
    b = np.zeros(n); k = int(0.08 * SR); b[k:] = np.sin(2 * np.pi * f * 1.5 * tt[:n - k]) * np.exp(-tt[:n - k] * 9)
    return (a + b) * 0.5
for tc in (1.1, 4.1, 7.0, 12.5, 15.5, 19.5):
    add(tc - 0.175, whoosh(), 0.10)
add(0.05, pop(), 0.25)
add(2.4, thump(), 0.45)
for i, tc in enumerate((7.7, 8.7, 9.7)): add(tc, chime(1320 + i * 120), 0.10)
add(13.0, thump(), 0.40)
for k in range(0, 16, 2): add(16.9 + k / 20, tick(), 0.05)
add(15.55, pop(900, 500, 0.06), 0.15); add(15.9, pop(), 0.2)
add(20.2, pop(), 0.25); add(20.4, pop(800, 300), 0.25)
au = np.clip(au, -0.95, 0.95)
with wave.open("/tmp/m/sfx.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((au * 32767).astype(np.int16).tobytes())

cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
       "-i", "/tmp/m/sfx.wav", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
       "-shortest", "-movflags", "+faststart", OUT]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for i in range(int(DUR * FPS)):
    p.stdin.write(frame(i / FPS).tobytes())
p.stdin.close(); p.wait()
