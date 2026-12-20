# -*- coding: utf-8 -*-
"""寬看板「摺疊」：遊戲只吃正方形貼圖，15:1 的計分板塞進 1024² 會變成垂直方向 15 倍過取樣，
GPU 依較大的導數選 mip → 遠看整片糊掉。把看板沿寬度切成 k 段、每段放貼圖的一列，
讓貼圖像素接近正方形（k≈√寬高比），幾何也照 u 切開對應。"""
import math
import numpy as np
from PIL import Image

SIZE = 1024
GUTTER = 4


def k_for(aspect):
    return max(1, min(8, int(round(math.sqrt(aspect)))))


def atlas(src_rgba, k):
    """src_rgba: PIL RGBA 原圖 → (SIZE,SIZE,4) uint8；第 i 列 = 原圖第 i 段。"""
    W, H = src_rgba.size
    rh = SIZE // k
    out = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    for i in range(k):
        x0, x1 = round(i * W / k), round((i + 1) * W / k)
        piece = src_rgba.crop((x0, 0, x1, H)).resize((SIZE, rh - 2 * GUTTER), Image.LANCZOS)
        y = i * rh
        out.paste(piece, (0, y + GUTTER))
        # 上下各補 GUTTER 像素（複製邊緣列），避免 mip 互相滲色
        top = piece.crop((0, 0, SIZE, 1)).resize((SIZE, GUTTER))
        bot = piece.crop((0, piece.height - 1, SIZE, piece.height)).resize((SIZE, GUTTER))
        out.paste(top, (0, y)); out.paste(bot, (0, y + rh - GUTTER))
    return np.array(out)


def _clip(poly, u0, u1):
    """poly: list of (pos3, nor3, uv2) ; 保留 u0<=u<=u1 的部分。"""
    def clip_edge(pts, inside, inter):
        res = []
        for a, b in zip(pts, pts[1:] + pts[:1]):
            ia, ib = inside(a), inside(b)
            if ia:
                res.append(a)
            if ia != ib:
                res.append(inter(a, b))
        return res

    def lerp(a, b, t):
        return tuple(x + (y - x) * t for x, y in zip(a, b))

    def mk(bound):
        def inter(a, b):
            t = (bound - a[2][0]) / (b[2][0] - a[2][0])
            return (lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t))
        return inter

    p = clip_edge(poly, lambda q: q[2][0] >= u0, mk(u0))
    if not p:
        return p
    return clip_edge(p, lambda q: q[2][0] <= u1, mk(u1))


def fold_geometry(pos, nor, uv, k):
    """回傳新的 (pos, nor, uv)；uv 範圍外的三角形（側面、背面）改取第 0 列中央的顏色。"""
    rh = 1.0 / k
    g = GUTTER / SIZE
    P, N, U = [], [], []
    for t in range(len(pos)):
        u = uv[t, :, 0]; v = uv[t, :, 1]
        if u.min() < -0.02 or u.max() > 1.02 or v.min() < -0.02 or v.max() > 1.02:
            P.append(pos[t]); N.append(nor[t]); U.append(np.full((3, 2), (0.5, 0.5 * rh)))
            continue
        poly = [(tuple(pos[t, j]), tuple(nor[t, j]), (float(np.clip(u[j], 0, 1)), float(np.clip(v[j], 0, 1)))) for j in range(3)]
        for i in range(k):
            piece = _clip(poly, i / k, (i + 1) / k)
            if len(piece) < 3:
                continue
            for j in range(1, len(piece) - 1):
                tri = (piece[0], piece[j], piece[j + 1])
                P.append([q[0] for q in tri]); N.append([q[1] for q in tri])
                U.append([((q[2][0] - i / k) * k, i * rh + g + q[2][1] * (rh - 2 * g)) for q in tri])
    return np.array(P, np.float32), np.array(N, np.float32), np.array(U, np.float64)
