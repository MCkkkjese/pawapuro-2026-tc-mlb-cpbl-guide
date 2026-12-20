# -*- coding: utf-8 -*-
"""在芬威內外野圍牆（OOTP 模型裡是無貼圖的純綠 Default_Material）前面貼一排廣告看板。
做法：找出面向球場、貼地的垂直牆面 → 依平面分群 → 每面牆沿水平方向排 8m×1m 的看板（距牆 4cm），
看板貼圖用一張 1024² 圖集（8 列，每列一則 8:1 廣告）。"""
import os
import numpy as np
from PIL import Image, ImageDraw
import hd_textures as H

BOARD_H = 1.0
BOARD_L = 8.0
GAP = 0.6
Y0 = 0.35
OFFSET = 0.04
SRC_MATS = ("Default_Material",)

ADS = [
    ("SAMUEL ADAMS", "georgia", (16, 36, 80), (245, 240, 230)),
    ("JOHN HANCOCK", "georgia", (245, 245, 245), (20, 50, 140)),
    ("BANK OF AMERICA", "arialblk", (245, 245, 245), (200, 20, 40)),
    ("DUNKIN'", "arialblk", (255, 120, 20), (240, 20, 120)),
    ("NEW BALANCE", "impact", (30, 30, 30), (220, 40, 50)),
    ("JETBLUE", "arialblk", (20, 50, 130), (245, 245, 245)),
    ("CITIZENS BANK", "arialb", (20, 120, 90), (245, 245, 245)),
    ("COCA-COLA", "georgia", (200, 16, 30), (245, 245, 245)),
]


def atlas():
    W, Hh = 2048, 2048
    im = Image.new("RGB", (W, Hh), (0, 0, 0))
    d = ImageDraw.Draw(im)
    rh = Hh // len(ADS)
    for k, (txt, fnt, bg, fg) in enumerate(ADS):
        y = k * rh
        d.rectangle((0, y, W, y + rh), fill=bg)
        d.rectangle((0, y, W - 1, y + rh - 1), outline=(250, 250, 250), width=8)
        H.text_fit(d, (40, y + 16, W - 40, y + rh - 16), txt, fnt, fg, 0.06)
    a = np.array(im.resize((1024, 1024), Image.LANCZOS))
    return np.dstack([a, np.full(a.shape[:2], 255, np.uint8)])


EXCLUDE = ("dented_wall", "score", "garage", "bullpen", "fenc", "image", "chain", "net", "sign", "verizon", "volvo",
           "sports_auth", "aaa1", "dugout", "photo", "vent", "window", "glass")


def _planes(g):
    # 取「最靠近球場的那一層」牆面（任何材質），避免看板貼在被前排護墊擋住的後牆上
    mats = [m for m in g if not any(k in m.lower() for k in EXCLUDE)]
    P = np.concatenate([g[m]["pos"] for m in mats])
    c = P.mean(1)
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    a = np.linalg.norm(n, axis=1) / 2
    n = n / np.maximum(2 * a, 1e-9)[:, None]
    r = np.hypot(c[:, 0], c[:, 2])
    toward = -(c[:, [0, 2]] / np.maximum(r, 1e-6)[:, None])
    f = n[:, 0] * toward[:, 0] + n[:, 2] * toward[:, 1]
    ybot, ytop = P[..., 1].min(1), P[..., 1].max(1)
    n = n * np.sign(f + 1e-9)[:, None]   # 有些牆（護墊）繞序反向，一律翻成朝球場
    m = (np.abs(f) > 0.6) & (np.abs(n[:, 1]) < 0.2) & (ybot < 0.4) & (ybot > -0.5) & (ytop < 8) & (r > 25) & (a > 0.5)
    P, n = P[m], n[m]
    # 牆面最前緣輪廓：沿三角形取樣點，每 0.5° 的最小半徑
    w = np.random.default_rng(0).dirichlet((1, 1, 1), 40)
    S = np.einsum("kj,tjc->tkc", w, P).reshape(-1, 3)
    sb = np.floor(np.degrees(np.arctan2(S[:, 0], -S[:, 2])) * 2).astype(int)
    rs = np.hypot(S[:, 0], S[:, 2])
    global FRONT
    FRONT = {}
    for k, rr in zip(sb, rs):
        if rr < FRONT.get(k, 1e9):
            FRONT[k] = rr
    # 每 1° 只留最前面（r 最小）那層
    c = P.mean(1); r = np.hypot(c[:, 0], c[:, 2])
    th = np.degrees(np.arctan2(c[:, 0], -c[:, 2]))
    b = np.floor(th).astype(int)
    front = np.ones(len(P), bool)
    for k in np.unique(b):
        s_ = b == k
        front[s_] = r[s_] <= r[s_].min() + 1.0
    P, n = P[front], n[front]
    nh = n.copy(); nh[:, 1] = 0
    nh /= np.linalg.norm(nh, axis=1, keepdims=True)
    dd = (nh * P[:, 0]).sum(1)
    keys = np.stack([np.round(nh[:, 0] * 50), np.round(nh[:, 2] * 50), np.round(dd / 0.3)], 1)
    planes = {}
    for i, k in enumerate(map(tuple, keys.astype(int))):
        planes.setdefault(k, []).append(i)
    return P, nh, planes


