# 開店ミッション 第1話 v3：図解・線画アニメ＋ナレーション
# usage: python3 mission_01_render_v3.py OUT.mp4 FRAMES_DIR FONT_SERIF FONT_SANS NARR_DIR
#   NARR_DIR に n01.wav〜n08.wav（無音を切って速度調整済み）。無ければ推定の長さで無音版を作る
import subprocess, sys, math, os, wave, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
OUT, FR, SERIF, SANS = sys.argv[1:5]
NARR = sys.argv[5] if len(sys.argv) > 5 else ""
SHU = (217, 69, 43); WH = (255, 255, 255); BG = (14, 13, 13); GR = (120, 116, 112)
SR = 44100
fc = {}
def F(p, s):
    if (p, s) not in fc: fc[(p, s)] = ImageFont.truetype(p, s)
    return fc[(p, s)]
def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3

# ---------- narration & timeline ----------
EST = {"n01": 2.6, "n02": 1.4, "n03": 4.1, "n04": 4.1, "n05": 4.2, "n06": 2.3, "n07": 5.2, "n08": 2.4}
narr = {}
for k in EST:
    p = f"{NARR}/{k}.wav"
    if NARR and os.path.exists(p):
        with wave.open(p) as w:
            a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
            if w.getnchannels() == 2: a = a.reshape(-1, 2).mean(1)
        narr[k] = a; EST[k] = len(a) / SR
LEAD = 0.12; PAD = 0.2
# scenes: (name, [lines]) ; scene length = sum(lines) + gaps
SCENES = [("hook", ["n01", "n02"]), ("name", ["n03"]), ("stage1", ["n04"]), ("rest", ["n05"]),
          ("together", ["n06"]), ("next", ["n07"]), ("cta", ["n08"])]
T = {}; t = 0.0; LINE_T = {}
for name, ls in SCENES:
    st = t; tt = t + LEAD
    for k in ls:
        LINE_T[k] = tt; tt += EST[k] + 0.08
    t = tt + PAD
    if name == "cta": t += 1.2
    T[name] = (st, t)
DUR = t
print(json.dumps({k: [round(a, 2), round(b, 2)] for k, (a, b) in T.items()}), file=sys.stderr)

def footage(prefix, t, t0, dim):
    n = int((t - t0) * FPS) + 1
    path = f"{FR}/{prefix}_{n:04d}.jpg"
    if not os.path.exists(path):
        files = sorted(f for f in os.listdir(FR) if f.startswith(prefix)); path = f"{FR}/{files[min(n, len(files)) - 1]}"
    im = Image.open(path).convert("RGB")
    if dim: im = Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), dim)
    return im

# ---------- text ----------
def mincho(img, lines, y0, t, t0, size=92):
    d = ImageDraw.Draw(img); f = F(SERIF, size)
    for i, s in enumerate(lines):
        p = ease((t - t0 - i * 0.25) / 0.3)
        if p <= 0: continue
        tw = d.textlength(s, font=f); y = y0 + i * int(size * 1.22) + (1 - p) * 36
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
        ld.text(((W - tw) / 2, y), s, font=f, fill=WH + (255,), stroke_width=5, stroke_fill=(0, 0, 0, 255))
        a = np.array(layer); a[..., 3] = (a[..., 3] * p).astype(np.uint8)
        img.alpha_composite(Image.fromarray(a))

def band(img, lines, cy, t, t0, size=60, fill=(0, 0, 0, 150), mode="grow"):
    d = ImageDraw.Draw(img); f = F(SANS, size); lh = int(size * 1.4)
    tw = max(d.textlength(s, font=f) for s in lines); bh = lh * len(lines) - (lh - size) + 56; bw = tw + 56
    nchars = None
    if mode == "grow":
        p = ease((t - t0) / 0.3)
        if p <= 0: return
        d.rectangle([(W - bw * p) / 2, cy - bh / 2, (W + bw * p) / 2, cy + bh / 2], fill=fill)
        if t - t0 < 0.3: return
    else:
        if t < t0: return
        d.rectangle([(W - bw) / 2, cy - bh / 2, (W + bw) / 2, cy + bh / 2], fill=fill)
        if mode == "type": nchars = int((t - t0) * 20)
    y = cy - bh / 2 + 28 - size * 0.12; used = 0
    for s in lines:
        if nchars is not None: s = s[:max(0, nchars - used)]; used += len(s)
        d.text(((W - tw) / 2, y), s, font=f, fill=WH); y += lh

