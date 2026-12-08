"""hakko.3d toB案内リール（お問い合わせ版）簡易レンダラ。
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


SAFE_BOTTOM = int(H * 0.8)  # 下端20%はインスタUIに被るので使わない（役割手順書④）
EN = (186, 192, 200)


def header(d, tag):
    d.text((60, 70), "@hakko.3d", font=font(34), fill=AMBER)
    d.text((W - 60, 70), tag, font=font(26), fill=SUB, anchor="ra")


def footer(d):
    d.text((W - 60, 112), "※ 模式的な映像です / Schematic", font=font(20), fill=SUB, anchor="ra")


def jp_en(d, y, jp, en, jsize, color=FG, a=1.0, esize=None, gap=16, jsp=18):
    """日本語（上）＋英語（下・小さめ）を中央揃えで描き、英語の下端yを返す"""
    if a <= 0:
        return y
    esize = esize or max(22, int(jsize * 0.52))
    jl = jp.count("\n") + 1
    jh = jl * jsize + (jl - 1) * jsp
    text(d, (W // 2, y), jp, jsize, color, a, "ma", spacing=jsp)
    ey = y + jh + gap
    text(d, (W // 2, ey), en, esize, EN, a, "ma", bold=False, spacing=8)
    el = en.count("\n") + 1
    return ey + el * esize + (el - 1) * 8


# ---------- scenes ----------

def s_title(d, t):
    # 0-3s
    header(d, "")
    text(d, (W // 2, 440), "Anaerobic Natural", 60, (60, 66, 76), 1.0, "mm")
    y = jp_en(d, 620, "コーヒー豆の翻訳、\nさせてください", "Let us translate your coffee beans.",
              104, FG, fade(t, 0.0, 0.5), esize=46, gap=34, jsp=30)
    jp_en(d, y + 90, "コーヒー豆を届ける方へ。\nhakko.3dからのお願いです", "To everyone who brings coffee beans to people:\na request from hakko.3d",
          46, AMBER, fade(t, 0.6), esize=28)


def s_label(d, t):
    # 3-11s
    header(d, "FOR COFFEE SELLERS")
    footer(d)
    x0, y0, x1, y1 = 200, 200, 880, 600
    d.rounded_rectangle((x0, y0, x1, y1), 30, fill=(196, 170, 128))
    d.rounded_rectangle((x0 + 60, y0 + 90, x1 - 60, y0 + 330), 16, fill=(245, 240, 228))
    d.text((W // 2, y0 + 140), "ETHIOPIA", font=font(40), fill=(60, 50, 40), anchor="mm")
    hl = fade(t, 0.3)
    if hl > 0:
        d.rectangle((x0 + 80, y0 + 195, x1 - 80, y0 + 270), fill=mix(AMBER, 0.55 * hl, (245, 240, 228)))
    d.text((W // 2, y0 + 232), "Process: Anaerobic Natural", font=font(40), fill=(30, 30, 30), anchor="mm")
    d.text((W // 2, y0 + 295), "(一般名の例。実在の商品ではありません)", font=font(22), fill=(110, 100, 90), anchor="mm")
    y = jp_en(d, 650, "あなたが書いた、ラベルの一行。", "The one line you wrote on the label.",
              54, FG, fade(t, 0.5), esize=30)
    jp_en(d, y + 20, "飲む人には、こう読まれているかもしれない（例）",
          "It may be read like this by drinkers (examples)", 34, SUB, fade(t, 1.8), esize=24, gap=10)
    qs = [("発酵って、傷んでる？", "Fermented = spoiled?"),
          ("ナチュラルって、無農薬？", "Natural = organic?"),
          ("なんで、この値段？", "Why this price?")]
    for i, (q, e) in enumerate(qs):
        a = fade(t, 2.6 + i * 1.1)
        if a <= 0:
            continue
        yy = 960 + i * 185 + int((1 - a) * 30)
        bw = 660
        bx = 210 if i % 2 == 0 else 290
        d.rounded_rectangle((bx, yy, bx + bw, yy + 160), 40, fill=mix(PANEL, a), outline=mix(ROSE, a), width=3)
        d.text((bx + bw // 2, yy + 58), q, font=font(46), fill=mix(FG, a), anchor="mm")
        d.text((bx + bw // 2, yy + 118), e, font=font(28), fill=mix(EN, a), anchor="mm")


def s_translate(d, t):
    # 11-21s
    header(d, "WHAT WE DO")
    footer(d)
    jp_en(d, 190, "hakko.3dは、精製と発酵の工程を\n3Dで「見える形」に翻訳しています",
          "hakko.3d translates coffee processing\nand fermentation into 3D visuals.", 48, FG, fade(t, 0.0), esize=28)
    seg = t / (10.0 / 3)
    k = int(min(2, seg))
    lt = (t - k * 10.0 / 3)
    cx, cy = W // 2, 860
    labels = [("アナエロビック：密閉タンクで酸素が減っていく", "Anaerobic: oxygen runs out in a sealed tank"),
              ("ハニー：果肉の粘液を残したまま乾かす", "Honey: dried with the mucilage left on"),
              ("デカフェ：生豆からカフェインを抜く", "Decaf: caffeine removed from green beans")]
    if k == 0:
        d.rounded_rectangle((cx - 240, cy - 280, cx + 240, cy + 280), 40, outline=TEAL, width=6)
        d.rectangle((cx - 60, cy - 315, cx + 60, cy - 280), fill=TEAL)
        rng = np.random.default_rng(1)
        for i in range(70):
            px = cx - 200 + (i * 37) % 400
            py = cy + 250 - ((i * 53 + int(lt * 140)) % 500)
            alive = 1.0 - ease(lt / 3.0) if i % 3 else 1.0 - ease(lt / 2.0)
            if rng.random() < alive:
                d.ellipse((px - 9, py - 9, px + 9, py + 9), outline=(150, 200, 255), width=3)
        for i in range(14):
            px = cx - 180 + (i % 5) * 90
            py = cy + 90 + (i // 5) * 75
            d.ellipse((px - 32, py - 32, px + 32, py + 32), fill=(170, 40, 50))
        d.text((cx + 280, cy - 240), "O2", font=font(44), fill=(150, 200, 255))
    elif k == 1:
        rr = [(280, (170, 40, 50)), (235, (230, 180, 90)), (185, (245, 225, 170)), (145, (200, 190, 160)), (110, (120, 150, 90))]
        for i, (r, c) in enumerate(rr):
            if i == 0:
                c = mix(c, 1.0 - ease(lt / 1.5))
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c)
        d.text((cx, cy + 320), "果肉・粘液（mucilage）を残す", font=font(30), fill=AMBER, anchor="mm")
    else:
        d.ellipse((cx - 170, cy - 230, cx + 170, cy + 230), fill=(110, 140, 90))
        d.line((cx, cy - 190, cx, cy + 190), fill=(80, 100, 60), width=10)
        for i in range(10):
            ang = i * 0.63
            r = 110 + ease(lt / 3.0) * 360 * ((i % 4) + 1) / 4
            px, py = cx + r * math.cos(ang), cy + r * math.sin(ang)
            a = 1.0 - ease((lt - 1.5) / 1.8)
            d.text((px, py), "caffeine", font=font(26), fill=mix(ROSE, max(a, 0)), anchor="mm")
    jl, el = labels[k]
    jp_en(d, 1260, jl, el, 40, AMBER, fade(lt, 0.1), esize=28)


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
    jp_en(d, 160, "これまでの実績（2026年12月時点）", "Our track record (as of Dec 2026)", 44, FG, fade(t, 0.0), esize=26, gap=10)
    x0, y0 = 60, 290
    BGT = (247, 246, 243)
    d.rounded_rectangle((x0, y0, W - 60, y0 + 690), 20, fill=BGT)
    d.text((x0 + 30, y0 + 24), "投稿マスタ（@hakko.3d）", font=font(32), fill=(40, 40, 40))
    d.text((x0 + 30, y0 + 72), "ネタ・タイトル / Title", font=font(22), fill=(120, 120, 120))
    d.text((x0 + 800, y0 + 72), "リーチ Reach", font=font(22), fill=(120, 120, 120), anchor="ra")
    d.text((x0 + 940, y0 + 72), "保存 Saves", font=font(22), fill=(120, 120, 120), anchor="ra")
    shown = min(len(ROWS), int(t * 2.2) + 1)
    for i in range(shown):
        y = y0 + 110 + i * 68
        a = fade(t, i / 2.2, 0.3)
        name, r, s = ROWS[i]
        c = mix((30, 30, 30), a, BGT)
        d.line((x0 + 20, y, W - 80, y), fill=(225, 223, 218), width=2)
        d.text((x0 + 30, y + 18), name, font=font(27), fill=c)
        d.text((x0 + 800, y + 18), f"{r:,}", font=font(27), fill=c, anchor="ra")
        d.text((x0 + 940, y + 18), f"{s:,}", font=font(27), fill=c, anchor="ra")
    d.text((x0 + 30, y0 + 660), "※ 7日時点の値。Notionの実データから作成した画面の模式 / 7-day values, schematic of our Notion",
           font=font(18), fill=(130, 130, 130))
    big = [("コーヒーの解説 累計リーチ", "Total reach (coffee posts)", "約20万", "~200K", 4.0),
           ("保存", "Saves", "5,000回超", "5,000+", 5.8),
           ("フォロワー", "Followers", "約3,700人", "~3,700", 7.6)]
    for i, (lab, elab, val, ev, st) in enumerate(big):
        a = fade(t, st)
        y = 1010 + i * 135
        text(d, (80, y + 10), lab, 34, SUB, a)
        text(d, (80, y + 55), elab, 24, EN, a, bold=False)
        text(d, (W - 80, y), val, 76, AMBER, a, "ra")
        text(d, (W - 80, y + 82), ev, 24, EN, a, "ra", bold=False)
    jp_en(d, 1420, "保存＝あとで見返す人がいる", "Saves = people come back to it", 38, TEAL, fade(t, 6.4), esize=24, gap=8)
    d.text((W - 60, 112), "Instagramインサイト合計（コーヒー回・未記入除く）", font=font(18), fill=SUB, anchor="ra")


def s_method(d, t):
    # 32-44s
    header(d, "HOW WE WORK")
    footer(d)
    jp_en(d, 170, "進め方", "How we work", 60, FG, fade(t, 0.0), esize=30, gap=10)
    items = [("すべての主張に、出典をつける", "Every claim is sourced"),
             ("豆は、飲んでから翻訳する", "We taste before we translate"),
             ("味は決めつけない", "We never dictate the taste"),
             ("事実関係は、公開前に確認してもらう", "You check the facts before release")]
    for i, (s, e) in enumerate(items):
        a = fade(t, 0.5 + i * 1.0)
        y = 330 + i * 120
        d.ellipse((80, y, 145, y + 65), fill=mix(AMBER, a))
        d.text((112, y + 32), str(i + 1), font=font(38), fill=mix(BG, a, AMBER), anchor="mm")
        text(d, (180, y + 2), s, 42, FG, a)
        text(d, (180, y + 56), e, 26, EN, a, bold=False)
    jp_en(d, 830, "画面では、3つを分けて書きます", "On screen, we keep these three apart", 38, SUB, fade(t, 5.0), esize=24, gap=8)
    bands = [("事実", "Facts", "生産者・販売元の情報＋公開資料", TEAL),
             ("販売元のフレーバーノート", "Your tasting notes", "あなたが書いた味の言葉", AMBER),
             ("一消費者の感想", "Our impression as a consumer", "hakko.3dが飲んで感じたこと", ROSE)]
    for i, (h, eh, sub, c) in enumerate(bands):
        a = fade(t, 5.6 + i * 0.9)
        y = 950 + i * 185
        d.rounded_rectangle((80, y, W - 80, y + 165), 24, fill=mix(PANEL, a), outline=mix(c, a), width=5)
        d.rectangle((80, y, 110, y + 165), fill=mix(c, a))
        text(d, (150, y + 22), h, 42, c, a)
        text(d, (150, y + 76), eh, 26, EN, a, bold=False)
        text(d, (150, y + 116), sub, 30, FG, a, bold=False)


def s_deliver(d, t):
    # 44-52s
    header(d, "DELIVERABLES")
    footer(d)
    jp_en(d, 200, "集客のためではなく、\n正しく飲まれるために", "Not for more customers —\nfor your coffee to be understood.",
          68, FG, fade(t, 0.0), esize=34, jsp=24)
    cards = [("リール", "Reel", "60秒・コラボ投稿"), ("比較表の静止画", "Comparison chart", "商品ページ・店頭POPに"), ("キャプション", "Caption", "出典つき")]
    for i, (h, eh, sub) in enumerate(cards):
        a = fade(t, 1.0 + i * 0.8)
        x = 70 + i * 320
        y = 600 + int((1 - a) * 40)
        d.rounded_rectangle((x, y, x + 300, y + 520), 26, fill=mix(PANEL, a), outline=mix(TEAL, a), width=4)
        if i == 0:
            d.rounded_rectangle((x + 70, y + 50, x + 230, y + 300), 18, outline=mix(SUB, a), width=4)
            d.polygon([(x + 130, y + 130), (x + 130, y + 220), (x + 190, y + 175)], fill=mix(AMBER, a))
        elif i == 1:
            for r in range(4):
                for c in range(3):
                    d.rectangle((x + 50 + c * 70, y + 60 + r * 58, x + 110 + c * 70, y + 108 + r * 58), outline=mix(SUB, a), width=3)
        else:
            for r in range(6):
                d.line((x + 50, y + 70 + r * 40, x + 250 - (r % 2) * 60, y + 70 + r * 40), fill=mix(SUB, a), width=6)
        text(d, (x + 150, y + 360), h, 38, FG, a, "mm")
        text(d, (x + 150, y + 410), eh, 24, EN, a, "mm", bold=False)
        text(d, (x + 150, y + 460), sub, 24, SUB, a, "mm", bold=False)
    jp_en(d, 1220, "商品ページや店頭でも、\nそのまま説明に使えます", "Ready to use on your product page and in store.",
          46, AMBER, fade(t, 3.6), esize=28, jsp=18)


def s_cta(d, t):
    # 52-60s
    header(d, "CONTACT")
    y = jp_en(d, 170, "まずは、お問い合わせから。", "Start with an inquiry.", 62, AMBER, fade(t, 0.0), esize=34, gap=12)
    y = jp_en(d, y + 24, "お話を伺って、こちらからプランをご提案します",
              "We'll listen first, then propose a plan.", 40, FG, fade(t, 0.4), esize=26, gap=8)
    jp_en(d, y + 24, "豆は可能であれば、サンプルをお送りいただけると、\n翻訳者であり一次消費者でもある私も、\nより力になれると考えています",
          "If possible, a sample of the beans lets me help more,\nas both translator and first-hand consumer.",
          32, SUB, fade(t, 0.9), esize=22, gap=10, jsp=12)
    jp_en(d, 760, "珈琲豆が、正しく理解されて\n飲まれる手伝い。\n翻訳の手伝いを、\nさせてください。",
          "Helping your coffee be understood\nand enjoyed. Let us help translate it.", 60, FG, fade(t, 2.0, 0.6), esize=30, gap=26, jsp=22)
    b = fade(t, 4.0)
    if b > 0:
        d.rounded_rectangle((170, 1280, W - 170, 1400), 60, fill=mix(AMBER, b))
        d.text((W // 2, 1340), "プロフィールのリンクから", font=font(46), fill=mix(BG, b, AMBER), anchor="mm")
    jp_en(d, 1422, "「翻訳のご相談」", "Link in bio: \u201cTranslation inquiry\u201d", 36, SUB, b, esize=24, gap=6)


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
    final = out / "tob_translation_inquiry.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(silent), "-i", str(wav),
                    "-af", "loudnorm=I=-14:TP=-2.5:LRA=7", "-ar", "48000", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", str(final)], check=True)
    frame(int(1.8 * FPS)).save(out / "tob_translation_inquiry_cover.png")
    for sec in (1.8, 8.5, 14, 29, 42, 49, 58):
        frame(int(sec * FPS)).save(out / f"_check_{int(sec*10):03d}.png")
    wav.unlink()
    silent.unlink()


if __name__ == "__main__":
    main()
