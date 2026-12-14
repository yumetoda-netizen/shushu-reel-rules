import subprocess, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
DUR = 26.0
SERIF = "/home/claude/fonts/package/700Bold/NotoSerifJP_700Bold.ttf"
SANS = "/home/claude/fonts/package/700Bold/NotoSansJP_700Bold.ttf"
SHU = (217, 69, 43)
OUT = sys.argv[1]
fcache = {}
def font(p, s):
    k = (p, s)
    if k not in fcache: fcache[k] = ImageFont.truetype(p, s)
    return fcache[k]

# ---------- backgrounds ----------
def placeholder(label, tone):
    img = Image.new("RGB", (W, H), tone)
    arr = np.array(img).astype(np.float32)
    g = np.linspace(1.15, 0.75, H)[:, None, None]
    arr = np.clip(arr * g, 0, 255).astype(np.uint8)
    img = Image.fromarray(arr)
    d = ImageDraw.Draw(img, "RGBA")
    # simple beam / pillar silhouettes so it reads as "interior"
    d.rectangle([0, 420, W, 470], fill=(0, 0, 0, 90))
    d.rectangle([180, 0, 230, H], fill=(0, 0, 0, 70))
    d.rectangle([850, 0, 900, H], fill=(0, 0, 0, 70))
    f = font(SANS, 40)
    txt = "仮｜" + label
    tw = d.textlength(txt, font=f)
    d.rounded_rectangle([(W - tw) / 2 - 24, 280, (W + tw) / 2 + 24, 340], 8, outline=(255, 255, 255, 140), width=2)
    d.text(((W - tw) / 2, 286), txt, font=f, fill=(255, 255, 255, 150))
    return img

def tray_bg():
    img = Image.new("RGB", (W, H), (22, 20, 19))
    d = ImageDraw.Draw(img, "RGBA")
    cx, cy, r = 540, 860, 400
    d.ellipse([cx - r + 20, cy - r + 60, cx + r + 20, cy + r + 60], fill=(0, 0, 0, 160))  # shadow
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(18, 14, 13))  # black base
    d.ellipse([cx - r + 14, cy - r + 14, cx + r - 14, cy + r - 14], fill=(169, 50, 32))
    d.ellipse([cx - r + 70, cy - r + 70, cx + r - 70, cy + r - 70], fill=(186, 58, 37))
    rng = np.random.default_rng(3)
    for _ in range(26):  # worn spots where black shows through
        a = rng.uniform(0, 2 * math.pi); rr = rng.uniform(r - 60, r - 18)
        x, y = cx + rr * math.cos(a), cy + rr * math.sin(a)
        s = rng.uniform(8, 26)
        d.ellipse([x - s, y - s * 0.6, x + s, y + s * 0.6], fill=(25, 18, 16, int(rng.uniform(120, 220))))
    img = img.filter(ImageFilter.GaussianBlur(1.2))
    d = ImageDraw.Draw(img, "RGBA")
    f = font(SANS, 40)
    txt = "イメージ｜根来塗（本番は美術館の写真）"
    tw = d.textlength(txt, font=f)
    d.rounded_rectangle([(W - tw) / 2 - 24, 280, (W + tw) / 2 + 24, 340], 8, outline=(255, 255, 255, 140), width=2)
    d.text(((W - tw) / 2, 286), txt, font=f, fill=(255, 255, 255, 150))
    return img


def _label(img, label):
    d = ImageDraw.Draw(img, "RGBA")
    f = font(SANS, 38)
    txt = "イメージ｜" + label
    tw = d.textlength(txt, font=f)
    d.rounded_rectangle([(W - tw) / 2 - 22, 282, (W + tw) / 2 + 22, 338], 8, fill=(0, 0, 0, 90))
    d.text(((W - tw) / 2, 288), txt, font=f, fill=(255, 255, 255, 170))
    return img

def grad(c1, c2):
    a = np.linspace(0, 1, H)[:, None, None]
    arr = np.array(c1, np.float32) * (1 - a) + np.array(c2, np.float32) * a
    return Image.fromarray(np.repeat(arr, W, axis=1).astype(np.uint8))

