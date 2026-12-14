"""5本目 v8：「ぼくたちが高野山の店もやっている」がはっきり伝わる版（約24.2秒）.
- フック：看護師をやめて／高野山のお寺で／カフェをやっています
- 2場面目で「寺カフェ成慶院／ぼくたちのお店です」と言い切る（精進御膳の俯瞰）
- 新素材：IMG_5638（精進御膳）、IMG_2953（抹茶をかけるスイーツ）
- 朱々の場面は色を成慶院に寄せる（明るく、黄色みを抑える）
- 効果音は録音系CC0（sfx_cc0/）。値段は載せない
使い方: python3 shushu_05_seikeiin_render_v8.py OUT.mp4 [still秒 ...]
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
FOOT = "/home/claude/s5/foot8/"
CLIPS = {
    "h1": (SZ + "IMG_5665.mov", 1.1, 1.2),   # 窓から庭
    "h2": (SZ + "IMG_5843.mov", 1.5, 1.3),   # 外観
    "h3": (SZ + "IMG_5789.mov", 0.4, 1.6),   # 畳の店内
    "zen": (SZ + "IMG_5638.mov", 0.1, 2.8),  # 精進御膳
    "mat": (SZ + "IMG_2953.mov", 0.2, 2.8),  # 抹茶をかける
    "a": (SZ + "IMG_5681.mov", 0.4, 2.5),    # 縁側
    "b": (SZ + "IMG_5658.mov", 0.2, 2.5),    # 石仏
    "mapbg": (SZ + "IMG_5843.mov", 0.3, 3.3),  # 図解の背景：外観
    "k1": (UP + "f697040b-a5af-4169-a19e-0a3df8d0625e", 0.0, 2.9),  # 朱々 座敷
    "end": (SZ + "IMG_2953.mov", 3.4, 3.0),  # 締め：抹茶のスイーツ
}
SCENES = [(0.0, 1.2, "h1"), (1.2, 2.5, "h2"), (2.5, 4.1, "h3"), (4.1, 6.9, "zen"), (6.9, 9.4, "mat"),
          (9.4, 11.9, "a"), (11.9, 14.4, "b"), (14.4, 17.4, "map"), (17.4, 20.3, "k1"), (20.3, 24.2, "end")]
DUR = 24.2
GRADE = {"k1": ",colorbalance=rs=-0.06:gs=0.0:bs=0.07:rm=-0.05:bm=0.05:rh=-0.03:bh=0.03,eq=brightness=0.06:saturation=0.95"}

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
        m = V.mapscene(lt); a = np.asarray(m).astype(np.int16)
        mask = (np.abs(a - np.array([14, 12, 12])).sum(axis=2) > 6).astype(np.uint8) * 255
        bg.paste(m, (0, 0), Image.fromarray(mask))
        return bg
    dd = FOOT + k; n = len(os.listdir(dd))
    img = Image.open(f"{dd}/{min(n, int(lt * 30) + 1):04d}.jpg").convert("RGB")
    if k == "end":  # 素材が尽きたあとはゆっくり寄る
        z = 1.0 + 0.05 * lt / (e - s); cw, ch = int(1080 / z), int(1920 / z)
        x0, y0 = (1080 - cw) // 2, (1920 - ch) // 2
        img = img.crop((x0, y0, x0 + cw, y0 + ch)).resize((1080, 1920), Image.BILINEAR)
    return img

def draw_text(img, t):
    d = ImageDraw.Draw(img, "RGBA")
    if t < 4.1:   # フック：明朝2行 → 朱帯（フェードなし）
        R.title_block(d, ["看護師をやめて", "高野山のお寺で"], 740, t, [None, 1.2], size=100)
        if t >= 2.5:
            R.band(d, "カフェをやっています", 1080, size=92, color=SHU, op=1.0, pad=24)
    elif t < 6.9:
        R.title_block(d, ["寺カフェ成慶院"], 700, t, [4.15], size=100, out=6.9)
        R.stamp(img, "ぼくたちのお店です", 1000, t, 4.7, size=84, color=(0, 0, 0), op=0.55, out=6.9)
    elif t < 9.4:
        R.desc_block(d, ["精進料理のランチと", "抹茶のスイーツ"], 1060, t, 6.95, out=9.4)
    elif t < 11.9:
        R.band(d, "場所は高野山", 640, size=50, alpha=R.fade(t, 9.4, 11.9))
        R.stamp(img, "高野山で初めて", 820, t, 9.45, size=96, color=(0, 0, 0), op=0.55, out=11.9)
        R.desc_block(d, ["お寺の中でランチができる", "カフェです"], 1080, t, 9.95, out=11.9)
    elif t < 14.4:
        R.desc_block(d, ["武田信玄ゆかりのお寺", "元は宿坊（お寺の宿）"], 1000, t, 11.95, mode="type", out=14.4, starts=[0, 0.6])
    elif t < 17.4:
        if t < 15.9:
            R.desc_block(d, ["根来寺も、もとは", "高野山から分かれたお寺"], 1060, t, 14.55, out=15.9)
        else:
            R.title_block(d, ["そして今", "ふもとの根来寺の前で"], 1040, t, [15.9, 16.2], size=88, out=17.4)
    elif t < 20.3:
        R.band(d, "和歌山県岩出市", 640, size=44, alpha=R.fade(t, 17.4, 20.3))
        R.band(d, "古民家カフェ朱々", 800, size=100, color=SHU, op=1.0, pad=24)
        R.desc_block(d, ["ぼくたちの2軒目を", "つくっています"], 1060, t, 17.9, mode="type", out=20.3, starts=[0, 0.5])
    else:
        bot = R.title_block(d, ["お寺でランチ", "したことある？"], 720, t, [20.35, 20.65], size=100)
        R.desc_block(d, ["ある・ないでコメントしてね"], bot + 70, t, 21.4)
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
    for c, n in ((1.2, "foley-paper-slide"), (4.1, "whoosh-fast-soft"), (6.9, "foley-paper-slide"),
                 (9.4, "whoosh-fast-soft"), (11.9, "foley-paper-slide"), (17.4, "foley-fabric-slide"), (20.3, "whoosh-fast-soft")):
        add(c, n, -10)
    add(0.05, "foley-wood-touch", -8)
    add(1.25, "foley-wood-touch", -10)
    add(2.5, "impact-heavy-firm", -2)            # 朱帯 = ドン
    add(4.15, "tone-ding-low", -16)              # 店名＝小さな鈴
    add(4.7, "impact-medium-firm", -6)           # 「ぼくたちのお店です」
    add(9.45, "impact-medium-firm", -7)          # 「高野山で初めて」
    add(12.0, "writing-pen-write", -12)
    add(14.45, "writing-pencil-draw", -12)
    add(15.9, "foley-card-touch", -10)
    add(17.4, "impact-medium-firm", -6); add(17.42, "tone-ding-mid", -18)
    add(17.95, "writing-pen-write", -14)
    add(20.4, "impact-light-firm", -8)
    out = out / (np.abs(out).max() + 1e-9) * 10 ** (-12 / 20)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out[: int(SR * (DUR + 0.5))] * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    prep()
    if STILLS:
        for ts in STILLS: frame(float(ts)).save(f"{OUT}_{ts}.jpg", quality=85)
        sys.exit()
    tmpv = "/home/claude/s5/silent8.mp4"; tmpa = "/home/claude/s5/sfx8.wav"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-",
                          "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-an", tmpv], stdin=subprocess.PIPE)
    for i in range(int(round(DUR * 30))): p.stdin.write(frame(i / 30).tobytes())
    p.stdin.close(); p.wait()
    sfx(tmpa)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmpv, "-i", tmpa, "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-shortest", "-movflags", "+faststart", OUT], check=True)
