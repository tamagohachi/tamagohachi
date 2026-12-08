"""hakko.3d toB案内リール（A版：モニター募集）簡易レンダラ。
PIL + ffmpeg。1080x1920 / 30fps / 60秒。v3エンジンではない（作り直し前提の版）。
使い方: python3 render_tob.py OUT_DIR
"""
import math
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR = 1080, 1920, 30, 60.0
N = int(FPS * DUR)
FONT = "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf"
BG = (14, 17, 22)
FG = (240, 238, 232)
SUB = (160, 165, 172)
AMBER = (232, 163, 74)
TEAL = (79, 179, 169)
ROSE = (214, 112, 120)
PANEL = (28, 33, 41)

_fc = {}


def font(size):
    if size not in _fc:
        _fc[size] = ImageFont.truetype(FONT, size)
    return _fc[size]


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def fade(t, start, dur=0.4):
    return ease((t - start) / dur)


def mix(c, a, bg=BG):
    return tuple(int(bg[i] + (c[i] - bg[i]) * a) for i in range(3))


def text(d, xy, s, size, color, a=1.0, anchor="la", bold=True, spacing=14):
    if a <= 0:
        return
    col = mix(color, a)
    sw = 1 if bold and size >= 40 else 0
    d.multiline_text(xy, s, font=font(size), fill=col, anchor=anchor,
                     spacing=spacing, stroke_width=sw, stroke_fill=col,
                     align="center" if anchor[0] == "m" else "left")


def header(d, tag):
    d.text((60, 70), "hakko.3d", font=font(34), fill=AMBER)
    d.text((W - 60, 70), tag, font=font(26), fill=SUB, anchor="ra")


