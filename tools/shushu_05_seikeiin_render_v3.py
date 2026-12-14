"""5本目：成慶院とのつながり（自己紹介）本番素材版 v3（成慶院の素材5本を反映）.
使い方: python3 shushu_05_seikeiin_render.py OUT.mp4 [still秒 ...]
素材: /home/claude/s5/foot/<名前>/0001.jpg... に場面ごとの連番を置く（下の prep() が作る）。
成慶院の場面（4〜6）は素材待ちのため仮画面。
"""
import subprocess, sys, os, math, wave
import numpy as np
OUT = sys.argv[1]
STILLS = sys.argv[2:]
sys.argv = [sys.argv[0], "/dev/null"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageDraw, ImageFilter

W, H, FPS = 1080, 1920, 30
SHU = R.SHU
UP = "/mnt/project-files/uploads/hearth/"
FOOTDIR = "/home/claude/s5/foot3/"
# name: (source, start, duration)
CLIPS = {
    "s1": ("f697040b-a5af-4169-a19e-0a3df8d0625e", 0.0, 1.1),
    "s2": ("c9ad574e-c185-468f-b572-f1e4f72d801e", 0.0, 1.3),
    "s3": ("f7b7e893-fec4-4480-a3e2-36a9b6e3eaa9", 0.5, 1.7),
    "p4": ("/mnt/project-files/reel-system/seikeiin_sozai/IMG_5843.mov", 1.2, 2.3),
    "p5": ("/mnt/project-files/reel-system/seikeiin_sozai/IMG_5789.mov", 0.6, 2.5),
    "p6": ("/mnt/project-files/reel-system/seikeiin_sozai/IMG_5658.mov", 0.2, 2.5),
    "p7": ("/mnt/project-files/reel-system/seikeiin_sozai/IMG_5665.mov", 0.5, 2.6),
    "p8": ("/mnt/project-files/reel-system/seikeiin_sozai/IMG_5681.mov", 0.6, 2.0),
    "s8": ("f697040b-a5af-4169-a19e-0a3df8d0625e", 1.2, 3.0),
    "s9": ("8f978e57-124e-4a1c-b450-83168e62843d", 0.5, 2.7),
    "s10": ("c9ad574e-c185-468f-b572-f1e4f72d801e", 1.4, 3.5),
}
SCENES = [(0.0, 1.1, "s1"), (1.1, 2.4, "s2"), (2.4, 4.1, "s3"), (4.1, 6.4, "p4"), (6.4, 8.9, "p5"),
          (8.9, 11.4, "p6"), (11.4, 14.0, "p7"), (14.0, 16.0, "p8"), (16.0, 19.6, "map"), (19.6, 22.3, "s9"), (22.3, 25.8, "s10")]
DUR = 25.8

def prep():
    for k, (src, ss, d) in CLIPS.items():
        dd = FOOTDIR + k
        if os.path.isdir(dd) and os.listdir(dd): continue
        os.makedirs(dd, exist_ok=True)
        vf = ("scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,"
              "eq=brightness=0.05:contrast=1.04:saturation=1.08")
        subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-i", src if src.startswith("/") else UP + src, "-t", str(d + 0.1), "-vf", vf,
                        "-q:v", "3", f"{dd}/%04d.jpg"], check=True)

PH = {}
def ph(k):
    if k not in PH:
        lab, tone = {"p4": ("成慶院：お寺の門か外観", (70, 58, 46)),
                     "p5": ("成慶院：畳の店内の広い画", (96, 78, 58)),
                     "p6": ("成慶院：庭か廊下（宿坊らしさ）", (66, 72, 58)),
                     "p7": ("成慶院：精進おでんか御膳", (60, 44, 36)),
                     "p8": ("成慶院：パフェの寄り", (88, 60, 52))}[k]
        PH[k] = R.placeholder(lab + "（素材待ち）", tone)
    return PH[k]

def mapscene(lt):
    img = Image.new("RGB", (W, H), (14, 12, 12)); d = ImageDraw.Draw(img, "RGBA")
    # mountain (高野山) upper-left
    pk = (330, 470)
    d.polygon([(40, 900), (200, 600), pk, (470, 560), (640, 900)], fill=(48, 44, 42))
    d.polygon([(260, 900), (420, 640), (560, 700), (760, 900)], fill=(36, 33, 32))
    # foothill line + temple mark (根来寺) lower-right
    d.rectangle([0, 900, W, 904], fill=(80, 74, 70))
    tx, ty = 800, 900
    d.polygon([(tx - 90, ty - 70), (tx, ty - 120), (tx + 90, ty - 70)], fill=(230, 226, 220))
    d.rectangle([tx - 62, ty - 70, tx + 62, ty], fill=(230, 226, 220))
    d.rectangle([tx - 20, ty - 46, tx + 20, ty], fill=(14, 12, 12))
    f = R.font(R.SANS, 62)
    d.text((pk[0] - d.textlength("高野山", font=f) / 2, pk[1] - 100), "高野山", font=f, fill=(255, 255, 255))
    if lt > 1.5:
        a = int(255 * min(1, (lt - 1.5) / 0.25))
        d.text((tx - d.textlength("根来寺", font=f) / 2 + 40, ty - 230), "根来寺", font=f, fill=(255, 255, 255, a))
    # 朱 path from summit to temple (drawn progressively)
    p = R.ease(lt / 1.5)
    pts = []
    for i in range(61):
        u = i / 60 * p
        x = pk[0] + (tx - pk[0]) * u
        y = pk[1] + (ty - 130 - pk[1]) * u + math.sin(u * math.pi) * 120
        pts.append((x, y))
    if len(pts) > 1: d.line(pts, fill=SHU + (255,), width=12, joint="curve")
    x, y = pts[-1]; d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=SHU + (255,))
    d.ellipse([pk[0] - 14, pk[1] - 14, pk[0] + 14, pk[1] + 14], fill=(255, 255, 255))
    return img

