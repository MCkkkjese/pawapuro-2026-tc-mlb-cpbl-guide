# -*- coding: utf-8 -*-
"""重新繪製芬威計分板／大螢幕／看板的高解析度貼圖（OOTP 原圖只有 77~291px 高、模糊）。
輸出到 hd_tex/<原檔名>.png，inject_v2.resolve_tex 會優先使用。以 2 倍寬度繪製再縮小，文字邊緣乾淨。"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "hd_tex")
SUP = "/System/Library/Fonts/Supplemental/"
F = {
    "din": SUP + "DIN Condensed Bold.ttf",
    "dina": SUP + "DIN Alternate Bold.ttf",
    "impact": SUP + "Impact.ttf",
    "arialb": SUP + "Arial Bold.ttf",
    "arialblk": SUP + "Arial Black.ttf",
    "narrow": SUP + "Arial Narrow Bold.ttf",
    "georgia": SUP + "Georgia Bold.ttf",
    "copper": SUP + "Copperplate.ttc",
}

MONSTER = (33, 66, 50)
MONSTER_D = (22, 44, 34)
RED = (189, 30, 45)
NAVY = (18, 36, 74)
WHITE = (245, 245, 240)
YELLOW = (250, 204, 40)


def font(name, size):
    return ImageFont.truetype(F[name], int(size))


def text_c(d, box, s, fnt, fill, anchor="mm"):
    x0, y0, x1, y1 = box
    d.text(((x0 + x1) / 2, (y0 + y1) / 2), s, font=fnt, fill=fill, anchor=anchor)


def fit_font(d, s, name, w, h):
    size = h
    while size > 6:
        f = font(name, size)
        b = d.textbbox((0, 0), s, font=f)
        if b[2] - b[0] <= w and b[3] - b[1] <= h:
            return f
        size -= 1
    return font(name, 6)


def text_fit(d, box, s, name, fill, pad=0.08):
    x0, y0, x1, y1 = box
    w, h = (x1 - x0) * (1 - 2 * pad), (y1 - y0) * (1 - 2 * pad)
    f = fit_font(d, s, name, w, h)
    text_c(d, box, s, f, fill)


def slot(d, box, s, name="din", fg=WHITE, bg=MONSTER_D):
    d.rectangle(box, fill=bg)
    text_fit(d, box, s, name, fg, 0.12)


def canvas(w, h, bg):
    im = Image.new("RGB", (w, h), bg)
    return im, ImageDraw.Draw(im)


def save(im, name, w):
    """縮回目標寬度（超取樣反鋸齒）。"""
    h = round(im.height * w / im.width)
    im.resize((w, h), Image.LANCZOS).save(os.path.join(OUT, name))


# ---------- 綠色怪物手動計分板（score1，比例 15.2:1） ----------
def score1():
    W, H = 4672, 308
    im, d = canvas(W, H, MONSTER)
    x = 0

    def panel(w, bg):
        nonlocal x
        b = (x + 6, 6, x + w - 6, H - 6)
        d.rectangle(b, fill=bg)
        x += w
        return b

    b = panel(420, WHITE)
    text_fit(d, (b[0], b[1], b[2], b[1] + (b[3] - b[1]) * 0.62), "MINUTE CLINIC", "arialblk", RED)
    text_fit(d, (b[0], b[1] + (b[3] - b[1]) * 0.6, b[2], b[3]), "CVS PHARMACY", "arialb", RED)
    # AL EAST 戰績
    b = panel(520, MONSTER)
    text_fit(d, (b[0], b[1], b[2], b[1] + 52), "AL EAST    W   L   GB", "din", WHITE)
    teams = ["NEW YORK", "TAMPA BAY", "BALTIMORE", "BOSTON", "TORONTO"]
    for i, t in enumerate(teams):
        y = b[1] + 56 + i * 46
        text_fit(d, (b[0] + 10, y, b[0] + 260, y + 44), t, "din", WHITE, 0.02)
        for j, v in enumerate(["0", "0", "-"]):
            slot(d, (b[0] + 290 + j * 74, y + 3, b[0] + 352 + j * 74, y + 42), v)
    b = panel(420, WHITE)
    text_fit(d, (b[0], b[1], b[2], b[1] + 90), "WHO BUT", "arialb", NAVY)
    text_fit(d, (b[0], b[1] + 80, b[2], b[3] - 50), "W.B.MASON", "arialblk", NAVY)
    text_fit(d, (b[0], b[3] - 60, b[2], b[3]), "SINCE 1898", "arialb", NAVY)
    # 本場比分（FENWAY PARK 1~10 R H E）
    b = panel(1100, MONSTER)
    text_fit(d, (b[0], b[1], b[2], b[1] + 56), "F E N W A Y   P A R K", "din", WHITE)
    cols = [str(i) for i in range(1, 11)] + ["R", "H", "E"]
    cx0 = b[0] + 260
    cw = (b[2] - cx0 - 10) / len(cols)
    for j, c in enumerate(cols):
        text_fit(d, (cx0 + j * cw, b[1] + 56, cx0 + (j + 1) * cw, b[1] + 104), c, "din", YELLOW if c in "RHE" else WHITE)
    for i, t in enumerate(["VISITORS", "RED SOX"]):
        y = b[1] + 112 + i * 72
        text_fit(d, (b[0] + 10, y, cx0 - 10, y + 64), t, "din", WHITE, 0.04)
        for j in range(len(cols)):
            slot(d, (cx0 + j * cw + 5, y + 4, cx0 + (j + 1) * cw - 5, y + 64), "0" if j < 3 or j >= 10 else "")
    lab = ["AT BAT", "BALL", "STRIKE", "OUT"]
    for k, s in enumerate(lab):
        xx = b[0] + 20 + k * 280
        text_fit(d, (xx, b[3] - 52, xx + 150, b[3] - 4), s, "din", WHITE)
        d.ellipse((xx + 160, b[3] - 46, xx + 200, b[3] - 8), fill=MONSTER_D)
    # 美聯 / 國聯其他場比分
    for title in ("AMERICAN LEAGUE", "NATIONAL LEAGUE"):
        b = panel(700, MONSTER)
        text_fit(d, (b[0], b[1], b[2], b[1] + 52), title, "din", WHITE)
        for r in range(3):
            for c2 in range(2):
                y = b[1] + 60 + r * 76
                xx = b[0] + 10 + c2 * 345
                slot(d, (xx, y, xx + 60, y + 68), str(r * 2 + c2 + 1))
                slot(d, (xx + 70, y, xx + 170, y + 32), "---", "din")
                slot(d, (xx + 70, y + 36, xx + 170, y + 68), "---", "din")
                slot(d, (xx + 180, y, xx + 230, y + 32), "0")
                slot(d, (xx + 180, y + 36, xx + 230, y + 68), "0")
    b = panel(420, MONSTER_D)
    text_fit(d, (b[0], b[1], b[2], b[1] + 120), "F.W.WEBB", "georgia", WHITE)
    text_fit(d, (b[0], b[1] + 130, b[2], b[3]), "SINCE 1866", "georgia", WHITE)
    b = panel(W - x, MONSTER_D)
    text_fit(d, b, "HYUNDAI", "arialblk", WHITE)
    save(im, "score1.jpg.png", 2048)


# ---------- 外野小螢幕：投打對決（score2，5.4:1） ----------
def score2():
    W, H = 2580, 480
    im, d = canvas(W, H, (40, 62, 52))
    d.rectangle((0, 0, W, 80), fill=(28, 46, 38))
    text_fit(d, (20, 0, 700, 80), "AWAY", "din", YELLOW)
    text_fit(d, (W - 700, 0, W - 20, 80), "HOME", "din", YELLOW)
    text_fit(d, (1000, 0, 1580, 80), "PITCH  92 MPH", "din", WHITE)
    for side, x0 in (("VISITOR", 40), ("RED SOX", W - 900)):
        d.rectangle((x0, 110, x0 + 860, 460), fill=(28, 46, 38))
        text_fit(d, (x0, 120, x0 + 860, 220), side, "dina", WHITE)
        for j, (k, v) in enumerate((("AVG", ".281"), ("HR", "24"), ("RBI", "77"))):
            xx = x0 + 30 + j * 280
            text_fit(d, (xx, 240, xx + 240, 300), k, "din", YELLOW)
            slot(d, (xx, 310, xx + 240, 440), v, "dina")
    for j, (k, v) in enumerate((("BALLS", "3"), ("STRIKES", "1"), ("OUTS", "2"))):
        xx = 980 + j * 210
        text_fit(d, (xx, 120, xx + 190, 190), k, "din", WHITE)
        slot(d, (xx + 20, 200, xx + 170, 440), v, "dina", YELLOW)
    save(im, "score2.jpg.png", 1280)


# ---------- 右外野看板：廣告＋打線＋PLAY BALL（score3，6.7:1） ----------
def score3():
    W, H = 3360, 500
    im, d = canvas(W, H, (30, 30, 34))
    d.rectangle((0, 0, 1220, H), fill=RED)
    text_fit(d, (60, 60, 1160, 440), "JUST PLAY", "impact", WHITE)
    d.rectangle((1220, 0, 2160, H), fill=(36, 52, 44))
    pos = ["LF", "3B", "SS", "DH", "1B", "2B", "CF", "C", "RF"]
    rh = (H - 20) / 9
    for i, p in enumerate(pos):
        y = 10 + i * rh
        text_fit(d, (1240, y, 1340, y + rh), p, "din", WHITE, 0.05)
        text_fit(d, (1360, y, 1900, y + rh), "-" * 12, "din", (180, 200, 190), 0.05)
        text_fit(d, (1960, y, 2140, y + rh), "0-0", "din", WHITE, 0.05)
    d.rectangle((2160, 0, W, H), fill=NAVY)
    text_fit(d, (2200, 40, W - 40, 340), "PLAY BALL", "impact", WHITE)
    for k in range(6):
        d.polygon([(2260 + k * 40, 400), (2290 + k * 40, 430), (2260 + k * 40, 460)], fill=RED)
        d.polygon([(W - 260 - k * 40, 400), (W - 290 - k * 40, 430), (W - 260 - k * 40, 460)], fill=RED)
    text_fit(d, (2560, 380, 2960, 480), "BOSTON", "din", WHITE)
    save(im, "score3.jpg.png", 1680)


# ---------- 中外野大螢幕（score4，2.53:1） ----------
def score4():
    W, H = 2948, 1164
    im, d = canvas(W, H, (25, 25, 28))
    for x0 in (0, W - 530):
        d.rectangle((x0 + 10, 10, x0 + 520, H - 10), fill=RED)
        text_fit(d, (x0 + 40, 120, x0 + 490, 520), "RED", "impact", WHITE)
        text_fit(d, (x0 + 40, 560, x0 + 490, 960), "SOX", "impact", WHITE)
    cx0, cx1 = 560, W - 560
    d.rectangle((cx0, 10, cx1, H - 10), fill=(46, 72, 60))
    d.rectangle((cx0 + 40, 40, cx0 + 760, 220), fill=(30, 50, 40), outline=(160, 180, 170), width=6)
    text_fit(d, (cx0 + 40, 40, cx0 + 760, 220), "BOS", "dina", WHITE)
    d.rectangle((cx0 + 40, 260, cx0 + 1100, 440), fill=(30, 50, 40), outline=(160, 180, 170), width=6)
    text_fit(d, (cx0 + 40, 260, cx0 + 1100, 440), "NOW BATTING", "dina", YELLOW)
    # 右上：打者背號大字
    d.rectangle((cx1 - 640, 40, cx1 - 40, 600), fill=(150, 25, 38))
    text_fit(d, (cx1 - 640, 60, cx1 - 40, 520), "#2", "impact", WHITE)
    text_fit(d, (cx1 - 640, 500, cx1 - 40, 600), "RED SOX", "din", WHITE)
    stats = (("AVG", ".309"), ("HR", "33"), ("RBI", "117"), ("OBP", ".384"), ("SLG", ".555"))
    sw = (cx1 - cx0 - 80) / 5
    for j, (k, v) in enumerate(stats):
        xx = cx0 + 40 + j * sw
        text_fit(d, (xx, 640, xx + sw - 30, 720), k, "din", WHITE)
        d.rectangle((xx, 730, xx + sw - 30, 900), fill=(30, 50, 40), outline=(160, 180, 170), width=5)
        text_fit(d, (xx, 730, xx + sw - 30, 900), v, "dina", WHITE)
    d.rectangle((cx0 + 40, 950, cx1 - 40, H - 40), fill=WHITE)
    text_fit(d, (cx0 + 40, 950, cx1 - 40, H - 40), "FENWAY PARK  ·  BOSTON", "arialblk", NAVY)
    save(im, "score4.jpg.png", 1474)


# ---------- 內野緞帶看板（score_slim1，18.9:1；score_slim2，9.4:1） ----------
def score_slim1():
    W, H = 5732, 304
    im, d = canvas(W, H, (28, 28, 30))
    d.rectangle((0, 0, 1000, H), fill=NAVY)
    text_fit(d, (30, 20, 970, H - 20), "BASEBALL", "impact", WHITE)
    d.rectangle((1000, 0, 3500, H), fill=(70, 20, 28))
    text_fit(d, (1050, 10, 2000, 150), "VISITORS", "dina", WHITE)
    text_fit(d, (1050, 154, 2000, 294), "RED SOX", "dina", WHITE)
    for j, c in enumerate("RHE"):
        xx = 2100 + j * 200
        text_fit(d, (xx, 0, xx + 180, 100), c, "dina", YELLOW)
        text_fit(d, (xx, 100, xx + 180, 200), "0", "dina", WHITE)
        text_fit(d, (xx, 200, xx + 180, 300), "0", "dina", WHITE)
    for j, (c, v) in enumerate((("B", "0"), ("S", "0"), ("O", "0"))):
        y = 6 + j * 98
        text_fit(d, (2750, y, 2880, y + 96), c, "dina", YELLOW)
        text_fit(d, (2900, y, 3030, y + 96), v, "dina", WHITE)
    d.rectangle((3500, 0, 4700, H), fill=RED)
    text_fit(d, (3540, 30, 4660, H - 30), "RED SOX", "impact", WHITE)
    d.rectangle((4700, 0, W, H), fill=(30, 90, 170))
    text_fit(d, (4740, 30, W - 40, H - 30), "BOYS & GIRLS CLUBS", "arialblk", WHITE)
    save(im, "score_slim1.jpg.png", 2048)


def score_slim2():
    W, H = 3208, 340
    im, d = canvas(W, H, (40, 40, 44))
    d.rectangle((0, 0, 560, H), fill=RED)
    text_fit(d, (20, 20, 540, H - 20), "BOS", "impact", WHITE)
    text_fit(d, (600, 10, 1300, 170), "PITCHER", "dina", WHITE)
    text_fit(d, (600, 170, 1300, 330), "# 57", "dina", YELLOW)
    labels = (("BALLS", "0"), ("STRIKES", "2"), ("TOTAL", "2"), ("MPH", "87"))
    for j, (k, v) in enumerate(labels):
        xx = 1380 + j * 300
        text_fit(d, (xx, 10, xx + 280, 120), k, "din", YELLOW)
        text_fit(d, (xx, 120, xx + 280, 320), v, "dina", WHITE)
    for j, (k, v) in enumerate((("W-L", "19-6"), ("ERA", "3.81"), ("SO", "213"))):
        xx = 2600 + j * 200
        text_fit(d, (xx, 10, xx + 190, 120), k, "din", YELLOW)
        text_fit(d, (xx, 120, xx + 190, 320), v, "dina", WHITE)
    save(im, "score_slim2.jpg.png", 1604)


def main():
    os.makedirs(OUT, exist_ok=True)
    for f in (score1, score2, score3, score4, score_slim1, score_slim2):
        f()
    print("hd textures:", sorted(os.listdir(OUT)))


if __name__ == "__main__":
    main()
