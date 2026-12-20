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


# ---------- 綠色怪物手動計分板（score1）----------
# 依實景照片（Wikimedia Commons: Fenway_Scoreboard_02-May-2018.jpg）重畫：
# 左 W.B.MASON「SINCE 1898」／ FENWAY PARK 1~10 R H E 線上比分＋AT BAT BALL STRIKE OUT (H)(E) 燈
# ／ AMERICAN LEAGUE 兩欄（P IN R）／ NATIONAL LEAGUE 三欄 ／ 右 F.W.WEBB「Since 1866」。全部深綠底白字、黑底白字號碼牌。
SB = (34, 70, 55)        # 計分板綠
CARD = (24, 30, 27)      # 號碼牌
LINE = (225, 230, 222)


def score1():
    W, H = 5100, 300
    im, d = canvas(W, H, SB)
    def vline(x): d.rectangle((x - 3, 0, x + 3, H), fill=LINE)
    d.rectangle((0, 0, W, 5), fill=LINE); d.rectangle((0, H - 5, W, H), fill=LINE)
    def card(box, s=""):
        d.rectangle(box, fill=CARD)
        if s:
            text_fit(d, box, s, "din", WHITE, 0.10)
    def lab(box, s, fill=WHITE, f="din"):
        text_fit(d, box, s, f, fill, 0.04)
    # W.B.MASON
    x0, x1 = 0, 440
    lab((x0 + 20, 40, x1 - 20, 190), "W.B.MASON", WHITE, "arialblk")
    lab((x0 + 70, 195, x1 - 70, 265), "SINCE 1898", WHITE, "georgia")
    vline(x1)
    # FENWAY PARK 線上比分
    x0 = x1; x1 = x0 + 1500
    lab((x0 + 380, 12, x0 + 1060, 62), "F E N W A Y    P A R K")
    tx = x0 + 330; cw = 64
    for j in range(10):
        lab((tx + j * cw, 64, tx + (j + 1) * cw, 108), str(j + 1))
    rx = tx + 10 * cw + 40
    d.rectangle((rx - 22, 60, rx - 16, 222), fill=LINE)
    for j, c in enumerate("RHE"):
        lab((rx + j * 70, 64, rx + (j + 1) * 70, 108), c)
    lab((x0 + 20, 64, x0 + 80, 108), "P")
    teams = [("46", "VISITOR"), ("46", "BOSTON")]
    line = ["1200000", "0003101"]
    for i, (pn, tm) in enumerate(teams):
        y = 114 + i * 54
        card((x0 + 16, y, x0 + 84, y + 48), pn)
        lab((x0 + 92, y, tx - 8, y + 48), tm)
        for j in range(10):
            card((tx + j * cw + 4, y, tx + (j + 1) * cw - 4, y + 48), line[i][j] if j < len(line[i]) else "")
        for j, v in enumerate(["3" if i == 0 else "5", "10", "0"]):
            card((rx + j * 70 + 4, y, rx + (j + 1) * 70 - 4, y + 48), v)
    d.rectangle((x0, 226, x1, 231), fill=LINE)
    lab((x0 + 30, 238, x0 + 170, 290), "AT BAT"); card((x0 + 180, 240, x0 + 240, 290))
    def lights(xx, n, col):
        for k in range(n):
            d.ellipse((xx + k * 40, 252, xx + k * 40 + 26, 278), fill=col)
    lab((x0 + 270, 238, x0 + 380, 290), "BALL"); lights(x0 + 390, 3, (70, 120, 200))
    lab((x0 + 520, 238, x0 + 670, 290), "STRIKE"); lights(x0 + 680, 2, (200, 50, 50))
    lab((x0 + 780, 238, x0 + 880, 290), "OUT"); lights(x0 + 890, 2, (200, 50, 50))
    for k, c in enumerate("HE"):
        cx = rx + 20 + k * 110
        d.ellipse((cx, 240, cx + 50, 290), outline=WHITE, width=5); lab((cx, 240, cx + 50, 290), c)
    vline(x1)
    # 美聯 / 國聯
    def league(x0, title, cols):
        width = 540 * len(cols)
        lab((x0 + 60, 10, x0 + width - 60, 56), title)
        for c, teams in enumerate(cols):
            cx = x0 + c * 540
            if c: d.rectangle((cx - 2, 60, cx + 2, H - 8), fill=LINE)
            lab((cx + 14, 58, cx + 70, 96), "P"); lab((cx + 330, 58, cx + 410, 96), "IN"); lab((cx + 430, 58, cx + 500, 96), "R")
            for r, tm in enumerate(teams):
                y = 98 + r * 32
                card((cx + 14, y + 2, cx + 70, y + 30), str(10 + (r * 7 + c * 13) % 50))
                lab((cx + 80, y, cx + 230, y + 32), tm)
                card((cx + 340, y + 2, cx + 400, y + 30), "N" if r % 2 == 0 and r < 4 else "")
                card((cx + 430, y + 2, cx + 490, y + 30), str((r * 3 + c) % 9) if r % 3 else "")
        return x0 + width
    x1 = league(x1, "AMERICAN  LEAGUE", [["BAL", "LAA", "TB", "DET", "NYY", "HOU"], ["OAK", "SEA", "TOR", "MIN", "TEX", "CLE"]])
    vline(x1)
    x1 = league(x1, "NATIONAL  LEAGUE", [["PIT", "WSH", "CWS", "STL", "SD", "SF"], ["LAD", "ARI", "COL", "CHC", "PHI", "MIA"], ["MIL", "CIN", "ATL", "NYM"]])
    vline(x1)
    # F.W.WEBB
    lab((x1 + 30, 30, W - 30, 150), "F.W.WEBB", WHITE, "georgia")
    lab((x1 + 40, 170, W - 40, 260), "Since 1866", WHITE, "georgia")
    save(im, "score1.jpg.png", 4096)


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