def ill_gaikan(evening=False, sway=0.0):
    img = grad((246, 214, 170), (250, 238, 220)) if not evening else grad((232, 150, 110), (248, 214, 180))
    d = ImageDraw.Draw(img, "RGBA")
    d.polygon([(0, 900), (220, 760), (430, 860), (650, 720), (900, 840), (1080, 780), (1080, 1000), (0, 1000)], fill=(120, 140, 110))
    d.rectangle([0, 1000, W, H], fill=(196, 180, 150))
    # house
    d.rectangle([90, 1060, 990, 1500], fill=(244, 238, 226))
    d.rectangle([90, 1440, 990, 1520], fill=(110, 104, 98))
    d.polygon([(20, 1080), (160, 880), (920, 880), (1060, 1080)], fill=(62, 62, 66))
    for y in range(900, 1080, 22):
        d.line([(20 + (1080 - y) * 0.7, y), (1060 - (1080 - y) * 0.7, y)], fill=(48, 48, 52), width=3)
    d.rectangle([20, 1070, 1060, 1094], fill=(40, 40, 44))
    for x0 in (150, 590):
        d.rectangle([x0, 1150, x0 + 340, 1440], fill=(120, 78, 44))
        for x in range(x0 + 14, x0 + 340, 22):
            d.line([(x, 1150), (x, 1440)], fill=(84, 52, 28), width=6)
    for x in (90, 540, 980):
        d.rectangle([x, 1094, x + 14, 1440], fill=(90, 60, 36))
    if evening:
        sw = 10 * sway
        d.polygon([(380, 1160), (700, 1160), (700 + sw, 1330), (380 + sw, 1330)], fill=SHU)
        for xx in (486, 594):
            d.line([(xx, 1200), (xx + sw * 0.8, 1330)], fill=(150, 40, 25), width=4)
        f = font(SERIF, 70)
        d.text((540 - d.textlength("朱々", font=f) / 2 + sw * 0.5, 1205), "朱々", font=f, fill=(255, 255, 255))
    else:
        d.rectangle([380, 1160, 700, 1330], fill=(60, 50, 44))
    return img

def ill_hari():
    img = grad((236, 228, 212), (200, 188, 168))
    d = ImageDraw.Draw(img, "RGBA")
    d.polygon([(0, 260), (1080, 620), (1080, 760), (0, 400)], fill=(70, 46, 30))
    d.polygon([(0, 900), (1080, 540), (1080, 650), (0, 1010)], fill=(84, 56, 36))
    d.rectangle([380, 0, 520, H], fill=(96, 64, 40))
    d.rectangle([0, 1300, W, 1380], fill=(76, 50, 32))
    for i in range(12):
        x = 392 + i * 11
        d.line([(x, 0), (x + 6, H)], fill=(80, 52, 32, 120), width=2)
    return img

def ill_shitsunai(bright=False):
    img = grad((238, 232, 218), (214, 200, 170)) if not bright else grad((252, 246, 232), (226, 212, 180))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 0, W, 180], fill=(80, 54, 34))
    d.rectangle([140, 380, 940, 1000], fill=(250, 248, 240))
    for x in range(140, 941, 100):
        d.line([(x, 380), (x, 1000)], fill=(150, 112, 74), width=6)
    for y in range(380, 1001, 78):
        d.line([(140, y), (940, y)], fill=(150, 112, 74), width=6)
    d.rectangle([90, 180, 140, 1060], fill=(110, 74, 46)); d.rectangle([940, 180, 990, 1060], fill=(110, 74, 46))
    d.rectangle([0, 340, W, 380], fill=(96, 64, 40))
    d.polygon([(0, 1060), (W, 1060), (W, H), (0, H)], fill=(196, 190, 128))
    for k in range(-6, 7):
        d.line([(540 + k * 90, 1060), (540 + k * 330, H)], fill=(150, 140, 90), width=4)
    for y in (1180, 1360, 1620):
        d.line([(0, y), (W, y)], fill=(150, 140, 90), width=4)
    # low table in shu-black
    d.rectangle([330, 1200, 750, 1250], fill=(170, 48, 30)); d.rectangle([350, 1250, 380, 1330], fill=(30, 22, 20)); d.rectangle([700, 1250, 730, 1330], fill=(30, 22, 20))
    return img

