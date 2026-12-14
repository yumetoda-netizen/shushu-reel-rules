"""4本目「もしも和歌山県岩出市がなかったら」仮版レンダー（ナレーションなし・効果音あり）"""
import subprocess, sys, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
SERIF = "/home/claude/fonts/pkg_expo-google-fonts-noto-serif-jp-0.4.4/700Bold/NotoSerifJP_700Bold.ttf"
SANS = "/home/claude/fonts/pkg_expo-google-fonts-noto-sans-jp-0.4.4/700Bold/NotoSansJP_700Bold.ttf"
SHU = (217, 69, 43); WHITE = (255, 255, 255); BG0 = (22, 20, 19)
FOOT = "/home/claude/b4/foot"
fc = {}
def font(p, s):
    if (p, s) not in fc: fc[(p, s)] = ImageFont.truetype(p, s)
    return fc[(p, s)]

def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3

# ---------------- timeline ----------------
ITEM = 2.6
T_ITEMS = 4.1
ITEMS = [  # (num, title, sub, icon)
    ("①", "金メダリストのふるさと", "スケボー金・四十住さくら選手の町", "post"),
    ("②", "赤い漆器「根来塗」", "輪島や黒江に技が伝わったとも", "bowl"),
    ("③", "鉄砲をいち早くつくった町", "種子島の鉄砲を根来で再現", "gun"),
    ("④", "長谷寺と智積院のルーツ", "奈良と京都の大きなお寺のはじまり", "temple"),
    ("⑤", "岩出橋の渋滞", "それは、うれしい", "bridge"),
    ("⑥", "鉄砲の跡が残る国宝の塔", "440年前の戦いで焼け残った", "tower"),
]
T7 = T_ITEMS + ITEM * len(ITEMS)          # 19.7
T7b = T7 + 1.5                             # face
TCL = T7b + 1.7                            # 22.9
DUR = TCL + 3.5                            # 26.4

# ---------------- drawing helpers ----------------
def dark_bg():
    a = np.linspace(0, 1, H)[:, None, None]
    arr = np.array((30, 27, 25), np.float32) * (1 - a) + np.array((12, 11, 10), np.float32) * a
    img = Image.fromarray(np.repeat(arr, W, axis=1).astype(np.uint8))
    d = ImageDraw.Draw(img, "RGBA")
    d.line([(65, 770), (W - 65, 770)], fill=(255, 255, 255, 50), width=2)  # ground line like the reference
    return img
BG = dark_bg().convert("RGBA")

def text_w(d, s, f): return d.textlength(s, font=f)

def draw_serif(img, s, y, size=82, alpha=1.0, dy=0, scale=1.0, color=WHITE):
    """明朝タイトル（白＋黒フチ5px）。scale はハンコ用"""
    f = font(SERIF, int(size * scale))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    tw = text_w(d, s, f)
    d.text(((W - tw) / 2, y + dy - (size * scale - size) / 2), s, font=f, fill=color + (255,), stroke_width=5, stroke_fill=(0, 0, 0, 255))
    if alpha < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * alpha)))
    img.alpha_composite(lay)

def draw_band(img, s, y, size=50, alpha=1.0, grow=1.0, color=(0, 0, 0, 140), pad=28, txt=WHITE):
    """ゴシック帯。grow<1 の間は帯だけ横に伸びる"""
    f = font(SANS, size)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    tw = text_w(d, s, f)
    bw = (tw + pad * 2) * ease(grow)
    d.rectangle([(W - bw) / 2, y - pad * 0.7, (W + bw) / 2, y + size * 1.15 + pad * 0.7], fill=color)
    if grow >= 1: d.text(((W - tw) / 2, y), s, font=f, fill=txt + (255,))
    if alpha < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * alpha)))
    img.alpha_composite(lay)

