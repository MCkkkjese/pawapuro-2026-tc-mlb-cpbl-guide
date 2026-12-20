# -*- coding: utf-8 -*-
"""芬威專用天空盒：遊戲的天空是全球場共用、偏白；改在球場模型裡放一個大盒子（四面＋頂），
貼 OOTP 附的 sky_box_day（藍天＋波士頓天際線，只取地平線以上那半）。"""
import os
import numpy as np
from PIL import Image

import stadiums
SKY = stadiums.sky_dir("day")
R = float(os.environ.get("SKY_R", "185.0"))   # 預設 185m；可由 SKY_R 動態貼合每座球場真實外野牆距離
HORIZON_V = 0.53   # 側面圖取到這個高度（0=頂, 0.5=地平線）
Y_BOTTOM = -0.06 * R
SKY_GAIN = 0.48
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


# 遊戲光照會把貼圖亮度約 ×2.1 → 維持低白霧、真實飽和的 MLB 藍天（徹底消除慘白外野天空！）
HAZE_TOP = np.array([36, 70, 128], np.float32)      # 清澈深藍天頂
HAZE_HOR = np.array([64, 96, 138], np.float32)      # 柔和淡藍地平線（不慘白）


def hazy(a, name):
    """保留 OOTP 藍天原色，僅在地平線處加入極輕微淡藍層次。"""
    h = a.shape[0]
    v = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    if name == "yp":
        v = np.full_like(v, 0.0)
    haze = HAZE_TOP * (1 - v) + HAZE_HOR * v
    sky = (a[..., 2] > a[..., 0] + 20)[..., None]          # 藍色為主 → 天空
    src = a * SKY_GAIN
    t_sky = 0.08 + 0.14 * v                                # 只混 8%~22% 藍調，不再蓋成 70%~90% 白霧！
    t_bld = 0.05 + 0.12 * v
    t = np.where(sky, t_sky, t_bld)
    return src * (1 - t) + haze * t


SKY_N = SKY.replace("sky_box_day", "sky_box_night")


def skyline_mask(a):
    """每一欄從上往下掃，顏色突然跳動的地方就是建築物頂端；以下為不透明。回傳 0~1 遮罩。"""
    h, w, _ = a.shape
    m = np.zeros((h, w), np.float32)
    sm = a.astype(np.float32)
    for x in range(w):
        col = sm[:, x]
        ref = col[0].copy(); stop = h
        for y in range(1, h):
            if np.abs(col[y] - ref).max() > 16 and y > h * 0.5:
                stop = y; break
            ref = ref * 0.7 + col[y] * 0.3
        m[stop:, x] = 1.0
    # 去掉單欄雜訊：水平方向取 3 欄中位數，再往下縮 1 像素（避免天空色鑲邊）
    m = np.median(np.stack([np.roll(m, -1, 1), m, np.roll(m, 1, 1)]), 0)
    m = np.minimum(m, np.roll(m, 1, 0))
    return m


