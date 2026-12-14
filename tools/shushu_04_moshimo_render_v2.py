"""4本目 v2：もしも和歌山県岩出市がなかったら（3D地図版）
地図データ：国土地理院「地球地図日本」(jpn-atlas)
"""
import subprocess, sys, math, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
SERIF = "/home/claude/fonts/pkg_expo-google-fonts-noto-serif-jp-0.4.4/700Bold/NotoSerifJP_700Bold.ttf"
SANS = "/home/claude/fonts/pkg_expo-google-fonts-noto-sans-jp-0.4.4/700Bold/NotoSansJP_700Bold.ttf"
SHU = (217, 69, 43); WHITE = (255, 255, 255)
FOOT = "/home/claude/b4/foot"
fc = {}
def font(p, s):
    if (p, s) not in fc: fc[(p, s)] = ImageFont.truetype(p, s)
    return fc[(p, s)]
def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def eio(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k

# ---------------- geo ----------------
G = "/home/claude/geo/"
def rings(g):
    return [g["coordinates"][0]] if g["type"] == "Polygon" else [c[0] for c in g["coordinates"]]
def load(fn, keep=None):
    out = []
    for f in json.load(open(G + fn))["features"]:
        if keep and not keep(f["id"]): continue
        for r in rings(f["geometry"]):
            a = np.array(r, np.float32)
            out.append((f["id"], a, a[:, 0].min(), a[:, 0].max(), a[:, 1].min(), a[:, 1].max()))
    return out
PREF = load("pref.json")
MUNI = load("muni.json", lambda i: i[:2] in ("27", "29", "30"))
IW = [p for p in MUNI if p[0] == "30209"][0][1]
IWC = (float(IW[:, 0].mean()), float(IW[:, 1].mean()))
x0, x1, y0, y1 = IW[:, 0].min(), IW[:, 0].max(), IW[:, 1].min(), IW[:, 1].max()
# 根来寺：市の北東寄り（おおよそ）／岩出橋：市の南端・西寄り（おおよそ）
NEGORO = (float(lerp(x0, x1, 0.66)), float(lerp(y0, y1, 0.30)))
BRIDGE = (float(lerp(x0, x1, 0.38)), float(y1 - 0.05))
def cen(code):
    pts = np.concatenate([p[1] for p in load("muni.json", lambda i: i == code)])
    return (float(pts[:, 0].mean()), float(pts[:, 1].mean()))
PLACES = {"wajima": cen("17204"), "kuroe": cen("30202"), "tane": cen("46213"), "hase": cen("29206"), "kyoto": cen("26100")}

# ---------------- camera / projection ----------------
TILT = math.radians(38); D = 1700; Y0 = 560
def proj(pts, cam):
    cx, cy, s = cam
    u = (pts[:, 0] - cx) * s; v = (pts[:, 1] - cy) * s
    y3 = v * math.cos(TILT); z = v * math.sin(TILT)
    f = D / (D + z)
    return np.stack([540 + u * f, Y0 + y3 * f], 1), f
def P(pt, cam):
    a, f = proj(np.array([pt], np.float32), cam); return float(a[0, 0]), float(a[0, 1]), float(f[0])

def sea():
    a = np.linspace(0, 1, H)[:, None, None]
    arr = np.array((44, 96, 132), np.float32) * (1 - a) + np.array((22, 54, 84), np.float32) * a
    return Image.fromarray(np.repeat(arr, W, axis=1).astype(np.uint8)).convert("RGBA")
SEA = sea()

def draw_map(cam, iwade_state=("glow", 0.0), lift=0.0):
    img = SEA.copy(); d = ImageDraw.Draw(img, "RGBA")
    cx, cy, s = cam
    span_x = 1300 / s; span_y = 2600 / s
    detail = s > 25
    polys = MUNI if detail else PREF
    if detail:  # background prefectures first (outside 27/29/30)
        for pid, a, ax0, ax1, ay0, ay1 in PREF:
            if pid in ("27", "29", "30"): continue
            if ax1 < cx - span_x or ax0 > cx + span_x or ay1 < cy - span_y * 0.6 or ay0 > cy + span_y: continue
            q, _ = proj(a, cam); d.polygon([tuple(p) for p in q], fill=(98, 130, 88, 255), outline=(255, 255, 255, 50))
    for pid, a, ax0, ax1, ay0, ay1 in polys:
        if ax1 < cx - span_x or ax0 > cx + span_x or ay1 < cy - span_y * 0.6 or ay0 > cy + span_y: continue
        if pid == "30209": continue
        q, _ = proj(a, cam)
        fill = (132, 168, 104, 255) if (pid[:2] == "30") else (98, 130, 88, 255)
        d.polygon([tuple(p) for p in q], fill=fill, outline=(255, 255, 255, 70 if detail else 55))
    # Wakayama prefecture outline stronger
    for pid, a, *_ in PREF:
        if pid == "30":
            q, _ = proj(a, cam); d.line([tuple(p) for p in q] + [tuple(q[0])], fill=(255, 255, 255, 150), width=3)
    # Iwade
    q, f = proj(IW, cam); pts = [tuple(p) for p in q]
    mode, k = iwade_state
    if mode == "glow":
        g = 0.5 + 0.5 * math.sin(k * 10)
        d.polygon(pts, fill=SHU + (int(200 + 55 * g),), outline=(255, 255, 255, 255))
    elif mode == "lift":     # 朱色の岩出が、穴の中へ沈んで消える（下方向）
        HOLE = (10, 22, 34, 255)
        d.polygon(pts, fill=HOLE, outline=(255, 255, 255, 160))
        mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).polygon(pts, fill=255)
        h = 26 * ease(k / 0.25) + 520 * max(0, k - 0.25) ** 1.7
        alpha = 1 - ease(max(0, k - 0.35) / 0.6)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        dark = 1 - 0.55 * ease(k / 0.8)
        dl.polygon([(x, y + h) for x, y in pts], fill=tuple(int(c * dark) for c in SHU) + (int(255 * alpha),))
        lay.putalpha(Image.composite(lay.getchannel("A"), Image.new("L", (W, H), 0), mask))
        img.alpha_composite(lay); d = ImageDraw.Draw(img, "RGBA")
        wall = min(h, 46)  # 穴のふちの壁（深さ）
        for step in range(0, int(wall), 3):
            d.line([(x, y + step) for x, y in pts[: len(pts) // 2 + 2]], fill=(60, 78, 56, 255), width=3)
        d.line(pts + [pts[0]], fill=(255, 255, 255, 200), width=3)
    elif mode == "hole":
        d.polygon(pts, fill=(10, 22, 34, 255))
        for step in range(0, 46, 3):
            d.line([(x, y + step) for x, y in pts[: len(pts) // 2 + 2]], fill=(60, 78, 56, 255), width=3)
        for i in range(len(pts)):  # dashed outline
            if i % 2 == 0: d.line([pts[i], pts[(i + 1) % len(pts)]], fill=(255, 255, 255, 200), width=4)
    return img

# ---------------- text (same rules as 1〜3本目) ----------------
def serif_block(img, lines, y, size=86, alpha=1.0, dys=None, band=True, scale=1.0, colors=None):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    lh = size * 1.22; ws = [d.textlength(l, font=font(SERIF, size)) for l in lines]
    if band:
        bw = max(ws) + 56
        d.rectangle([(W - bw) / 2, y - 26, (W + bw) / 2, y + lh * (len(lines) - 1) + size * 1.18 + 26], fill=(0, 0, 0, int(140 * (alpha if not isinstance(alpha, list) else max(alpha)))))
    for i, l in enumerate(lines):
        dy = dys[i] if dys else 0
        sz = int(size * scale)
        f = font(SERIF, sz); tw = d.textlength(l, font=f)
        a = alpha if not isinstance(alpha, list) else alpha[i]
        col = (colors[i] if colors else WHITE)
        lay2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay2).text(((W - tw) / 2, y + i * lh + dy - (sz - size) / 2), l, font=f, fill=col + (255,), stroke_width=5, stroke_fill=(0, 0, 0, 255))
        if a < 1: lay2.putalpha(lay2.getchannel("A").point(lambda v: int(v * a)))
        lay.alpha_composite(lay2)
    img.alpha_composite(lay)

def band(img, s, y, size=50, grow=1.0, color=(0, 0, 0, 140), pad=26, alpha=1.0, fsize=None):
    f = font(SANS, size)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    tw = d.textlength(s, font=f); bw = (tw + pad * 2) * ease(grow)
    d.rectangle([(W - bw) / 2, y - pad * 0.7, (W + bw) / 2, y + size * 1.2 + pad * 0.7], fill=color[:3] + (int(color[3] * alpha),))
    if grow >= 1: d.text(((W - tw) / 2, y), s, font=f, fill=WHITE + (int(255 * alpha),))
    img.alpha_composite(lay)

def pin(img, x, y, label, alpha=1.0, gray=0.0, size=40, below=False, dx=0):
    d = ImageDraw.Draw(img, "RGBA")
    c = tuple(int(lerp(SHU[i], 120, gray)) for i in range(3)) + (int(255 * alpha),)
    d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=c, outline=(255, 255, 255, int(255 * alpha)), width=4)
    d.line([(x, y - 14), (x, y - 70)], fill=(255, 255, 255, int(220 * alpha)), width=4)
    f = font(SANS, size); tw = d.textlength(label, font=f)
    ly = y - 70 - size * 1.3
    if dx: d.line([(x, y - 70), (x + dx, y - 70)], fill=(255, 255, 255, int(220 * alpha)), width=4); x = x + dx
    d.rectangle([x - tw / 2 - 16, ly - 6, x + tw / 2 + 16, ly + size * 1.25], fill=c[:3] + (int(230 * alpha),))
    d.text((x - tw / 2, ly), label, font=f, fill=(255, 255, 255, int(255 * alpha)))

def arc(img, a, b, p, alpha=1.0, gray=0.0, lift=0.25):
    """a→b に弧を描く（p:0..1 の伸び具合）"""
    d = ImageDraw.Draw(img, "RGBA")
    (ax, ay), (bx, by) = a, b
    mx, my = (ax + bx) / 2, (ay + by) / 2 - math.hypot(bx - ax, by - ay) * lift
    n = 40; m = max(2, int(n * ease(p)))
    pts = [((1 - t) ** 2 * ax + 2 * (1 - t) * t * mx + t * t * bx, (1 - t) ** 2 * ay + 2 * (1 - t) * t * my + t * t * by) for t in [i / n for i in range(m + 1)]]
    c = tuple(int(lerp(255, 120, gray)) for _ in range(3)) + (int(235 * alpha),)
    d.line(pts, fill=c, width=7)
    if p >= 1:
        d.ellipse([bx - 12, by - 12, bx + 12, by + 12], fill=c)

def foot(name, t0, t1, t, zoom=(1.0, 1.06), still=False):
    files = sorted(os.listdir(f"{FOOT}/{name}"))
    fn = files[0] if still else files[min(len(files) - 1, int((t - t0) * FPS))]
    im = Image.open(f"{FOOT}/{name}/{fn}").convert("RGB")
    z = zoom[0] + (zoom[1] - zoom[0]) * (t - t0) / (t1 - t0)
    w2, h2 = int(W * z), int(H * z)
    im = im.resize((w2, h2), Image.LANCZOS).crop(((w2 - W) // 2, (h2 - H) // 2, (w2 - W) // 2 + W, (h2 - H) // 2 + H))
    return im.convert("RGBA")

def vanish(img, lt, t0=1.7):
    """消える：朱帯が出る"""
    if lt > t0:
        q = ease((lt - t0) / 0.2)
        band(img, "消える", 1210, size=54, color=SHU + (255,), pad=18, alpha=q)

# ---------------- timeline ----------------
IWZ = (IWC[0], IWC[1], 230.0)
def camlerp(c1, c2, k):
    k = eio(k)
    s = math.exp(lerp(math.log(c1[2]), math.log(c2[2]), k))
    return (lerp(c1[0], c2[0], k), lerp(c1[1], c2[1], k), s)
CAM_JP = (330.0, 360.0, 3.2)
CAM_KANSAI = (IWC[0], IWC[1], 14.0)
NEG_CAM = (NEGORO[0], NEGORO[1] + 0.25, 420.0)
CAM_WAJ = ((NEGORO[0] + PLACES["wajima"][0]) / 2, (NEGORO[1] + PLACES["wajima"][1]) / 2 + 25, 6.5)
CAM_TANE = ((NEGORO[0] + PLACES["tane"][0]) / 2, (NEGORO[1] + PLACES["tane"][1]) / 2 + 20, 4.6)
CAM_NARA = ((NEGORO[0] + PLACES['kyoto'][0]) / 2 + 2, (NEGORO[1] + PLACES['kyoto'][1]) / 2 + 3, 16.0)

S = dict(i1=4.1, i2=6.6, tr=9.1, i3=11.1, i4=13.6, i5=16.1, i6=18.6, h1=21.1, h2=23.1, cl=25.1, end=28.1)
DUR = S["end"]

def frame(t):
    # ---- hook ----
    if t < S["i1"]:
        if t < 1.1:
            cam = camlerp(CAM_KANSAI, IWZ, t / 1.0)
            img = draw_map(cam, ("glow", t))
            sc = 1.3 - 0.3 * ease(t / 0.22)
            serif_block(img, ["もしも和歌山県岩出市が"], 830, size=84, scale=sc)
        elif t < 2.4:
            lt = t - 1.1
            cam = camlerp(IWZ, (IWC[0], IWC[1], 260), lt / 1.3)
            img = draw_map(cam, ("lift", lt / 1.3))
            p = ease(lt / 0.3)
            serif_block(img, ["もしも和歌山県岩出市が", "なかったら？"], 830, size=84, alpha=[1, p], dys=[0, 36 * (1 - p)])
        else:
            lt = t - 2.4
            img = draw_map((IWC[0], IWC[1], 260 + 20 * lt), ("hole", 0))
            serif_block(img, ["もしも和歌山県岩出市が", "なかったら？"], 830, size=84)
            band(img, "起こること", 1110, size=70, color=SHU + (255,), pad=20)
        return img
    # ---- items on the map ----
    def item(lt, num, title, sub, kind):
        return lt
    if t < S["tr"]:
        first = t < S["i2"]
        lt = t - (S["i1"] if first else S["i2"])
        if first:
            cam = camlerp((IWC[0], IWC[1], 300), (BRIDGE[0], BRIDGE[1] - 0.3, 330), lt / 2.5)
            img = draw_map(cam, ("hole", 0))
            x, y, _ = P(BRIDGE, cam)
            gray = ease((lt - 1.6) / 0.4)
            pin(img, x, y, "岩出橋", alpha=ease(lt / 0.25) * (1 - 0.6 * gray), gray=gray)
            serif_block(img, ["①岩出橋の渋滞"], 830, size=86, alpha=ease(lt / 0.3), dys=[36 * (1 - ease(lt / 0.3))])
            if lt > 0.4: band(img, "それは、うれしい", 1040, grow=(lt - 0.4) / 0.3)
        else:
            cam = camlerp((IWC[0], IWC[1], 330), (IWC[0], IWC[1], 200), lt / 2.5)
            img = draw_map(cam, ("hole", 0))
            x, y, _ = P(IWC, cam)
            gray = ease((lt - 1.6) / 0.4)
            pin(img, x, y, "金メダリストのふるさと", alpha=ease(lt / 0.25) * (1 - 0.6 * gray), gray=gray, size=36)
            n = int(lt * 20) + 1; title = "②金メダリストのふるさと"
            serif_block(img, [title[:n]], 830, size=82)
            if lt > 0.5: band(img, "スケボー金・四十住さくら選手の町", 1040, grow=(lt - 0.5) / 0.3)
        vanish(img, lt)
        return img
    if t < S["i3"]:  # transition to Negoro-ji
        lt = t - S["tr"]
        cam = camlerp((IWC[0], IWC[1], 200), NEG_CAM, lt / 2.0)
        img = draw_map(cam, ("hole", 0))
        x, y, _ = P(NEGORO, cam)
        pin(img, x, y, "根来寺", alpha=ease(lt / 0.3), size=48)
        p = ease(lt / 0.3)
        serif_block(img, ["そして、", "根来寺も"], 800, size=92, alpha=[p, ease((lt - 0.25) / 0.3)], dys=[36 * (1 - p), 36 * (1 - ease((lt - 0.25) / 0.3))])
        return img
    if t < S["i6"]:
        if t < S["i4"]:
            lt = t - S["i3"]; cam = camlerp(NEG_CAM, CAM_WAJ, lt / 0.9); targets = [("wajima", "輪島"), ("kuroe", "黒江")]
            title, sub = "③赤い漆器「根来塗」", "輪島や黒江に技が伝わったとも"
        elif t < S["i5"]:
            lt = t - S["i4"]; cam = camlerp(CAM_WAJ, CAM_TANE, lt / 0.9); targets = [("tane", "種子島")]
            title, sub = "③鉄砲をいち早くつくった町".replace("③", "④"), "種子島の鉄砲を根来で再現"
        else:
            lt = t - S["i5"]; cam = camlerp(CAM_TANE, CAM_NARA, lt / 0.9); targets = [("hase", "長谷寺"), ("kyoto", "智積院")]
            title, sub = "⑤長谷寺と智積院のルーツ", "奈良と京都の大きなお寺のはじまり"
        img = draw_map(cam, ("hole", 0))
        gray = ease((lt - 1.6) / 0.4)
        nx, ny, _ = P(NEGORO, cam)
        for j, (key, lab) in enumerate(targets):
            tx, ty, _ = P(PLACES[key], cam)
            a, b = ((tx, ty), (nx, ny)) if key == "tane" else ((nx, ny), (tx, ty))
            arc(img, a, b, (lt - 0.5 - 0.2 * j) / 0.6, alpha=1 - 0.6 * gray, gray=gray)
            if lt > 0.9 + 0.2 * j:
                pin(img, tx, ty, lab, alpha=(1 - 0.6 * gray) * ease((lt - 0.9 - 0.2 * j) / 0.2), gray=gray, size=36, dx=(-150 if key == "kuroe" else 0))
        pin(img, nx, ny, "根来寺", alpha=1 - 0.6 * gray, gray=gray, size=36)
        if t < S["i4"] or t >= S["i5"]:
            p = ease(lt / 0.3); serif_block(img, [title], 830, size=82, alpha=p, dys=[36 * (1 - p)])
        else:
            serif_block(img, [title[: int(lt * 20) + 1]], 830, size=82)
        if lt > 0.4: band(img, sub, 1040, grow=(lt - 0.4) / 0.3)
        vanish(img, lt)
        return img
    if t < S["h1"]:  # ⑥ tower
        lt = t - S["i6"]
        cam = camlerp(CAM_NARA, (NEGORO[0], NEGORO[1] + 0.2, 520), lt / 1.0)
        img = draw_map(cam, ("hole", 0))
        x, y, _ = P(NEGORO, cam)
        gray = ease((lt - 1.6) / 0.4)
        pin(img, x, y, "国宝の大塔", alpha=1 - 0.6 * gray, gray=gray, size=44)
        n = int(lt * 20) + 1; title = "⑥鉄砲の跡が残る国宝の塔"
        serif_block(img, [title[:n]], 830, size=80)
        if lt > 0.5: band(img, "440年前の戦いで焼け残った", 1040, grow=(lt - 0.5) / 0.3)
        vanish(img, lt)
        return img
    # ---- into the house ----
    if t < S["h2"]:
        lt = t - S["h1"]
        if lt < 0.8:
            cam = camlerp((NEGORO[0], NEGORO[1] + 0.2, 520), (NEGORO[0], NEGORO[1] + 0.02, 3000), lt / 0.8)
            img = draw_map(cam, ("hole", 0))
            x, y, _ = P(NEGORO, cam); pin(img, x, y, "その門前", size=48)
            k = ease((lt - 0.5) / 0.3)
            if k > 0:
                f = foot("tatami", S["h1"], S["h2"], t); f.putalpha(int(255 * k)); img.alpha_composite(f)
        else:
            img = foot("tatami", S["h1"], S["h2"], t)
        p = ease(lt / 0.3); p2 = ease((lt - 0.25) / 0.3)
        serif_block(img, ["その門前の", "築200年の古民家で"], 800, size=90, alpha=[p, p2], dys=[36 * (1 - p), 36 * (1 - p2)])
        return img
    if t < S["cl"]:
        lt = t - S["h2"]
        img = foot("doma", S["h2"], S["cl"], t, zoom=(1.0, 1.05))
        p = ease(lt / 0.3)
        serif_block(img, ["古民家カフェを", "つくっています"], 780, size=90, alpha=p, dys=[36 * (1 - p)] * 2)
        if lt > 0.5:
            sc = 1.3 - 0.3 * ease((lt - 0.5) / 0.22)
            f = font(SANS, int(76 * sc)); d = ImageDraw.Draw(img, "RGBA"); s = "元看護師"; tw = d.textlength(s, font=f)
            d.rectangle([(W - tw) / 2 - 24, 1060, (W + tw) / 2 + 24, 1060 + 76 * 1.25 + 20], fill=SHU + (255,))
            d.text(((W - tw) / 2, 1068 - (76 * sc - 76) / 2), s, font=f, fill=WHITE)
        return img
    lt = t - S["cl"]
    img = foot("close", S["cl"], DUR, t, zoom=(1.04, 1.0))
    p = ease(lt / 0.3); p2 = ease((lt - 0.3) / 0.3)
    serif_block(img, ["岩出になかったら困るもの", "ほかにある？"], 780, size=82, alpha=[p, max(0, p2)], dys=[36 * (1 - p), 36 * (1 - max(0, p2))])
    if lt > 0.9: band(img, "コメントで教えてください", 1060, grow=(lt - 0.9) / 0.3)
    return img

if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        for s in sys.argv[2:]: frame(float(s)).convert("RGB").save(f"{out}_{s}.jpg", quality=85)
        sys.exit()
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-an", out], stdin=subprocess.PIPE)
    for k in range(int(DUR * FPS)): p.stdin.write(frame(k / FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait(); print("DUR", DUR)