_IRI = None
def ill_iriguchi(op=0.0):
    global _IRI
    if _IRI is None: _IRI = grad((60, 48, 40), (40, 32, 28))
    img = _IRI.copy()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([120, 200, 1000, 1700], fill=(255, 236, 200))  # light outside
    d.polygon([(560, 1700), (1000, 1700), (1080, 1920), (420, 1920)], fill=(255, 236, 200, int(120 * op)))
    left = 560 - 440 * op
    d.rectangle([120, 200, 560, 1700], fill=(122, 80, 46))
    d.rectangle([left + 440 * 0, 200, left + 440, 1700], fill=(132, 88, 52))
    for x in range(int(left) + 20, int(left) + 440, 30):
        d.line([(x, 200), (x, 1700)], fill=(86, 54, 30), width=8)
    d.rectangle([100, 180, 1020, 210], fill=(70, 46, 30)); d.rectangle([100, 1690, 1020, 1720], fill=(70, 46, 30))
    d.rounded_rectangle([left + 30, 900, left + 52, 1040], 8, fill=(60, 40, 24))
    return img

def ill_hari2():
    img = grad((214, 200, 178), (176, 160, 136))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([300, 0, 780, H], fill=(104, 70, 44))
    rng = np.random.default_rng(5)
    for i in range(40):
        x = 310 + i * 12 + rng.uniform(-4, 4)
        pts = [(x + 6 * math.sin(y / 140 + i), y) for y in range(0, H, 40)]
        d.line(pts, fill=(78, 50, 30, 160), width=2)
    d.rectangle([0, 520, W, 640], fill=(86, 58, 36))
    return img

BG = {
    "gaikan": ill_gaikan(),
    "hari": ill_hari(),
    "shitsunai": ill_shitsunai(),

    "hari2": ill_hari2(),
    "kirei": ill_shitsunai(True),

    "tray": tray_bg(),
}

# scenes: (start, end, kind)
SCENES = [
    (0.0, 1.1, "gaikan"), (1.1, 2.4, "hari"), (2.4, 4.1, "shitsunai"),
    (4.1, 6.8, "iriguchi"), (6.8, 9.8, "tray"), (9.8, 12.0, "paint"),
    (12.0, 14.5, "hari2"), (14.5, 17.5, "shu"), (17.5, 20.0, "kuro"),
    (20.0, 23.0, "kirei"), (23.0, 26.0, "gaikan2"),
]

def bg_at(t):
    for s, e, k in SCENES:
        if s <= t < e: break
    lt = t - s
    FOOT = {"gaikan": "sc1", "hari": "sc2", "shitsunai": "sc3", "iriguchi": "sc4", "tray": "sc5", "hari2": "sc7", "kirei": "sc10", "gaikan2": "sc11"}
    if k in FOOT:
        import os
        dd = "/home/claude/foot/" + FOOT[k]
        s0, e0 = s, e
        if k == "kirei":
            if t >= 21.5: dd += "b"; s0 = 21.5
            else: e0 = 21.5
        n = len(os.listdir(dd))
        idx = min(n, int((t - s0) / (e0 - s0) * n) + 1)
        return Image.open(f"{dd}/{idx:04d}.jpg").convert("RGB")
    if k == "tray":
        z = 1.0 + 0.08 * (lt / (e - s))
        img = BG["tray"]
        cw, ch = int(W / z), int(H / z)
        x0, y0 = (W - cw) // 2, int(860 - ch / 2 * (860 / 960))
        y0 = max(0, min(H - ch, y0))
        return img.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.BILINEAR)
    if k == "paint":
        base = np.zeros((H, W, 3), np.float32) + np.array([12, 10, 10], np.float32)
        shu = np.array(SHU, np.float32)
        xs = np.arange(W, dtype=np.float32)
        for i, (a, b) in enumerate([(0.0, 0.6), (0.7, 1.3), (1.4, 2.0)]):
            if lt < a: break
            p = min(1.0, (lt - a) / (b - a))
            p = 1 - (1 - p) ** 2
            edge = p * (W + 160) - 80
            m = np.clip((edge - xs) / 80.0, 0, 1)[None, :, None]
            # each layer is a slightly tilted brush band covering the frame
            al = 0.5 * m
            base = base * (1 - al) + shu * al
        return Image.fromarray(base.astype(np.uint8))
    if k == "shu":
        return Image.new("RGB", (W, H), SHU)
    if k == "kuro":
        return Image.new("RGB", (W, H), (14, 12, 12))
    labels = {"gaikan": "築200年の外観", "hari": "太い梁", "shitsunai": "座敷", "hari2": "古い柱", "kirei": "明るい座敷",
              "iriguchi": "戸を開ける", "gaikan2": "夕方の外観"}
    if k == "iriguchi":
        p = min(1.0, lt / 1.6); p = 1 - (1 - p) ** 3
        img = ill_iriguchi(p)
    elif k == "gaikan2":
        img = ill_gaikan(True, math.sin(lt * 3.0))
    else:
        img = BG[k]
    # slow camera push
    z = {"gaikan": 0.10, "kirei": 0.06, "gaikan2": 0.04}.get(k, 0.0) * (lt / (e - s)) + 1.0
    cw, ch = int(W / z), int(H / z)
    x0, y0 = (W - cw) // 2, (H - ch) // 2
    img = img.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.BILINEAR)
    if k == "kirei":  # moving light shafts
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        for i in range(3):
            x = -400 + i * 380 + lt * 60
            od.polygon([(x, 0), (x + 140, 0), (x + 640, H), (x + 500, H)], fill=(255, 246, 220, 46))
        img = Image.alpha_composite(img.convert("RGBA"), ov.filter(ImageFilter.GaussianBlur(30))).convert("RGB")
    return _label(img.copy(), labels[k])