# ---------------- icons (white line + 朱) ----------------
def icon(kind, d, cx=540, cy=560, k=1.0):
    wl = (255, 255, 255, 235); sw = 7
    if kind == "post":
        d.rounded_rectangle([cx - 110, cy - 190, cx + 110, cy + 150], 40, fill=SHU + (255,))
        d.rectangle([cx - 70, cy - 110, cx + 70, cy - 92], fill=(30, 20, 18, 255))
        d.rectangle([cx - 20, cy + 150, cx + 20, cy + 205], fill=wl)
        d.ellipse([cx + 70, cy - 20, cx + 190, cy + 100], outline=wl, width=sw)       # medal
        d.line([(cx + 110, cy - 20), (cx + 90, cy - 80)], fill=wl, width=sw); d.line([(cx + 150, cy - 20), (cx + 170, cy - 80)], fill=wl, width=sw)
        f = font(SERIF, 60); d.text((cx + 112, cy + 2), "金", font=f, fill=wl)
    elif kind == "bowl":
        d.ellipse([cx - 230, cy + 120, cx + 230, cy + 190], fill=(0, 0, 0, 200))
        d.pieslice([cx - 210, cy - 170, cx + 210, cy + 170], 0, 180, fill=SHU + (255,))
        d.ellipse([cx - 210, cy - 40, cx + 210, cy + 40], fill=(150, 40, 25, 255), outline=wl, width=4)
        d.rectangle([cx - 70, cy + 165, cx + 70, cy + 195], fill=(20, 16, 15, 255))
        rng = np.random.default_rng(2)
        for _ in range(14):
            a = rng.uniform(0.15, 2.95); r = rng.uniform(150, 195)
            x, y = cx + r * math.cos(a), cy + r * math.sin(a) * 0.82
            s = rng.uniform(8, 18); d.ellipse([x - s, y - s * 0.6, x + s, y + s * 0.6], fill=(25, 18, 16, 200))
    elif kind == "gun":
        d.line([(cx - 330, cy - 30), (cx + 160, cy - 30)], fill=wl, width=16)            # barrel
        d.polygon([(cx + 120, cy - 52), (cx + 330, cy - 40), (cx + 360, cy + 80), (cx + 230, cy + 60), (cx + 110, cy - 4)], fill=(120, 78, 46, 255), outline=wl)
        d.rectangle([cx + 60, cy - 46, cx + 110, cy - 14], fill=SHU + (255,))           # 火皿
        d.line([(cx + 80, cy - 14), (cx + 95, cy + 40)], fill=wl, width=6)                # trigger
        d.arc([cx + 60, cy - 10, cx + 130, cy + 60], 20, 160, fill=wl, width=5)
        # smoke puffs
        for i, (dx, dy, r) in enumerate([(-370, -60, 26), (-410, -90, 34), (-455, -130, 40)]):
            d.ellipse([cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r], outline=(255, 255, 255, 150), width=4)
    elif kind == "temple":
        for ox, sc in ((-200, 0.8), (190, 0.95)):
            x0 = cx + ox; s = sc
            d.polygon([(x0 - 170 * s, cy), (x0, cy - 120 * s), (x0 + 170 * s, cy)], outline=wl, fill=(0, 0, 0, 0))
            d.line([(x0 - 190 * s, cy + 4), (x0 + 190 * s, cy + 4)], fill=wl, width=sw)
            d.rectangle([x0 - 120 * s, cy + 10, x0 + 120 * s, cy + 190], outline=wl, width=sw)
            d.rectangle([x0 - 40 * s, cy + 80, x0 + 40 * s, cy + 190], fill=SHU + (255,))
        f = font(SANS, 40)
        d.text((cx - 260, cy + 205), "奈良", font=f, fill=wl); d.text((cx + 150, cy + 205), "京都", font=f, fill=wl)
    elif kind == "bridge":
        d.arc([cx - 420, cy - 120, cx + 420, cy + 260], 200, 340, fill=wl, width=sw + 2)
        d.line([(cx - 470, cy + 150), (cx + 470, cy + 150)], fill=wl, width=sw)
        for i in range(-4, 5):
            x = cx + i * 95; y = cy - 50 + abs(i) ** 1.6 * 10
            d.rounded_rectangle([x - 36, y - 26, x + 36, y + 22], 8, fill=(255, 255, 255, 220))
            d.ellipse([x - 26, y + 14, x - 10, y + 30], fill=(20, 18, 16, 255)); d.ellipse([x + 10, y + 14, x + 26, y + 30], fill=(20, 18, 16, 255))
        for i in range(6):  # water lines
            d.line([(cx - 300 + i * 110, cy + 200), (cx - 240 + i * 110, cy + 200)], fill=(255, 255, 255, 90), width=4)
    elif kind == "tower":
        b = cy + 200
        d.rectangle([cx - 120, b - 150, cx + 120, b], outline=wl, width=sw)                       # 1st floor
        d.polygon([(cx - 230, b - 150), (cx + 230, b - 150), (cx + 150, b - 200), (cx - 150, b - 200)], outline=wl, fill=(0, 0, 0, 0))
        d.ellipse([cx - 80, b - 250, cx + 80, b - 190], outline=wl, width=sw)                      # round 亀腹
        d.rectangle([cx - 70, b - 330, cx + 70, b - 230], outline=wl, width=sw)
        d.polygon([(cx - 200, b - 330), (cx + 200, b - 330), (cx + 110, b - 380), (cx - 110, b - 380)], outline=wl, fill=(0, 0, 0, 0))
        d.line([(cx, b - 380), (cx, b - 520)], fill=wl, width=sw)
        for j in range(5): d.ellipse([cx - 22, b - 400 - j * 24, cx + 22, b - 388 - j * 24], outline=wl, width=4)
        for (hx, hy) in [(-60, -80), (30, -110), (75, -45)]:                                       # bullet holes
            d.ellipse([cx + hx - 9, b + hy - 9, cx + hx + 9, b + hy + 9], fill=SHU + (255,))

