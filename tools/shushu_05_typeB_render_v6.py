"""5本目 型B v6：朱々の場面を昼の外観（shushu_sozai/IMG_3359 ほか、12/14受領）に差し替え。元はv5：v4にナレーション（ElevenLabs SHIN）を入れ、場面の長さを声に合わせた版。
声の素材は /mnt/project-files/reel-system/narration_05B/n01..n07.wav（田輪さんが耳で選んだ読み）。
"""
import sys, os, subprocess, wave, json
import numpy as np
OUT = sys.argv[1]; STILLS = sys.argv[2:]
sys.argv = [sys.argv[0], "/dev/null"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shushu_05_typeB_render_v4 as B
R = B.R; SHU = B.SHU; SR = B.SR
from PIL import Image, ImageDraw
NAR = "/mnt/project-files/reel-system/narration_05B/"
TEMPO = [1.2, 1.15, 1.15, 1.15, 1.15, 1.15, 1.15]
LEAD = 0.12
HOOK = os.environ.get("HOOK", "")   # ""=名乗り（本編）、"A"=結論を先に、"B"=数字（トライアル用の冒頭ちがい）

def voice(i):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{NAR}n{i+1:02d}{'_' + HOOK if (HOOK and i == 0) else ''}.wav", "-af", f"atempo={TEMPO[i]}",
                          "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()
VO = [voice(i) for i in range(7)]
LEN = [len(v) / SR for v in VO]
T = [0.0]
for i, l in enumerate(LEN):
    T.append(round((T[-1] + LEAD + l + (1.0 if i == 6 else 0.28)) * 30) / 30)
DUR = T[7]
k = T[1] / 4.0
C1, C2 = round(1.1 * k * 30) / 30, round(2.4 * k * 30) / 30
B.SCENES = [(0.0, C1, "h1"), (C1, C2, "h2"), (C2, T[1], "h3"), (T[1], T[2], "in"), (T[2], T[3], "a"),
            (T[3], T[4], "zen"), (T[4], T[5], "map"), (T[5], T[6], "k1"), (T[6], DUR, "end")]
B.DUR = DUR; B.FOOT = f"/home/claude/s5/footB5{HOOK}/"
B.FOOT = f"/home/claude/s5/footB6{HOOK}/"
SS = "/mnt/project-files/reel-system/shushu_sozai/"
def extract(key, src, ss, src_d, out_d):
    """朱々の昼素材（720p・120fps）を、場面の長さに合わせてゆっくりにして切り出す。初花の看板が映る1.6〜3.4秒は使わない."""
    dd = B.FOOT + key
    if os.path.isdir(dd) and os.listdir(dd): return
    os.makedirs(dd, exist_ok=True)
    vf = (f"setpts={out_d / src_d:.4f}*PTS,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,fps=30,"
          "eq=brightness=0.03:contrast=1.04:saturation=1.08")
    subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-t", str(src_d), "-i", src, "-vf", vf, "-t", str(out_d + 0.1),
                    "-q:v", "3", f"{dd}/%04d.jpg"], check=True)
LK = T[6] - T[5]
if HOOK == "B":   # 築200年の古民家：冒頭3カットは朱々の昼（外観・縁側・店内）
    extract("h1", SS + "IMG_3359.mp4", 0.0, 1.2, C1)
    extract("h2", SS + "IMG_3360.mp4", 0.9, 1.2, C2 - C1)
    extract("h3", SS + "IMG_3362.mp4", 1.3, 1.4, T[1] - C2)
    extract("k1", SS + "IMG_3359.mp4", 3.95, 0.75, LK)
else:
    extract("k1", SS + "IMG_3359.mp4", 0.0, 1.5, LK)

