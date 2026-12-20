# -*- coding: utf-8 -*-
"""把看台貼圖上「畫死的觀眾」去掉，換成空座位（真正的 3D 觀眾由 SPECTKB 座位資料生成）。
讀 hd_tex_bak_paintedcrowd/ 原圖，找出空座位那一格當樣板，逐排鋪滿，走道欄保留。"""
import os, numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "hd_tex_bak_paintedcrowd"); DST = os.path.join(HERE, "hd_tex")
NAMES = ["seating_popularity2.jpg.png", "seating_popularity3.jpg.png", "seating_popularity4_red.jpg.png"]

def period(sig, lo, hi):
    f = np.abs(np.fft.rfft(sig - sig.mean())); n = len(sig)
    ks = np.arange(len(f)); ok = (ks > 0) & (n / np.maximum(ks, 1) >= lo) & (n / np.maximum(ks, 1) <= hi)
    k = ks[ok][np.argmax(f[ok])]; return n / k

def draw_seat(h, w, col):
    """程式畫一格空座位：上方靠背（圓角、上亮下暗）、下方水泥踏階"""
    t = np.zeros((h, w, 3), np.float32)
    tread = np.array([92, 92, 90], np.float32)
    t[:] = tread
    yy = np.arange(h)[:, None]; xx = np.arange(w)[None, :]
    back_h = int(h * 0.55)
    inside = (yy >= 1) & (yy < back_h) & (xx >= 1) & (xx < w - 1)
    # 圓角
    cx0, cx1 = 1 + 3, w - 2 - 3
    corner = (yy < 4) & (((xx < cx0) & ((xx - cx0) ** 2 + (yy - 4) ** 2 > 9)) | ((xx > cx1) & ((xx - cx1) ** 2 + (yy - 4) ** 2 > 9)))
    inside &= ~corner
    shade = 1.25 - 0.55 * (yy / back_h) - 0.15 * np.abs(xx - w / 2) / (w / 2)
    seat = np.array(col, np.float32)[None, None, :] * shade[..., None]
    t = np.where(inside[..., None], seat, t)
    t[back_h:back_h + 3] *= 0.55                  # 椅子下方陰影
    t[back_h + 3:back_h + 5] *= 0.8
    t[-2:] *= 0.7                                 # 下一階的邊
    return np.clip(t, 0, 255)

def run(name):
    a = np.asarray(Image.open(os.path.join(SRC, name)).convert("RGB")).astype(np.float32)
    H, W, _ = a.shape
    sat = a.max(2) - a.min(2); aisle = sat.mean(0) < 12
    g = a[..., 1] - (a[..., 0] + a[..., 2]) / 2; r = a[..., 0] - (a[..., 1] + a[..., 2]) / 2
    seatc = np.maximum(g, r)                      # 座椅顏色強度（綠或紅）
    py = period(a[:, ~aisle].mean((1, 2)), 30, 46)
    px = period(seatc[:, ~aisle].mean(0), 16, 32)
    py_i = int(round(py)); px_i = int(round(px))
    # 相位：每排座椅靠背最飽和的那一行
    prof = np.array([seatc[y::py_i, ~aisle].mean() if True else 0 for y in range(py_i)])
    ph = int(np.argmax(prof)) - py_i // 4
    # 找空座位：一格內座椅色佔比最高的
    best, tile = -1, None
    for y0 in range(ph % py_i, H - py_i, py_i):
        for x0 in range(0, W - px_i):
            if aisle[x0:x0 + px_i].any(): continue
            c = seatc[y0:y0 + int(py_i * 0.6), x0:x0 + px_i]
            sc = (c > 25).mean()
            if sc > best: best, tile, bx, by = sc, a[y0:y0 + py_i, x0:x0 + px_i].copy(), x0, y0
    tile = draw_seat(py_i, px_i, (22, 92, 52))
    # 排的顏色：原圖該排綠多還是紅多
    out = a.copy()
    tg = draw_seat(py_i, px_i, (22, 92, 52)); tr = draw_seat(py_i, px_i, (128, 30, 30))
    y0 = ph % py_i - py_i
    while y0 < H:
        ys = slice(max(y0, 0), min(y0 + py_i, H))
        band_g = (g[ys][:, ~aisle] > 25).sum(); band_r = (r[ys][:, ~aisle] > 25).sum()
        t = tr if band_r > band_g else tg
        rowimg = np.tile(t, (1, W // px_i + 2, 1))[:, :W]
        rowimg = rowimg[max(0, -y0):max(0, -y0) + (ys.stop - ys.start)]
        blk = out[ys]; blk[:, ~aisle] = rowimg[:, ~aisle]; out[ys] = blk
        y0 += py_i
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(os.path.join(DST, name))
    print(name, "row", round(py, 2), "seat", round(px, 2), "empty-seat score", round(best, 2), "at", bx, by)

if __name__ == "__main__":
    for n in NAMES: run(n)
