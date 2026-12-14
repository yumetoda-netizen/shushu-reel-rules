import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

W, H = 1080, 1350
SERIF = "/home/claude/fonts/package/700Bold/NotoSerifJP_700Bold.ttf"
SANS = "/home/claude/fonts/package/700Bold/NotoSansJP_700Bold.ttf"
SHU = (217, 69, 43)
WHITE = (255, 255, 255)
BLACK = (20, 17, 16)
SRC = "/home/claude/work/"
OUT = sys.argv[1]
_fc = {}
def F(p, s):
    if (p, s) not in _fc: _fc[(p, s)] = ImageFont.truetype(p, s)
    return _fc[(p, s)]

def photo(name, yfrac, bright=1.0):
    im = Image.open(SRC + name + ".jpg").convert("RGB")
    w, h = im.size
    ch = int(w * H / W)
    y0 = int((h - ch) * yfrac)
    im = im.crop((0, y0, w, y0 + ch)).resize((W, H), Image.LANCZOS)
    im = ImageEnhance.Brightness(im).enhance(1.03 * bright)
    im = ImageEnhance.Contrast(im).enhance(1.04)
    im = ImageEnhance.Color(im).enhance(1.08)
    return im

def band(im, y0, y1, a=0.5):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(ov).rectangle([0, y0, W, y1], fill=(0, 0, 0, int(255 * a)))
    return Image.alpha_composite(im.convert("RGBA"), ov)

def ctext(d, y, txt, font, fill=WHITE, stroke=0, sfill=(0, 0, 0)):
    tw = d.textlength(txt, font=font)
    d.text(((W - tw) / 2, y), txt, font=font, fill=fill, stroke_width=stroke, stroke_fill=sfill)

def label(d, y, txt, size=46, bg=SHU, fg=WHITE, pad=18):
    f = F(SANS, size)
    tw = d.textlength(txt, font=f)
    x0 = (W - tw) / 2
    d.rectangle([x0 - pad, y - pad * 0.45, x0 + tw + pad, y + size * 1.32 + pad * 0.45], fill=bg)
    d.text((x0, y), txt, font=f, fill=fg)

def lines(d, y, arr, font, lh, **kw):
    for i, t in enumerate(arr):
        ctext(d, y + i * lh, t, font, **kw)

slides = []

# 1 hook
im = band(photo("beams", 0.08, 1.05), 330, 1120, 0.55)
d = ImageDraw.Draw(im)
label(d, 380, "和歌山県岩出市")
lines(d, 490, ["築200年の古民家カフェ", "名前が決まりました"], F(SERIF, 70), 92, stroke=4)
ctext(d, 650, "朱々", F(SERIF, 250), fill=SHU, stroke=6, sfill=WHITE)
ctext(d, 990, "この漢字、読めますか？", F(SANS, 58))
d.text((W - 150, 1240), "→", font=F(SANS, 60), fill=WHITE, stroke_width=3, stroke_fill=(0, 0, 0))
slides.append(im)

# 2 answer
im = Image.new("RGBA", (W, H), SHU + (255,))
d = ImageDraw.Draw(im)
ctext(d, 300, "読み方は", F(SANS, 56))
ctext(d, 410, "しゅしゅ", F(SERIF, 200))
ctext(d, 710, "古民家カフェ 朱々", F(SERIF, 80))
lines(d, 930, ["和歌山県岩出市の根来寺の前で", "元看護師のぼくがつくる", "古民家カフェです"], F(SANS, 50), 74)
slides.append(im)

