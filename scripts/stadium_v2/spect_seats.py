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


# ───────── 走道網（賣啤酒的人走的路線）2026-12-22 解出 ─────────
# 座位表後面：檔頭 0x68 的 u32 = 走道段數 N，每段 88 bytes：
#   +0 前端 xyz、+12 後端 xyz、+24 長度、+28 (人流值)、+32 u16[8] 前端連到誰、+48 u16[8] 後端連到誰（值 = 段號*2 + 端），
#   +64 前端連結數、+65 後端連結數、之後為旗標（保留）
def fix_aisles(raw, groups, lift=0.03):
    b = bytearray(raw)
    nb, ns, n3 = struct.unpack_from("<HHI", b, 0x64); t0 = B0 + nb * BS + ns * SS
    F = np.frombuffer(bytes(b), "<f4", n3 * 22, t0).reshape(n3, 22).copy()
    H = np.frombuffer(bytes(b), "<u2", n3 * 44, t0).reshape(n3, 44); C = np.frombuffer(bytes(b), "u1", n3 * 88, t0).reshape(n3, 88)
    assert np.mean(abs(np.linalg.norm(F[:, 3:6] - F[:, :3], axis=1) - F[:, 6]) < .05) > .99, "走道表格式不符"
    par = list(range(n3))
    def fd(x):
        while par[x] != x: x = par[x]
        return x
    for i in range(n3):
        for c0, cb in ((16, 64), (24, 65)):
            for k in range(C[i, cb]): par[fd(i)] = fd(int(H[i, c0 + k]) // 2)
    comp = {}
    for i in range(n3): comp.setdefault(fd(i), []).append(i)
    T = np.concatenate([g["pos"] for g in groups if any(any(k in n.lower() for k in SEAT_KEYS) for n in g["names"])]).astype(np.float64)
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ar = np.linalg.norm(n, axis=1) / 2; n = n / np.maximum(ar * 2, 1e-9)[:, None]; n *= np.sign(n[:, 1:2] + 1e-9)
    e = np.stack([np.linalg.norm(T[:, 1] - T[:, 2], axis=1), np.linalg.norm(T[:, 2] - T[:, 0], axis=1), np.linalg.norm(T[:, 0] - T[:, 1], axis=1)], 1)
    inr = 2 * ar / np.maximum(e.sum(1), 1e-9); ic = (T * e[:, :, None]).sum(1) / np.maximum(e.sum(1), 1e-9)[:, None]
    ok = (n[:, 1] > .55) & (n[:, 1] < .995) & (np.hypot(ic[:, 0], ic[:, 2]) < 170)
    need = 2.0
    while (ok & (inr > need)).sum() < 25 and need > .6: need -= .2
    q = np.nonzero(ok & (inr > need))[0]; use = np.zeros(len(q)); th = np.degrees(np.arctan2(ic[q, 0], -ic[q, 2]))
    for seg in sorted(comp.values(), key=len, reverse=True):
        P = F[seg][:, :6].reshape(-1, 3).astype(np.float64); c = (P.min(0) + P.max(0)) / 2
        a = np.degrees(np.arctan2(c[0], -c[2])); j = np.argmin(abs((th - a + 180) % 360 - 180) + 9 * use); use[j] += 1; k = q[j]
        out = np.array([c[0], c[2] + 40]); out /= max(np.linalg.norm(out), 1e-6); lat = np.array([-out[1], out[0]])
        d = (P[:, [0, 2]] - c[[0, 2]]); u = d @ lat; v = d @ out; s = min(1.0, inr[k] * .92 * n[k, 1] / max(np.hypot(u, v).max(), 1e-6))
        g = -np.array([n[k, 0], n[k, 2]]); g /= np.linalg.norm(g); gl = np.array([-g[1], g[0]])      # 上坡方向
        xz = ic[k, [0, 2]] + (u * s)[:, None] * gl + (v * s)[:, None] * g
        y = ic[k, 1] - ((xz[:, 0] - ic[k, 0]) * n[k, 0] + (xz[:, 1] - ic[k, 2]) * n[k, 2]) / n[k, 1] + lift
        F[seg, :6] = np.stack([xz[:, 0], y, xz[:, 1]], 1).reshape(-1, 6)
    F[:, 6] = np.linalg.norm(F[:, 3:6] - F[:, :3], axis=1)
    for i in range(n3): b[t0 + i * 88:t0 + i * 88 + 28] = F[i, :7].astype("<f4").tobytes()
    assert len(b) == len(raw)
    print(f"  [走道] {n3} 段、{len(comp)} 塊 → {len(np.nonzero(use)[0])} 個看台斜面（內切半徑 ≥ {need:.1f}m）")
    return bytes(b)
