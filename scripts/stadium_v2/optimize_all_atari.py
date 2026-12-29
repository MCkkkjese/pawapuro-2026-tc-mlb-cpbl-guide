#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
optimize_all_atari.py — 完整解析並依每座 MLB 模型的真實外野牆距離與高度優化全部 15 座 C<STEM>.CHK (ATARI)。

ATARI 結構 (已對 CKOBE.CHK 實證 0 byte 誤差)：
  CHK header: 0x00..0x10
  ATARI header: 0x10..0x40
    0x24..0x3C: 全場 bbox_min/max (f32, 單位: 公寸 = 10 × 公尺)
    0x3C: (nx, ny, nz) u8/u16 空間網格維度 (例 10×1×10 = 100 cells)
  Cells (依序串接，自 0x40 起):
    +0x00: bbox_min (3f), bbox_max (3f), n_vtx (u32), pad (u32)  = 0x20 bytes
    +0x20: n_vtx × (f32 x, f32 y, f32 z, u32 0)                  = n_vtx × 16 bytes
           [0x10 header: u32 2, u32 2, u32 0, u32 n_tri]         = 0x10 bytes
           n_tri × (u16 i0,i1,i2,mat_id, u32 0,0, f32 nx,ny,nz,1)= n_tri × 32 bytes

用法：
  python3 optimize_all_atari.py verify   → 只解析驗證 15 座 C*.CHK（不動 mod）
  python3 optimize_all_atari.py apply    → 依 15 座 MLB 模型真實外野距離與牆高改寫並安裝驗證
