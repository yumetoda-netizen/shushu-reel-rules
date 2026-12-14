"""5本目 型B v4（フックを名乗り「和歌山県岩出市で古民家カフェをオープンする元看護師」に）。元はv3（箸で持ち上げる手元・パフェの素材を追加、使い回しをなくした）。元はv1：主役は岩出の朱々。「高野山で寺カフェをやっている人たちが、岩出にもつくる」が伝わる版.
コンセプト（田輪さん 12/14）：日々の喧騒を忘れる空間づくり／体にやさしい野菜中心のお料理
"""
import sys, os, subprocess, wave
import numpy as np
OUT = sys.argv[1]; STILLS = sys.argv[2:]
sys.argv = [sys.argv[0], "/dev/null"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shushu_05_seikeiin_render_v3 as V
R = V.R
from PIL import Image, ImageDraw

SHU = V.SHU
SZ = "/mnt/project-files/reel-system/seikeiin_sozai/"
UP = "/mnt/project-files/uploads/hearth/"
FOOT = "/home/claude/s5/footB3/"
CLIPS = {
    "h1": (SZ + "IMG_2953.mov", 0.25, 1.1),  # 抹茶をかける
    "h2": (SZ + "IMG_5638.mov", 0.1, 1.3),   # 精進御膳
    "h3": (SZ + "IMG_5843.mov", 1.5, 1.6),   # 外観
    "in": (SZ + "IMG_5789.mov", 0.4, 2.6),   # 畳の店内
    "a": (SZ + "IMG_5681.mov", 0.4, 2.6),    # 縁側
    "zen": (SZ + "IMG_5635.mov", 0.0, 2.4),  # 箸で持ち上げる手元
    "mapbg": (SZ + "IMG_5665.mov", 1.0, 2.3),  # 図解の背景：庭
    "k1": (UP + "f697040b-a5af-4169-a19e-0a3df8d0625e", 0.0, 3.0),  # 朱々 座敷
    "end": (SZ + "parfait_CB60B5DA.mov", 0.0, 3.0),  # 締め：パフェ
}
SCENES = [(0.0, 1.1, "h1"), (1.1, 2.4, "h2"), (2.4, 4.0, "h3"), (4.0, 6.6, "in"), (6.6, 9.2, "a"),
          (9.2, 11.8, "zen"), (11.8, 14.6, "map"), (14.6, 17.6, "k1"), (17.6, 21.0, "end")]
DUR = 21.0
GRADE = {"k1": ",colorbalance=rs=-0.06:gs=0.0:bs=0.07:rm=-0.05:bm=0.05:rh=-0.03:bh=0.03,eq=brightness=0.06:saturation=0.95"}

import math
def map2(lt):
    W, H = 1080, 1920
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img, "RGBA")
    pk = (300, 470); tx, ty = 790, 900
    d.polygon([(20, 900), (180, 620), pk, (450, 580), (640, 900)], fill=(255, 255, 255, 60), outline=(255, 255, 255, 200))
    d.line([(0, 902), (W, 902)], fill=(255, 255, 255, 150), width=4)
    d.polygon([(tx - 90, ty - 70), (tx, ty - 120), (tx + 90, ty - 70)], fill=(240, 236, 230, 255))
    d.rectangle([tx - 62, ty - 70, tx + 62, ty], fill=(240, 236, 230, 255))
    d.rectangle([tx - 20, ty - 46, tx + 20, ty], fill=(40, 30, 26, 255))
    def lab(cx, y, small, big, a=255):
        f1 = R.font(R.SANS, 40); f2 = R.font(R.SANS, 64)
        w1 = d.textlength(small, font=f1)
        d.rectangle([cx - w1 / 2 - 16, y, cx + w1 / 2 + 16, y + 60], fill=SHU + (a,))
        d.text((cx - w1 / 2, y + 4), small, font=f1, fill=(255, 255, 255, a))
        w2 = d.textlength(big, font=f2)
        d.text((cx - w2 / 2, y + 70), big, font=f2, fill=(255, 255, 255, a), stroke_width=4, stroke_fill=(0, 0, 0, a))
    lab(pk[0], pk[1] - 200, "1軒目", "高野山")
    if lt > 1.3:
        lab(tx, ty - 330, "2軒目", "岩出市", int(255 * min(1, (lt - 1.3) / 0.25)))
    p = R.ease(lt / 1.3); pts = []
    for i in range(61):
        u = i / 60 * p
        pts.append((pk[0] + (tx - pk[0]) * u, pk[1] + (ty - 130 - pk[1]) * u + math.sin(u * math.pi) * 120))
    d.line(pts, fill=SHU + (255,), width=12, joint="curve")
    x, y = pts[-1]; d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=SHU + (255,))
    d.ellipse([pk[0] - 14, pk[1] - 14, pk[0] + 14, pk[1] + 14], fill=(255, 255, 255, 255))
    return img

def prep():
    for k, (src, ss, d) in CLIPS.items():
        dd = FOOT + k
        if os.path.isdir(dd) and os.listdir(dd): continue
        os.makedirs(dd, exist_ok=True)
        vf = ("scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,"
              "eq=brightness=0.03:contrast=1.04:saturation=1.08") + GRADE.get(k, "")
        subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-i", src, "-t", str(d + 0.1), "-vf", vf,
                        "-q:v", "3", f"{dd}/%04d.jpg"], check=True)

