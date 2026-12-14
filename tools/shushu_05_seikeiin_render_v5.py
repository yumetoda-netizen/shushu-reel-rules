"""5本目 v5：バズ要素の検証を反映した版（約20.8秒）.
- 冒頭を「看護師をやめて／お寺の中で／カフェを始めた」（表紙と同じ言葉）に。成慶院の画から始める
- 名乗り（岩出で古民家カフェ）は後半に移す（引き継ぎメモ：名乗りは2〜3場面目以降）
- 保存の理由として値段（精進御膳3,000円）を補足で出す
- 図解は3.0秒に短縮、「お庭を眺めながら」の場面は削除
使い方: python3 shushu_05_seikeiin_render_v5.py OUT.mp4 [still秒 ...]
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
FOOT = "/home/claude/s5/foot5/"
CLIPS = {
    "h1": (SZ + "IMG_5665.mov", 1.1, 1.2),   # 窓から庭
    "h2": (SZ + "IMG_5789.mov", 0.4, 1.3),   # 畳の店内
    "h3": (SZ + "IMG_5843.mov", 1.5, 1.5),   # 外観
    "a": (SZ + "IMG_5681.mov", 0.4, 2.5),    # 縁側
    "b": (SZ + "IMG_5658.mov", 0.2, 2.5),    # 石仏
    "c": (SZ + "IMG_5789.mov", 1.9, 2.6),    # 畳の店内（別の位置）
    "k1": (UP + "f697040b-a5af-4169-a19e-0a3df8d0625e", 0.0, 2.7),  # 朱々 座敷
    "k2": (UP + "c9ad574e-c185-468f-b572-f1e4f72d801e", 1.4, 3.5),  # 朱々 テーブル席
}
SCENES = [(0.0, 1.2, "h1"), (1.2, 2.5, "h2"), (2.5, 4.0, "h3"), (4.0, 6.5, "a"), (6.5, 9.0, "b"),
          (9.0, 11.6, "c"), (11.6, 14.6, "map"), (14.6, 17.3, "k1"), (17.3, 20.8, "k2")]
DUR = 20.8

def prep():
    for k, (src, ss, d) in CLIPS.items():
        dd = FOOT + k
        if os.path.isdir(dd) and os.listdir(dd): continue
        os.makedirs(dd, exist_ok=True)
        vf = ("scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,"
              "eq=brightness=0.03:contrast=1.04:saturation=1.08")
        subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-i", src, "-t", str(d + 0.1), "-vf", vf,
                        "-q:v", "3", f"{dd}/%04d.jpg"], check=True)

def bg_at(t):
    for s, e, k in SCENES:
        if s <= t < e: break
    lt = t - s
    if k == "map": return V.mapscene(lt)
    dd = FOOT + k; n = len(os.listdir(dd))
    return Image.open(f"{dd}/{min(n, int(lt * 30) + 1):04d}.jpg").convert("RGB")

def draw_text(img, t):
    d = ImageDraw.Draw(img, "RGBA")
    if t < 4.0:   # フック：明朝2行 → 朱帯（フェードなし）
        R.title_block(d, ["看護師をやめて", "お寺の中で"], 740, t, [None, 1.2], size=100)
        if t >= 2.5:
            R.band(d, "カフェを始めました", 1080, size=96, color=SHU, op=1.0, pad=24)
    elif t < 6.5:
        R.band(d, "場所は高野山", 640, size=50, alpha=R.fade(t, 4.0, 6.5))
        R.stamp(img, "高野山で初めて", 820, t, 4.05, size=96, color=(0, 0, 0), op=0.55, out=6.5)
        R.desc_block(d, ["お寺の中でランチができる", "カフェです"], 1080, t, 4.55, out=6.5)
    elif t < 9.0:
        R.desc_block(d, ["武田信玄ゆかりのお寺", "元は宿坊（お寺の宿）"], 1000, t, 6.55, mode="type", out=9.0, starts=[0, 0.6])
    elif t < 11.6:
        bot = R.title_block(d, ["寺カフェ成慶院"], 760, t, [9.05], size=100, out=11.6)
        b2 = R.desc_block(d, ["精進料理と", "和歌山のフルーツのパフェ"], 1000, t, 9.6, out=11.6)
        if t >= 10.2: R.band(d, "精進御膳 3,000円", b2 + 40, size=46, alpha=R.fade(t, 10.2, 11.6))
    elif t < 14.6:
        if t < 13.1:
            R.desc_block(d, ["根来寺も、もとは", "高野山から分かれたお寺"], 1060, t, 11.75, out=13.1)
        else:
            R.title_block(d, ["そして今", "ふもとの根来寺の前で"], 1040, t, [13.1, 13.4], size=88, out=14.6)
    elif t < 17.3:
        R.band(d, "和歌山県岩出市", 640, size=44, alpha=R.fade(t, 14.6, 17.3))
        R.band(d, "古民家カフェ朱々", 800, size=100, color=SHU, op=1.0, pad=24)
        R.desc_block(d, ["2軒目をつくっています"], 1080, t, 15.1, mode="type", out=17.3)
    else:
        bot = R.title_block(d, ["山の上とふもと", "行ってみたいのは？"], 720, t, [17.35, 17.65])
        R.desc_block(d, ["コメントで教えてください"], bot + 70, t, 18.4)
    return img

def frame(t):
    return draw_text(bg_at(t).convert("RGB"), t).convert("RGB")

def sfx(path):
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx.py")).read()
    src = src.split("# --- timeline ---")[0].replace("DUR = 26.0", "DUR = 21.3")
    g = {"sys": sys}; exec(src, g); add = g["add"]
    add(0.0, g["pop"](), 0.35)
    for c in (1.2, 2.5, 4.0, 6.5, 9.0, 11.6, 14.6, 17.3):
        add(c - 0.175, g["whoosh"](), 0.10)
    add(1.25, g["pop"](900, 500, 0.05), 0.12)
    add(2.5, g["thump"](), 0.40)
    add(4.05, g["pop"](620, 240), 0.28); add(4.55, g["pop"](900, 500, 0.05), 0.12)
    for k in range(0, 22, 2): add(6.55 + k / 20, g["tick"](), 0.05)
    add(9.05, g["ping"](), 0.07)
    for tt in (11.6, 12.3): add(tt, g["brush"](), 0.22)
    add(13.1, g["pop"](), 0.28)
    add(14.6, g["bell"](), 0.12)
    for k in range(0, 10, 2): add(15.1 + k / 20, g["tick"](), 0.05)
    add(17.4, g["pop"](), 0.30); add(17.7, g["pop"](620, 240), 0.30)
    out = g["out"]; out = out / (np.abs(out).max() + 1e-9) * 10 ** (-12 / 20)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(g["SR"]); w.writeframes((out * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    prep()
    if STILLS:
        for ts in STILLS: frame(float(ts)).save(f"{OUT}_{ts}.jpg", quality=85)
        sys.exit()
    tmpv = "/home/claude/s5/silent5.mp4"; tmpa = "/home/claude/s5/sfx5.wav"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-",
                          "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-an", tmpv], stdin=subprocess.PIPE)
    for i in range(int(round(DUR * 30))): p.stdin.write(frame(i / 30).tobytes())
    p.stdin.close(); p.wait()
    sfx(tmpa)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmpv, "-i", tmpa, "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-shortest", "-movflags", "+faststart", OUT], check=True)
