"""5本目 v4：v3の反省を直した版.
- フックを4.1秒→2.4秒に短縮。2.4秒で成慶院の外観＋「実はもう1軒」に切り替え（何の話かを早く出す）
- 全体 25.8→24.1秒
- 朱々の場面は明朝の「下から」が3回続いていたので、朱帯の切り替え＋1文字ずつに変更
使い方: python3 shushu_05_seikeiin_render_v4.py OUT.mp4 [still秒 ...]
"""
import sys, os, subprocess, wave
import numpy as np
OUT = sys.argv[1]; STILLS = sys.argv[2:]
sys.argv = [sys.argv[0], "/dev/null"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shushu_05_seikeiin_render_v3 as V
R = V.R
from PIL import ImageDraw

SHIFT = 1.7          # v3 の 2.4–4.1（3カット目）を削る
DUR = V.DUR - SHIFT  # 24.1
SHU = V.SHU

def frame(t):
    if t < 2.4:
        k = "s1" if t < 1.1 else "s2"
        lt = t if t < 1.1 else t - 1.1
        img = V.bg_at(0.0 + lt if k == "s1" else 1.1 + lt).convert("RGB")
        d = ImageDraw.Draw(img, "RGBA")
        R.band(d, "和歌山県岩出市で", 640, size=44)
        R.title_block(d, ["古民家カフェを", "オープンする"], 760, t, [None, 0.3], size=96)
        if t >= 1.1:  # フェードなしで出す
            R.band(d, "元看護師", 1080, size=120, color=SHU, op=1.0, pad=24)
        return img
    to = t + SHIFT
    img = V.bg_at(to).convert("RGB")
    if 19.6 <= to < 22.3:  # 朱々の場面
        d = ImageDraw.Draw(img, "RGBA")
        R.band(d, "古民家カフェ朱々", 800, size=100, color=SHU, op=1.0, pad=24)
        R.desc_block(d, ["ここも、ほっとできる場所に"], 1080, to, 20.1, mode="type", out=22.3)
        return img
    return V.draw_text(img, to)

def sfx(path):
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx.py")).read()
    src = src.split("# --- timeline ---")[0].replace("DUR = 26.0", "DUR = 24.6")
    g = {"sys": sys}; exec(src, g); add = g["add"]
    S = lambda x: x - SHIFT
    add(0.0, g["pop"](), 0.35)
    add(0.3, g["pop"](900, 500, 0.05), 0.12)
    add(1.1 - 0.175, g["whoosh"](), 0.10); add(1.1, g["thump"](), 0.40)
    for c in (2.4, S(6.4), S(8.9), S(11.4), S(14.0), S(16.0), S(19.6), S(22.3)):
        add(c - 0.175, g["whoosh"](), 0.10)
    add(2.45, g["thump"](), 0.40)
    add(S(4.6), g["pop"](900, 500, 0.05), 0.12)
    add(S(6.45), g["pop"](620, 240), 0.28); add(S(6.95), g["pop"](900, 500, 0.05), 0.12)
    for k in range(0, 22, 2): add(S(8.95) + k / 20, g["tick"](), 0.05)
    add(S(11.45), g["ping"](), 0.07)
    add(S(14.05), g["pop"](620, 240), 0.25)
    for tt in (16.0, 16.7): add(S(tt), g["brush"](), 0.22)
    add(S(17.5), g["pop"](), 0.30)
    add(S(19.6), g["bell"](), 0.12)
    for k in range(0, 13, 2): add(S(20.1) + k / 20, g["tick"](), 0.05)
    add(S(22.4), g["pop"](), 0.30); add(S(22.7), g["pop"](620, 240), 0.30)
    out = g["out"]; out = out / (np.abs(out).max() + 1e-9) * 10 ** (-12 / 20)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(g["SR"]); w.writeframes((out * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    V.prep()
    if STILLS:
        for ts in STILLS: frame(float(ts)).convert("RGB").save(f"{OUT}_{ts}.jpg", quality=85)
        sys.exit()
    tmpv = "/home/claude/s5/silent4.mp4"; tmpa = "/home/claude/s5/sfx4.wav"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-",
                          "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-an", tmpv], stdin=subprocess.PIPE)
    for i in range(int(round(DUR * 30))): p.stdin.write(frame(i / 30).convert("RGB").tobytes())
    p.stdin.close(); p.wait()
    sfx(tmpa)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmpv, "-i", tmpa, "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-shortest", "-movflags", "+faststart", OUT], check=True)
