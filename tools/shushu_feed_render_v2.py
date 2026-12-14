import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter

W, H, M = 1080, 1440, 64
SERIF = "/home/claude/fonts/package/700Bold/NotoSerifJP_700Bold.ttf"
SANS = "/home/claude/fonts/package/700Bold/NotoSansJP_700Bold.ttf"
SHU = (217, 69, 43); WHITE = (255, 255, 255); BLACK = (20, 17, 16)
SRC = "/home/claude/work/"; OUT = sys.argv[1]; N = 7
_fc = {}
def F(p, s):
    if (p, s) not in _fc: _fc[(p, s)] = ImageFont.truetype(p, s)
    return _fc[(p, s)]

def photo(name, yfrac, w, h, bright=1.08):
    im = Image.open(SRC + name + ".jpg").convert("RGB")
    sw, sh = im.size
    ch = int(sw * h / w); y0 = int((sh - ch) * yfrac)
    im = im.crop((0, y0, sw, y0 + ch)).resize((w, h), Image.LANCZOS)
    im = ImageEnhance.Brightness(im).enhance(1.03 * bright)
    im = ImageEnhance.Contrast(im).enhance(1.04)
    return ImageEnhance.Color(im).enhance(1.08)

def page(i):
    im = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(im)
    t = f"{i} / {N}"
    f = F(SANS, 24)
    d.text((W - M - d.textlength(t, font=f), H - M - 20), t, font=f, fill=(150, 150, 150))
    return im, d

def ctext(d, y, t, f, fill=BLACK):
    d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=fill)

def ltext(d, x, y, arr, f, lh, fill=BLACK):
    for k, t in enumerate(arr): d.text((x, y + k * lh), t, font=f, fill=fill)

PW, PH = W - 2 * M, 1000
slides = []

# 1
im, d = page(1)
im.paste(photo("beams", 0.10, PW, PH), (M, M))
d.text((M - 6, 1080), "朱々", font=F(SERIF, 190), fill=SHU)
ltext(d, 470, 1108, ["築200年の古民家カフェ", "名前が決まりました"], F(SERIF, 46), 66)
d.text((470, 1250), "この漢字、読めますか？", font=F(SANS, 40), fill=BLACK)
slides.append(im)

# 2
im, d = page(2)
ctext(d, 300, "読み方は", F(SANS, 40))
ctext(d, 400, "しゅしゅ", F(SERIF, 190))
d.line([W / 2 - 60, 700, W / 2 + 60, 700], fill=SHU, width=4)
f = F(SERIF, 64); a, b = "古民家カフェ ", "朱々"
x = (W - d.textlength(a + b, font=f)) / 2
d.text((x, 760), a, font=f, fill=BLACK); d.text((x + d.textlength(a, font=f), 760), b, font=f, fill=SHU)
for k, t in enumerate(["和歌山県岩出市・根来寺の前で", "元看護師のぼくがつくる", "古民家カフェです"]):
    ctext(d, 960 + k * 62, t, F(SANS, 38))
slides.append(im)

# 3 lacquer surface (illustration)
im, d = page(3)
rng = np.random.default_rng(11)
def octave(div, blur):
    a = rng.random((PH // div + 1, PW // div + 1)).astype(np.float32)
    a = np.array(Image.fromarray((a * 255).astype(np.uint8)).resize((PW, PH), Image.BICUBIC).filter(ImageFilter.GaussianBlur(blur))) / 255.0
    return (a - a.mean()) / (a.std() + 1e-6)
n = 0.55 * octave(40, 20) + 0.3 * octave(10, 6) + 0.15 * octave(3, 1.5)
yy, xx = np.mgrid[0:PH, 0:PW]
edge = np.minimum.reduce([xx, PW - xx, yy, PH - yy]).astype(np.float32)
wear = np.clip(1 - edge / 170, 0, 1) ** 1.8
mask = n < (2.1 - wear * 4.2)
surf = np.zeros((PH, PW, 3), np.float32); surf[:] = (18, 13, 12)
grain = octave(2, 0.6)[..., None]
shu = np.array([186, 56, 35], np.float32) * (1 + 0.04 * n[..., None] + 0.03 * grain)
surf[mask] = shu[mask]
soft = np.array(Image.fromarray(mask.astype(np.uint8) * 255).filter(ImageFilter.GaussianBlur(2.5))) / 255.0
surf = surf * 1.0
base = np.zeros_like(surf); base[:] = (18, 13, 12)
surf = base * (1 - soft[..., None]) + np.where(mask[..., None], surf, shu) * soft[..., None]
gl = np.exp(-(((xx - PW * 0.3) / (PW * 0.3)) ** 2 + ((yy - PH * 0.28) / (PH * 0.22)) ** 2))[..., None]
surf = np.clip(surf + gl * 30, 0, 255).astype(np.uint8)
s_im = Image.fromarray(surf).filter(ImageFilter.GaussianBlur(0.8))
im.paste(s_im, (M, M)); d = ImageDraw.Draw(im)
d.text((M, 1100), "名前のもとは、根来塗（ねごろぬり）", font=F(SERIF, 52), fill=BLACK)
ltext(d, M, 1196, ["根来寺で生まれた漆の器。", "黒の上に、朱を塗り重ねてつくります。"], F(SANS, 36), 56)
slides.append(im)

# 4
im, d = page(4)
im.paste(photo("shoji", 0.22, PW, PH), (M, M))
d.text((M, 1100), "重ねるほど、味が出る。", font=F(SERIF, 64), fill=BLACK)
d.text((M, 1210), "この家も200年、時間を重ねてきました。", font=F(SANS, 36), fill=BLACK)
slides.append(im)

# 5
im, d = page(5)
f = F(SERIF, 340); w1 = d.textlength("朱", font=f); w2 = d.textlength("々", font=f)
x = (W - w1 - w2) / 2
d.text((x, 330), "朱", font=f, fill=BLACK); d.text((x + w1, 330), "々", font=f, fill=SHU)
ctext(d, 900, "「々」は、同じ字を重ねるしるし。", F(SERIF, 52))
slides.append(im)

# 6
im, d = page(6)
im.paste(photo("tatami", 0.42, PW, PH, 1.04), (M, M))
ltext(d, M, 1100, ["200年の歴史を大切にしながら", "ぼくたちの色を、少しずつ重ねていきます。"], F(SERIF, 46), 74)
slides.append(im)

# 7
im, d = page(7)
im.paste(photo("tables", 0.35, PW, 560), (M, M))
d.text((M, 680), "古民家カフェ", font=F(SERIF, 52), fill=BLACK)
d.text((M - 4, 740), "朱々", font=F(SERIF, 150), fill=SHU)
d.text((M + 330, 850), "しゅしゅ", font=F(SANS, 40), fill=BLACK)
d.line([M, 960, W - M, 960], fill=BLACK, width=2)
rows = [("場所", "和歌山県岩出市・根来寺の前"), ("お店", "和を感じるランチと"), ("", "地元のフルーツのスイーツ"), ("開店", "2027年6月ごろの予定")]
for k, (a, b) in enumerate(rows):
    y = 995 + k * 62
    if a: d.text((M, y), a, font=F(SANS, 34), fill=SHU)
    d.text((M + 120, y), b, font=F(SANS, 34), fill=BLACK)
d.text((M, 1275), "開店までの毎日を、ここで残しています。", font=F(SANS, 34), fill=BLACK)
slides.append(im)

for i, s in enumerate(slides, 1):
    s.save(f"{OUT}/shushu_feed_v2_{i:02d}.jpg", quality=93)
