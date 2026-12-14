"""4本目 v3（1から作り直し）：もしも和歌山県岩出市がなかったら
07_ファン化とアルゴリズム_見直し を反映：新しく知ることは3つに絞る／送る相手を指定して締める／
誰でもわかる言葉（古民家・カフェ・ランチ）を画面に／作り込みすぎない（演出は冒頭の地図に集中、後半は実写）
"""
import sys, subprocess
sys.argv_saved = sys.argv; sys.argv = [sys.argv[0]]
import render5 as R
sys.argv = sys.argv_saved
from PIL import ImageDraw

S = dict(i1=3.6, i2=6.4, i3=9.0, tr=11.8, h1=13.6, cl=16.4, end=20.2)
DUR = S["end"]
IWC, NEGORO, BRIDGE, PL = R.IWC, R.NEGORO, R.BRIDGE, R.PLACES
CAM_KANSAI = (IWC[0], IWC[1], 14.0); CAM_JP = (400.0, 300.0, 2.3); IWZ = (IWC[0], IWC[1], 230.0)
CAM_WAJ = ((NEGORO[0] + PL["wajima"][0]) / 2, (NEGORO[1] + PL["wajima"][1]) / 2 + 25, 6.5)
CAM_NARA = ((NEGORO[0] + PL["kyoto"][0]) / 2 + 2, (NEGORO[1] + PL["kyoto"][1]) / 2 + 3, 16.0)
NEG_CAM = (NEGORO[0], NEGORO[1] + 0.2, 520.0)
ease, cl = R.ease, R.camlerp

def map_item(t, t0, cam, targets, title, sub, typewriter=False):
    lt = t - t0
    img = R.draw_map(cam, ("hole", 0))
    gray = ease((lt - 1.9) / 0.4)
    nx, ny, _ = R.P(NEGORO, cam)
    for j, (key, lab) in enumerate(targets):
        tx, ty, _ = R.P(PL[key], cam)
        R.arc(img, (nx, ny), (tx, ty), (lt - 0.5 - 0.2 * j) / 0.6, alpha=1 - 0.6 * gray, gray=gray)
        if lt > 0.9 + 0.2 * j:
            R.pin(img, tx, ty, lab, alpha=(1 - 0.6 * gray) * ease((lt - 0.9 - 0.2 * j) / 0.2), gray=gray, size=36, dx=(-150 if key == "kuroe" else 0))
    R.pin(img, nx, ny, "根来寺", alpha=1 - 0.6 * gray, gray=gray, size=36)
    if typewriter: R.serif_block(img, [title[: int(lt * 20) + 1]], 830, size=82)
    else:
        p = ease(lt / 0.3); R.serif_block(img, [title], 830, size=82, alpha=p, dys=[36 * (1 - p)])
    if lt > 0.4: R.band(img, sub, 1040, grow=(lt - 0.4) / 0.3)
    if lt > 1.9: R.band(img, "消える", 1210, size=54, color=R.SHU + (255,), pad=18, alpha=ease((lt - 1.9) / 0.2))
    return img