def draw_text(img, t):
    d = ImageDraw.Draw(img, "RGBA")
    if t < T[1]:
        small, ttl, big, bs = {"": ("和歌山県岩出市で", ["古民家カフェを", "オープンする"], "元看護師", 120),
                               "A": ("和歌山県岩出市に", ["古民家カフェが", "できます"], "元看護師がつくる", 96),
                               "B": ("和歌山県岩出市", ["この古民家が", "カフェになります"], "築200年", 120)}[HOOK]
        R.band(d, small, 640, size=44)
        R.title_block(d, ttl, 760, t, [None, C1], size=96)
        if t >= C2:
            R.band(d, big, 1080, size=bs, color=SHU, op=1.0, pad=24)
    elif t < T[2]:
        s, e = T[1], T[2]
        R.band(d, "寺カフェ成慶院", 640, size=50, alpha=R.fade(t, s, e))
        R.stamp(img, "実は高野山でも", 820, t, s + 0.05, size=100, color=(0, 0, 0), op=0.55, out=e)
        R.desc_block(d, ["お寺のカフェを", "やっています"], 1080, t, s + 0.9, out=e)
    elif t < T[3]:
        s, e = T[2], T[3]
        R.title_block(d, ["忙しい毎日を", "ちょっと忘れる場所"], 760, t, [s + 0.05, s + 0.35], size=100, out=e)
    elif t < T[4]:
        s, e = T[3], T[4]
        R.title_block(d, ["体をいたわる", "やさしいごはん"], 760, t, [s + 0.05, s + 0.35], size=100, out=e)
    elif t < T[5]:
        s, e = T[4], T[5]
        R.desc_block(d, ["この想いのまま", "岩出市にも"], 1080, t, s + 0.6, out=e)
    elif t < T[6]:
        s, e = T[5], T[6]
        R.band(d, "和歌山県岩出市・根来寺の前", 640, size=44, alpha=R.fade(t, s, e))
        R.band(d, "古民家カフェ朱々", 800, size=100, color=SHU, op=1.0, pad=24)
        R.desc_block(d, ["いま、つくっています"], 1080, t, s + 1.2, mode="type", out=e)
    else:
        s = T[6]
        R.title_block(d, ["一緒に行きたい人に", "送ってね"], 760, t, [s + 0.05, s + 0.35], size=96)
    return img

def frame(t):
    return draw_text(B.bg_at(t).convert("RGB"), t).convert("RGB")

def audio(path):
    sync = {k: v["sync"] for k, v in json.load(open(B.SFXDIR + "index.json")).items()}
    n = int(SR * (DUR + 0.5)); fx = np.zeros(n, np.float32); vo = np.zeros(n, np.float32); cache = {}
    def add(t, name, db):
        if name not in cache: cache[name] = B.load(name)
        x = cache[name] * 10 ** (db / 20)
        i = max(0, int((t - sync.get(name, 0)) * SR)); j = min(n, i + len(x)); fx[i:j] += x[: j - i]
    for c, nm in ((C1, "foley-paper-slide"), (T[1], "whoosh-fast-soft"), (T[2], "whoosh-medium-soft"),
                  (T[3], "foley-paper-slide"), (T[4], "foley-fabric-slide"), (T[6], "whoosh-fast-soft")):
        add(c, nm, -10)
    add(0.05, "foley-wood-touch", -8); add(C1 + 0.05, "foley-wood-touch", -10)
    add(C2, "impact-heavy-firm", -2)
    add(T[1] + 0.05, "impact-medium-firm", -6); add(T[1] + 0.9, "foley-card-touch", -10)
    add(T[2] + 0.1, "tone-ding-mid", -22); add(T[3] + 0.1, "impact-light-firm", -10)
    add(T[4] + 0.1, "writing-pencil-draw", -12); add(T[4] + 0.65, "foley-card-touch", -10)
    add(T[5], "impact-medium-firm", -6); add(T[5] + 0.02, "tone-ding-mid", -18); add(T[5] + 1.25, "writing-pen-write", -14)
    add(T[6] + 0.1, "impact-light-firm", -8)
    fx = fx / (np.abs(fx).max() + 1e-9) * 10 ** (-16 / 20)       # 声があるので効果音は -16dB まで
    for i, v in enumerate(VO):
        v = v / (np.abs(v).max() + 1e-9) * 10 ** (-3 / 20)        # 文ごとに音量をそろえる
        a = int((T[i] + LEAD) * SR); vo[a:a + len(v)] += v[: n - a]
    mix = vo + fx; mix = mix / max(1.0, np.abs(mix).max() / 10 ** (-1 / 20))
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    print("T", [round(x, 2) for x in T], "cuts", C1, C2, "voice", [round(x, 2) for x in LEN])
    B.prep()
    if STILLS:
        for ts in STILLS: frame(float(ts)).save(f"{OUT}_{ts}.jpg", quality=85)
        sys.exit()
    tmpv = f"/home/claude/s5/silentB6{HOOK}.mp4"; tmpa = f"/home/claude/s5/mixB6{HOOK}.wav"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-",
                          "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-an", tmpv], stdin=subprocess.PIPE)
    for i in range(int(round(DUR * 30))): p.stdin.write(frame(i / 30).tobytes())
    p.stdin.close(); p.wait()
    audio(tmpa)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmpv, "-i", tmpa, "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-shortest", "-movflags", "+faststart", OUT], check=True)