def stamp(img, s, cy, t, t0, size=120):
    if t < t0: return
    p = min(1, (t - t0) / 0.22); sc = 1.3 - 0.3 * ease(p); f = F(SANS, size)
    tmp = Image.new("RGBA", (W, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(tmp)
    tw = d.textlength(s, font=f); bw, bh = tw + 80, size + 60
    d.rectangle([(W - bw) / 2, 200 - bh / 2, (W + bw) / 2, 200 + bh / 2], fill=SHU + (255,))
    d.text(((W - tw) / 2, 200 - size * 0.62), s, font=f, fill=WH)
    tmp = tmp.resize((int(W * sc), int(400 * sc)), Image.LANCZOS)
    img.alpha_composite(tmp, (int((W - W * sc) / 2), int(cy - 200 * sc)))

# ---------- line-art illustrations (white lines, shu accents) ----------
def reveal(img, art, p, direction="x"):
    """art: RGBA layer; p 0..1 sweeps it in like a pen drawing"""
    if p <= 0: return
    a = np.array(art)
    if direction == "x":
        cut = int(W * p); a[:, cut:, 3] = 0
    else:
        cut = int(H * p); a[cut:, :, 3] = 0
    img.alpha_composite(Image.fromarray(a))

def art_house(cx, cy, s, col=WH, lw=6):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    x0, x1 = cx - 3.2 * s, cx + 3.2 * s
    # roof (big thatched/tiled roof of a kominka)
    d.polygon([(x0 - 0.5 * s, cy - 0.2 * s), (cx - 1.6 * s, cy - 2.2 * s), (cx + 1.6 * s, cy - 2.2 * s), (x1 + 0.5 * s, cy - 0.2 * s)], outline=col + (255,), width=lw)
    for k in range(1, 6):  # roof tiles lines
        yy = cy - 0.2 * s - k * 0.33 * s
        d.line([(x0 - 0.5 * s + k * 0.27 * s, yy), (x1 + 0.5 * s - k * 0.27 * s, yy)], fill=col + (110,), width=2)
    # walls
    d.rectangle([x0, cy - 0.2 * s, x1, cy + 2.2 * s], outline=col + (255,), width=lw)
    # sliding doors (shoji grid)
    for j in range(4):
        dx = x0 + 0.4 * s + j * 1.4 * s
        d.rectangle([dx, cy + 0.3 * s, dx + 1.2 * s, cy + 2.2 * s], outline=col + (255,), width=4)
        for q in range(1, 4):
            d.line([(dx, cy + 0.3 * s + q * 0.48 * s), (dx + 1.2 * s, cy + 0.3 * s + q * 0.48 * s)], fill=col + (130,), width=2)
        d.line([(dx + 0.6 * s, cy + 0.3 * s), (dx + 0.6 * s, cy + 2.2 * s)], fill=col + (130,), width=2)
    # noren in shu at the 2nd door
    nx = x0 + 1.8 * s
    for q in range(3):
        d.rectangle([nx + q * 0.4 * s + 4, cy + 0.3 * s, nx + (q + 1) * 0.4 * s - 4, cy + 0.95 * s], fill=SHU + (255,))
    d.line([(x0 - 0.8 * s, cy + 2.2 * s), (x1 + 0.8 * s, cy + 2.2 * s)], fill=col + (255,), width=lw)
    return L

def icon(kind, cx, cy, s, col=WH, lw=6):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L); c = col + (255,)
    if kind == "key":
        d.ellipse([cx - s, cy - s, cx, cy], outline=c, width=lw)
        d.line([(cx - 0.15 * s, cy - 0.15 * s), (cx + s, cy + s)], fill=c, width=lw)
        d.line([(cx + 0.55 * s, cy + 0.55 * s), (cx + 0.85 * s, cy + 0.25 * s)], fill=c, width=lw)
        d.line([(cx + 0.8 * s, cy + 0.8 * s), (cx + 1.05 * s, cy + 0.55 * s)], fill=c, width=lw)
    elif kind == "bowl":
        d.chord([cx - s, cy - s, cx + s, cy + s], 0, 180, outline=c, width=lw)
        d.line([(cx - s, cy), (cx + s, cy)], fill=c, width=lw)
        d.line([(cx + 0.1 * s, cy - 0.2 * s), (cx + 1.1 * s, cy - 1.1 * s)], fill=SHU + (255,), width=lw - 1)
        d.line([(cx + 0.35 * s, cy - 0.1 * s), (cx + 1.3 * s, cy - 0.95 * s)], fill=SHU + (255,), width=lw - 1)
        for k in range(3):  # steam
            x = cx - 0.5 * s + k * 0.45 * s
            d.arc([x - 0.15 * s, cy - 1.0 * s, x + 0.15 * s, cy - 0.4 * s], 90, 270, fill=c, width=3)
    elif kind == "noren":
        d.line([(cx - 1.2 * s, cy - s), (cx + 1.2 * s, cy - s)], fill=c, width=lw)
        for q in range(3):
            x = cx - 1.05 * s + q * 0.72 * s
            d.rectangle([x, cy - s, x + 0.62 * s, cy + 0.9 * s], fill=SHU + (255,))
    elif kind == "people":
        for q, dx in enumerate((-1.3, 0, 1.3)):
            x = cx + dx * s; y = cy + (0.15 * s if q != 1 else 0)
            d.ellipse([x - 0.35 * s, y - 1.0 * s, x + 0.35 * s, y - 0.3 * s], outline=c, width=lw)
            d.arc([x - 0.6 * s, y - 0.15 * s, x + 0.6 * s, y + 1.0 * s], 180, 360, fill=SHU + (255,) if q == 1 else c, width=lw)
    elif kind == "badge":
        d.ellipse([cx - s, cy - s, cx + s, cy + s], outline=c, width=lw)
        d.ellipse([cx - 0.72 * s, cy - 0.72 * s, cx + 0.72 * s, cy + 0.72 * s], outline=SHU + (255,), width=4)
        d.polygon([(cx - 0.6 * s, cy + 0.75 * s), (cx - 0.9 * s, cy + 1.8 * s), (cx - 0.4 * s, cy + 1.5 * s), (cx - 0.1 * s, cy + 1.9 * s), (cx, cy + s)], outline=c, width=4)
        d.polygon([(cx + 0.6 * s, cy + 0.75 * s), (cx + 0.9 * s, cy + 1.8 * s), (cx + 0.4 * s, cy + 1.5 * s), (cx + 0.1 * s, cy + 1.9 * s), (cx, cy + s)], outline=c, width=4)
        d.line([(cx - 0.35 * s, cy), (cx - 0.08 * s, cy + 0.3 * s), (cx + 0.4 * s, cy - 0.3 * s)], fill=c, width=lw)
    elif kind == "plane":
        d.polygon([(cx - s, cy), (cx + s, cy - 0.8 * s), (cx + 0.2 * s, cy + 0.9 * s)], outline=c, width=lw)
        d.line([(cx + s, cy - 0.8 * s), (cx - 0.1 * s, cy + 0.15 * s), (cx + 0.2 * s, cy + 0.9 * s)], fill=c, width=4)
    elif kind == "calendar":
        d.rectangle([cx - s, cy - 0.8 * s, cx + s, cy + s], outline=c, width=lw)
        d.rectangle([cx - s, cy - 0.8 * s, cx + s, cy - 0.3 * s], fill=SHU + (255,))
        for q in (-0.5, 0.5): d.line([(cx + q * s, cy - s), (cx + q * s, cy - 0.6 * s)], fill=c, width=lw)
        f = F(SANS, int(0.75 * s)); tx = "6月"; d.text((cx - d.textlength(tx, font=f) / 2, cy - 0.25 * s), tx, font=f, fill=c)
    return L

def draw_icon(img, kind, cx, cy, s, t, t0, dur=0.45):
    p = ease((t - t0) / dur)
    if p <= 0: return
    art = icon(kind, cx, cy, s)
    a = np.array(art); x0 = int(cx - 1.6 * s); cut = int(x0 + (3.4 * s) * p); a[:, max(0, cut):, 3] = 0
    img.alpha_composite(Image.fromarray(a))

# ---------- HUD ----------
CLEAR_T = []
def hud(img, t):
    d = ImageDraw.Draw(img)
    c = sum(1 for tc in CLEAR_T if t >= tc)
    d.text((70, 292), "開店まで", font=F(SANS, 36), fill=WH)
    x0, x1, y0, y1 = 240, 830, 304, 330
    d.rectangle([x0, y0, x1, y1], outline=WH, width=3)
    frac = 0
    for tc in CLEAR_T: frac += ease((t - tc) / 0.25)
    frac /= 20
    if frac > 0: d.rectangle([x0 + 5, y0 + 5, x0 + 5 + (x1 - x0 - 10) * frac, y1 - 5], fill=SHU)
    s = f"{c}/20"; f2 = F(SANS, 44)
    d.text((1010 - d.textlength(s, font=f2), 284), s, font=f2, fill=SHU if c else WH)

def grid(img, filled, y0=400):
    d = ImageDraw.Draw(img); s, g = 72, 18; x0 = (W - (10 * s + 9 * g)) / 2
    for i in range(20):
        r, c = divmod(i, 10); x, y = x0 + c * (s + g), y0 + r * (s + 18)
        if i < filled:
            d.rectangle([x, y, x + s, y + s], fill=SHU)
            d.line([(x + 16, y + 38), (x + 31, y + 53), (x + 57, y + 20)], fill=WH, width=8)
        else:
            d.rectangle([x, y, x + s, y + s], outline=WH, width=4)

def check(d, x, y, s, p):
    d.rectangle([x, y, x + s, y + s], fill=SHU)
    pts = [(x + s * .22, y + s * .52), (x + s * .43, y + s * .74), (x + s * .80, y + s * .28)]
    if p > 0:
        a, b, c = pts; L1 = min(1, p * 2)
        d.line([a, (a[0] + (b[0] - a[0]) * L1, a[1] + (b[1] - a[1]) * L1)], fill=WH, width=10)
        if p > .5:
            L2 = (p - .5) * 2; d.line([b, (b[0] + (c[0] - b[0]) * L2, b[1] + (c[1] - b[1]) * L2)], fill=WH, width=10)

STAGE1 = [("物件を決める", "key"), ("店の形を決める", "bowl"), ("店名を決める", "noren")]
REST = ["食品衛生責任者になる", "保健所に事前相談", "消防署に相談", "古民家の水回りを調べる", "厨房をつくる",
        "客席をととのえる", "ランチを決める", "スイーツを決める", "仕入れ先を見つける", "のれんと看板をつくる",
        "器と家具をそろえる", "飲食店営業許可をとる", "衛生管理の計画を書く", "消防に使い始めを届ける",
        "開業届を出す", "お店を見つけてもらう", "オープン！"]

s1a, s1b = T["stage1"]; d1 = s1b - s1a
CLEAR_T[:] = [s1a + d1 * f for f in (0.22, 0.45, 0.68)]
HOUSE = art_house(540, 440, 58)

def frame(t):
    img = Image.new("RGBA", (W, H), BG + (255,))
    a, b = T["hook"]
    if t < b:
        cut2 = a + 1.1; cut3 = LINE_T["n02"]
        if t < cut2:
            reveal(img, HOUSE, ease((t - a) / 1.0))
        elif t < cut3:
            grid(img, 0)
        else:
            grid(img, 3)
        band(img, ["和歌山の古民家で"], 640, t, a, size=50, mode="cut")
        mincho(img, ["ランチが食べられる", "日まで"], 730, t, a - 1, size=96)
        if t >= cut3: stamp(img, "あと17ミッション", 1080, t, cut3, size=96)
        return img.convert("RGB")
    a, b = T["name"]
    if t < b:
        img = footage("b", t, a, 0.15).convert("RGBA")
        band(img, ["和歌山県岩出市で古民家カフェを", "オープンする元看護師です"], 1080, t, a + 0.1, size=58)
        hud(img, t); return img.convert("RGB")
    d = ImageDraw.Draw(img)
    a, b = T["stage1"]
    if t < b:
        mincho(img, ["ステージ1"], 430, t, a + 0.05, size=84)
        f = F(SANS, 54)
        for i, (m, ic) in enumerate(STAGE1):
            y = 600 + i * 150; p = ease((t - a - 0.15 - i * 0.12) / 0.3)
            if p <= 0: continue
            x = 90 - (1 - p) * 60; tc = CLEAR_T[i]
            if t >= tc: check(d, x, y, 80, min(1, (t - tc) / 0.25))
            else: d.rectangle([x, y, x + 80, y + 80], outline=WH, width=5)
            d.text((x + 110, y + 6), m, font=f, fill=WH)
            if t >= tc: draw_icon(img, ic, 880, y + 40, 46, t, tc, 0.35)
        band(img, ["ここまでクリアしたのは3つ"], 1080, t, CLEAR_T[2] + 0.4)
        hud(img, t); return img.convert("RGB")
    a, b = T["rest"]
    if t < b:
        f = F(SANS, 40); off = (t - a) * 60
        for i, m in enumerate(REST * 2):
            y = 420 + i * 64 - off
            if 380 < y < 1230: d.text((120, y), f"□ {m}", font=f, fill=(48, 46, 45))
        mincho(img, ["残りのミッション"], 600, t, a + 0.05, size=88)
        if t >= a + 0.5:
            n = min(17, int(17 * ease((t - a - 0.5) / 0.45)))
            stamp(img, f"{n}個", 810, t, a + 0.5, size=130)
        mid = LINE_T["n05"] + EST["n05"] * 0.45
        band(img, ["オープンは2027年6月ごろ"], 1080, t, mid)
        hud(img, t); return img.convert("RGB")
    a, b = T["together"]
    if t < b:
        draw_icon(img, "people", 540, 520, 70, t, a + 0.05, 0.5)
        fm = F(SANS, 50); fg = F(SANS, 34)
        for k, (no, m) in enumerate([("09", "客席をととのえる"), ("10", "ランチを決める"), ("11", "スイーツを決める")]):
            p = ease((t - a - 0.3 - k * 0.15) / 0.3)
            if p <= 0: continue
            y = 690 + k * 115; x = 100 - (1 - p) * 60
            d.rectangle([x, y, x + 72, y + 72], outline=WH, width=5)
            d.text((x + 100, y + 6), f"{no}  {m}", font=fm, fill=WH)
            d.rectangle([800, y + 10, 990, y + 62], fill=SHU)
            d.text((895 - d.textlength("みんなで", font=fg) / 2, y + 14), "みんなで", font=fg, fill=WH)
        band(img, ["この3つは、みんなと決めます"], 1100, t, a + 0.6)
        hud(img, t); return img.convert("RGB")
    a, b = T["next"]
    if t < b:
        blink = (int((t - a) * 3) % 2 == 0) or t > a + 0.9
        if blink: band(img, ["次のミッション"], 450, t, a + 0.05, size=46, fill=SHU + (255,), mode="cut")
        draw_icon(img, "badge", 540, 600, 70, t, a + 0.3, 0.5)
        d.text((W / 2 - d.textlength("04", font=F(SANS, 40)) / 2, 760), "04", font=F(SANS, 40), fill=(170, 168, 166))
        mincho(img, ["食品衛生責任者", "になる"], 820, t, a + 0.4, size=92)
        band(img, ["看護師の資格では代わりにならない"], 1130, t, LINE_T["n07"] + EST["n07"] * 0.42, size=54, mode="type")
        hud(img, t); return img.convert("RGB")
    a, b = T["cta"]
    mincho(img, ["オープンしたら", "一緒に行きたい人に"], 600, t, a + 0.05, size=86)
    ts = LINE_T["n08"] + EST["n08"] * 0.55
    if t >= ts:
        stamp(img, "送ってね", 980, t, ts, size=100)
        p = ease((t - ts - 0.2) / 0.9)
        if p > 0:
            x = 300 + 520 * p; y = 1170 - 120 * math.sin(p * math.pi * 0.9)
            pl = icon("plane", x, y, 44); img.alpha_composite(pl)
    hud(img, t)
    return img.convert("RGB")

# ---------- audio: narration + recorded CC0 sfx ----------
SFXD = "/mnt/project-files/reel-system/sfx_cc0"
IDX = json.load(open(f"{SFXD}/index.json"))
au = np.zeros(int(SR * DUR) + SR, np.float32)
_c = {}
def load(name):
    if name not in _c:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{SFXD}/{name}.flac", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
        _c[name] = np.frombuffer(raw, np.float32)
    return _c[name]
def addx(t, x):
    i = max(0, int(t * SR)); j = min(len(au), i + len(x)); au[i:j] += x[:j - i]
def sfx(t, name, db): addx(t - IDX[name]["sync"], load(name) * (10 ** (db / 20)))
for k, x in narr.items(): addx(LINE_T[k], x * (10 ** (-3 / 20)))
SD = -8 if narr else 0  # sfx quieter under voice
for name, (a, b) in T.items():
    if name != "hook": sfx(a, "whoosh-fast-soft", -8 + SD)
sfx(T["hook"][0] + 1.1, "whoosh-fast-soft", -8 + SD)
sfx(T["hook"][0] + 0.05, "writing-pencil-draw", -6 + SD)
sfx(LINE_T["n02"], "impact-medium-firm", -2 + SD)
for tc in CLEAR_T: sfx(tc, "tone-ding-mid", -12 + SD)
sfx(T["rest"][0] + 0.5, "impact-medium-firm", -4 + SD)
sfx(T["together"][0] + 0.3, "foley-card-touch", -4 + SD)
sfx(T["next"][0] + 0.05, "props-page-turn", -4 + SD)
sfx(LINE_T["n08"] + EST["n08"] * 0.55, "impact-light-firm", 0 + SD)
sfx(LINE_T["n08"] + EST["n08"] * 0.55 + 0.2, "whoosh-medium-soft", -8 + SD)
au = au[:int(SR * DUR)]
pk = np.abs(au).max()
if pk > 0.89: au *= 0.89 / pk
with wave.open("/tmp/m/mix_v3.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((au * 32767).astype(np.int16).tobytes())

if __name__ == "__main__" and os.environ.get("SNAP"):
    ts = [float(x) for x in os.environ["SNAP"].split(",")]
    ims = [frame(x).resize((270, 480)) for x in ts]
    sh = Image.new("RGB", (270 * len(ims), 480))
    for i, im in enumerate(ims): sh.paste(im, (i * 270, 0))
    sh.save(OUT); sys.exit()

cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
       "-i", "/tmp/m/mix_v3.wav", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
       "-shortest", "-movflags", "+faststart", OUT]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for i in range(int(DUR * FPS)):
    p.stdin.write(frame(i / FPS).tobytes())
p.stdin.close(); p.wait()