"""
import os, sys, struct, math, zlib, time, shutil, collections
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = "/Volumes/威中Mac/實況野球2026/拆包遊戲/pawapuro2026/work"
LIBS = "/Volumes/威中Mac/實況野球2026/libs"
for p in (HERE, WORK, LIBS):
    if p not in sys.path:
        sys.path.insert(0, p)

import build_cpbl_mod, rdblib, stadiums

MOD_CDVD = "/Volumes/威中Mac/實況野球2026/模式測試/mods/S2Arm_Stadium_Mod/romfs/cdvdroot"
OUT_DIR = os.path.join(HERE, "verify", "atari_out")

KEPT = ["fenway", "yankee", "dodger", "wrigley", "oracle", "truist", "citizens",
        "citi", "petco", "tmobile", "minutemaid", "angel", "camden", "coors", "chase"]


def parse_atari_cells(raw: bytes):
    nx = raw[0x3C]
    ny = raw[0x3D]
    nz = raw[0x3E]
    ncell = max(1, nx * ny * nz)
    p = 0x40
    cells = []
    for ci in range(ncell):
        while p + 16 <= len(raw) and raw[p:p + 16] == b"\x00" * 16:
            p += 16
        if p + 0x30 > len(raw):
            raise ValueError(f"cell {ci} OOB at {hex(p)} / {hex(len(raw))}")
        bmin = struct.unpack_from("<3f", raw, p)
        bmax = struct.unpack_from("<3f", raw, p + 12)
        nvtx, pad = struct.unpack_from("<II", raw, p + 24)
        v_off = p + 0x20
        t_hdr = v_off + nvtx * 16
        if t_hdr + 0x10 > len(raw):
            raise ValueError(f"cell {ci} vtx OOB nvtx={nvtx} at {hex(p)}")
        ntri = struct.unpack_from("<I", raw, t_hdr + 12)[0]
        t_off = t_hdr + 0x10
        end = t_off + ntri * 32
        if end > len(raw):
            raise ValueError(f"cell {ci} tri OOB ntri={ntri} at {hex(t_hdr)}")
        cells.append((ci, p, v_off, nvtx, t_off, ntri, bmin, bmax))
        p = end
    return cells, p, (nx, ny, nz)


def measure_wall_profile(obj_path: str, n_bins: int = 19):
    """從 Blender 匯出的 *_game.obj 量出 -45°..+45°（每 5° 一格）的真實外野牆距離 (m) 與牆高 (m)。"""
    V = []
    for line in open(obj_path, errors="ignore"):
        if line.startswith("v "):
            parts = line.split()
            V.append((float(parts[1]), float(parts[2]), float(parts[3])))
    V = np.array(V, np.float32)
    # Blender obj: x=右(+), y=外野(+), z=上(+)
    dx, dz, dy = V[:, 0], V[:, 1], V[:, 2]
    r = np.hypot(dx, dz)
    ang = np.degrees(np.arctan2(dx, dz))
    ok = (dy > 0.8) & (dy < 16.0) & (r > 75.0) & (r < 155.0) & (np.abs(ang) <= 47.0)
    dx, dy, r, ang = dx[ok], dy[ok], r[ok], ang[ok]

    centers = np.linspace(-45.0, 45.0, n_bins)
    dists = np.zeros(n_bins, np.float32)
    heights = np.zeros(n_bins, np.float32)
    for i, c in enumerate(centers):
        m = (ang >= c - 4.0) & (ang <= c + 4.0)
        if m.sum() >= 5:
            d = float(np.percentile(r[m], 10))
            near = m & (r <= d + 3.5)
            h = float(np.percentile(dy[near], 90)) if near.any() else 3.0
            dists[i] = float(np.clip(d, 88.0, 142.0))
            heights[i] = float(np.clip(h, 1.8, 13.5))
        else:
            dists[i] = np.nan
            heights[i] = np.nan
    # 線性內插補齊空洞
    good = np.isfinite(dists)
    if good.sum() >= 2:
        dists = np.interp(centers, centers[good], dists[good])
        heights = np.interp(centers, centers[good], heights[good])
    else:
        dists[:] = 110.0
        heights[:] = 3.0
    return centers, dists, heights


def _tri_nrm_inward(p0, p1, p2, ref_x=0.0, ref_z=0.0):
    """計算三角形單位法線並強制指向場內 (ref_x, ref_z)。注意 ATARI 座標: z = -zm*10。"""
    a0 = np.array(p0, np.float64)
    a1 = np.array(p1, np.float64)
    a2 = np.array(p2, np.float64)
    n = np.cross(a1 - a0, a2 - a0)
    ln = np.linalg.norm(n)
    if ln < 1e-8:
        return (0.0, 0.0, 1.0)
    n /= ln
    cx = (a0[0] + a1[0] + a2[0]) / 3.0
    cz = (a0[2] + a1[2] + a2[2]) / 3.0
    to_in = np.array([ref_x - cx, 0.0, ref_z - cz], np.float64)
    if np.dot(n, to_in) < 0:
        n = -n
    return (float(n[0]), float(n[1]), float(n[2]))


def _add_wall_quad(tris_out, x0, z0, x1, z1, y0, y1, mat_id, out_offset=0.0):
    """在場地座標 (xm, zm) 建立一面單層牆（y0..y1），自動依法線指向場內 (0,0) 偏移並轉為 ATARI (x*10, y*10, -z*10)。"""
    dx = x1 - x0
    dz = z1 - z0
    seg_len = math.hypot(dx, dz)
    if seg_len < 1e-4 or y1 <= y0 + 1e-4:
        return
    # 指向場內 (0,0) 的水平單位法線 (nx, nz) in (xm, zm)
    nx, nz = -dz / seg_len, dx / seg_len
    mx, mz = (x0 + x1) * 0.5, (z0 + z1) * 0.5
    if nx * (-mx) + nz * (-mz) < 0:
        nx, nz = -nx, -nz
    # 向外（遠離場內）偏移 out_offset 公尺
    ox, oz = -nx * out_offset, -nz * out_offset
    ax0, az0 = (x0 + ox) * 10.0, -(z0 + oz) * 10.0
    ax1, az1 = (x1 + ox) * 10.0, -(z1 + oz) * 10.0
    ay0, ay1 = y0 * 10.0, y1 * 10.0
    p00 = (ax0, ay0, az0)
    p10 = (ax1, ay0, az1)
    p11 = (ax1, ay1, az1)
    p01 = (ax0, ay1, az0)
    nrm = _tri_nrm_inward(p00, p10, p11, 0.0, 0.0)
    # 確保 winding 方向與法線一致
    e1 = np.array(p10) - np.array(p00)
    e2 = np.array(p11) - np.array(p00)
    if np.dot(np.cross(e1, e2), np.array(nrm)) >= 0:
        tris_out.append((p00, p10, p11, mat_id, nrm))
        tris_out.append((p00, p11, p01, mat_id, nrm))
    else:
        tris_out.append((p00, p11, p10, mat_id, nrm))
        tris_out.append((p00, p01, p11, mat_id, nrm))


def _old_fair_wall(p0, p1, p2, mat_id, wall_r_at):
    """舊日本球場留在界內外野的直立面（不看材質編號，只看幾何）。界外邊牆 35/33/8 只在明顯深入界內時才移除。"""
    a = np.array(p0, np.float64); n = np.cross(np.array(p1) - a, np.array(p2) - a); ln = np.linalg.norm(n)
    if ln < 1e-9 or abs(n[1]) / ln >= 0.5:
        return False
    foul = mat_id in (35, 33, 8)
    for pt in (p0, p1, p2):
        xm, ym, zm = pt[0] / 10.0, pt[1] / 10.0, -pt[2] / 10.0
        if zm <= 20.0 or ym <= 0.15:
            continue
        rm = math.hypot(xm, zm); ang = math.degrees(math.atan2(xm, zm))
        if foul:
            if abs(ang) <= 42.0 and rm < wall_r_at(ang) - 1.0:
                return True
        elif abs(ang) <= 46.5 and rm < 160.0:
            return True
    return False


def fenway_wall_polyline():
    """真實芬威球場 (Fenway Park) 外野牆折線 [(xm, zm, wall_h_m), ...]，實測自 fenway_game.obj。
    單位：公尺，x=右外野(+), z=中外野(+)。
    - LF Green Monster (-45°..-10°): 11.34m (37.2 ft)
    - CF Triangle (-9°..+11°): 5.49m (18 ft), 最深處 +11° r=135.15m
    - RF Bullpen (+13°..+37°): 1.52m (5 ft)
    - Pesky's Pole (+37°..+45°): 1.52m -> 2.26m, r=97.71m
    """
    return [
        # Green Monster (straight wall from LF foul pole to LF-CF corner)
        (-71.80,  71.80, 11.34),  # -45.0° LF foul pole (r=100.04m)
        (-55.28,  88.32, 11.34),
        (-38.77, 104.84, 11.34),
        (-21.60, 121.60, 11.34),  # -10.0° Green Monster right edge (r=122.05m)
        # Transition down to CF Triangle (keep Green Monster height across -10..-9 corner)
        (-19.15, 120.94,  5.49),  #  -9.0° (r=122.44m)
        # CF / Deep Triangle
        (-10.80, 123.50,  5.49),  #  -5.0°
        (  0.00, 126.20,  5.49),  #   0.0° dead center (r=126.20m)
        (  6.70, 128.18,  5.49),  #  +3.0°
        ( 13.70, 130.00,  5.49),  #  +6.0°
        ( 20.93, 132.12,  5.49),  #  +9.0°
        ( 25.79, 132.67,  5.49),  # +11.0° deepest Triangle corner (r=135.15m)
        # Triangle -> RF bullpen step (closed watertight!)
        ( 27.09, 127.47,  5.49),  # +12.0°
        ( 28.31, 122.63,  1.52),  # +13.0° bullpen start (r=125.86m)
        # RF Bullpen front wall (5 ft = 1.52m)
        ( 32.20, 120.17,  1.52),  # +15.0°
        ( 38.11, 117.29,  1.52),  # +18.0°
        ( 43.93, 114.44,  1.52),  # +21.0°
        ( 49.70, 111.63,  1.52),  # +24.0°
        ( 55.45, 108.82,  1.52),  # +27.0°
        ( 61.20, 106.01,  1.52),  # +30.0°
        ( 67.00, 103.18,  1.52),  # +33.0°
        ( 72.83, 100.24,  1.52),  # +36.0°
        ( 74.46,  98.81,  1.52),  # +37.0°
        # Pesky's Pole corner
        ( 76.91,  94.97,  1.80),  # +39.0°
        ( 77.47,  89.12,  2.08),  # +41.0°
        ( 73.99,  79.35,  2.26),  # +43.0°
        ( 69.09,  69.09,  2.26),  # +45.0° Pesky's Pole (r=97.71m)
    ]


def build_fenway_atari(orig_raw: bytes):
    """為 Fenway Park (CKOBE.CHK) 建立水密、真實幾何的外野牆與全壘打邊界。
    嚴格保留：
      - orig_gmin / orig_gmax / dims=(10,1,10) 不變
      - 所有內野格子 (iz >= 6, zm <= 21.6m) 100% bit-for-bit 與原版 Konami 相同
      - 每個 ATARI cell 嚴格 32-byte 對齊
    """
    cells, end_p, (nx, ny, nz) = parse_atari_cells(orig_raw)
    gmin = np.array(struct.unpack_from("<3f", orig_raw, 0x24), np.float64)
    gmax = np.array(struct.unpack_from("<3f", orig_raw, 0x30), np.float64)
    dx = (gmax[0] - gmin[0]) / max(1, nx)
    dy = (gmax[1] - gmin[1]) / max(1, ny)
    dz = (gmax[2] - gmin[2]) / max(1, nz)
    infield_iz_start = max(1, int(nz * 0.6))  # 6

    poly = fenway_wall_polyline()
    poly_angs = np.array([math.degrees(math.atan2(x, z)) for x, z, _ in poly], np.float64)
    poly_rs = np.array([math.hypot(x, z) for x, z, _ in poly], np.float64)

    def wall_r_at(ang_deg: float) -> float:
        return float(np.interp(ang_deg, poly_angs, poly_rs))

    # 1. 保留 iz <= 5 的原版非外野牆/非阻擋三角形 (保留界內草地、界外牆、界外看台等)
    #    移除會與芬威外野牆衝突的 Kobe 舊外野牆 (mat 26/14/9)、舊外框 (mat 13)、舊中外野視線牆 (mat 3)、舊標竿 (mat 18)
    #    並移除任何落入芬威新外野界內 (|ang|<=45° 且 r < wall_r - 0.5m) 的看台/雜物碰撞面 (mat 22/36)
    drop_mats = {3, 9, 13, 14, 18, 26}
    seen_tris = set()
    all_tris = []
    for ci, p, v_off, nvtx, t_off, ntri, bmin, bmax in cells:
        iz = ci // (nx * ny)
        if iz >= infield_iz_start or nvtx == 0 or ntri == 0:
            continue
        for ti in range(ntri):
            to = t_off + ti * 32
            i0, i1, i2, mat_id = struct.unpack_from("<4H", orig_raw, to)
            if mat_id in drop_mats or max(i0, i1, i2) >= nvtx:
                continue
            p0 = struct.unpack_from("<3f", orig_raw, v_off + i0 * 16)
            p1 = struct.unpack_from("<3f", orig_raw, v_off + i1 * 16)
            p2 = struct.unpack_from("<3f", orig_raw, v_off + i2 * 16)
            nrm = struct.unpack_from("<3f", orig_raw, to + 16)
            # 移除任何有任一頂點落入芬威外野界內或牛棚/看台區 (|ang|<=46.5° 且 r < 160m) 的舊神戶看台/牆面 (mat 22, 36)
            # 先前只檢查重心 (centroid)，導致 16 片大三角形伸入界內達 15.2m 變成空氣牆！
            if _old_fair_wall(p0, p1, p2, mat_id, wall_r_at):
                continue
            if mat_id in (22, 36):
                hit_fair = False
                for pt in (p0, p1, p2):
                    xm, ym, zm = pt[0] / 10.0, pt[1] / 10.0, -pt[2] / 10.0
                    if zm > 20.0 and ym > 0.15:
                        rm = math.hypot(xm, zm)
                        ang = math.degrees(math.atan2(xm, zm))
                        if abs(ang) <= 46.5 and rm < 160.0:
                            hit_fair = True
                            break
                if hit_fair:
                    continue
            key = (
                round(p0[0], 2), round(p0[1], 2), round(p0[2], 2),
                round(p1[0], 2), round(p1[1], 2), round(p1[2], 2),
                round(p2[0], 2), round(p2[1], 2), round(p2[2], 2),
                mat_id,
            )
            if key in seen_tris:
                continue
            seen_tris.add(key)
            all_tris.append((p0, p1, p2, mat_id, nrm))

    # 2. 建立真實芬威外野牆（完全連續水密）
    #    - 底部墊高至 -0.3m，確保滾地球絕不鑽牆底
    #    - mat=26: 下段緩衝牆 (-0.3m .. min(1.4m, h))
    #    - mat=14: 上段反彈實牆 (min(1.4m, h) .. h) — 綠色怪物整面 1.4m..11.34m 皆為實牆反彈！
    #    - mat=9 : 全壘打判定天牆 (h .. 300.0m, 向外退 0.15m 與原版 Konami 一致)
    #    - mat=13: 最外圈保險天牆 (r + 10m, -0.5m .. 300.0m, 嚴格 clamp 在 orig_gmin..orig_gmax 內)
    outer_pts = []
    for i in range(len(poly) - 1):
        x0, z0, h0 = poly[i]
        x1, z1, h1 = poly[i + 1]
        # 該段牆高取該段較高側的真實牆高（避免綠色怪物邊緣出現低牆縫隙）
        # 例外：+12°..+13° 牛棚台階段維持 5.49m 封死缺口
        seg_h = max(h0, h1) if (i <= 2 or i == 10 or i == 11) else (h0 + h1) * 0.5
        if i == 3:
            # -10° -> -9° 過渡角：左側仍是綠色怪物，右側轉入中外野
            seg_h = h1
        pad_top = min(1.40, seg_h)
        _add_wall_quad(all_tris, x0, z0, x1, z1, -0.30, pad_top, 26, out_offset=0.0)
        if seg_h > pad_top + 0.05:
            _add_wall_quad(all_tris, x0, z0, x1, z1, pad_top, seg_h, 14, out_offset=0.0)
        # HR trigger sky wall directly above solid wall (shared vertices = 100% watertight at sharp corners!)
        _add_wall_quad(all_tris, x0, z0, x1, z1, seg_h, 300.0, 9, out_offset=0.0)
        # 記下外圈保險天牆點 (+10m 往外推，限制在 orig_gmin..orig_gmax 內)
        r0 = math.hypot(x0, z0)
        scale_o = (r0 + 10.0) / max(r0, 1.0)
        ox0 = max(float(gmin[0]) / 10.0 + 0.5, min(float(gmax[0]) / 10.0 - 0.5, x0 * scale_o))
        oz0 = max(-float(gmax[2]) / 10.0 + 0.5, min(-float(gmin[2]) / 10.0 - 0.5, z0 * scale_o))
        outer_pts.append((ox0, oz0))
    lx, lz, _ = poly[-1]
    lr = math.hypot(lx, lz)
    lsc = (lr + 10.0) / max(lr, 1.0)
    outer_pts.append((
        max(float(gmin[0]) / 10.0 + 0.5, min(float(gmax[0]) / 10.0 - 0.5, lx * lsc)),
        max(-float(gmax[2]) / 10.0 + 0.5, min(-float(gmin[2]) / 10.0 - 0.5, lz * lsc)),
    ))
    for i in range(len(outer_pts) - 1):
        ox0, oz0 = outer_pts[i]
        ox1, oz1 = outer_pts[i + 1]
        _add_wall_quad(all_tris, ox0, oz0, ox1, oz1, -0.50, 300.0, 13, out_offset=0.0)

    # 3. 界外牆與兩支標竿無縫接合 (ORIG CKOBE 界外牆終點: LF (-70.53, 70.53), RF (70.53, 70.53))
    # LF connector -> (-70.74, 70.74) Green Monster edge
    _add_wall_quad(all_tris, -70.53, 70.53, -70.74, 70.74, -0.30, 1.40, 35, out_offset=0.0)
    _add_wall_quad(all_tris, -70.53, 70.53, -70.74, 70.74,  1.40, 11.34, 33, out_offset=0.0)
    _add_wall_quad(all_tris, -70.53, 70.53, -70.74, 70.74, 11.34, 300.0, 8, out_offset=0.0)
    # RF connector -> (69.09, 69.09) Pesky's Pole
    _add_wall_quad(all_tris,  70.53, 70.53,  69.09, 69.09, -0.30, 1.40, 35, out_offset=0.0)
    _add_wall_quad(all_tris,  70.53, 70.53,  69.09, 69.09,  1.40, 2.26, 33, out_offset=0.0)
    _add_wall_quad(all_tris,  70.53, 70.53,  69.09, 69.09,  2.26, 300.0, 8, out_offset=0.0)

    # 4. 兩支界外標竿 (mat=18) — 細直柱體碰撞 (半徑 0.2m, y=0..34m)
    for px, pz, py0 in [(-70.74, 70.74, 11.34), (69.09, 69.09, 2.26)]:
        for s in range(6):
            a0 = 2.0 * math.pi * s / 6.0
            a1 = 2.0 * math.pi * (s + 1) / 6.0
            _add_wall_quad(
                all_tris,
                px + 0.20 * math.cos(a0), pz + 0.20 * math.sin(a0),
                px + 0.20 * math.cos(a1), pz + 0.20 * math.sin(a1),
                py0, 34.0, 18, out_offset=0.0,
            )

    # 5. 補齊外野深處地面 (mat=31 警戒區泥土, y=0.0m, ny=1.0)
    #    原版 CKOBE 地面在 CF 只到 r=115.88m；芬威 CF Triangle 深達 135.15m，補到 wall_r + 10m 絕不漏球！
    for i in range(len(poly) - 1):
        x0, z0, _ = poly[i]
        x1, z1, _ = poly[i + 1]
        ox0, oz0 = outer_pts[i]
        ox1, oz1 = outer_pts[i + 1]
        # 內緣收到 r=105m 與原版地面無縫重疊
        r0 = math.hypot(x0, z0)
        r1 = math.hypot(x1, z1)
        si0 = min(1.0, 92.0 / max(r0, 1.0))
        si1 = min(1.0, 92.0 / max(r1, 1.0))
        ix0, iz0 = x0 * si0, z0 * si0
        ix1, iz1 = x1 * si1, z1 * si1
        g00 = (ix0 * 10.0, 0.0, -iz0 * 10.0)
        g10 = (ix1 * 10.0, 0.0, -iz1 * 10.0)
        g11 = (ox1 * 10.0, 0.0, -oz1 * 10.0)
        g01 = (ox0 * 10.0, 0.0, -oz0 * 10.0)
        all_tris.append((g00, g10, g11, 31, (0.0, 1.0, 0.0)))
        all_tris.append((g00, g11, g01, 31, (0.0, 1.0, 0.0)))

    # 6. 均勻網格重新分箱 (僅 iz < 6)，嚴格限制頂點在 orig_gmin..orig_gmax 內
    def _cl(pt):
        return (
            max(float(gmin[0]) + 0.5, min(float(gmax[0]) - 0.5, pt[0])),
            max(float(gmin[1]) + 0.5, min(float(gmax[1]) - 0.5, pt[1])),
            max(float(gmin[2]) + 0.5, min(float(gmax[2]) - 0.5, pt[2])),
        )

    cell_tris = [[] for _ in range(nx * ny * nz)]
    for tri in all_tris:
        p0, p1, p2, mat_id, nrm = tri
        p0, p1, p2 = _cl(p0), _cl(p1), _cl(p2)
        tmin_x = min(p0[0], p1[0], p2[0]) - 0.5
        tmax_x = max(p0[0], p1[0], p2[0]) + 0.5
        tmin_z = min(p0[2], p1[2], p2[2]) - 0.5
        tmax_z = max(p0[2], p1[2], p2[2]) + 0.5
        ix0 = max(0, min(nx - 1, int(math.floor((tmin_x - gmin[0]) / dx))))
        ix1 = max(0, min(nx - 1, int(math.floor((tmax_x - gmin[0]) / dx))))
        iz0 = max(0, min(nz - 1, int(math.floor((tmin_z - gmin[2]) / dz))))
        iz1 = max(0, min(nz - 1, int(math.floor((tmax_z - gmin[2]) / dz))))
        for iz in range(iz0, min(iz1 + 1, infield_iz_start)):
            for iy in range(ny):
                for ix in range(ix0, ix1 + 1):
                    ci = (iz * ny + iy) * nx + ix
                    cell_tris[ci].append((p0, p1, p2, mat_id, nrm))

    # 7. 序列化為 CHK + ATARI，iz >= 6 100% bit-for-bit 複製原版位元組，所有 cell 嚴格 32-byte 對齊
    out = bytearray(orig_raw[:0x40])
    orig_cell_slices = {}
    for ci, p, v_off, nvtx, t_off, ntri, bmin, bmax in cells:
        end = t_off + ntri * 32
        aligned_end = (end + 31) & ~31
        orig_cell_slices[ci] = orig_raw[p:aligned_end]

    for iz in range(nz):
        for iy in range(ny):
            for ix in range(nx):
                ci = (iz * ny + iy) * nx + ix
                if iz >= infield_iz_start:
                    out += orig_cell_slices[ci]
                    continue
                cbmin = (gmin[0] + ix * dx, gmin[1] + iy * dy, gmin[2] + iz * dz)
                cbmax = (gmin[0] + (ix + 1) * dx, gmin[1] + (iy + 1) * dy, gmin[2] + (iz + 1) * dz)
                tris = cell_tris[ci]
                vmap = {}
                vlist = []
                tlist = []
                for p0, p1, p2, mat_id, nrm in tris:
                    idxs = []
                    for pt in (p0, p1, p2):
                        vk = (round(pt[0], 4), round(pt[1], 4), round(pt[2], 4))
                        vi = vmap.get(vk)
                        if vi is None:
                            vi = len(vlist)
                            vmap[vk] = vi
                            vlist.append(pt)
                        idxs.append(vi)
                    tlist.append((idxs[0], idxs[1], idxs[2], mat_id, nrm))
                out += struct.pack("<6fII",
                                   float(cbmin[0]), float(cbmin[1]), float(cbmin[2]),
                                   float(cbmax[0]), float(cbmax[1]), float(cbmax[2]),
                                   len(vlist), 0)
                for vx, vy, vz in vlist:
                    out += struct.pack("<3fI", float(vx), float(vy), float(vz), 0)
                out += struct.pack("<4I", 2, 2, 0, len(tlist))
                for i0, i1, i2, mat_id, (nnx, nny, nnz) in tlist:
                    out += struct.pack("<4HII4f", i0, i1, i2, mat_id, 0, 0, nnx, nny, nnz, 1.0)
                if len(out) % 32 != 0:
                    out += b"\x00" * (32 - (len(out) % 32))

    out += b"\xff" + b"\xcc" * 15 + b"CHUNKEND" + b"\x00" * 8
    total_len = len(out)
    struct.pack_into("<I", out, 0x0C, total_len)
    struct.pack_into("<II", out, 0x18, total_len - 0x20, total_len - 0x3F)
    return bytes(out), len(poly) - 1, len(all_tris)


def _mlb_real_wall_height(label: str, ang_deg: float) -> float:
    """真實 MLB 球場各區段全壘打牆高度 (公尺)，避免 OBJ 測高被看台/屋頂/標竿干擾。"""
    if label == "oracle":
        return 7.32 if ang_deg >= 12.0 else 2.44          # RF brick wall 24 ft
    if label == "truist":
        return 4.88 if ang_deg >= 18.0 else 2.44          # RF wall 16 ft
    if label == "citizens":
        return 3.96 if ang_deg >= 15.0 else 2.44          # RF wall 13 ft
    if label == "minutemaid":
        return 5.79 if ang_deg <= -18.0 else 2.74         # LF Crawford Boxes 19 ft
    if label == "angel":
        return 5.49 if ang_deg >= 15.0 else 2.44          # RF wall 18 ft
    if label == "camden":
        if ang_deg >= 15.0:
            return 7.62                                    # RF scoreboard wall 25 ft
        return 3.66 if ang_deg <= -12.0 else 2.13         # LF 12 ft, CF 7 ft
    if label == "coors":
        return 4.27 if ang_deg >= 15.0 else 2.44          # RF wall 14 ft
    if label == "wrigley":
        return 3.51                                        # Ivy brick wall 11.5 ft
    if label in ("yankee", "dodger", "citi", "petco", "tmobile"):
        return 2.44                                        # 8 ft standard MLB wall
    return 2.74


def measure_mlb_polyline(obj_path: str, label: str, max_zm: float = 150.0):
    """從 *_game.obj 透過向量化射線量測 -45°..+45°（每 3°）的真實外野牆 2D 折線 [(xm, zm, h_m), ...]。"""
    V = []
    mat = None
    wtris = []
    skip_kw = ("foul_pole", "chainlink_top", "sky", "net")
    with open(obj_path, errors="ignore") as f:
        for line in f:
            if line.startswith("v "):
                p = line.split()
                V.append((float(p[1]), float(p[2]), float(p[3])))
            elif line.startswith("usemtl "):
                mat = line.split(None, 1)[1].strip().lower()
            elif line.startswith("f "):
                if mat and any(kw in mat for kw in skip_kw):
                    continue
                idxs = [int(tok.split("/")[0]) - 1 for tok in line.split()[1:]]
                for i in range(1, len(idxs) - 1):
                    p0, p1, p2 = V[idxs[0]], V[idxs[i]], V[idxs[i + 1]]
                    a0 = (p0[0], p0[2], p0[1])
                    a1 = (p1[0], p1[2], p1[1])
                    a2 = (p2[0], p2[2], p2[1])
                    if max(a0[1], a1[1], a2[1]) < 0.6 or min(a0[1], a1[1], a2[1]) > 15.0:
                        continue
                    cx = (a0[0] + a1[0] + a2[0]) / 3.0
                    cz = (a0[2] + a1[2] + a2[2]) / 3.0
                    if cz < 40.0:
                        continue
                    r = math.hypot(cx, cz)
                    if r < 75.0 or r > 155.0:
                        continue
                    e1x, e1y, e1z = a1[0] - a0[0], a1[1] - a0[1], a1[2] - a0[2]
                    e2x, e2y, e2z = a2[0] - a0[0], a2[1] - a0[1], a2[2] - a0[2]
                    ny_ = e1z * e2x - e1x * e2z
                    nx_ = e1y * e2z - e1z * e2y
                    nz_ = e1x * e2y - e1y * e2x
                    ln = math.sqrt(nx_ * nx_ + ny_ * ny_ + nz_ * nz_)
                    if ln < 1e-5 or abs(ny_) / ln > 0.65:
                        continue
                    wtris.append((np.array(a0, np.float64), np.array(a1, np.float64), np.array(a2, np.float64)))

    angs = np.arange(-45.0, 45.1, 1.5)
    if not wtris:
        return [(110.0 * math.sin(math.radians(a)), 110.0 * math.cos(math.radians(a)), _mlb_real_wall_height(label, a)) for a in angs]

    V0 = np.array([t[0] for t in wtris])
    E1 = np.array([t[1] - t[0] for t in wtris])
    E2 = np.array([t[2] - t[0] for t in wtris])

    def ray_min_t(orig, d):
        h = np.cross(d, E2)
        a = np.einsum("ij,ij->i", E1, h)
        ok = np.abs(a) > 1e-7
        if not ok.any():
            return None
        f = np.zeros_like(a)
        f[ok] = 1.0 / a[ok]
        s = orig - V0
        u = f * np.einsum("ij,ij->i", s, h)
        ok &= (u >= -1e-4) & (u <= 1.0 + 1e-4)
        if not ok.any():
            return None
        q = np.cross(s[ok], E1[ok])
        v = f[ok] * np.einsum("j,ij->i", d, q)
        ok2 = (v >= -1e-4) & (u[ok] + v <= 1.0 + 1e-4)
        if not ok2.any():
            return None
        t = f[ok][ok2] * np.einsum("ij,ij->i", E2[ok][ok2], q[ok2])
        good = (t > 80.0) & (t < 150.0)
        if not good.any():
            return None
        return float(t[good].min())

    rs = []
    for ang in angs:
        rad = math.radians(ang)
        d = np.array([math.sin(rad), 0.0, math.cos(rad)])
        hits = []
        for y in (0.9, 1.3, 1.8):
            t = ray_min_t(np.array([0.0, y, 0.0]), d)
            if t is not None:
                hits.append(t)
        rs.append(float(np.clip(min(hits), 88.0, 145.0)) if hits else np.nan)
    ra = np.array(rs, dtype=np.float64)
    good = np.isfinite(ra)
    if good.sum() >= 2:
        ra = np.interp(angs, angs[good], ra[good])
    else:
        ra[:] = 110.0

    # 標竿處射線可能從圍欄縫隙穿過：與鄰點差太多就用鄰點
    if abs(ra[0] - ra[1]) > 8.0:
        ra[0] = ra[1]
    if abs(ra[-1] - ra[-2]) > 8.0:
        ra[-1] = ra[-2]

    # Clamp each vertex strictly inside orig_gmin..orig_gmax (leaving 1.5m margin for backup wall)
    poly = []
    for ang, r in zip(angs, ra):
        rad = math.radians(ang)
        xm = float(r) * math.sin(rad)
        zm = float(r) * math.cos(rad)
        if zm > max_zm:
            sc = max_zm / zm
            xm *= sc
            zm = max_zm
        poly.append((xm, zm, _mlb_real_wall_height(label, float(ang))))
    return poly


def _find_orig_foul_endpoints(orig_raw: bytes, cells, nx: int, ny: int):
    """找出原版 C*.CHK 界外牆 (mat=35/33/8) 最接近外野標竿的 LF / RF 端點 (xm, zm)。"""
    lf_pts, rf_pts = [], []
    for ci, p, v_off, nvtx, t_off, ntri, *_ in cells:
        for ti in range(ntri):
            to = t_off + ti * 32
            i0, i1, i2, m = struct.unpack_from("<4H", orig_raw, to)
            if m not in (35, 33, 8):
                continue
            for idx in (i0, i1, i2):
                x, y, z = struct.unpack_from("<3f", orig_raw, v_off + idx * 16)
                xm, zm = x / 10.0, -z / 10.0
                if zm > 50.0:
                    if xm < 0:
                        lf_pts.append((xm, zm))
                    else:
                        rf_pts.append((xm, zm))
    lf = max(lf_pts, key=lambda q: q[1]) if lf_pts else None
    rf = max(rf_pts, key=lambda q: q[1]) if rf_pts else None
    return lf, rf


def build_mlb_atari(orig_raw: bytes, obj_path: str, label: str):
    """通用水密 MLB 外野牆建置器（與 Fenway 驗證通過版本完全相同架構）。"""
    if label == "fenway":
        return build_fenway_atari(orig_raw)
    cells, end_p, (nx, ny, nz) = parse_atari_cells(orig_raw)
    gmin = np.array(struct.unpack_from("<3f", orig_raw, 0x24), np.float64)
    gmax = np.array(struct.unpack_from("<3f", orig_raw, 0x30), np.float64)
    dx = (gmax[0] - gmin[0]) / max(1, nx)
    dy = (gmax[1] - gmin[1]) / max(1, ny)
    dz = (gmax[2] - gmin[2]) / max(1, nz)
    infield_iz_start = max(1, int(nz * 0.6))  # 6

    max_zm = max(110.0, (-float(gmin[2]) / 10.0) - 2.0)
    poly = measure_mlb_polyline(obj_path, label, max_zm=max_zm)
    poly_angs = np.array([math.degrees(math.atan2(x, z)) for x, z, _ in poly], np.float64)
    poly_rs = np.array([math.hypot(x, z) for x, z, _ in poly], np.float64)

    def wall_r_at(ang_deg: float) -> float:
        return float(np.interp(ang_deg, poly_angs, poly_rs))

    drop_mats = {3, 9, 13, 14, 18, 26}
    seen_tris = set()
    all_tris = []
    for ci, p, v_off, nvtx, t_off, ntri, bmin, bmax in cells:
        iz = ci // (nx * ny)
        if iz >= infield_iz_start or nvtx == 0 or ntri == 0:
            continue
        for ti in range(ntri):
            to = t_off + ti * 32
            i0, i1, i2, mat_id = struct.unpack_from("<4H", orig_raw, to)
            if mat_id in drop_mats or max(i0, i1, i2) >= nvtx:
                continue
            p0 = struct.unpack_from("<3f", orig_raw, v_off + i0 * 16)
            p1 = struct.unpack_from("<3f", orig_raw, v_off + i1 * 16)
            p2 = struct.unpack_from("<3f", orig_raw, v_off + i2 * 16)
            nrm = struct.unpack_from("<3f", orig_raw, to + 16)
            # 移除任何有任一頂點落入界內外野或牛棚/看台區 (|ang|<=46.5° 且 r < 160m) 的舊原型看台/牆面 (mat 22, 36)
            if _old_fair_wall(p0, p1, p2, mat_id, wall_r_at):
                continue
            if mat_id in (22, 36):
                hit_fair = False
                for pt in (p0, p1, p2):
                    xm, ym, zm = pt[0] / 10.0, pt[1] / 10.0, -pt[2] / 10.0
                    if zm > 20.0 and ym > 0.15:
                        rm = math.hypot(xm, zm)
                        ang = math.degrees(math.atan2(xm, zm))
                        if abs(ang) <= 46.5 and rm < 160.0:
                            hit_fair = True
                            break
                if hit_fair:
                    continue
            key = (
                round(p0[0], 2), round(p0[1], 2), round(p0[2], 2),
                round(p1[0], 2), round(p1[1], 2), round(p1[2], 2),
                round(p2[0], 2), round(p2[1], 2), round(p2[2], 2),
                mat_id,
            )
            if key in seen_tris:
                continue
            seen_tris.add(key)
            all_tris.append((p0, p1, p2, mat_id, nrm))

    outer_pts = []
    for i in range(len(poly) - 1):
        x0, z0, h0 = poly[i]
        x1, z1, h1 = poly[i + 1]
        seg_h = max(h0, h1)
        pad_top = min(1.40, seg_h)
        _add_wall_quad(all_tris, x0, z0, x1, z1, -0.30, pad_top, 26, out_offset=0.0)
        if seg_h > pad_top + 0.05:
            _add_wall_quad(all_tris, x0, z0, x1, z1, pad_top, seg_h, 14, out_offset=0.0)
        _add_wall_quad(all_tris, x0, z0, x1, z1, seg_h, 300.0, 9, out_offset=0.0)
        r0 = math.hypot(x0, z0)
        scale_o = (r0 + 8.0) / max(r0, 1.0)
        ox0 = max(float(gmin[0]) / 10.0 + 0.5, min(float(gmax[0]) / 10.0 - 0.5, x0 * scale_o))
        oz0 = max(-float(gmax[2]) / 10.0 + 0.5, min(-float(gmin[2]) / 10.0 - 0.5, z0 * scale_o))
        outer_pts.append((ox0, oz0))
    lx, lz, _ = poly[-1]
    lr = math.hypot(lx, lz)
    lsc = (lr + 8.0) / max(lr, 1.0)
    outer_pts.append((
        max(float(gmin[0]) / 10.0 + 0.5, min(float(gmax[0]) / 10.0 - 0.5, lx * lsc)),
        max(-float(gmax[2]) / 10.0 + 0.5, min(-float(gmin[2]) / 10.0 - 0.5, lz * lsc)),
    ))
    for i in range(len(outer_pts) - 1):
        _add_wall_quad(all_tris, outer_pts[i][0], outer_pts[i][1], outer_pts[i + 1][0], outer_pts[i + 1][1], -0.50, 300.0, 13, out_offset=0.0)

    # 界外牆無縫接合
    foul_lf, foul_rf = _find_orig_foul_endpoints(orig_raw, cells, nx, ny)
    plx, plz, plh = poly[0]
    prx, prz, prh = poly[-1]
    if foul_lf is not None and math.hypot(foul_lf[0] - plx, foul_lf[1] - plz) > 0.05:
        _add_wall_quad(all_tris, foul_lf[0], foul_lf[1], plx, plz, -0.30, min(1.40, plh), 35, out_offset=0.0)
        _add_wall_quad(all_tris, foul_lf[0], foul_lf[1], plx, plz, min(1.40, plh), plh, 33, out_offset=0.0)
        _add_wall_quad(all_tris, foul_lf[0], foul_lf[1], plx, plz, plh, 300.0, 8, out_offset=0.0)
    if foul_rf is not None and math.hypot(foul_rf[0] - prx, foul_rf[1] - prz) > 0.05:
        _add_wall_quad(all_tris, foul_rf[0], foul_rf[1], prx, prz, -0.30, min(1.40, prh), 35, out_offset=0.0)
        _add_wall_quad(all_tris, foul_rf[0], foul_rf[1], prx, prz, min(1.40, prh), prh, 33, out_offset=0.0)
        _add_wall_quad(all_tris, foul_rf[0], foul_rf[1], prx, prz, prh, 300.0, 8, out_offset=0.0)
    # 河濱公園原型 (petco / CKASENJIKI) 界外 ±45°..±55° 開放無牆：補上界外翼牆封閉 140°/40°（僅在 iz<=5）
    if label == "petco":
        _add_wall_quad(all_tris, -95.0, 22.0, plx, plz, -0.30, 1.40, 35, out_offset=0.0)
        _add_wall_quad(all_tris, -95.0, 22.0, plx, plz,  1.40, plh, 33, out_offset=0.0)
        _add_wall_quad(all_tris, -95.0, 22.0, plx, plz,  plh, 300.0, 8, out_offset=0.0)
        _add_wall_quad(all_tris,  95.0, 22.0, prx, prz, -0.30, 1.40, 35, out_offset=0.0)
        _add_wall_quad(all_tris,  95.0, 22.0, prx, prz,  1.40, prh, 33, out_offset=0.0)
        _add_wall_quad(all_tris,  95.0, 22.0, prx, prz,  prh, 300.0, 8, out_offset=0.0)

    # 界外標竿 (mat=18)
    for px, pz, py0 in [(plx, plz, plh), (prx, prz, prh)]:
        for s in range(6):
            a0 = 2.0 * math.pi * s / 6.0
            a1 = 2.0 * math.pi * (s + 1) / 6.0
            _add_wall_quad(
                all_tris,
                px + 0.20 * math.cos(a0), pz + 0.20 * math.sin(a0),
                px + 0.20 * math.cos(a1), pz + 0.20 * math.sin(a1),
                py0, 34.0, 18, out_offset=0.0,
            )

    # 補齊外野深處地面 (mat=31, y=0.0m, ny=1.0)
    for i in range(len(poly) - 1):
        x0, z0, _ = poly[i]
        x1, z1, _ = poly[i + 1]
        ox0, oz0 = outer_pts[i]
        ox1, oz1 = outer_pts[i + 1]
        r0 = math.hypot(x0, z0)
        r1 = math.hypot(x1, z1)
        si0 = min(1.0, 92.0 / max(r0, 1.0))
        si1 = min(1.0, 92.0 / max(r1, 1.0))
        g00 = (x0 * si0 * 10.0, 0.0, -z0 * si0 * 10.0)
        g10 = (x1 * si1 * 10.0, 0.0, -z1 * si1 * 10.0)
        g11 = (ox1 * 10.0, 0.0, -oz1 * 10.0)
        g01 = (ox0 * 10.0, 0.0, -oz0 * 10.0)
        all_tris.append((g00, g10, g11, 31, (0.0, 1.0, 0.0)))
        all_tris.append((g00, g11, g01, 31, (0.0, 1.0, 0.0)))

    def _cl(pt):
        return (
            max(float(gmin[0]) + 0.5, min(float(gmax[0]) - 0.5, pt[0])),
            max(float(gmin[1]) + 0.5, min(float(gmax[1]) - 0.5, pt[1])),
            max(float(gmin[2]) + 0.5, min(float(gmax[2]) - 0.5, pt[2])),
        )

    cell_tris = [[] for _ in range(nx * ny * nz)]
    for p0, p1, p2, mat_id, nrm in all_tris:
        p0, p1, p2 = _cl(p0), _cl(p1), _cl(p2)
        tmin_x = min(p0[0], p1[0], p2[0]) - 0.5
        tmax_x = max(p0[0], p1[0], p2[0]) + 0.5
        tmin_z = min(p0[2], p1[2], p2[2]) - 0.5
        tmax_z = max(p0[2], p1[2], p2[2]) + 0.5
        ix0 = max(0, min(nx - 1, int(math.floor((tmin_x - gmin[0]) / dx))))
        ix1 = max(0, min(nx - 1, int(math.floor((tmax_x - gmin[0]) / dx))))
        iz0 = max(0, min(nz - 1, int(math.floor((tmin_z - gmin[2]) / dz))))
        iz1 = max(0, min(nz - 1, int(math.floor((tmax_z - gmin[2]) / dz))))
        for iz in range(iz0, min(iz1 + 1, infield_iz_start)):
            for iy in range(ny):
                for ix in range(ix0, ix1 + 1):
                    ci = (iz * ny + iy) * nx + ix
                    cell_tris[ci].append((p0, p1, p2, mat_id, nrm))

    out = bytearray(orig_raw[:0x40])
    orig_cell_slices = {}
    for ci, p, v_off, nvtx, t_off, ntri, bmin, bmax in cells:
        end = t_off + ntri * 32
        aligned_end = (end + 31) & ~31
        orig_cell_slices[ci] = orig_raw[p:aligned_end]

    for iz in range(nz):
        for iy in range(ny):
            for ix in range(nx):
                ci = (iz * ny + iy) * nx + ix
                if iz >= infield_iz_start:
                    out += orig_cell_slices[ci]
                    continue
                cbmin = (gmin[0] + ix * dx, gmin[1] + iy * dy, gmin[2] + iz * dz)
                cbmax = (gmin[0] + (ix + 1) * dx, gmin[1] + (iy + 1) * dy, gmin[2] + (iz + 1) * dz)
                tris = cell_tris[ci]
                vmap = {}
                vlist = []
                tlist = []
                for p0, p1, p2, mat_id, nrm in tris:
                    idxs = []
                    for pt in (p0, p1, p2):
                        vk = (round(pt[0], 4), round(pt[1], 4), round(pt[2], 4))
                        vi = vmap.get(vk)
                        if vi is None:
                            vi = len(vlist)
                            vmap[vk] = vi
                            vlist.append(pt)
                        idxs.append(vi)
                    tlist.append((idxs[0], idxs[1], idxs[2], mat_id, nrm))
                out += struct.pack("<6fII",
                                   float(cbmin[0]), float(cbmin[1]), float(cbmin[2]),
                                   float(cbmax[0]), float(cbmax[1]), float(cbmax[2]),
                                   len(vlist), 0)
                for vx, vy, vz in vlist:
                    out += struct.pack("<3fI", float(vx), float(vy), float(vz), 0)
                out += struct.pack("<4I", 2, 2, 0, len(tlist))
                for i0, i1, i2, mat_id, (nnx, nny, nnz) in tlist:
                    out += struct.pack("<4HII4f", i0, i1, i2, mat_id, 0, 0, nnx, nny, nnz, 1.0)
                if len(out) % 32 != 0:
                    out += b"\x00" * (32 - (len(out) % 32))

    out += b"\xff" + b"\xcc" * 15 + b"CHUNKEND" + b"\x00" * 8
    total_len = len(out)
    struct.pack_into("<I", out, 0x0C, total_len)
    struct.pack_into("<II", out, 0x18, total_len - 0x20, total_len - 0x3F)
    return bytes(out), poly, len(all_tris)


def optimize_one(raw: bytes, centers, dists, heights, label: str):
    """將 ATARI 內外野界內牆面頂點平滑對齊 MLB 真實外野牆距離與牆高，並完整重算均勻空間網格分箱（Re-binning）。"""
    if label == "fenway":
        return build_fenway_atari(raw)
    cells, end_p, (nx, ny, nz) = parse_atari_cells(raw)

    # 先找出原場地外野牆的平均基準距離與高度
    orig_rs = []
    orig_hs = []
    orig_by_bin = [[] for _ in centers]
    for ci, p, v_off, nvtx, t_off, ntri, bmin, bmax in cells:
        if nvtx == 0:
            continue
        for vi in range(nvtx):
            x, y, z = struct.unpack_from("<3f", raw, v_off + vi * 16)
            xm, ym, zm = x / 10.0, y / 10.0, -z / 10.0
            if 0.6 < ym < 40.0 and zm > 40.0:
                rm = math.hypot(xm, zm)
                ang = math.degrees(math.atan2(xm, zm))
                if 70.0 <= rm <= 165.0 and abs(ang) <= 54.0:
                    if zm > 50.0 and abs(ang) <= 47.0:
                        orig_rs.append(rm)
                    bi = int(np.argmin(np.abs(centers - ang)))
                    orig_by_bin[bi].append(rm)
            if 1.0 <= ym <= 16.0 and zm > 60.0:
                rm = math.hypot(xm, zm)
                if 70.0 <= rm <= 160.0 and abs(math.degrees(math.atan2(xm, zm))) <= 47.0:
                    orig_hs.append(ym)
    if not orig_rs:
        return raw, 0, 0

    orig_base_r = float(np.median(orig_rs))
    orig_base_h = float(np.percentile(orig_hs, 75)) if orig_hs else 4.0
    orig_bin_r = np.array([float(np.percentile(b, 15)) if len(b) >= 3 else np.nan for b in orig_by_bin], np.float32)
    good_o = np.isfinite(orig_bin_r)
    if good_o.sum() >= 2:
        orig_bin_r = np.interp(centers, centers[good_o], orig_bin_r[good_o])
    else:
        orig_bin_r[:] = orig_base_r

    def move_pt(pt):
        x, y, z = pt
        xm, ym, zm = x / 10.0, y / 10.0, -z / 10.0
        rm = math.hypot(xm, zm)
        ang = math.degrees(math.atan2(xm, zm)) if zm > 1.0 else 999.0
        if 70.0 <= rm <= 165.0 and abs(ang) <= 54.0 and ym >= -0.5:
            target_r = float(np.interp(ang, centers, dists))
            target_h = float(np.interp(ang, centers, heights))
            local_orig_r = float(np.interp(ang, centers, orig_bin_r))
            scale_r = max(0.78, min(1.32, target_r / max(local_orig_r, 60.0)))
            new_xm = xm * scale_r
            new_zm = zm * scale_r
            new_ym = ym
            if 1.0 <= ym <= 18.0 and orig_base_h > 0.5:
                scale_h = max(0.50, min(3.20, target_h / orig_base_h))
                new_ym = max(1.0, min(18.0, ym * scale_h))
            return (new_xm * 10.0, new_ym * 10.0, -new_zm * 10.0), True
        return (x, y, z), False

    # 1. 收集全場不重複三角形（以移動後的量化座標＋材質去重）並移動頂點＋重算法線
    seen_tris = set()
    all_tris = []
    moved_v = 0
    rebuilt_n = 0
    g_min = np.array([1e9, 1e9, 1e9], np.float64)
    g_max = np.array([-1e9, -1e9, -1e9], np.float64)

    for ci, p, v_off, nvtx, t_off, ntri, bmin, bmax in cells:
        if nvtx == 0 or ntri == 0:
            continue
        verts = []
        v_moved = []
        for vi in range(nvtx):
            pt = struct.unpack_from("<3f", raw, v_off + vi * 16)
            npt, ch = move_pt(pt)
            verts.append(npt)
            v_moved.append(ch)
            if ch:
                moved_v += 1
        for ti in range(ntri):
            to = t_off + ti * 32
            i0, i1, i2, mat_id = struct.unpack_from("<4H", raw, to)
            if max(i0, i1, i2) >= nvtx:
                continue
            p0, p1, p2 = verts[i0], verts[i1], verts[i2]
            key = (
                round(p0[0], 2), round(p0[1], 2), round(p0[2], 2),
                round(p1[0], 2), round(p1[1], 2), round(p1[2], 2),
                round(p2[0], 2), round(p2[1], 2), round(p2[2], 2),
                mat_id,
            )
            if key in seen_tris:
                continue
            seen_tris.add(key)
            old_n = struct.unpack_from("<3f", raw, to + 16)
            nx_n, ny_n, nz_n = old_n
            if v_moved[i0] or v_moved[i1] or v_moved[i2]:
                a0 = np.array(p0, np.float64)
                a1 = np.array(p1, np.float64)
                a2 = np.array(p2, np.float64)
                n = np.cross(a1 - a0, a2 - a0)
                ln = np.linalg.norm(n)
                if ln > 1e-6:
                    n /= ln
                    if np.dot(n, np.array(old_n, np.float64)) < 0:
                        n = -n
                    nx_n, ny_n, nz_n = float(n[0]), float(n[1]), float(n[2])
                    rebuilt_n += 1
            for pt in (p0, p1, p2):
                g_min = np.minimum(g_min, pt)
                g_max = np.maximum(g_max, pt)
            all_tris.append((p0, p1, p2, mat_id, (nx_n, ny_n, nz_n)))

    # 2. 嚴格保留原版均勻網格邊界 (orig_gmin..orig_gmax)，絕不偏移任何內野格子！
    gmin = np.array(struct.unpack_from("<3f", raw, 0x24), np.float64)
    gmax = np.array(struct.unpack_from("<3f", raw, 0x30), np.float64)
    dx = (gmax[0] - gmin[0]) / max(1, nx)
    dy = (gmax[1] - gmin[1]) / max(1, ny)
    dz = (gmax[2] - gmin[2]) / max(1, nz)

    # 3. 保留所有內野格子（iz >= 6，約 z >= -43.8m 至本壘後方）100% 原封不動，確保內野手操作與物理零影響！
    #    僅針對外野格子（iz <= 5）進行頂點移動與均勻網格重新分箱，且移動後頂點嚴格限制於 orig_gmin..orig_gmax 內。
    infield_iz_start = max(1, int(nz * 0.6))
    cell_tris = [[] for _ in range(nx * ny * nz)]
    for tri in all_tris:
        p0, p1, p2, mat_id, nrm = tri
        # Clamp vertices strictly inside original grid bounds
        def _cl(pt):
            return (
                max(float(gmin[0]) + 0.5, min(float(gmax[0]) - 0.5, pt[0])),
                max(float(gmin[1]) + 0.5, min(float(gmax[1]) - 0.5, pt[1])),
                max(float(gmin[2]) + 0.5, min(float(gmax[2]) - 0.5, pt[2])),
            )
        p0, p1, p2 = _cl(p0), _cl(p1), _cl(p2)
        tri = (p0, p1, p2, mat_id, nrm)
        tmin_x = min(p0[0], p1[0], p2[0]) - 0.5
        tmax_x = max(p0[0], p1[0], p2[0]) + 0.5
        tmin_z = min(p0[2], p1[2], p2[2]) - 0.5
        tmax_z = max(p0[2], p1[2], p2[2]) + 0.5
        ix0 = max(0, min(nx - 1, int(math.floor((tmin_x - gmin[0]) / dx))))
        ix1 = max(0, min(nx - 1, int(math.floor((tmax_x - gmin[0]) / dx))))
        iz0 = max(0, min(nz - 1, int(math.floor((tmin_z - gmin[2]) / dz))))
        iz1 = max(0, min(nz - 1, int(math.floor((tmax_z - gmin[2]) / dz))))
        for iz in range(iz0, min(iz1 + 1, infield_iz_start)):
            for iy in range(ny):
                for ix in range(ix0, ix1 + 1):
                    ci = (iz * ny + iy) * nx + ix
                    cell_tris[ci].append(tri)

    # 4. 序列化為完整合法的 CHK + ATARI 二進位：iz < infield_iz_start 用重分箱外野，iz >= infield_iz_start 原封不動複製原版位元組！
    out = bytearray(raw[:0x40])
    # 預先算出原版每個 cell 的原始位元組切片 (含 32-byte 對齊)
    orig_cell_slices = {}
    for ci, p, v_off, nvtx, t_off, ntri, bmin, bmax in cells:
        end = t_off + ntri * 32
        aligned_end = (end + 31) & ~31
        orig_cell_slices[ci] = raw[p:aligned_end]

    for iz in range(nz):
        for iy in range(ny):
            for ix in range(nx):
                ci = (iz * ny + iy) * nx + ix
                if iz >= infield_iz_start:
                    out += orig_cell_slices[ci]
                    continue
                cbmin = (gmin[0] + ix * dx, gmin[1] + iy * dy, gmin[2] + iz * dz)
                cbmax = (gmin[0] + (ix + 1) * dx, gmin[1] + (iy + 1) * dy, gmin[2] + (iz + 1) * dz)
                tris = cell_tris[ci]
                vmap = {}
                vlist = []
                tlist = []
                for p0, p1, p2, mat_id, nrm in tris:
                    idxs = []
                    for pt in (p0, p1, p2):
                        vk = (round(pt[0], 4), round(pt[1], 4), round(pt[2], 4))
                        vi = vmap.get(vk)
                        if vi is None:
                            vi = len(vlist)
                            vmap[vk] = vi
                            vlist.append(pt)
                        idxs.append(vi)
                    tlist.append((idxs[0], idxs[1], idxs[2], mat_id, nrm))
                out += struct.pack("<6fII",
                                   float(cbmin[0]), float(cbmin[1]), float(cbmin[2]),
                                   float(cbmax[0]), float(cbmax[1]), float(cbmax[2]),
                                   len(vlist), 0)
                for vx, vy, vz in vlist:
                    out += struct.pack("<3fI", float(vx), float(vy), float(vz), 0)
                out += struct.pack("<4I", 2, 2, 0, len(tlist))
                for i0, i1, i2, mat_id, (nnx, nny, nnz) in tlist:
                    out += struct.pack("<4HII4f", i0, i1, i2, mat_id, 0, 0, nnx, nny, nnz, 1.0)
                # 關鍵：Konami ATARI 解析器要求每個 cell 嚴格 32-byte 對齊！
                if len(out) % 32 != 0:
                    out += b"\x00" * (32 - (len(out) % 32))

    # 補上 0xff 結尾旗標 + 0xcc 對齊 + CHUNKEND（與原版 100% 一致）
    out += b"\xff" + b"\xcc" * 15 + b"CHUNKEND" + b"\x00" * 8
    total_len = len(out)
    struct.pack_into("<I", out, 0x0C, total_len)
    struct.pack_into("<II", out, 0x18, total_len - 0x20, total_len - 0x3F)

    return bytes(out), moved_v, rebuilt_n


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "verify"
    if mode == "apply-fenway":
        orig_rdi = rdblib.RdiIndex()
        _, orig_raw = orig_rdi.read_chk("CKOBE.CHK")
        new_raw, n_seg, n_tri = build_fenway_atari(orig_raw)
        os.makedirs(OUT_DIR, exist_ok=True)
        out_p = os.path.join(OUT_DIR, "CKOBE.CHK")
        open(out_p, "wb").write(new_raw)
        print(f"  [BUILD] fenway CKOBE.CHK: segs={n_seg} unique_tris={n_tri} size={len(new_raw)}B -> {out_p}")
        generated = {"CKOBE.CHK": new_raw}
        mode_install = True
    elif mode == "apply-mlb-13":
        orig_rdi = rdblib.RdiIndex()
        os.makedirs(OUT_DIR, exist_ok=True)
        generated = {}
        for k in KEPT:
            if k in ("fenway", "chase"):
                continue
            sc = stadiums.CFG[k]
            fn = f"C{sc['stem']}.CHK"
            obj_p = os.path.join(HERE, sc["dir"], sc["obj"])
            _, orig_raw = orig_rdi.read_chk(fn)
            new_raw, poly, n_tri = build_mlb_atari(orig_raw, obj_p, k)
            out_p = os.path.join(OUT_DIR, fn)
            open(out_p, "wb").write(new_raw)
            generated[fn] = new_raw
            r_lf = math.hypot(poly[0][0], poly[0][1])
            r_cf = math.hypot(poly[len(poly) // 2][0], poly[len(poly) // 2][1])
            r_rf = math.hypot(poly[-1][0], poly[-1][1])
            h_lf, h_cf, h_rf = poly[0][2], poly[len(poly) // 2][2], poly[-1][2]
            print(f"  [BUILD] {k:11s} {fn:14s} LF={r_lf:5.1f}m/{h_lf:4.2f}m CF={r_cf:5.1f}m/{h_cf:4.2f}m RF={r_rf:5.1f}m/{h_rf:4.2f}m tris={n_tri:4d} size={len(new_raw):6d}B")
        mode_install = True
    else:
        mode_install = (mode == "apply")
        rdi = build_cpbl_mod.RepackRdiIndex()
        os.makedirs(OUT_DIR, exist_ok=True)
        generated = {}

        for k in KEPT:
            sc = stadiums.CFG[k]
            stem = sc["stem"]
            fn = f"C{stem}.CHK"
            if fn not in rdi.names:
                print(f"  [SKIP] {k:11s} {fn} not in RDI")
                continue
            try:
                _, raw = rdi.read_chk(fn)
            except Exception as e:
                print(f"  [SKIP] {k:11s} {fn:14s} read err: {e}")
                continue
            try:
                cells, end_p, dims = parse_atari_cells(raw)
                tail = len(raw) - end_p
                if mode == "verify":
                    mats = collections.Counter()
                    for ci, p, v_off, nvtx, t_off, ntri, *_ in cells:
                        for ti in range(ntri):
                            mats[struct.unpack_from("<H", raw, t_off + ti * 32 + 6)[0]] += 1
                    print(f"  [OK] {k:11s} {fn:14s} dims={dims} cells={len(cells):3d} end={hex(end_p)} tail={tail:3d}B top_mats={mats.most_common(4)}")
                elif mode == "apply":
                    obj_p = os.path.join(HERE, sc["dir"], sc["obj"])
                    centers, dists, heights = measure_wall_profile(obj_p)
                    new_raw, mv, rn = optimize_one(raw, centers, dists, heights, k)
                    out_p = os.path.join(OUT_DIR, fn)
                    open(out_p, "wb").write(new_raw)
                    generated[fn] = new_raw
                    print(f"  [OPT] {k:11s} {fn:14s} LF={dists[0]:5.1f}m/{heights[0]:4.1f}m CF={dists[9]:5.1f}m/{heights[9]:4.1f}m RF={dists[-1]:5.1f}m/{heights[-1]:4.1f}m | moved_v={mv:4d} nrm={rn:4d}")
            except Exception as e:
                print(f"  [ERR] {k:11s} {fn:14s} {e}")

    if os.environ.get("NOINSTALL"):
        print("只產生，不安裝"); return
    if mode_install and generated:
        rdi_p = os.path.join(MOD_CDVD, "RES00.RDI")
        rdb_p = os.path.join(MOD_CDVD, "RES10.RDB")
        bk = os.path.join(HERE, "backup_mod_" + time.strftime("%Y%m%d_%H%M%S") + "_pre_atari")
        os.makedirs(bk, exist_ok=True)
        shutil.copy2(rdi_p, bk)
        dec = bytearray(rdblib.crypt_bytes(open(rdi_p, "rb").read(), rdblib.RDI_KEY))
        flag3, fcnt = struct.unpack_from("<II", dec, 12)
        t2 = struct.unpack_from("<I", dec, 36)[0]
        noo = 48 + (16 if flag3 == 2 else 8)
        no = struct.unpack_from(f"<{fcnt}I", dec, noo)
        eo = noo + fcnt * 4
        nb = eo + fcnt * 9 + t2 * 8
        idx_of = {dec[nb + o:dec.index(b"\0", nb + o)].decode(): i for i, o in enumerate(no)}
        B = rdblib.RES10_SECTOR_BASE

        with open(rdb_p, "r+b") as f:
            f.seek(0, os.SEEK_END)
            for fn, body in sorted(generated.items()):
                i = idx_of[fn]; e = eo + i * 9
                _, _, flg = struct.unpack_from("<IIB", dec, e)
                cur = f.tell(); pad = (-cur) % 0x200
                f.write(b"\0" * pad); cur += pad
                ls = cur // 0x200
                h = bytearray(32); nm_b = fn.encode()[:23]; h[:len(nm_b)] = nm_b
                comp = zlib.compress(body, 6) if flg == 0x20 else body
                struct.pack_into("<II", h, 0x18, len(comp), ls)
                slot = bytes(h) + comp
                slot += b"\0" * ((-len(slot)) % 4)
                enc = rdblib.crypt_bytes(slot, rdblib.RDI_KEY ^ rdblib.generate_key(fn))
                f.write(enc); f.write(b"\0" * ((-len(enc)) % 0x200))
                struct.pack_into("<IIB", dec, e, B + ls, (len(body) + 3) & ~3, flg)
        open(rdi_p + ".tmp", "wb").write(rdblib.crypt_bytes(bytes(dec), rdblib.RDI_KEY))
        os.replace(rdi_p + ".tmp", rdi_p)

        # 回讀驗證
        dec2 = rdblib.crypt_bytes(open(rdi_p, "rb").read(), rdblib.RDI_KEY)
        with open(rdb_p, "rb") as f:
            for fn, body in sorted(generated.items()):
                g, dsz, flg = struct.unpack_from("<IIB", dec2, eo + idx_of[fn] * 9)
                f.seek((g - B) * 0x200)
                k = rdblib.RDI_KEY ^ rdblib.generate_key(fn)
                csz = struct.unpack_from("<I", rdblib.crypt_bytes(f.read(32), k), 0x18)[0]
                f.seek((g - B) * 0x200)
                tot = 32 + csz; tot += (-tot) % 4
                s = rdblib.crypt_bytes(f.read(tot), k)[32:32 + csz]
                got = zlib.decompress(s) if flg == 0x20 else s
                assert got == body, fn
        print(f"INSTALL & VERIFY OK: {len(generated)} C*.CHK ATARI files updated!")


if __name__ == "__main__":
    main()