def footer(d):
    d.text((W // 2, H - 70), "※ 模式的な映像です", font=font(24), fill=SUB, anchor="mm")


# ---------- scenes ----------

def s_title(d, t):
    # 0-3s
    text(d, (W // 2, 520), "Anaerobic Natural", 64, (60, 66, 76), 1.0, "mm")
    text(d, (W // 2, 860), "コーヒー豆の翻訳、\nさせてください", 104, FG, fade(t, 0.0, 0.5), "mm", spacing=30)
    text(d, (W // 2, 1150), "ロースターの方へ。\nhakko.3dからのお願いです", 46, AMBER, fade(t, 0.6), "mm", spacing=18)


def s_label(d, t):
    # 3-11s, local t
    header(d, "TO ROASTERS")
    # bag label
    x0, y0, x1, y1 = 200, 260, 880, 760
    d.rounded_rectangle((x0, y0, x1, y1), 30, fill=(196, 170, 128))
    d.rounded_rectangle((x0 + 60, y0 + 120, x1 - 60, y0 + 400), 16, fill=(245, 240, 228))
    d.text((W // 2, y0 + 190), "ETHIOPIA", font=font(40), fill=(60, 50, 40), anchor="mm")
    hl = fade(t, 0.3)
    if hl > 0:
        d.rectangle((x0 + 80, y0 + 255, x1 - 80, y0 + 335), fill=mix(AMBER, 0.55 * hl, (245, 240, 228)))
    d.text((W // 2, y0 + 295), "Process: Anaerobic Natural", font=font(40), fill=(30, 30, 30), anchor="mm")
    d.text((W // 2, y0 + 360), "(一般名の例。実在の商品ではありません)", font=font(22), fill=(110, 100, 90), anchor="mm")
    text(d, (W // 2, 860), "あなたが書いた、ラベルの一行。", 56, FG, fade(t, 0.5), "mm")
    text(d, (W // 2, 950), "飲む人には、こう読まれているかもしれない（例）", 36, SUB, fade(t, 1.8), "mm")
    qs = ["発酵って、傷んでる？", "ナチュラルって、無農薬？", "なんで、この値段？"]
    for i, q in enumerate(qs):
        a = fade(t, 2.6 + i * 1.1)
        if a <= 0:
            continue
        y = 1100 + i * 190 + int((1 - a) * 30)
        bw = 640
        bx = 220 if i % 2 == 0 else 220 + 80
        d.rounded_rectangle((bx, y, bx + bw, y + 130), 40, fill=mix(PANEL, a), outline=mix(ROSE, a), width=3)
        d.text((bx + bw // 2, y + 65), q, font=font(46), fill=mix(FG, a), anchor="mm")
    footer(d)


def s_translate(d, t):
    # 11-21s
    header(d, "WHAT WE DO")
    text(d, (W // 2, 300), "hakko.3dは、精製と発酵の工程を\n3Dで「見える形」に翻訳しています", 50, FG, fade(t, 0.0), "mm", spacing=22)
    seg = t / (10.0 / 3)
    k = int(min(2, seg))
    lt = (t - k * 10.0 / 3)
    cx, cy = W // 2, 1050
    labels = ["アナエロビック：密閉タンクで酸素が減っていく",
              "ハニー：果肉の粘液を残したまま乾かす",
              "デカフェ：生豆からカフェインを抜く"]
    if k == 0:
        d.rounded_rectangle((cx - 260, cy - 330, cx + 260, cy + 330), 40, outline=TEAL, width=6)
        d.rectangle((cx - 60, cy - 370, cx + 60, cy - 330), fill=TEAL)
        rng = np.random.default_rng(1)
        for i in range(70):
            px = cx - 220 + (i * 37) % 440
            py = cy + 300 - ((i * 53 + int(lt * 140)) % 600)
            alive = 1.0 - ease(lt / 3.0) if i % 3 else 1.0 - ease(lt / 2.0)
            if rng.random() < alive:
                d.ellipse((px - 9, py - 9, px + 9, py + 9), outline=(150, 200, 255), width=3)
        for i in range(14):
            px = cx - 200 + (i % 5) * 100
            py = cy + 120 + (i // 5) * 80
            d.ellipse((px - 34, py - 34, px + 34, py + 34), fill=(170, 40, 50))
        d.text((cx + 300, cy - 280), "O2", font=font(44), fill=(150, 200, 255))
    elif k == 1:
        rr = [(330, (170, 40, 50)), (280, (230, 180, 90)), (220, (245, 225, 170)), (170, (200, 190, 160)), (130, (120, 150, 90))]
        for i, (r, c) in enumerate(rr):
            if i == 0:
                a = 1.0 - ease(lt / 1.5)
                c = mix(c, a)
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c)
        d.text((cx + 300, cy - 300), "果皮", font=font(30), fill=SUB)
        d.text((cx + 300, cy - 250), "果肉・粘液", font=font(30), fill=AMBER)
        d.text((cx + 300, cy - 200), "パーチメント", font=font(30), fill=SUB)
        d.text((cx + 300, cy - 150), "生豆", font=font(30), fill=(150, 190, 120))
    else:
        d.ellipse((cx - 200, cy - 260, cx + 200, cy + 260), fill=(110, 140, 90))
        d.line((cx, cy - 220, cx, cy + 220), fill=(80, 100, 60), width=10)
        for i in range(10):
            ang = i * 0.63
            r = 120 + ease(lt / 3.0) * 420 * ((i % 4) + 1) / 4
            px, py = cx + r * math.cos(ang), cy + r * math.sin(ang)
            a = 1.0 - ease((lt - 1.5) / 1.8)
            d.text((px, py), "カフェイン", font=font(26), fill=mix(ROSE, max(a, 0)), anchor="mm")
    text(d, (W // 2, 1560), labels[k], 40, AMBER, fade(lt, 0.1), "mm")
    footer(d)


ROWS = [
    ("デカフェの作り方", 46113, 1314),
    ("ナチュラル vs アナエロビック・ナチュラル", 40391, 1306),
    ("ダブルアナエロ", 19366, 459),
    ("ハニープロセス", 16567, 443),
    ("アナエロビック（嫌気性発酵）", 15435, 395),
    ("カーボニック・マセレーション", 10196, 309),
    ("infused と co-fermentation の違い", 7084, 150),
    ("サーマルショック", 5077, 91),
]


def s_results(d, t):
    # 21-32s
    header(d, "RESULTS")
    text(d, (W // 2, 210), "これまでの実績（2026年12月時点）", 46, FG, fade(t, 0.0), "mm")
    # mock Notion table
    x0, y0 = 60, 300
    d.rounded_rectangle((x0, y0, W - 60, y0 + 800), 20, fill=(247, 246, 243))
    d.text((x0 + 30, y0 + 28), "投稿マスタ（@hakko.3d）", font=font(34), fill=(40, 40, 40))
    d.text((x0 + 30, y0 + 80), "ネタ・タイトル", font=font(24), fill=(120, 120, 120))
    d.text((x0 + 700, y0 + 80), "リーチ", font=font(24), fill=(120, 120, 120))
    d.text((x0 + 860, y0 + 80), "保存", font=font(24), fill=(120, 120, 120))
    shown = min(len(ROWS), int(t * 2.2) + 1)
    for i in range(shown):
        y = y0 + 125 + i * 78
        a = fade(t, i / 2.2, 0.3)
        name, r, s = ROWS[i]
        d.line((x0 + 20, y, W - 80, y), fill=(225, 223, 218), width=2)
        d.text((x0 + 30, y + 22), name, font=font(28), fill=mix((30, 30, 30), a, (247, 246, 243)))
        d.text((x0 + 800, y + 22), f"{r:,}", font=font(28), fill=mix((30, 30, 30), a, (247, 246, 243)), anchor="ra")
        d.text((x0 + 940, y + 22), f"{s:,}", font=font(28), fill=mix((30, 30, 30), a, (247, 246, 243)), anchor="ra")
    d.text((x0 + 30, y0 + 765), "※ 7日時点の値。Notionの実データから作成した画面の模式", font=font(20), fill=(130, 130, 130))
    big = [("コーヒーの解説　累計リーチ", "約20万", 4.0),
           ("保存", "5,000回超", 5.8),
           ("フォロワー", "約3,700人", 7.6)]
    for i, (lab, val, st) in enumerate(big):
        a = fade(t, st)
        y = 1170 + i * 185
        text(d, (90, y), lab, 38, SUB, a)
        text(d, (W - 90, y + 50), val, 86, AMBER, a, "ra")
    text(d, (W // 2, 1760), "保存＝あとで見返す人がいる", 40, TEAL, fade(t, 6.4), "mm")
    d.text((W // 2, H - 70), "Instagramインサイトの合計（コーヒー回、未記入の回を除く）", font=font(22), fill=SUB, anchor="mm")


def s_method(d, t):
    # 32-44s
    header(d, "HOW WE WORK")
    text(d, (W // 2, 230), "進め方", 64, FG, fade(t, 0.0), "mm")
    items = ["すべての主張に、出典をつける",
             "豆は、飲んでから翻訳する",
             "味は決めつけない",
             "事実関係は、公開前に確認してもらう"]
    for i, s in enumerate(items):
        a = fade(t, 0.5 + i * 1.0)
        y = 360 + i * 150
        d.ellipse((90, y, 160, y + 70), fill=mix(AMBER, a))
        d.text((125, y + 35), str(i + 1), font=font(40), fill=mix(BG, a, AMBER), anchor="mm")
        text(d, (200, y + 12), s, 46, FG, a)
    bands = [("事実", "生産者・販売元の情報＋公開資料", TEAL),
             ("販売元のフレーバーノート", "あなたが書いた味の言葉", AMBER),
             ("一消費者の感想", "hakko.3dが飲んで感じたこと", ROSE)]
    text(d, (W // 2, 1010), "画面では、3つを分けて書きます", 40, SUB, fade(t, 5.0), "mm")
    for i, (h, sub, c) in enumerate(bands):
        a = fade(t, 5.6 + i * 0.9)
        y = 1100 + i * 210
        d.rounded_rectangle((90, y, W - 90, y + 170), 24, fill=mix(PANEL, a), outline=mix(c, a), width=5)
        d.rectangle((90, y, 120, y + 170), fill=mix(c, a))
        text(d, (160, y + 30), h, 46, c, a)
        text(d, (160, y + 100), sub, 34, FG, a)
    footer(d)


def s_deliver(d, t):
    # 44-52s
    header(d, "DELIVERABLES")
    text(d, (W // 2, 300), "集客のためではなく、\n正しく飲まれるために", 70, FG, fade(t, 0.0), "mm", spacing=26)
    cards = [("リール", "60秒・コラボ投稿"), ("比較表の静止画", "商品ページ・店頭POPに"), ("キャプション", "出典つき")]
    for i, (h, sub) in enumerate(cards):
        a = fade(t, 1.0 + i * 0.8)
        x = 70 + i * 320
        y = 620 + int((1 - a) * 40)
        d.rounded_rectangle((x, y, x + 300, y + 520), 26, fill=mix(PANEL, a), outline=mix(TEAL, a), width=4)
        if i == 0:
            d.rounded_rectangle((x + 70, y + 60, x + 230, y + 330), 18, outline=mix(SUB, a), width=4)
            d.polygon([(x + 130, y + 150), (x + 130, y + 240), (x + 190, y + 195)], fill=mix(AMBER, a))
        elif i == 1:
            for r in range(4):
                for c in range(3):
                    d.rectangle((x + 50 + c * 70, y + 80 + r * 60, x + 110 + c * 70, y + 130 + r * 60), outline=mix(SUB, a), width=3)
        else:
            for r in range(6):
                d.line((x + 50, y + 90 + r * 40, x + 250 - (r % 2) * 60, y + 90 + r * 40), fill=mix(SUB, a), width=6)
        text(d, (x + 150, y + 400), h, 40, FG, a, "mm")
        text(d, (x + 150, y + 460), sub, 26, SUB, a, "mm")
    text(d, (W // 2, 1340), "商品ページや店頭でも、\nそのまま説明に使えます", 48, AMBER, fade(t, 3.6), "mm", spacing=20)
    footer(d)


def s_cta(d, t):
    # 52-60s
    header(d, "MONITOR")
    text(d, (W // 2, 420), "まず3店。", 90, AMBER, fade(t, 0.0), "mm")
    text(d, (W // 2, 560), "モニターとして、無償で翻訳します", 50, FG, fade(t, 0.4), "mm")
    text(d, (W // 2, 640), "（豆のサンプルをお送りいただく形です）", 32, SUB, fade(t, 0.8), "mm")
    a = fade(t, 2.0, 0.6)
    text(d, (W // 2, 1000), "珈琲豆が、正しく理解されて\n飲まれる手伝い。\n翻訳の手伝いを、\nさせてください。", 66, FG, a, "mm", spacing=28)
    b = fade(t, 4.0)
    if b > 0:
        d.rounded_rectangle((180, 1420, W - 180, 1560), 70, fill=mix(AMBER, b))
        d.text((W // 2, 1490), "プロフィールのリンクから", font=font(46), fill=mix(BG, b, AMBER), anchor="mm")
    text(d, (W // 2, 1650), "「ロースターの方へ」", 40, SUB, b, "mm")


SCENES = [(0, 3, s_title), (3, 11, s_label), (11, 21, s_translate), (21, 32, s_results),
          (32, 44, s_method), (44, 52, s_deliver), (52, 60, s_cta)]


def frame(i):
    t = i / FPS
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    for st, en, fn in SCENES:
        if st <= t < en or (en == 60 and t >= st):
            fn(d, t - st)
            # fade in/out at scene edges
            edge = min(t - st, en - t)
            if edge < 0.2 and st > 0 and en < 60:
                a = 1 - edge / 0.2
                img = Image.blend(img, Image.new("RGB", (W, H), BG), a * 0.8)
            break
    return img


def audio(path):
    sr = 48000
    n = int(sr * DUR)
    t = np.arange(n) / sr
    chords = [[220.0, 277.18, 329.63], [196.0, 246.94, 293.66], [174.61, 220.0, 261.63], [196.0, 246.94, 329.63]]
    sig = np.zeros(n)
    seg = 4.0
    for k in range(int(DUR / seg)):
        c = chords[k % 4]
        s, e = int(k * seg * sr), int((k + 1) * seg * sr)
        tt = t[s:e] - k * seg
        env = np.minimum(1, tt / 0.8) * np.minimum(1, (seg - tt) / 0.8)
        for f in c:
            sig[s:e] += 0.12 * env * np.sin(2 * np.pi * f * tt) * (1 + 0.15 * np.sin(2 * np.pi * 0.3 * tt))
            sig[s:e] += 0.04 * env * np.sin(2 * np.pi * f * 2 * tt)
    for st, _, _ in SCENES:
        s = int(st * sr)
        L = int(0.25 * sr)
        tt = np.arange(L) / sr
        sig[s:s + L] += 0.5 * np.exp(-tt * 18) * np.sin(2 * np.pi * 880 * tt)
    fadeout = np.minimum(1, (DUR - t) / 1.5)
    sig *= fadeout
    sig /= np.max(np.abs(sig)) + 1e-9
    pcm = (sig * 0.6 * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    wav = out / "_tmp_audio.wav"
    audio(wav)
    silent = out / "_tmp_video.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                          "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "medium", str(silent)],
                         stdin=subprocess.PIPE)
    for i in range(N):
        p.stdin.write(frame(i).tobytes())
    p.stdin.close()
    p.wait()
    final = out / "tob_roaster_monitor_A.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(silent), "-i", str(wav),
                    "-af", "loudnorm=I=-14:TP=-2.5:LRA=7", "-ar", "48000", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", str(final)], check=True)
    frame(int(1.8 * FPS)).save(out / "tob_roaster_monitor_A_cover.png")
    for sec in (1.8, 8.5, 14, 29, 42, 49, 58):
        frame(int(sec * FPS)).save(out / f"_check_{int(sec*10):03d}.png")
    wav.unlink()
    silent.unlink()


if __name__ == "__main__":
    main()