def bg_at(t):
    for s, e, k in SCENES:
        if s <= t < e: break
    lt = t - s
    if k in CLIPS:
        dd = FOOTDIR + k; n = len(os.listdir(dd))
        return Image.open(f"{dd}/{min(n, int(lt * 30) + 1):04d}.jpg").convert("RGB")
    if k == "map": return mapscene(lt)
    z = 1.0 + 0.06 * lt / (e - s)
    img = ph(k); cw, ch = int(W / z), int(H / z)
    x0, y0 = (W - cw) // 2, (H - ch) // 2
    return img.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.BILINEAR)

def draw_text(img, t):
    d = ImageDraw.Draw(img, "RGBA")
    if t < 4.1:  # hook: small band -> mincho 2 lines -> 朱 band
        R.band(d, "和歌山県岩出市で", 640, size=44)
        R.title_block(d, ["古民家カフェを", "オープンする"], 760, t, [0.0, 1.1], size=96)
        if t >= 2.4:
            R.band(d, "元看護師", 1080, size=120, color=SHU, op=1.0, pad=24)
    elif t < 6.4:
        R.stamp(img, "実はもう1軒", 820, t, 4.15, size=100, out=6.4)
        R.desc_block(d, ["お寺の中で", "カフェをやっています"], 1080, t, 4.6, out=6.4)
    elif t < 8.9:
        R.band(d, "場所は高野山", 640, size=50, alpha=R.fade(t, 6.4, 8.9))
        R.stamp(img, "高野山で初めて", 820, t, 6.45, size=96, color=(0, 0, 0), op=0.55, out=8.9)
        R.desc_block(d, ["お寺の中でランチができる", "カフェです"], 1080, t, 6.95, out=8.9)
    elif t < 11.4:
        R.desc_block(d, ["武田信玄ゆかりのお寺", "元は宿坊（お寺の宿）"], 1000, t, 8.95, mode="type", out=11.4, starts=[0, 0.6])
    elif t < 14.0:
        R.title_block(d, ["寺カフェ成慶院"], 780, t, [11.45], size=100, out=14.0)
        R.desc_block(d, ["精進料理と", "和歌山のフルーツのパフェ"], 1080, t, 12.1, out=14.0)
    elif t < 16.0:
        R.desc_block(d, ["お庭を眺めながら"], 1080, t, 14.05, out=16.0)
    elif t < 19.6:
        if t < 17.9:
            R.desc_block(d, ["根来寺も、もとは", "高野山から分かれたお寺"], 1060, t, 16.2, out=17.9)
        else:
            R.title_block(d, ["山の上のお寺から", "ふもとのお寺の前へ"], 1040, t, [17.9, 18.25], out=19.6)
    elif t < 22.3:
        R.title_block(d, ["古民家カフェ朱々"], 780, t, [19.65], size=100, out=22.3)
        R.desc_block(d, ["ここも、ほっとできる場所に"], 1080, t, 20.2, out=22.3)
    else:
        bot = R.title_block(d, ["山の上とふもと", "行ってみたいのは？"], 720, t, [22.35, 22.65])
        R.desc_block(d, ["コメントで教えてください"], bot + 70, t, 23.4)
    return img

def frame(t):
    return draw_text(bg_at(t).convert("RGB"), t).convert("RGB")

def sfx(path):
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx.py")).read()
    src = src.split("# --- timeline ---")[0].replace("DUR = 26.0", "DUR = 26.3")
    g = {"sys": sys}; exec(src, g); add = g["add"]
    add(0.0, g["pop"](), 0.35)
    for c in (1.1, 2.4, 4.1, 6.4, 8.9, 11.4, 14.0, 16.0, 19.6, 22.3):
        add(c - 0.175, g["whoosh"](), 0.10)
    add(2.4, g["thump"](), 0.40)
    add(4.15, g["thump"](), 0.40)
    add(4.6, g["pop"](900, 500, 0.05), 0.12)
    add(6.45, g["thump"](), 0.32); add(6.95, g["pop"](900, 500, 0.05), 0.12)
    for k in range(0, 22, 2): add(8.95 + k / 20, g["tick"](), 0.05)
    add(11.45, g["bell"](), 0.12)
    add(14.05, g["pop"](620, 240), 0.25)
    for tt in (16.0, 16.7): add(tt, g["brush"](), 0.22)
    add(17.5, g["pop"](), 0.30)
    add(19.65, g["ping"](), 0.07)
    add(22.4, g["pop"](), 0.30); add(22.7, g["pop"](620, 240), 0.30)
    out = g["out"]; out = out / (np.abs(out).max() + 1e-9) * 10 ** (-12 / 20)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(g["SR"]); w.writeframes((out * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    prep()
    if STILLS:
        for ts in STILLS: frame(float(ts)).save(f"{OUT}_{ts}.jpg", quality=85)
        sys.exit()
    tmpv = "/home/claude/s5/silent.mp4"; tmpa = "/home/claude/s5/sfx.wav"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-an", tmpv], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    sfx(tmpa)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmpv, "-i", tmpa, "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-shortest", "-movflags", "+faststart", OUT], check=True)