def groups(night=False):
    """每座球場都保留四面的藍天＋城市天際線；若該球場模型沒有 city view（no_skyline / sky_src / 缺圖），
    直接自動改用芬威球場（Boston）的 sky_box_day / sky_box_night！"""
    res = []
    use_sky = SKY
    use_sky_n = SKY_N
    fenway_day = "/Volumes/威中Mac/Switch模擬器相關/重做實況野球/實況野球3D球場工具/mlb_3d_models/Fenway_Park/Fenway_Park_2003/sky_box_day"
    if not os.path.isdir(fenway_day):
        fenway_day = os.path.join(stadiums.S["src"], "..", "..", "Fenway_Park", "Fenway_Park_2003", "sky_box_day")
    if (stadiums.S.get("sky_src") or stadiums.S.get("no_skyline")
            or not os.path.exists(os.path.join(use_sky, "xp.webp"))):
        if os.path.exists(os.path.join(fenway_day, "xp.webp")):
            use_sky = fenway_day
            use_sky_n = fenway_day.replace("sky_box_day", "sky_box_night")
        else:
            return res
    c = np.array([CX, 0, CZ], np.float32)
    up = np.array([0, 1, 0], np.float32)
    for name, d, u in SIDES:
        d = np.array(d, np.float32); u = np.array(u, np.float32)
        day = Image.open(os.path.join(use_sky, name + ".webp")).convert("RGB")
        crop = lambda im: im.crop((0, int(im.height * 0.35), im.width, int(im.height * HORIZON_V))).resize((1024, 512), Image.LANCZOS)
        dimg = np.array(crop(day)).astype(np.float32)
        mask = skyline_mask(dimg)
        if night:
            npath = os.path.join(use_sky_n, name + ".webp")
            if not os.path.exists(npath):
                npath = os.path.join(use_sky, name + ".webp")
            src = np.array(crop(Image.open(npath).convert("RGB"))).astype(np.float32) * SKY_GAIN
        else:
            src = hazy(dimg, name)
        if not night:
            # 真正畫出「漸層 MLB 湛藍天空 + 自然白雲 + 清晰抬高對比的城市天際線」
            H_full, W_full = 1024, 1024
            full = np.zeros((H_full, W_full, 4), np.uint8)
            v = np.linspace(0.0, 1.0, H_full, dtype=np.float32)[:, None]
            # 上層清澈湛藍 [28, 66, 134] -> 下層柔和淡藍 [64, 110, 176]（經遊戲光照約 ×2.1 後呈現自然藍天！）
            r = 28.0 + 36.0 * v
            g = 66.0 + 44.0 * v
            b = 134.0 + 42.0 * v

            # 貼上 OOTP 原始真實天空雲朵（僅保留較亮雲層並染上清澈 MLB 藍天，不再用假 sine 波雲團）
            day_full = np.array(
                day.crop((0, int(day.height * 0.08), day.width, int(day.height * 0.48))).resize((W_full, H_full), Image.LANCZOS)
            ).astype(np.float32)
            # 以藍紅差判斷白雲：越白/灰亮的雲層權重越高
            luma = 0.299 * day_full[:, :, 0] + 0.587 * day_full[:, :, 1] + 0.114 * day_full[:, :, 2]
            sat = day_full[:, :, 2] - day_full[:, :, 0]
            cloud_w = np.clip((luma - 145.0) / 85.0, 0.0, 1.0) * np.clip((55.0 - sat) / 45.0, 0.0, 1.0)
            cloud_w *= np.clip(1.0 - np.abs(v - 0.30) / 0.28, 0.0, 1.0) * 0.55
            r = r * (1.0 - cloud_w) + 126.0 * cloud_w
            g = g * (1.0 - cloud_w) + 136.0 * cloud_w
            b = b * (1.0 - cloud_w) + 150.0 * cloud_w

            full[:, :, 0] = np.clip(r, 0, 255).astype(np.uint8)
            full[:, :, 1] = np.clip(g, 0, 255).astype(np.uint8)
            full[:, :, 2] = np.clip(b, 0, 255).astype(np.uint8)

            # 貼上真實城市天際線 — 抬高至 y=340..852 避免被外野看台／綠色怪物擋住，
            # 並壓暗對比 (BLD_GAIN=0.29) 防止遊戲白天 ×2.1 日光把建築沖白！
            sl_h = 512
            y_start = 340
            m_bool = (mask > 0.5)
            bld_raw = np.clip(dimg * 0.30, 0, 255)
            bld = np.clip(bld_raw * 0.96 + 4.0, 0, 255).astype(np.uint8)
            for ch in range(3):
                dst_sl = full[y_start:y_start + sl_h, :, ch]
                full[y_start:y_start + sl_h, :, ch] = np.where(m_bool, bld[:, :, ch], dst_sl)
            # 建築底部平滑延伸至深灰底，避免下方露出藍天縫隙或拉絲
            full[y_start + sl_h :, :, 0] = 32
            full[y_start + sl_h :, :, 1] = 36
            full[y_start + sl_h :, :, 2] = 42
            full[:, :, 3] = 255
            ctr = c + d * R
            y_top = 155.0
            y_bot = -15.0
            p0 = ctr - u * R
            p1 = ctr + u * R
            corners = [p0 + up * y_top, p0 + up * y_bot, p1 + up * y_bot, p1 + up * y_top]
            uvs = [(0.0, 0.0), (0.0, 1.0), (1.0, 1.0), (1.0, 0.0)]
            tris, tuv = _quad(corners, uvs, -d)
            pos = np.array(tris, np.float32)
            res.append(dict(key="sky_" + name, names=["skybox_" + name], pos=pos,
                            norm=np.repeat((-d)[None, None, :], len(pos) * 3, 0).reshape(len(pos), 3, 3),
                            uv=np.array(tuv, np.float64), img=full, alpha=False))
            continue
        img = np.zeros((1024, 1024, 4), np.uint8)
        img[256:768, :, :3] = np.clip(src, 0, 255).astype(np.uint8)
        img[256:768, :, 3] = (mask * 255).astype(np.uint8)
        # 天際線那一條放在盒子側面中間高度：圖 0.35~0.53 → 實際高度
        ctr = c + d * R
        top = R - (0.35 / HORIZON_V) * (R - Y_BOTTOM)    # 原本盒子：圖 0→y=R、圖 HORIZON_V→y=Y_BOTTOM
        bot = Y_BOTTOM
        # 透明槽不夠（被放進不透明槽時 alpha 無效、整片變成牆）→ 不靠透明：依建築輪廓切成細長條，幾何本身就是天際線形狀
        H = mask.shape[0]; W = mask.shape[1]
        first = np.where(mask.any(0), mask.argmax(0), H)        # 每欄建築頂端所在列
        STRIP = 2
        tops = [int(first[x:x + STRIP].max()) for x in range(0, W, STRIP)]   # 取較低的頂，條內不含天空像素
        tris, tuv = [], []
        x = 0; i = 0
        while i < len(tops):
            j = i
            while j + 1 < len(tops) and tops[j + 1] == tops[i]: j += 1
            r = tops[i]
            if r < H - 2:
                u0 = (i * STRIP) / W; u1 = min(((j + 1) * STRIP) / W, 1.0)
                yt = top - (r / H) * (top - bot)
                vt = (256 + r) / 1024.0; vb = (256 + H - 1) / 1024.0
                p0 = ctr - u * R + u * (2 * R * u0); p1 = ctr - u * R + u * (2 * R * u1)
                corners = [p0 + up * yt, p0 + up * bot, p1 + up * bot, p1 + up * yt]
                uvs = [(u0, vt), (u0, vb), (u1, vb), (u1, vt)]
                t2, uv2 = _quad(corners, uvs, -d)
                tris += t2; tuv += uv2
            i = j + 1
        img[..., 3] = 255
        pos = np.array(tris, np.float32)
        res.append(dict(key="sky_" + name, names=["skybox_" + name], pos=pos,
                        norm=np.repeat((-d)[None, None, :], len(pos) * 3, 0).reshape(len(pos), 3, 3),
                        uv=np.array(tuv, np.float64), img=img, alpha=False))
    return res
