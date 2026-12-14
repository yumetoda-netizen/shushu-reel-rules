"""6本目：ゆかりさん向けの「聞く回」。スイーツに使う和歌山のフルーツを番号で選んでもらう（約19秒）.
使い方: python3 shushu_06_fruit_render.py OUT.mp4 [still秒 ...]
- フック：岩出のランチ／いつも同じ店に／なってませんか？（地元の言葉＋自分ごと）
- 素材は朱々の古民家だけ。顔が映る 7fa01885 の頭は使わない
- 文字と図形だけ。色は白・黒・朱。値段なし。効果音は録音系CC0
"""
import sys, os, subprocess, wave, json
import numpy as np
OUT = sys.argv[1]; STILLS = sys.argv[2:]
sys.argv = [sys.argv[0], "/dev/null"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageDraw

W, H = 1080, 1920
SHU = R.SHU
UP = "/mnt/project-files/uploads/hearth/"
FOOT = "/home/claude/s6/foot/"
CLIPS = {  # name: (source, start, duration, speed)
    "h1": (UP + "f697040b-a5af-4169-a19e-0a3df8d0625e", 0.2, 1.3, 1.0),   # 和室
    "h2": (UP + "c9ad574e-c185-468f-b572-f1e4f72d801e", 1.2, 1.3, 1.0),   # テーブル席
    "h3": ("/mnt/project-files/IMG_3222.mov", 5.0, 1.4, 1.0),             # 格子と土間
    "dm": (UP + "8f978e57-124e-4a1c-b450-83168e62843d", 0.0, 2.8, 1.0),   # 土間
    "tb": ("/mnt/project-files/IMG_3222.mov", 7.2, 2.6, 1.0),             # 襖とテーブル
    "ask": (UP + "c9ad574e-c185-468f-b572-f1e4f72d801e", 2.0, 6.0, 0.5),  # 質問の背景（ゆっくり）
    "end": (UP + "f697040b-a5af-4169-a19e-0a3df8d0625e", 1.5, 3.6, 0.8),  # 締め：和室
}
SCENES = [(0.0, 1.3, "h1"), (1.3, 2.6, "h2"), (2.6, 4.0, "h3"), (4.0, 6.8, "dm"), (6.8, 9.4, "tb"),
          (9.4, 15.4, "ask"), (15.4, 19.0, "end")]
DUR = 19.0
DARK = {"ask": 0.36}
FRUITS = ["柿", "桃", "みかん", "いちご"]

def prep():
    for k, (src, ss, d, sp) in CLIPS.items():
        dd = FOOT + k
        if os.path.isdir(dd) and os.listdir(dd): continue
        os.makedirs(dd, exist_ok=True)
        pts = f"setpts={1/sp}*PTS," if sp != 1.0 else ""
        vf = (pts + "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,"
              "eq=brightness=0.05:contrast=1.04:saturation=1.08")
        subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-i", src, "-t", str(d * sp + 0.1), "-vf", vf,
                        "-q:v", "3", f"{dd}/%04d.jpg"], check=True)

def bg_at(t):
    for s, e, k in SCENES:
        if s <= t < e: break
    lt = t - s; dd = FOOT + k; n = len(os.listdir(dd))
    img = Image.open(f"{dd}/{min(n, int(lt * 30) + 1):04d}.jpg").convert("RGB")
    if k == "end":
        z = 1.0 + 0.06 * lt / (e - s); cw, ch = int(W / z), int(H / z)
        x0, y0 = (W - cw) // 2, (H - ch) // 2
        img = img.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.BILINEAR)
    if k in DARK:
        img = Image.fromarray((np.asarray(img).astype(np.float32) * DARK[k]).astype(np.uint8))
    return img

