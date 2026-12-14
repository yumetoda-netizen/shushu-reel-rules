"""5本目 v7：締めを「お寺でランチ、したことある？」＋庭の画に、図解を庭の画に重ねた版。元はv6：v5から値段を外し、効果音を録音系CC0（sfx_cc0/）に差し替えた版（約20.8秒）.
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
FOOT = "/home/claude/s5/foot7/"
CLIPS = {
    "h1": (SZ + "IMG_5665.mov", 1.1, 1.2),   # 窓から庭
    "h2": (SZ + "IMG_5789.mov", 0.4, 1.3),   # 畳の店内
    "h3": (SZ + "IMG_5843.mov", 1.5, 1.5),   # 外観
    "a": (SZ + "IMG_5681.mov", 0.4, 2.5),    # 縁側
    "b": (SZ + "IMG_5658.mov", 0.2, 2.5),    # 石仏
    "c": (SZ + "IMG_5789.mov", 1.9, 2.6),    # 畳の店内（別の位置）
    "k1": (UP + "f697040b-a5af-4169-a19e-0a3df8d0625e", 0.0, 2.7),  # 朱々 座敷
    "end": (SZ + "IMG_5665.mov", 1.0, 2.3),   # 締め：窓から庭（最後は静止して寄る）
    "mapbg": (SZ + "IMG_5843.mov", 0.3, 3.3),  # 図解の背景：外観
}
SCENES = [(0.0, 1.2, "h1"), (1.2, 2.5, "h2"), (2.5, 4.0, "h3"), (4.0, 6.5, "a"), (6.5, 9.0, "b"),
          (9.0, 11.6, "c"), (11.6, 14.6, "map"), (14.6, 17.3, "k1"), (17.3, 20.8, "end")]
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
        R.desc_block(d, ["精進料理と", "和歌山のフルーツのパフェ"], 1060, t, 9.6, out=11.6)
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
        bot = R.title_block(d, ["お寺でランチ", "したことある？"], 720, t, [17.35, 17.65], size=100)
        R.desc_block(d, ["ある・ないでコメントしてね"], bot + 70, t, 18.4)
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
    # 切り替え：紙がすべる音と、やわらかい風を交互に（毎回は鳴らさない）
    for c, n in ((1.2, "foley-paper-slide"), (2.5, None), (4.0, "whoosh-fast-soft"), (6.5, "foley-paper-slide"),
                 (9.0, "whoosh-fast-soft"), (11.6, None), (14.6, "foley-fabric-slide"), (17.3, "whoosh-fast-soft")):
        if n: add(c, n, -10)
    add(0.05, "foley-wood-touch", -8)            # 1行目
    add(1.25, "foley-wood-touch", -10)           # 2行目
    add(2.5, "impact-heavy-firm", -2)            # 朱帯「カフェを始めました」= ドン
    add(4.05, "impact-medium-firm", -6)          # 「高野山で初めて」
    add(6.6, "writing-pen-write", -12)           # 1文字ずつ
    add(9.05, "tone-ding-low", -16)              # 店名＝小さな鈴
    add(11.65, "writing-pencil-draw", -12)       # 線が伸びる
    add(13.1, "foley-card-touch", -10)
    add(14.6, "impact-medium-firm", -6); add(14.62, "tone-ding-mid", -18)  # 朱々
    add(15.15, "writing-pen-write", -14)
    add(17.4, "impact-light-firm", -8)           # 締めの問いかけ
    out = out / (np.abs(out).max() + 1e-9) * 10 ** (-12 / 20)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out[: int(SR * (DUR + 0.5))] * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    prep()
    if STILLS:
        for ts in STILLS: frame(float(ts)).save(f"{OUT}_{ts}.jpg", quality=85)
        sys.exit()
    tmpv = "/home/claude/s5/silent7.mp4"; tmpa = "/home/claude/s5/sfx7.wav"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-",
                          "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-an", tmpv], stdin=subprocess.PIPE)
    for i in range(int(round(DUR * 30))): p.stdin.write(frame(i / 30).tobytes())
    p.stdin.close(); p.wait()
    sfx(tmpa)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmpv, "-i", tmpa, "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-shortest", "-movflags", "+faststart", OUT], check=True)