def bg_at(t):
    for s, e, k in SCENES:
        if s <= t < e: break
    lt = t - s
    if k == "map":
        dd = FOOT + "mapbg"; n = len(os.listdir(dd))
        bg = Image.open(f"{dd}/{min(n, int(lt * 30 * 0.9) + 1):04d}.jpg").convert("RGB")
        bg = Image.fromarray((np.asarray(bg).astype(np.float32) * 0.38).astype(np.uint8))
        return Image.alpha_composite(bg.convert("RGBA"), map2(lt)).convert("RGB")
    dd = FOOT + k; n = len(os.listdir(dd))
    img = Image.open(f"{dd}/{min(n, int(lt * 30) + 1):04d}.jpg").convert("RGB")
    if k in ("end", "zen"):  # 素材が尽きたあとはゆっくり寄る
        z = 1.0 + 0.05 * lt / (e - s); cw, ch = int(1080 / z), int(1920 / z)
        x0, y0 = (1080 - cw) // 2, (1920 - ch) // 2
        img = img.crop((x0, y0, x0 + cw, y0 + ch)).resize((1080, 1920), Image.BILINEAR)
    return img

def draw_text(img, t):
    d = ImageDraw.Draw(img, "RGBA")
    if t < 4.0:   # フック：田輪さんのお気に入りの名乗り
        R.band(d, "和歌山県岩出市で", 640, size=44)
        R.title_block(d, ["古民家カフェを", "オープンする"], 760, t, [None, 1.1], size=96)
        if t >= 2.4:
            R.band(d, "元看護師", 1080, size=120, color=SHU, op=1.0, pad=24)
    elif t < 6.6:
        R.band(d, "寺カフェ成慶院", 640, size=50, alpha=R.fade(t, 4.0, 6.6))
        R.stamp(img, "実は高野山で", 820, t, 4.05, size=100, color=(0, 0, 0), op=0.55, out=6.6)
        R.desc_block(d, ["お寺のカフェも", "やっています"], 1080, t, 4.55, out=6.6)
    elif t < 9.2:
        R.title_block(d, ["忙しい毎日を", "ちょっと忘れる場所"], 760, t, [6.65, 6.95], size=100, out=9.2)
    elif t < 11.8:
        R.title_block(d, ["体をいたわる", "やさしいごはん"], 760, t, [9.25, 9.55], size=100, out=11.8)
    elif t < 14.6:
        R.desc_block(d, ["この想いのまま", "岩出にも"], 1080, t, 13.1, out=14.6)
    elif t < 17.6:
        R.band(d, "和歌山県岩出市・根来寺の前", 640, size=44, alpha=R.fade(t, 14.6, 17.6))
        R.band(d, "古民家カフェ朱々", 800, size=100, color=SHU, op=1.0, pad=24)
        R.desc_block(d, ["いま、つくっています"], 1080, t, 15.1, mode="type", out=17.6)
    else:
        R.title_block(d, ["一緒に行きたい人に", "送ってね"], 760, t, [17.65, 17.95], size=96)
    return img

def frame(t):
    return draw_text(bg_at(t).convert("RGB"), t).convert("RGB")

SFXDIR = "/mnt/project-files/reel-system/sfx_cc0/"
SR = 44100
def load(name):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SFXDIR + name + ".flac", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).copy()
    return x / (np.abs(x).max() + 1e-9)

def sfx(path):
    """録音系のCC0効果音（SFX Kit by Wyzowl）で組む。合成音は使わない."""
    import json
    sync = {k: v["sync"] for k, v in json.load(open(SFXDIR + "index.json")).items()}
    out = np.zeros(int(SR * (DUR + 1.5)), np.float32)
    cache = {}
    def add(t, name, db):
        if name not in cache: cache[name] = load(name)
        x = cache[name] * 10 ** (db / 20)
        i = max(0, int((t - sync.get(name, 0)) * SR)); j = min(len(out), i + len(x))
        out[i:j] += x[: j - i]
    for c, n in ((1.1, "foley-paper-slide"), (4.0, "whoosh-fast-soft"), (6.6, "whoosh-medium-soft"),
                 (9.2, "foley-paper-slide"), (11.8, "foley-fabric-slide"), (17.6, "whoosh-fast-soft")):
        add(c, n, -10)
    add(0.05, "foley-wood-touch", -8)
    add(1.15, "foley-wood-touch", -10)
    add(2.4, "impact-heavy-firm", -2)            # 高野山の寺カフェの人
    add(4.05, "impact-medium-firm", -6)          # 実は高野山で
    add(4.55, "foley-card-touch", -10)
    add(6.7, "tone-ding-mid", -22)               # 忙しい毎日を忘れる（ごく小さな鈴）
    add(9.3, "impact-light-firm", -10)
    add(11.9, "writing-pencil-draw", -12)
    add(13.15, "foley-card-touch", -10)
    add(14.6, "impact-medium-firm", -6); add(14.62, "tone-ding-mid", -18); add(15.15, "writing-pen-write", -14)
    add(17.7, "impact-light-firm", -8)
    out = out / (np.abs(out).max() + 1e-9) * 10 ** (-12 / 20)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out[: int(SR * (DUR + 0.5))] * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    prep()
    if STILLS:
        for ts in STILLS: frame(float(ts)).save(f"{OUT}_{ts}.jpg", quality=85)
        sys.exit()
    tmpv = "/home/claude/s5/silentB4.mp4"; tmpa = "/home/claude/s5/sfxB4.wav"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-",
                          "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-an", tmpv], stdin=subprocess.PIPE)
    for i in range(int(round(DUR * 30))): p.stdin.write(frame(i / 30).tobytes())
    p.stdin.close(); p.wait()
    sfx(tmpa)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmpv, "-i", tmpa, "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-shortest", "-movflags", "+faststart", OUT], check=True)