# ---------- text elements ----------
def title(d, text, y, size=92, fill=(255, 255, 255), alpha=1.0, back=False):
    f = font(SERIF, size)
    tw = d.textlength(text, font=f)
    a = int(255 * alpha)
    if back:
        bb = d.textbbox(((W - tw) / 2, y), text, font=f)
        d.rectangle([0, bb[1] - 22, W, bb[3] + 22], fill=(0, 0, 0, int(95 * alpha)))
    d.text(((W - tw) / 2, y), text, font=f, fill=fill + (a,), stroke_width=5, stroke_fill=(0, 0, 0, a))

def band(d, text, y, size=64, color=(0, 0, 0), op=0.55, pad=28, alpha=1.0, fontp=SANS, tcol=(255, 255, 255)):
    f = font(fontp, size)
    tw = d.textlength(text, font=f)
    x = (W - tw) / 2
    bb = d.textbbox((x, y), text, font=f)
    d.rectangle([bb[0] - pad, bb[1] - pad, bb[2] + pad, bb[3] + pad], fill=color + (int(255 * op * alpha),))
    d.text((x, y), text, font=f, fill=tcol + (int(255 * alpha),))
    return bb[3] + pad

def fade(t, s, e, f_in=True, f_out=True, d=0.25):
    a = 1.0
    if f_in and t < s + d: a = min(a, (t - s) / d)
    if f_out and t > e - d: a = min(a, (e - t) / d)
    return max(0.0, min(1.0, a))

def desc2(d, l1, l2, a, y=1040):
    yb = band(d, l1, y, alpha=a)
    if l2: band(d, l2, yb + 18 + 28, alpha=a)

def ease(p):
    p = max(0.0, min(1.0, p)); return 1 - (1 - p) ** 3

def rise(d, text, y, t, t0, size=92, back=True, out=None):
    p = ease((t - t0) / 0.3)
    if p <= 0: return
    a = p if out is None else min(p, max(0.0, (out - t) / 0.25))
    title(d, text, y + 36 * (1 - p), size=size, alpha=a, back=back)

def wipe(d, text, y, t, t0, size=64, out=None, color=(0, 0, 0), op=0.55):
    p = ease((t - t0) / 0.3)
    if p <= 0: return y
    a = 1.0 if out is None else max(0.0, min(1.0, (out - t) / 0.25))
    f = font(SANS, size)
    tw = d.textlength(text, font=f); x = (W - tw) / 2
    bb = d.textbbox((x, y), text, font=f); pad = 28
    x1 = bb[0] - pad; x2 = x1 + (bb[2] + pad - x1) * p
    d.rectangle([x1, bb[1] - pad, x2, bb[3] + pad], fill=color + (int(255 * op * a),))
    ta = max(0.0, (p - 0.5) / 0.5) * a
    d.text((x, y), text, font=f, fill=(255, 255, 255, int(255 * ta)))
    return bb[3] + pad

