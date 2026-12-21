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
WORK = "/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/pawapuro2026/work"
LIBS = "/Volumes/威中Mac/Switch模擬器相關/重做實況野球/libs"
for p in (HERE, WORK, LIBS):
    if p not in sys.path:
        sys.path.insert(0, p)

import build_cpbl_mod, rdblib, stadiums

MOD_CDVD = "/Volumes/威中Mac/本地switch/games/2026-2027/mods/S2Arm_Stadium_Mod/romfs/cdvdroot"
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


def optimize_one(raw: bytes, centers, dists, heights, label: str):
    """將 ATARI 內外野界內牆面頂點平滑對齊 MLB 真實外野牆距離與牆高，並完整重算均勻空間網格分箱（Re-binning）。"""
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

    if mode == "apply" and generated:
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