# Wakayama (stylized) – not to scale
WK = [(250, 420), (520, 400), (700, 430), (820, 470), (860, 620), (830, 800), (760, 960), (640, 1080),
      (560, 1130), (470, 1110), (420, 1010), (330, 930), (300, 800), (220, 700), (240, 560)]
def _m(x, y): return (540 + (x - 540) * 0.62, 300 + (y - 400) * 0.62)
WK = [_m(x, y) for x, y in WK]
IWADE = _m(560, 470)

def map_scene(img, lt, phase):
    d = ImageDraw.Draw(img, "RGBA")
    d.polygon(WK, fill=(48, 44, 41, 255), outline=(255, 255, 255, 200))
    d.line(WK + [WK[0]], fill=(255, 255, 255, 200), width=5)
    f = font(SANS, 40); d.text((470, 500), "和歌山県", font=f, fill=(255, 255, 255, 120))
    r = 46
    x, y = IWADE
    if phase == 0:     # 朱色で光る
        p = ease(lt / 0.35); glow = 0.5 + 0.5 * math.sin(lt * 9)
        rr = r * (0.6 + 0.4 * p)
        d.ellipse([x - rr - 18 * glow, y - rr - 18 * glow, x + rr + 18 * glow, y + rr + 18 * glow], fill=SHU + (70,))
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=SHU + (255,))
        d.text((x - 50, y - 28), "岩出", font=font(SANS, 46), fill=(255, 255, 255, int(255 * p)))
    else:              # 消えて穴になる
        p = ease(lt / 0.4) if phase == 1 else 1
        rr = r * (1 - 0.25 * p)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(12, 11, 10, 255))
        if p < 1:
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=SHU + (int(255 * (1 - p)),))
        for a in range(0, 360, 20):  # dashed outline of the hole
            d.arc([x - r, y - r, x + r, y + r], a, a + 10, fill=(255, 255, 255, 220), width=5)
        if phase == 2:
            q = font(SERIF, 70); d.text((x - 21, y - 48), "？", font=q, fill=WHITE)

