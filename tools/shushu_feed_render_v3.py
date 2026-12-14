import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter

W, H, M = 1080, 1350, 72
SERIF = "/home/claude/fonts/package/700Bold/NotoSerifJP_700Bold.ttf"
SANS = "/home/claude/fonts/package/700Bold/NotoSansJP_700Bold.ttf"
SHU = (217, 69, 43); WHITE = (255, 255, 255); BLACK = (20, 17, 16)
SRC = "/home/claude/work/"; OUT = sys.argv[1]
_fc = {}
def F(p, s):
    if (p, s) not in _fc: _fc[(p, s)] = ImageFont.truetype(p, s)
    return _fc[(p, s)]

def photo(name, yfrac, bright=1.08):
    im = Image.open(SRC + name + ".jpg").convert("RGB")
    sw, sh = im.size
    ch = int(sw * H / W); y0 = int((sh - ch) * yfrac)
    im = im.crop((0, y0, sw, y0 + ch)).resize((W, H), Image.LANCZOS)
    im = ImageEnhance.Brightness(im).enhance(1.03 * bright)
    im = ImageEnhance.Contrast(im).enhance(1.04)
    return ImageEnhance.Color(im).enhance(1.08).convert("RGBA")

def shade(im, start=0.45, strength=0.78, top=False):
    a = np.zeros((H, 1), np.float32)
    ys = np.arange(H) / H
    if top:
        a[:, 0] = np.clip((start - ys) / start, 0, 1) ** 1.4 * strength
    else:
        a[:, 0] = np.clip((ys - start) / (1 - start), 0, 1) ** 1.2 * strength
    alpha = (np.repeat(a, W, axis=1) * 255).astype(np.uint8)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ov.putalpha(Image.fromarray(alpha))
    return Image.alpha_composite(im, ov)

def T(im, xy, txt, font, fill=WHITE, shadow=True):
    if shadow:
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((xy[0] + 2, xy[1] + 3), txt, font=font, fill=(0, 0, 0, 150))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    ImageDraw.Draw(im).text(xy, txt, font=font, fill=fill)

def runs(im, x, y, parts, font, shadow=True):
    d = ImageDraw.Draw(im)
    for t, c in parts:
        T(im, (x, y), t, font, c, shadow); x += d.textlength(t, font=font)

