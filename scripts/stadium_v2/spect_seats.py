# -*- coding: utf-8 -*-
"""把神戶觀眾座位檔 SPECTKB.CHK 改成芬威看台座位。
格式（逆向）：LOCINFO 區塊內
  0x68 u32、0x6c 起 380 個「座位區塊」每筆 0x8c bytes：
     +0x00 四角 (x,y,z)*4（前左、前右、後右、後左；從場內往外看）
     +0x80 u32 類型標記、+0x86 u16 起始座位、+0x88 u32 座位數
  區塊後緊接 7031 個座位，每個 28 bytes：x,y,z,朝向角(=atan2(dx,dz))、12 bytes 類型/動作
  之後還有一段 ~80KB 資料（尚未解析，保留）。
只改座標與朝向，檔案大小不變。"""
import struct, numpy as np

B0, BS, NBLK = 0x6c, 0x8c, 380
SEAT0, NSEAT, SS = 0xd03c, 7031, 28
SEAT_KEYS = ("seating_attendance", "crowd")


def fenway_seat_points(groups, row=0.9, col=0.6, seed=1):
    """在芬威看台斜面上排座位格點；回傳 (pos[N,3], yaw[N])"""
    tris = [g["pos"] for g in groups if any(any(k in n.lower() for k in SEAT_KEYS) for n in g["names"])]
    T = np.concatenate(tris).astype(np.float64)
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    area = 0.5 * np.linalg.norm(n, axis=1)
    n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    n = n * np.sign(n[:, 1:2] + 1e-9)           # 朝上
    ok = (n[:, 1] > 0.55) & (area > 0.5)        # 去掉陡牆面、邊緣與垂直面，避免觀眾浮在牆壁上
    T, n, area = T[ok], n[ok], area[ok]
    rng = np.random.default_rng(seed)
    pts, yaws = [], []
    dens = 1.0 / (row * col)
    for t, nn, a in zip(T, n, area):
        k = int(round(a * dens))
        if k <= 0:
            continue
        u = rng.random(k); v = rng.random(k)
        m = u + v > 1; u[m] = 1 - u[m]; v[m] = 1 - v[m]
        p = t[0] + u[:, None] * (t[1] - t[0]) + v[:, None] * (t[2] - t[0])
        f = np.array([nn[0], 0.0, nn[2]])          # 下坡方向 = 面向場內
        if np.linalg.norm(f) < 0.05:                # 平台：朝向場地中心
            c = p.mean(0); f = np.array([-c[0], 0, -40 - c[2]])
        f /= np.linalg.norm(f)
        pts.append(p); yaws.append(np.full(k, np.arctan2(f[0], f[2])))
    P = np.concatenate(pts); Y = np.concatenate(yaws)
    return P, Y


def build(raw, groups, lift=0.05):
    global NBLK, NSEAT, SEAT0
    b = bytearray(raw)
    assert b[0x60:0x64] == b"SPLD", b[0x60:0x64]
    NBLK, NSEAT = struct.unpack_from("<HH", b, 0x64)     # 神戶 380/7031、倉敷 412/6691
    SEAT0 = B0 + NBLK * BS
    if not any(any(any(k in n.lower() for k in SEAT_KEYS) for n in g["names"]) for g in groups):
        print("  !! 模型沒有座位材質，觀眾檔維持原版"); return bytes(raw), 0
    P, Y = fenway_seat_points(groups)
    # 平均抽出 NSEAT 個（藍噪聲近似：依格子去重後隨機）
    rng = np.random.default_rng(7)
    key = np.floor(P[:, [0, 2]] / 0.55).astype(np.int64)
    _, uniq = np.unique(key[:, 0] * 100003 + key[:, 1] + (np.floor(P[:, 1] / 0.4).astype(np.int64) << 32), return_index=True)
    P, Y = P[uniq], Y[uniq]
    sel = rng.choice(len(P), size=min(NSEAT, len(P)), replace=False)
    P, Y = P[sel], Y[sel]
    # 空間排序：依方位角切 3° 一段，段內由前往後
    th = np.arctan2(P[:, 0], -P[:, 2])
    order = np.lexsort((np.hypot(P[:, 0], P[:, 2]), np.floor(np.degrees(th) / 3.0)))
    P, Y = P[order], Y[order]
    if len(P) < NSEAT:   # 不夠就埋地底
        pad = NSEAT - len(P)
        P = np.vstack([P, np.tile([0, -500, 0], (pad, 1))]); Y = np.concatenate([Y, np.zeros(pad)])
    for i in range(NSEAT):
        o = SEAT0 + i * SS
        struct.pack_into("<4f", b, o, P[i, 0], P[i, 1] + lift, P[i, 2], Y[i])
    # 區塊四角依各自座位重算
    for k in range(NBLK):
        o = B0 + k * BS
        st = struct.unpack_from("<H", b, o + 0x86)[0]; cn = struct.unpack_from("<I", b, o + 0x88)[0]
        Q = P[st:st + cn]
        if cn == 0 or len(Q) == 0 or b[o + 0x80:o + 0x84] != b"\xff\xff\xff\x00":
            continue
        yaw = np.median(Y[st:st + cn]); out = -np.array([np.sin(yaw), np.cos(yaw)])   # 往外 (x,z)
        right = np.array([-out[1], out[0]])
        q = Q[:, [0, 2]]
        a = q @ right; d = q @ out
        a0, a1, d0, d1 = a.min() - 0.3, a.max() + 0.3, d.min() - 0.3, d.max() + 0.3
        yf, yb = Q[:, 1].min(), Q[:, 1].max()
        def pt(aa, dd, yy):
            xz = aa * right + dd * out
            return (xz[0], yy, xz[1])
        corners = [pt(a0, d0, yf), pt(a1, d0, yf), pt(a1, d1, yb), pt(a0, d1, yb)]
        struct.pack_into("<12f", b, o, *[c for xyz in corners for c in xyz])
    return bytes(b), len(P)