def frame(t):
    if t < 1.5:      # 日本全体の引きから、岩出まで一気に寄る
        k = t / 1.4
        kk = R.eio(k); import math
        sc = math.exp(math.log(CAM_JP[2]) + (math.log(IWZ[2]) - math.log(CAM_JP[2])) * kk)
        ox, oy = (CAM_JP[0] - IWC[0]) * CAM_JP[2] * (1 - kk), (CAM_JP[1] - IWC[1]) * CAM_JP[2] * (1 - kk)
        cam = (IWC[0] + ox / sc, IWC[1] + oy / sc, sc)   # 岩出を画面の同じあたりに保ったまま寄る
        img = R.draw_map(cam, ("glow", t))
        x, y, _ = R.P(IWC, cam)
        if cam[2] < 120:
            a = 1 - ease((cam[2] - 60) / 60)
            R.pin(img, x, y, "和歌山県岩出市", alpha=a, size=44)
        R.serif_block(img, ["もしも和歌山県岩出市が"], 830, size=84, scale=1.12 - 0.12 * ease(t / 0.22))
        return img
    if t < 2.6:
        lt = t - 1.5; img = R.draw_map(cl(IWZ, (IWC[0], IWC[1], 260), lt / 1.1), ("lift", lt / 1.1))
        p = ease(lt / 0.3)
        R.serif_block(img, ["もしも和歌山県岩出市が", "なかったら？"], 830, size=84, alpha=[1, p], dys=[0, 36 * (1 - p)])
        return img
    if t < S["i1"]:
        img = R.draw_map((IWC[0], IWC[1], 260 + 20 * (t - 2.6)), ("hole", 0))
        R.serif_block(img, ["もしも和歌山県岩出市が", "なかったら？"], 830, size=84)
        R.band(img, "消えるもの、3つ", 1110, size=70, color=R.SHU + (255,), pad=20)
        return img
    if t < S["i2"]:   # ① 根来塗（誰でもわかる「赤い漆器」から）
        lt = t - S["i1"]
        return map_item(t, S["i1"], cl((IWC[0], IWC[1], 300), CAM_WAJ, lt / 0.9), [("wajima", "輪島"), ("kuroe", "黒江")],
                        "①赤い漆器「根来塗」", "輪島や黒江に技が伝わったとも", typewriter=True)
    if t < S["i3"]:
        lt = t - S["i2"]
        return map_item(t, S["i2"], cl(CAM_WAJ, CAM_NARA, lt / 0.9), [("hase", "長谷寺"), ("kyoto", "智積院")],
                        "②長谷寺と智積院のルーツ", "奈良と京都の大きなお寺のはじまり")
    if t < S["tr"]:   # ③ 岩出橋の渋滞（地元の人向けの笑いどころ）
        lt = t - S["i3"]
        cam = cl(CAM_NARA, (BRIDGE[0], BRIDGE[1] - 0.3, 330), lt / 0.9)
        img = R.draw_map(cam, ("hole", 0)); x, y, _ = R.P(BRIDGE, cam)
        gray = ease((lt - 1.9) / 0.4)
        if lt > 0.7: R.pin(img, x, y, "岩出橋", alpha=ease((lt - 0.7) / 0.25) * (1 - 0.6 * gray), gray=gray)
        p = ease(lt / 0.3); R.serif_block(img, ["③岩出橋の渋滞"], 830, size=86, alpha=p, dys=[36 * (1 - p)])
        if lt > 0.4: R.band(img, "いつものあれ", 1040, grow=(lt - 0.4) / 0.3)
        if lt > 1.9: R.band(img, "消える（それはうれしい）", 1210, size=54, color=R.SHU + (255,), pad=18, alpha=ease((lt - 1.9) / 0.2))
        return img
    if t < S["h1"]:   # 根来寺の門前へ寄って、そのまま古民家の中へ
        lt = t - S["tr"]
        if lt < 1.1:
            cam = cl((BRIDGE[0], BRIDGE[1] - 0.3, 330), (NEGORO[0], NEGORO[1] + 0.02, 2600), lt / 1.1)
            img = R.draw_map(cam, ("hole", 0)); x, y, _ = R.P(NEGORO, cam); R.pin(img, x, y, "根来寺の門前", size=48)
            k = ease((lt - 0.8) / 0.3)
            if k > 0:
                f = R.foot("tatami", S["tr"], S["h1"], t); f.putalpha(int(255 * k)); img.alpha_composite(f)
        else:
            img = R.foot("tatami", S["tr"], S["h1"], t)
        p = ease(lt / 0.3); p2 = ease((lt - 0.25) / 0.3)
        R.serif_block(img, ["そして、門前の", "築200年の古民家も"], 800, size=86, alpha=[p, p2], dys=[36 * (1 - p), 36 * (1 - p2)])
        return img
    if t < S["cl"]:
        lt = t - S["h1"]
        img = R.foot("doma", S["h1"], S["cl"], t, zoom=(1.0, 1.05))
        p = ease(lt / 0.3)
        R.serif_block(img, ["ここで古民家カフェを", "つくっています"], 780, size=86, alpha=p, dys=[36 * (1 - p)] * 2)
        if lt > 0.6: R.band(img, "和のランチと、地元のフルーツのスイーツ", 1040, size=46, grow=(lt - 0.6) / 0.3)
        return img
    lt = t - S["cl"]
    img = R.foot("close", S["cl"], DUR, t, zoom=(1.04, 1.0))
    p = ease(lt / 0.3); p2 = ease((lt - 0.3) / 0.3)
    R.serif_block(img, ["岩出になかったら困るもの", "ほかにある？"], 780, size=82, alpha=[p, max(0, p2)], dys=[36 * (1 - p), 36 * (1 - max(0, p2))])
    if lt > 0.9: R.band(img, "岩出の友だちに送って、聞いてみて", 1040, size=48, grow=(lt - 0.9) / 0.3)
    return img

if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        for s in sys.argv[2:]: frame(float(s)).convert("RGB").save(f"{out}_{s}.jpg", quality=85)
        sys.exit()
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-",
                          "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-an", out], stdin=subprocess.PIPE)
    for k in range(int(DUR * 30)): p.stdin.write(frame(k / 30).convert("RGB").tobytes())
    p.stdin.close(); p.wait(); print("DUR", DUR)