def lacquer():
    rng = np.random.default_rng(11)
    def octave(div, blur):
        a = rng.random((H // div + 1, W // div + 1)).astype(np.float32)
        a = np.array(Image.fromarray((a * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(blur))) / 255.0
        return (a - a.mean()) / (a.std() + 1e-6)
    n = 0.55 * octave(40, 20) + 0.3 * octave(10, 6) + 0.15 * octave(3, 1.5)
    yy, xx = np.mgrid[0:H, 0:W]
    edge = np.minimum.reduce([xx, W - xx, yy, H - yy]).astype(np.float32)
    wear = np.clip(1 - edge / 190, 0, 1) ** 1.8
    mask = n < (2.1 - wear * 4.2)
    base = np.zeros((H, W, 3), np.float32); base[:] = (18, 13, 12)
    shu = np.array([186, 56, 35], np.float32) * (1 + 0.04 * n[..., None] + 0.03 * octave(2, 0.6)[..., None])
    soft = np.array(Image.fromarray(mask.astype(np.uint8) * 255).filter(ImageFilter.GaussianBlur(2.5))) / 255.0
    s = base * (1 - soft[..., None]) + shu * soft[..., None]
    gl = np.exp(-(((xx - W * 0.3) / (W * 0.3)) ** 2 + ((yy - H * 0.25) / (H * 0.2)) ** 2))[..., None]
    return Image.fromarray(np.clip(s + gl * 30, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)).convert("RGBA")

TITLE = F(SERIF, 84); SUB = F(SANS, 38); SMALL = F(SANS, 32)
slides = []

# 1 cover: question + name
im = shade(photo("beams", 0.12), 0.38, 0.85)
T(im, (M, 752), "和歌山県岩出市・築200年の古民家", SUB)
T(im, (M, 815), "この漢字、", TITLE)
T(im, (M, 925), "読めますか？", TITLE)
T(im, (M - 6, 1030), "朱々", F(SERIF, 190), SHU)
T(im, (W - M - 60, 1240), "→", F(SANS, 48))
slides.append(im)

# 2 second cover (stands alone)
im = shade(photo("tatami", 0.40, 1.04), 0.40, 0.85)
T(im, (M, 800), "築200年の古民家に", TITLE)
T(im, (M, 910), "カフェができます", TITLE)
T(im, (M, 1050), "和歌山県岩出市・根来寺の前", SUB)
T(im, (M, 1110), "2027年6月ごろオープン予定", SUB)
slides.append(im)

# 3 answer (shu ground)
im = Image.new("RGBA", (W, H), SHU + (255,))
T(im, (M, 300), "読み方は", SUB, shadow=False)
T(im, (M - 6, 370), "しゅしゅ", F(SERIF, 200), shadow=False)
T(im, (M, 680), "古民家カフェ 朱々", F(SERIF, 72), shadow=False)
for k, t in enumerate(["元看護師のぼくが", "根来寺の前でつくっている", "古民家カフェの名前です"]):
    T(im, (M, 900 + k * 60), t, SUB, shadow=False)
slides.append(im)

# 4 negoro
im = shade(lacquer(), 0.5, 0.85)
T(im, (M, 860), "名前のもとは", SUB)
T(im, (M, 915), "根来塗（ねごろぬり）", TITLE)
T(im, (M, 1050), "根来寺で生まれた漆の器。", SUB)
T(im, (M, 1110), "黒の上に、朱を塗り重ねてつくります。", SUB)
slides.append(im)

# 5 house
im = shade(photo("shoji", 0.22, 1.06), 0.45, 0.85)
T(im, (M, 880), "この家も200年", TITLE)
T(im, (M, 990), "時間を重ねてきました", TITLE)
T(im, (M, 1120), "重ねるほど、味が出る。", SUB)
slides.append(im)

# 6 々 (black ground)
im = Image.new("RGBA", (W, H), BLACK + (255,))
runs(im, M - 10, 300, [("朱", WHITE), ("々", SHU)], F(SERIF, 360), shadow=False)
T(im, (M, 880), "「々」は", TITLE, shadow=False)
T(im, (M, 990), "同じ字を重ねるしるし", TITLE, shadow=False)
slides.append(im)

# 7 our colour
im = shade(photo("counter", 0.30, 1.06), 0.42, 0.85)
T(im, (M, 800), "200年の歴史を大切に", TITLE)
T(im, (M, 910), "ぼくたちの色を", TITLE)
runs(im, M, 1020, [("少しずつ", WHITE), ("重ねて", SHU), ("いきます", WHITE)], TITLE)
slides.append(im)

# 8 info + one action (send)
im = Image.new("RGBA", (W, H), BLACK + (255,))
p = photo("tables", 0.35).crop((0, 300, W, 860)); im.paste(p, (0, 0))
T(im, (M, 610), "古民家カフェ", F(SERIF, 52), shadow=False)
runs(im, M - 4, 665, [("朱々", SHU)], F(SERIF, 150), shadow=False)
T(im, (M + 330, 775), "しゅしゅ", SUB, shadow=False)
rows = [("場所", "和歌山県岩出市・根来寺の前"), ("お店", "和を感じるランチと"), ("", "地元のフルーツのスイーツ"), ("開店", "2027年6月ごろの予定")]
for k, (a, b) in enumerate(rows):
    y = 885 + k * 58
    if a: T(im, (M, y), a, SMALL, SHU, shadow=False)
    T(im, (M + 110, y), b, SMALL, shadow=False)
d = ImageDraw.Draw(im); d.line([M, 1140, W - M, 1140], fill=(90, 90, 90), width=2)
T(im, (M, 1170), "古民家が好きな人に、送ってください", F(SANS, 40), shadow=False)
slides.append(im)

for i, s in enumerate(slides, 1):
    s.convert("RGB").save(f"{OUT}/shushu_feed_v3_{i:02d}.jpg", quality=93)