def build_group(g):
    P, nh, planes = _planes(g)
    up = np.array([0.0, 1.0, 0.0])
    tris, uvs, nors = [], [], []
    nb = 0
    for k, idx in planes.items():
        n = nh[idx].mean(0); n /= np.linalg.norm(n)
        t = np.cross(-n, up); t /= np.linalg.norm(t)
        pts = P[idx]
        ytop = pts[..., 1].max()
        if ytop < Y0 + BOARD_H + 0.15:
            continue
        # 每個三角形在 t 軸上的區間（只取貼地那條邊附近）→ 合併成連續牆段
        iv = sorted((pts[i, :, :] @ t).min() for i in range(len(idx)))
        segs = []
        for i in range(len(idx)):
            s = pts[i] @ t
            segs.append((s.min(), s.max()))
        segs.sort()
        merged = []
        for s0, s1 in segs:
            if merged and s0 <= merged[-1][1] + 0.05:
                merged[-1][1] = max(merged[-1][1], s1)
            else:
                merged.append([s0, s1])
        d0 = float((pts.reshape(-1, 3) @ n).mean())
        for s0, s1 in merged:
            length = s1 - s0 - 0.6
            cnt = int((length + GAP) // (BOARD_L + GAP))
            if cnt <= 0:
                continue
            start = s0 + 0.3 + (length - (cnt * BOARD_L + (cnt - 1) * GAP)) / 2
            for j in range(cnt):
                a0 = start + j * (BOARD_L + GAP)
                a1 = a0 + BOARD_L
                base = n * (d0 + OFFSET)
                q = [base + t * a0 + up * (Y0 + BOARD_H),     # 左上
                     base + t * a0 + up * Y0,                 # 左下
                     base + t * a1 + up * Y0,                 # 右下
                     base + t * a1 + up * (Y0 + BOARD_H)]     # 右上
                cc = (q[0] + q[2]) / 2
                kb = int(np.floor(np.degrees(np.arctan2(cc[0], -cc[2])) * 2))
                fr = min(FRONT.get(kb + dk, 1e9) for dk in (-1, 0, 1))
                if np.hypot(cc[0], cc[2]) > fr + 0.8:      # 被前面的牆擋住 → 不放
                    continue
                row = nb % len(ADS)
                v0, v1 = row / len(ADS) + 0.004, (row + 1) / len(ADS) - 0.004
                quv = [(0.003, v0), (0.003, v1), (0.997, v1), (0.997, v0)]
                for tri in ((0, 1, 2), (0, 2, 3)):
                    tp = np.array([q[i] for i in tri])
                    cr = np.cross(tp[1] - tp[0], tp[2] - tp[0])
                    if cr @ n < 0:
                        tri = (tri[0], tri[2], tri[1]); tp = np.array([q[i] for i in tri])
                    tris.append(tp); uvs.append([quv[i] for i in tri]); nors.append([n, n, n])
                nb += 1
    if not tris:
        return None, 0
    return dict(pos=np.array(tris, np.float32), uv=np.array(uvs, np.float64), norm=np.array(nors, np.float32)), nb


if __name__ == "__main__":
    import sys
    sys.argv = ["x"]
    import inject_v2 as iv, objload
    g = objload.load_obj_by_material(iv.OBJ)
    G, nb = build_group(g)
    print("boards", nb, "tris", len(G["pos"]))
    c = G["pos"].mean(1)
    th = np.degrees(np.arctan2(c[:, 0], -c[:, 2]))
    print(np.round(np.sort(th[::2]), 0))
    Image.fromarray(atlas()).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hd_tex", "_wallads_atlas.png"))