def foot(name, t0, t1, t, zoom=(1.0, 1.06), still=False):
    files = sorted(os.listdir(f"{FOOT}/{name}"))
    if still: fn = files[0]
    else: fn = files[min(len(files) - 1, int((t - t0) * FPS))]
    im = Image.open(f"{FOOT}/{name}/{fn}").convert("RGB")
    z = zoom[0] + (zoom[1] - zoom[0]) * (t - t0) / (t1 - t0)
    if z != 1:
        w2, h2 = int(W * z), int(H * z)
        im = im.resize((w2, h2), Image.LANCZOS).crop(((w2 - W) // 2, (h2 - H) // 2, (w2 - W) // 2 + W, (h2 - H) // 2 + H))
    return im.convert("RGBA")

def strike(img, p):
    """朱の斜線が伸びる＝消える"""
    d = ImageDraw.Draw(img, "RGBA")
    x0, y0, x1, y1 = 180, 330, 900, 760
    d.line([(x0, y0), (x0 + (x1 - x0) * p, y0 + (y1 - y0) * p)], fill=SHU + (255,), width=22)

def frame(t):
    # ---------------- hook ----------------
    if t < T_ITEMS:
        img = BG.copy()
        if t < 1.1:
            map_scene(img, t, 0)
            sc = 1.3 - 0.3 * ease(t / 0.22)
            draw_serif(img, "もしも和歌山県岩出市が", 1180 - 300, size=82, scale=sc)
        elif t < 2.4:
            map_scene(img, t - 1.1, 1)
            draw_serif(img, "もしも和歌山県岩出市が", 880, size=82)
            lt = t - 1.1; p = ease(lt / 0.3)
            draw_serif(img, "なかったら？", 1000, size=100, alpha=p, dy=36 * (1 - p))
        else:
            map_scene(img, t - 2.4, 2)
            draw_serif(img, "もしも和歌山県岩出市が", 880, size=82)
            draw_serif(img, "なかったら？", 1000, size=100)
            draw_band(img, "起こること", 1150, size=72, color=SHU + (255,), pad=22)  # cut-in, no fade
        return img
    # ---------------- items ----------------
    if t < T7:
        i = int((t - T_ITEMS) // ITEM); lt = t - T_ITEMS - i * ITEM
        num, title, sub, kind = ITEMS[i]
        img = BG.copy()
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay, "RGBA")
        icon(kind, d)
        pin = ease(lt / 0.3)
        fade = 1.0 if lt < 1.5 else 1 - 0.7 * ease((lt - 1.5) / 0.4)   # icon fades = 消える
        a = pin * fade
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
        img.alpha_composite(lay, (0, int(30 * (1 - pin))))
        # number (count-up style pop)
        d2 = ImageDraw.Draw(img, "RGBA")
        nf = font(SERIF, 120); d2.text((90, 300), num, font=nf, fill=SHU + (255,))
        # title: alternate motions so the same move doesn't repeat 3x
        if i % 2 == 0:
            p = ease(lt / 0.3); draw_serif(img, title, 830, size=78, alpha=p, dy=36 * (1 - p))
        else:
            n = len(title); shown = title[: max(1, min(n, int(lt * 20) + 1))]  # typewriter 20 chars/s
            f = font(SERIF, 78); tw = ImageDraw.Draw(img).textlength(title, font=f)
            lay2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(lay2).text(((W - tw) / 2, 830), shown, font=f, fill=WHITE + (255,), stroke_width=5, stroke_fill=(0, 0, 0, 255))
            img.alpha_composite(lay2)
        # sub band grows
        if lt > 0.35: draw_band(img, sub, 1080, size=48, grow=(lt - 0.35) / 0.3)
        # 消える
        if lt > 1.5:
            strike(img, ease((lt - 1.5) / 0.3))
            if lt > 1.75:
                q = ease((lt - 1.75) / 0.2)
                draw_band(img, "消える", 690, size=56, color=SHU + (int(255 * q),), pad=18, alpha=q)
        return img
    # ---------------- ⑦ house + cafe ----------------
    if t < TCL:
        if t < T7b:
            img = foot("tatami", T7, T7b, t)
            draw_serif(img, "築200年の古民家と", 820, size=84, alpha=ease((t - T7) / 0.3), dy=36 * (1 - ease((t - T7) / 0.3)))
        else:
            img = foot("face", T7b, TCL, t, zoom=(1.0, 1.07), still=True)
            draw_serif(img, "築200年の古民家と", 820, size=84)
            p = ease((t - T7b) / 0.3)
            draw_serif(img, "そこにできる古民家カフェも", 930, size=76, alpha=p, dy=36 * (1 - p))
            if t - T7b > 0.6:
                draw_band(img, "元看護師のぼくがつくっています", 1080, size=48, grow=(t - T7b - 0.6) / 0.3)
        nf = font(SERIF, 120); ImageDraw.Draw(img).text((90, 300), "⑦", font=nf, fill=SHU + (255,), stroke_width=4, stroke_fill=(0, 0, 0))
        return img
    # ---------------- close ----------------
    img = foot("close", TCL, DUR, t, zoom=(1.04, 1.0))
    lt = t - TCL
    p = ease(lt / 0.3)
    draw_serif(img, "岩出になかったら困るもの", 800, size=80, alpha=p, dy=36 * (1 - p))
    p2 = ease((lt - 0.3) / 0.3)
    draw_serif(img, "ほかにある？", 910, size=96, alpha=max(0, p2), dy=36 * (1 - max(0, p2)))
    if lt > 0.9: draw_band(img, "コメントで教えてください", 1080, size=50, grow=(lt - 0.9) / 0.3)
    return img

if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:  # stills mode
        for s in sys.argv[2:]:
            frame(float(s)).convert("RGB").save(f"{out}_{s}.jpg", quality=85)
        sys.exit()
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-an", out], stdin=subprocess.PIPE)
    for k in range(int(DUR * FPS)):
        p.stdin.write(frame(k / FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait()
    print("DUR", DUR)