# 3 negoro (illustration)
im = Image.new("RGBA", (W, H), BLACK + (255,))
d = ImageDraw.Draw(im, "RGBA")
cx, cy, r = 540, 860, 330
d.ellipse([cx - r + 18, cy - r + 40, cx + r + 18, cy + r + 40], fill=(0, 0, 0, 170))
d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(12, 9, 8))
d.ellipse([cx - r + 14, cy - r + 14, cx + r - 14, cy + r - 14], fill=(170, 52, 33))
d.ellipse([cx - r + 60, cy - r + 60, cx + r - 60, cy + r - 60], fill=(190, 60, 38))
rng = np.random.default_rng(7)
for _ in range(70):
    a = rng.uniform(0, 2 * math.pi); rr = rng.uniform(r - 30, r - 12)
    x, y = cx + rr * math.cos(a), cy + rr * math.sin(a)
    s = rng.uniform(3, 12)
    d.ellipse([x - s * 1.6, y - s * 0.5, x + s * 1.6, y + s * 0.5], fill=(25, 17, 14, int(rng.uniform(60, 150))))
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(sh).ellipse([cx - r * 0.75, cy - r * 0.85, cx + r * 0.1, cy - r * 0.1], fill=(255, 220, 200, 38))
im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(60)))
d = ImageDraw.Draw(im, "RGBA")
im = im.filter(ImageFilter.GaussianBlur(1.0))
d = ImageDraw.Draw(im, "RGBA")
ctext(d, 150, "名前のもとは", F(SANS, 52))
ctext(d, 235, "根来塗（ねごろぬり）", F(SERIF, 88))
lines(d, 385, ["根来寺で生まれた漆の器", "黒の上に、朱を塗り重ねてつくります"], F(SANS, 46), 66)
slides.append(im)

# 4 time layered
im = band(photo("shoji", 0.25, 1.05), 470, 880, 0.55)
d = ImageDraw.Draw(im)
lines(d, 520, ["重ねるほど", "味が出る"], F(SERIF, 100), 122, stroke=5)
ctext(d, 790, "この家も200年、時間を重ねてきました", F(SANS, 46))
slides.append(im)

# 5 々
im = Image.new("RGBA", (W, H), BLACK + (255,))
d = ImageDraw.Draw(im)
f = F(SERIF, 330)
t1, t2 = "朱", "々"
w1, w2 = d.textlength(t1, font=f), d.textlength(t2, font=f)
x = (W - w1 - w2) / 2
d.text((x, 300), t1, font=f, fill=WHITE)
d.text((x + w1, 300), t2, font=f, fill=SHU)
lines(d, 850, ["「々」は", "同じ字を重ねるしるし"], F(SANS, 64), 96)
slides.append(im)

# 6 our color
im = band(photo("tatami", 0.45, 1.0), 400, 960, 0.5)
d = ImageDraw.Draw(im)
lines(d, 450, ["200年の歴史を", "大切にしながら", "ぼくたちの色を"], F(SERIF, 88), 116, stroke=5)
f = F(SANS, 70); txt = "少しずつ重ねていきます"
tw = d.textlength(txt, font=f)
d.rectangle([(W - tw) / 2 - 26, 815, (W + tw) / 2 + 26, 815 + 110], fill=SHU)
ctext(d, 822, txt, f)
slides.append(im)

# 7 info (white)
im = Image.new("RGBA", (W, H), (255, 255, 255, 255))
d = ImageDraw.Draw(im)
d.rectangle([0, 0, W, 22], fill=SHU)
ctext(d, 170, "古民家カフェ", F(SERIF, 64), fill=BLACK)
ctext(d, 250, "朱々", F(SERIF, 210), fill=SHU)
ctext(d, 505, "しゅしゅ", F(SANS, 48), fill=BLACK)
d.line([200, 610, 880, 610], fill=BLACK, width=3)
info = ["和歌山県岩出市・根来寺の前", "和を感じるランチと", "地元のフルーツのスイーツ", "2027年6月ごろオープン予定"]
lines(d, 660, info, F(SANS, 50), 80, fill=BLACK)
label(d, 1060, "開店までの毎日を記録しています", size=46, bg=BLACK)
ctext(d, 1170, "フォローで見守ってください", F(SANS, 50), fill=SHU)
slides.append(im)

for i, s in enumerate(slides, 1):
    s.convert("RGB").save(f"{OUT}/shushu_feed_{i:02d}.jpg", quality=93)
