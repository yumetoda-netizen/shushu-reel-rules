# 開店ミッション 第1話 イメージ動画
# usage: python3 mission_01_render.py OUT.mp4 FRAMES_DIR FONT_SERIF FONT_SANS
import subprocess, sys, math, os, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
DUR = 24.5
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

TOGETHER = {"客席をととのえる", "ランチを決める", "スイーツを決める"}
MISSIONS = ["物件を決める", "店の形を決める", "店名を決める"]
REST = ["食品衛生責任者になる", "保健所に事前相談", "消防署に相談", "古民家の水回りを調べる", "厨房をつくる",
        "客席をととのえる", "ランチを決める", "スイーツを決める", "仕入れ先を見つける", "のれんと看板をつくる",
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
        band(img, ["和歌山の古民家で"], 640, t, 0.0, size=50, mode="cut")
        mincho(d, img, ["ランチが食べられる", "日まで"], 730, t, -1, size=96)
        if t >= 2.4: stamp(img, "あと17ミッション", 1080, t, 2.4, size=96)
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
    elif t < 16.5:
        f = F(SANS, 40); ft = F(SANS, 30); off = (t - 12.5) * 60
        for i, m in enumerate(REST * 2):
            y = 420 + i * 64 - off
            if 380 < y < 1230:
                together = m in TOGETHER
                col = (150, 60, 45) if together else (48, 46, 45)
                d.text((120, y), f"□ {m}", font=f, fill=col)
                if together:
                    x = 120 + d.textlength(f"□ {m}", font=f) + 20
                    d.rectangle([x, y + 6, x + 130, y + 50], outline=(150, 60, 45), width=3)
                    d.text((x + 20, y + 10), "みんなで", font=ft, fill=(150, 60, 45))
        if t < 14.9:
            mincho(d, img, ["残りのミッション"], 640, t, 12.55, size=88)
            if t >= 13.0:
                n = min(17, int(17 * ease((t - 13.0) / 0.45)))
                stamp(img, f"{n}個", 850, t, 13.0, size=130)
            band(img, ["オープンは2027年6月ごろ"], 1080, t, 13.6)
        else:
            d.rectangle([0, 360, W, 1250], fill=BG)
            fm = F(SANS, 54); fg = F(SANS, 36)
            for k, (no, m) in enumerate([("09", "客席をととのえる"), ("10", "ランチを決める"), ("11", "スイーツを決める")]):
                p = ease((t - 14.95 - k * 0.15) / 0.3)
                if p <= 0: continue
                y = 560 + k * 130; x = 110 - (1 - p) * 60
                d.rectangle([x, y, x + 80, y + 80], outline=(255, 255, 255), width=5)
                d.text((x + 120, y + 6), f"{no}  {m}", font=fm, fill=(255, 255, 255))
                d.rectangle([800, y + 12, 1000, y + 68], fill=SHU)
                d.text((900 - d.textlength("みんなで", font=fg) / 2, y + 16), "みんなで", font=fg, fill=(255, 255, 255))
            band(img, ["この3つは、みんなと決めます"], 1080, t, 15.2)
    elif t < 20.5:
        blink = (int((t - 16.5) * 3) % 2 == 0) or t > 17.4
        if blink: band(img, ["次のミッション"], 560, t, 16.55, size=46, fill=SHU + (255,), mode="cut")
        d.text((W / 2 - d.textlength("04", font=F(SANS, 40)) / 2, 640), "04", font=F(SANS, 40), fill=(170, 168, 166))
        mincho(d, img, ["食品衛生責任者", "になる"], 720, t, 16.9, size=96)
        band(img, ["看護師の資格では代わりにならない"], 1080, t, 17.9, size=56, mode="type")
    else:
        mincho(d, img, ["オープンしたら", "一緒に行きたい人に"], 640, t, 20.55, size=86)
        if t >= 21.3: stamp(img, "送ってね", 1020, t, 21.3, size=100)
    if t >= 4.1: hud(img, t)
    return img.convert("RGB")

# ---------- sfx (recorded CC0: reel-system/sfx_cc0) ----------
import json
SR = 44100
SFXD = "/mnt/project-files/reel-system/sfx_cc0"
IDX = json.load(open(f"{SFXD}/index.json"))
au = np.zeros(int(SR * DUR), np.float32)
_c = {}
def load(name):
    if name not in _c:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{SFXD}/{name}.flac", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
        _c[name] = np.frombuffer(raw, np.float32)
    return _c[name]
def add(t, name, db):
    x = load(name) * (10 ** (db / 20)); t = t - IDX[name]["sync"]
    i = max(0, int(t * SR)); j = min(len(au), i + len(x)); au[i:j] += x[:j - i]
for tc in (1.1, 4.1, 7.0, 12.5, 16.5, 20.5):
    add(tc, "whoosh-fast-soft", -6)
add(0.05, "foley-paper-slide", -4)
add(2.4, "impact-medium-firm", -2)
for tc in (7.7, 8.7, 9.7): add(tc, "tone-ding-mid", -12)
add(13.0, "impact-medium-firm", -4)
add(14.95, "foley-card-touch", -4); add(15.1, "foley-card-touch", -6); add(15.25, "foley-card-touch", -6)
add(16.55, "props-page-turn", -4)
add(17.9, "writing-pen-write", -6)
add(21.3, "impact-light-firm", 0)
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