def typed(d, text, y, t, t0, size=64, out=None, cps=14):
    n = int((t - t0) * cps) + 1
    if t < t0: return y
    a = 1.0 if out is None else max(0.0, min(1.0, (out - t) / 0.25))
    f = font(SANS, size)
    tw = d.textlength(text, font=f); x = (W - tw) / 2
    bb = d.textbbox((x, y), text, font=f); pad = 28
    d.rectangle([bb[0] - pad, bb[1] - pad, bb[2] + pad, bb[3] + pad], fill=(0, 0, 0, int(140 * a)))
    d.text((x, y), text[:max(0, n)], font=f, fill=(255, 255, 255, int(255 * a)))
    return bb[3] + pad

def stamp(img, text, y, t, t0, size=96, color=SHU, out=None, op=1.0):
    p = ease((t - t0) / 0.22)
    if p <= 0: return
    a = p if out is None else min(p, max(0.0, (out - t) / 0.25))
    sc = 1.3 - 0.3 * p
    lay = Image.new("RGBA", (W, 400), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    band(ld, text, 140, size=size, color=color, op=op, pad=24, alpha=a)
    lay = lay.resize((int(W * sc), int(400 * sc)), Image.BILINEAR)
    img.paste(lay, (int((W - W * sc) / 2), int(y - 140 * sc)), lay)


LH_T = 1.22  # title line height (x size)
LH_D = 1.40  # description line height (x size)

def title_block(d, lines, y, t=None, starts=None, size=92, out=None, back=True, alpha=1.0):
    """Mincho lines sharing one translucent band; each line can rise in at its own start."""
    f = font(SERIF, size)
    lh = int(size * LH_T)
    top, bot = y - 22, y + lh * (len(lines) - 1) + size + 30
    vis = []
    for i, ln in enumerate(lines):
        st = None if starts is None else starts[i]
        p = 1.0 if (st is None or t is None) else ease((t - st) / 0.3)
        a = p * alpha
        if out is not None and t is not None: a = min(a, max(0.0, (out - t) / 0.25))
        vis.append((ln, p, a))
    ba = max(a for _, _, a in vis)
    if back and ba > 0:
        d.rectangle([0, top, W, bot], fill=(0, 0, 0, int(95 * ba)))
    for i, (ln, p, a) in enumerate(vis):
        if a <= 0: continue
        tw = d.textlength(ln, font=f)
        A = int(255 * a)
        d.text(((W - tw) / 2, y + i * lh + 30 * (1 - p)), ln, font=f, fill=(255, 255, 255, A), stroke_width=5, stroke_fill=(0, 0, 0, A))
    return bot

def desc_block(d, lines, y, t, t0, mode="wipe", size=64, out=None, starts=None):
    """Gothic lines in ONE black band (55%), even line spacing."""
    f = font(SANS, size)
    lh = int(size * LH_D); pad = 28
    widths = [d.textlength(ln, font=f) for ln in lines]
    bw = max(widths)
    x1, x2 = (W - bw) / 2 - pad, (W + bw) / 2 + pad
    top = y - pad; bot = y + lh * (len(lines) - 1) + size + pad + 8
    if t < t0: return bot
    a = 1.0 if out is None else max(0.0, min(1.0, (out - t) / 0.25))
    if mode == "wipe":
        p = ease((t - t0) / 0.3)
        d.rectangle([x1, top, x1 + (x2 - x1) * p, bot], fill=(0, 0, 0, int(140 * a)))
        for i, ln in enumerate(lines):
            st = t0 + 0.15 + (starts[i] if starts else 0.18 * i)
            ta = max(0.0, min(1.0, (t - st) / 0.2)) * a
            d.text(((W - widths[i]) / 2, y + i * lh), ln, font=f, fill=(255, 255, 255, int(255 * ta)))
    elif mode == "type":
        d.rectangle([x1, top, x2, bot], fill=(0, 0, 0, int(140 * min(1.0, (t - t0) / 0.2) * a)))
        for i, ln in enumerate(lines):
            st = t0 + (starts[i] if starts else 0)
            n = int((t - st) * 20) + 1
            if t >= st:
                d.text(((W - widths[i]) / 2, y + i * lh), ln[:max(0, n)], font=f, fill=(255, 255, 255, int(255 * a)))
    return bot

def draw_text(img, t):
    d = ImageDraw.Draw(img, "RGBA")
    if t < 4.1:
        band(d, "和歌山県岩出市で", 640, size=44, alpha=1.0)
        title_block(d, ["根来寺の前のこの家", "築200年です"], 760, t, [None, 1.1])
        if t >= 2.4:
            n = int(min(1.0, (t - 2.4) / 0.45) * 200)
            band(d, f"築{n}年", 1060, size=110, color=SHU, op=1.0, pad=24)
    elif t < 6.8:
        desc_block(d, ["元看護師のぼくが", "古民家カフェをつくっています"], 1040, t, 4.2, out=6.8)
    elif t < 9.8:
        desc_block(d, ["根来寺で生まれた根来塗", "黒の上に朱を塗り重ねる器"], 1040, t, 6.9, mode="type", out=9.8, starts=[0, 0.8])
    elif t < 12.0:
        stamp(img, "重ねるほど、味が出る", 1080, t, 10.0, size=72, color=(0, 0, 0), op=0.7)
    elif t < 14.5:
        title_block(d, ["この家も200年", "時間を重ねてきました"], 1000, t, [12.1, 12.45], size=84, out=14.5)
    elif t < 17.5:
        f = font(SANS, 52); s = "古民家カフェ"
        d.text(((W - d.textlength(s, font=f)) / 2, 640), s, font=f, fill=(255, 255, 255, 255))
        lt = t - 14.5
        for i, ch in enumerate("朱々"):
            p = min(1.0, max(0.0, (lt - 0.15 * i) / 0.28))
            if p <= 0: continue
            sc = 1.35 - 0.35 * (1 - (1 - p) ** 3)
            sz = int(300 * sc)
            f = font(SERIF, sz)
            cx = 540 + (i - 0.5) * 300
            d.text((cx - sz / 2, 700 + 150 - sz / 2 - 40 * (sc - 1)), ch, font=f, fill=(255, 255, 255, int(255 * p)), stroke_width=5, stroke_fill=(0, 0, 0, int(255 * p)))
        f = font(SANS, 56); s = "しゅしゅ"
        if lt > 0.5:
            al = int(255 * min(1.0, (lt - 0.5) / 0.25))
            d.text(((W - d.textlength(s, font=f)) / 2, 1110), s, font=f, fill=(255, 255, 255, al))
    elif t < 20.0:
        lt = t - 17.5
        f = font(SERIF, 300)
        w1 = d.textlength("朱", font=f)
        x0 = (W - 2 * w1) / 2
        d.text((x0, 700), "朱", font=f, fill=(255, 255, 255, 255))
        p = min(1.0, max(0.0, (lt - 0.3) / 0.5))
        col = tuple(int(255 + (c - 255) * p) for c in SHU)
        sc = 1.0 + 0.12 * math.sin(math.pi * min(1.0, max(0.0, (lt - 0.3) / 0.8)))
        f2 = font(SERIF, int(300 * sc))
        w2 = d.textlength("々", font=f2)
        d.text((x0 + w1 + (w1 - w2) / 2, 700 - (300 * sc - 300) / 2), "々", font=f2, fill=col + (255,))
        wipe(d, "「々」は同じ字を重ねるしるし", 1120, t, 18.4, size=60, out=20.0)
    elif t < 23.0:
        if t < 21.5:
            title_block(d, ["200年の歴史を", "大切にしながら"], 720, t, [20.05, 20.35], out=21.5)
        else:
            title_block(d, ["ぼくたちが", "現代の色を"], 720, t, [21.5, 21.7], out=23.0)
            stamp(img, "重ねていきます", 1050, t, 22.05, out=23.0)
    else:
        bot = title_block(d, ["重なっていく毎日を", "ここで残していきます"], 640, t, [23.05, 23.3])
        desc_block(d, ["フォローで見守ってください", "2027年6月ごろオープン予定"], bot + 60, t, 23.75)
    return img

def grade(img):
    a = np.asarray(img).astype(np.float32) / 255.0
    a = (a - 0.5) * 1.04 + 0.5 + 0.03
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))

if __name__ == "__main__":
    if len(sys.argv) > 2:  # stills: render.py out_prefix t1 t2 ...
        for ts in sys.argv[2:]:
            t = float(ts)
            draw_text(bg_at(t).convert("RGB"), t).convert("RGB").save(f"{OUT}_{ts}.jpg", quality=88)
        sys.exit()
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", OUT], stdin=subprocess.PIPE)
    n = int(DUR * FPS)
    for i in range(n):
        t = i / FPS
        img = draw_text(bg_at(t).convert("RGB"), t).convert("RGB")
        p.stdin.write(img.tobytes())
    p.stdin.close(); p.wait()
