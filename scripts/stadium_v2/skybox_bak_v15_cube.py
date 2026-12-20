# -*- coding: utf-8 -*-
"""芬威專用天空盒：遊戲的天空是全球場共用、偏白；改在球場模型裡放一個大盒子（四面＋頂），
貼 OOTP 附的 sky_box_day（藍天＋波士頓天際線，只取地平線以上那半）。"""
import os
import numpy as np
from PIL import Image

SKY = "/Volumes/威中Mac/Switch模擬器相關/重做實況野球/實況野球3D球場工具/mlb_3d_models/Fenway_Park/Fenway_Park_2003/sky_box_day"
R = 330.0          # 盒子半徑（公尺）；球場最遠 178m
HORIZON_V = 0.53   # 側面圖取到這個高度（0=頂, 0.5=地平線）
Y_BOTTOM = -0.06 * R
SKY_GAIN = 0.60
CX, CZ = 0.0, -40.0   # 盒子中心放在內野中央附近，減少視差

# OpenGL cubemap 慣例：(檔名, 朝外方向, 圖片 u 方向)
SIDES = [("xp", (1, 0, 0), (0, 0, -1)), ("xn", (-1, 0, 0), (0, 0, 1)),
         ("zp", (0, 0, 1), (1, 0, 0)), ("zn", (0, 0, -1), (-1, 0, 0))]


def _quad(corners, uvs, n):
    tris, tuv = [], []
    for tri in ((0, 1, 2), (0, 2, 3)):
        p = np.array([corners[i] for i in tri], np.float32)
        if np.cross(p[1] - p[0], p[2] - p[0]) @ n < 0:
            tri = (tri[0], tri[2], tri[1]); p = np.array([corners[i] for i in tri], np.float32)
        tris.append(p); tuv.append([uvs[i] for i in tri])
    return tris, tuv


# 參考甲子園實機：天空渲染值約 (195,217,230)，遊戲大約把貼圖亮度 ×2.1 → 貼圖目標約 (93,103,110)
HAZE_TOP = np.array([84, 100, 116], np.float32)     # 天頂稍藍
HAZE_HOR = np.array([100, 107, 111], np.float32)    # 地平線偏白霧


def hazy(a, name):
    """把 OOTP 飽和的深藍天改成實況原版那種淡藍帶霧的天空；建築物只加一點大氣霧。"""
    h = a.shape[0]
    v = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    if name == "yp":
        v = np.full_like(v, 0.0)
    haze = HAZE_TOP * (1 - v) + HAZE_HOR * v
    sky = (a[..., 2] > a[..., 0] + 20)[..., None]          # 藍色為主 → 天空
    src = a * SKY_GAIN
    t_sky = 0.70 + 0.20 * v                                # 越靠近地平線越白
    t_bld = 0.15 + 0.20 * v
    t = np.where(sky, t_sky, t_bld)
    return src * (1 - t) + haze * t


def groups():
    out = []
    c = np.array([CX, 0, CZ], np.float32)
    up = np.array([0, 1, 0], np.float32)
    for name, d, u in SIDES:
        d = np.array(d, np.float32); u = np.array(u, np.float32)
        im = Image.open(os.path.join(SKY, name + ".webp")).convert("RGB")
        im = im.crop((0, 0, im.width, int(im.height * HORIZON_V))).resize((1024, 1024), Image.LANCZOS)
        ctr = c + d * R
        top, bot = R, Y_BOTTOM
        corners = [ctr - u * R + up * top, ctr - u * R + up * bot, ctr + u * R + up * bot, ctr + u * R + up * top]
        uvs = [(0.002, 0.002), (0.002, 0.998), (0.998, 0.998), (0.998, 0.002)]
        tris, tuv = _quad(corners, uvs, -d)
        out.append((name, tris, tuv, -d, im))
    # 頂面
    im = Image.open(os.path.join(SKY, "yp.webp")).convert("RGB").resize((1024, 1024), Image.LANCZOS)
    y = R
    corners = [c + np.array([-R, y, -R]), c + np.array([-R, y, R]), c + np.array([R, y, R]), c + np.array([R, y, -R])]
    uvs = [(0.002, 0.002), (0.002, 0.998), (0.998, 0.998), (0.998, 0.002)]
    tris, tuv = _quad(corners, uvs, -up)
    out.append(("yp", tris, tuv, -up, im))
    res = []
    for name, tris, tuv, n, im in out:
        a = hazy(np.array(im).astype(np.float32), name)
        img = np.dstack([np.clip(a, 0, 255).astype(np.uint8), np.full((1024, 1024), 255, np.uint8)])
        pos = np.array(tris, np.float32)
        res.append(dict(key="sky_" + name, names=["skybox_" + name], pos=pos,
                        norm=np.repeat(np.array(n, np.float32)[None, None, :], len(pos) * 3, 0).reshape(len(pos), 3, 3),
                        uv=np.array(tuv, np.float64), img=img, alpha=False))
    return res