def tile(img, i, t, t0):
    """番号つきの選択肢。押すように出る."""
    p = R.ease((t - t0) / 0.22)
    if p <= 0: return
    col, row = i % 2, i // 2
    cx = 290 + col * 500; cy = 960 + row * 210
    lay = Image.new("RGBA", (460, 180), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle([0, 0, 459, 179], fill=(0, 0, 0, 150), outline=(255, 255, 255, 230), width=4)
    d.rectangle([0, 0, 120, 179], fill=SHU + (255,))
    f1 = R.font(R.SANS, 84); f2 = R.font(R.SERIF, 84)
    n = str(i + 1); w1 = d.textlength(n, font=f1)
    d.text((60 - w1 / 2, 36), n, font=f1, fill=(255, 255, 255, 255))
    w2 = d.textlength(FRUITS[i], font=f2)
    d.text((290 - w2 / 2, 30), FRUITS[i], font=f2, fill=(255, 255, 255, 255))
    sc = 1.3 - 0.3 * p
    lay = lay.resize((int(460 * sc), int(180 * sc)), Image.BILINEAR)
    if p < 1:
        a = np.asarray(lay).copy(); a[..., 3] = (a[..., 3] * p).astype(np.uint8); lay = Image.fromarray(a)
    img.paste(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)), lay)

def draw_text(img, t):
    d = ImageDraw.Draw(img, "RGBA")
    if t < 4.0:   # フック：0秒目から
        R.title_block(d, ["岩出のランチ", "いつも同じ店に"], 720, t, [None, 1.3], size=100)
        if t >= 2.6:
            R.band(d, "なってませんか？", 1060, size=92, color=SHU, op=1.0, pad=24)
    elif t < 6.8:
        R.band(d, "和歌山県岩出市", 600, size=44, color=SHU, op=1.0, pad=18, alpha=R.fade(t, 4.0, 6.8, f_out=False))
        R.title_block(d, ["築200年の古民家で"], 720, t, [4.05], size=92, out=6.8)
        R.desc_block(d, ["元看護師のぼくが", "カフェをつくっています"], 960, t, 4.6, out=6.8)
    elif t < 9.4:
        R.desc_block(d, ["和のランチと", "地元のフルーツのスイーツ"], 1000, t, 6.9, mode="type", out=9.4)
    elif t < 15.4:
        R.band(d, "和歌山のフルーツ", 470, size=46, color=SHU, op=1.0, pad=18)
        R.title_block(d, ["スイーツにするなら", "どれが食べたい？"], 580, t, [9.45, 9.75], size=92, back=False)
        for i in range(4):
            tile(img, i, t, 10.6 + 0.45 * i)
    else:
        bot = R.title_block(d, ["番号で", "コメントしてね"], 700, t, [15.45, 15.7], size=100)
        R.desc_block(d, ["一緒にランチに行く人にも", "送って聞いてみて"], bot + 80, t, 16.6)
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
    sync = {k: v["sync"] for k, v in json.load(open(SFXDIR + "index.json")).items()}
    out = np.zeros(int(SR * (DUR + 1.5)), np.float32); cache = {}
    def add(t, name, db):
        if name not in cache: cache[name] = load(name)
        x = cache[name] * 10 ** (db / 20)
        i = max(0, int((t - sync.get(name, 0)) * SR)); j = min(len(out), i + len(x))
        out[i:j] += x[: j - i]
    for c, n in ((1.3, "foley-paper-slide"), (4.0, "whoosh-fast-soft"), (6.8, "foley-paper-slide"),
                 (9.4, "whoosh-medium-soft"), (15.4, "whoosh-fast-soft")):
        add(c, n, -10)
    add(0.05, "foley-wood-touch", -8)
    add(2.6, "impact-heavy-firm", -2)
    add(4.05, "tone-ding-low", -16)
    add(4.75, "foley-card-touch", -12)
    add(6.9, "writing-pen-write", -14)
    add(9.5, "tone-ding-mid", -18)
    for i in range(4): add(10.6 + 0.45 * i, "foley-wood-touch", -9)
    add(15.5, "impact-light-firm", -8)
    add(16.7, "foley-card-touch", -12)
    out = out / (np.abs(out).max() + 1e-9) * 10 ** (-12 / 20)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((out[: int(SR * (DUR + 0.5))] * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    prep()
    if STILLS:
        for ts in STILLS: frame(float(ts)).save(f"{OUT}_{ts}.jpg", quality=85)
        sys.exit()
    os.makedirs("/home/claude/s6", exist_ok=True)
    tmpv = "/home/claude/s6/silent.mp4"; tmpa = "/home/claude/s6/sfx.wav"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-",
                          "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-an", tmpv], stdin=subprocess.PIPE)
    for i in range(int(round(DUR * 30))): p.stdin.write(frame(i / 30).tobytes())
    p.stdin.close(); p.wait()
    sfx(tmpa)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmpv, "-i", tmpa, "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-shortest", "-movflags", "+faststart", OUT], check=True)
