#!/usr/bin/env python3
"""
unify_turf_dirt.py — 快速批次更新全部 15 座 MLB 球場（D*.CHK / N*.CHK）：
  1. 紅土統一：將本壘打者區（00_bbox.geo）與內野弧／投手丘／警戒區全部統一指向同張紅土貼圖，
     顏色對齊本壘打者區那一圈的淺暖棕紅土 [186, 138, 104]（不再偏深暗紅）。
  2. 草皮調淡：將全部球場草皮貼圖調淡為自然清爽的 MLB 草皮綠 [104, 168, 78]。
"""
import math
import os
import shutil
import struct
import sys
import time
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "libs"))

import chklib
import chkmodel
import cpbl_assets
import rdblib

MOD_DIR = "/Volumes/威中Mac/本地switch/games/2026-2027/mods/S2Arm_Stadium_Mod/romfs/cdvdroot"
MOD_RDI = os.path.join(MOD_DIR, "RES00.RDI")
MOD_RDB = os.path.join(MOD_DIR, "RES10.RDB")

GRASS_KEYS = (
    "soil_out", "00_turf_natural", "00_turf_artificial", "00_turf_pawanx",
    "00_ground_artificial_turf", "02_turf.geo", "00_turf.geo", "00_nturf.geo",
    "03_aturf.geo", "01_turfgreen.geo", "00_shiba.geo",
)
DIRT_KEYS = (
    "00_bbox.geo", "00_batterbox", "bbox.geo",
    "00_soil.geo", "01_soil.geo", "00_soil_in.geo", "00_dirt.geo", "01_dirt.geo",
    "00_dirt_warning.geo", "00_ground_dirt.geo", "01_turfred.geo", "02_ground.geo",
    "08_mound_pawa", "09_mound", "12_mound",
)

STEMS = [
    "KOBE", "TOKYOD", "MATSUY", "YOKOH", "HIRO", "SAPPORO",
    "SEN", "NAGOYA", "OSAKA", "FUKU", "SEIBU", "CHIBA",
    "KOSHI", "JINGU", "OKINAWA",
]


GRASS_PRESETS = {
    "G1": ("柔和淺草綠", (128, 168, 106)),
    "G2": ("自然淺草綠", (122, 162, 100)),
    "G3": ("柔和芬威綠", (116, 156, 96)),
}
DIRT_PRESETS = {
    "D1": ("淺暖沙土", (196, 152, 118)),
    "D2": ("自然暖棕紅土", (186, 138, 104)),
    "D4": ("芬威暖橘棕紅土", (190, 130, 88)),
}


def make_grass(base_rgb, s=512, seed=42):
    gimg = np.zeros((s, s, 4), np.uint8)
    rng = np.random.default_rng(seed)
    base = np.array(base_rgb, np.int16)
    noise = rng.integers(-5, 6, size=(s, s, 3))
    grain = rng.integers(-4, 5, size=(s, s, 1))
    gimg[:, :, :3] = np.clip(base + noise + grain, 0, 255).astype(np.uint8)
    gimg[:, :, 3] = 255
    return gimg


def make_dirt(base_rgb, s=512, seed=99):
    dimg = np.zeros((s, s, 4), np.uint8)
    rng = np.random.default_rng(seed)
    base = np.array(base_rgb, np.int16)
    grain = rng.integers(-6, 7, size=(s, s, 1))
    chroma = rng.integers(-3, 4, size=(s, s, 3))
    rake = (np.sin(np.linspace(0, 24 * math.pi, s)) * 2.0).astype(np.int16)[:, None, None]
    dimg[:, :, :3] = np.clip(base + grain + chroma + rake, 0, 255).astype(np.uint8)
    dimg[:, :, 3] = 255
    return dimg


def main():
    import random
    t0 = time.time()
    # 預先準備 512x512 BC7 標準 10 層 mipmap 偏移（與 inject_v2.py TEX_TPL[512] 100% 一致）
    # 並改用「每個 CHK 真實 NX SUR chunk + orig_body」編碼全 10 層 mipmap，徹底杜絕遠景/斜角全黑！
    rng = random.Random(2026)
    stem_palette = {}
    grass_img_cache = {k: make_grass(rgb, 512, 42) for k, (_, rgb) in GRASS_PRESETS.items()}
    dirt_img_cache = {k: make_dirt(rgb, 512, 99) for k, (_, rgb) in DIRT_PRESETS.items()}
    enc_cache = {}

    def get_encoded(kind, key, t, orig_body):
        ck = (kind, key, t["blob"], t["bh"])
        c = t["chunk"]
        mips = struct.unpack_from("<I", orig_body, c + 0x90)[0]
        offs = struct.unpack_from(f"<{min(mips,16)}I", orig_body, c + 0x98) if 1 <= mips <= 16 else (0,)
        ck = (kind, key, t["blob"], t["bh"], mips, offs)
        if ck not in enc_cache:
            img = grass_img_cache[key] if kind == "g" else dirt_img_cache[key]
            enc = cpbl_assets.encode_bc7_swizzle(img, t, orig_body=orig_body)
            assert len(enc) == t["blob"]
            enc_cache[ck] = enc
        return enc_cache[ck]

    shutil.copy2(MOD_RDI, MOD_RDI + f".bak_before_turfdirt_{int(time.time())}")
    rdi_dec = bytearray(rdblib.crypt_bytes(open(MOD_RDI, "rb").read(), rdblib.RDI_KEY))
    flag3 = struct.unpack_from("<I", rdi_dec, 12)[0]
    fcnt = struct.unpack_from("<I", rdi_dec, 16)[0]
    t2cnt = struct.unpack_from("<I", rdi_dec, 36)[0]
    off = 48 + (16 if flag3 == 2 else 8)
    name_offs = struct.unpack_from(f"<{fcnt}I", rdi_dec, off)
    entries_off = off + fcnt * 4
    names_base = entries_off + fcnt * 9 + t2cnt * 8
    n2i = {rdi_dec[names_base + no : rdi_dec.index(b"\x00", names_base + no)].decode("ascii", "ignore"): i for i, no in enumerate(name_offs)}

    # Gather ALL D*.CHK and N*.CHK currently inside RES10.RDB that are valid SINF stadium models
    targets = []
    for nm, idx in sorted(n2i.items()):
        if (nm.startswith("D") or nm.startswith("N")) and nm.endswith(".CHK") and len(nm) <= 13:
            gsec, dec_sz, flg = struct.unpack_from("<IIB", rdi_dec, entries_off + idx * 9)
            if gsec >= rdblib.RES10_SECTOR_BASE and flg in (0x00, 0x20) and dec_sz > 2_000_000:
                targets.append((nm, idx, gsec, dec_sz))

    patched = []
    for nm, idx, gsec, dec_sz in targets:
        with open(MOD_RDB, "rb") as f:
            f.seek((gsec - rdblib.RES10_SECTOR_BASE) * 0x200)
            enc = f.read(dec_sz + 0x1000)
        raw = rdblib.crypt_bytes(enc, rdblib.RDI_KEY ^ rdblib.generate_key(nm))
        orig_hdr = raw[:0x20]
        comp_sz = struct.unpack_from("<I", raw, 0x18)[0]
        try:
            body = zlib.decompress(raw[0x20 : 0x20 + comp_sz])
            M = chkmodel.parse(body)
        except Exception:
            continue

        buf = bytearray(body)
        P = M["P"]
        sizes = P["sizes"]
        slot_offs = []
        cur_o = P["start_off"]
        for s_len in sizes:
            slot_offs.append(cur_o)
            cur_o += s_len
        t_by_idx = {t["idx"]: t for t in M["tex"]}

        grass_tidxs = set()
        dirt_mats = []
        for m in M["mats"]:
            me = m.get("mesh")
            if not me:
                continue
            nl = me["name"].lower()
            if "p01_ground" not in nl:
                continue
            tidx = struct.unpack_from("<H", buf, m["off"] + 12)[0]
            is_kasen_all = ("kasenjiki" in nl and nl.endswith("00_soil.geo"))
            if is_kasen_all or any(k in nl for k in GRASS_KEYS):
                grass_tidxs.add(tidx)
            elif ("kasenjiki" not in nl) and any(k in nl for k in DIRT_KEYS):
                dirt_mats.append((m["off"], tidx, me["name"]))

        if not grass_tidxs and not dirt_mats:
            continue

        # Find primary 512x512 BC7 dirt tidx
        primary_dirt = None
        for _, tidx, mname in dirt_mats:
            t = t_by_idx.get(tidx)
            if t and t["w"] == 512 and t["h"] == 512 and t["fmt"] == 75:
                if "00_soil" in mname.lower() or "08_mound" in mname.lower():
                    primary_dirt = tidx
                    break
        if primary_dirt is None:
            for _, tidx, _ in dirt_mats:
                t = t_by_idx.get(tidx)
                if t and t["w"] == 512 and t["h"] == 512 and t["fmt"] == 75:
                    primary_dirt = tidx
                    break

        stem = nm[1:-4]
        if stem not in stem_palette:
            stem_palette[stem] = (rng.choice(list(GRASS_PRESETS.keys())), rng.choice(list(DIRT_PRESETS.keys())))
        gk, dk = stem_palette[stem]
        orig_bytes_snap = bytes(buf)

        g_upd = d_upd = rebound = 0
        for gt in grass_tidxs:
            t = t_by_idx.get(gt)
            if t and t["w"] == 512 and t["h"] == 512 and t["fmt"] == 75 and sizes[t["slot"]] == 351744:
                t_full = dict(t, blob=sizes[t["slot"]], bh=struct.unpack_from("<I", orig_bytes_snap, t["chunk"] + 0xDC)[0])
                so = slot_offs[t["slot"]]
                buf[so : so + 351744] = get_encoded("g", gk, t_full, orig_bytes_snap)
                g_upd += 1

        if primary_dirt is not None:
            td = t_by_idx[primary_dirt]
            if sizes[td["slot"]] == 351744:
                t_full = dict(td, blob=sizes[td["slot"]], bh=struct.unpack_from("<I", orig_bytes_snap, td["chunk"] + 0xDC)[0])
                so = slot_offs[td["slot"]]
                buf[so : so + 351744] = get_encoded("d", dk, t_full, orig_bytes_snap)
                d_upd += 1
            for moff, tidx, mname in dirt_mats:
                if tidx != primary_dirt:
                    struct.pack_into("<H", buf, moff + 12, primary_dirt)
                    rebound += 1

        if g_upd or d_upd or rebound:
            patched.append((nm, idx, orig_hdr, bytes(buf)))
            print(f"  OK {nm:14s} [{gk}+{dk}]: grass={g_upd}, dirt={d_upd}, rebound_bbox/dirt={rebound}", flush=True)

    # Write all patched CHKs back to RES10.RDB + RES00.RDI
    with open(MOD_RDB, "r+b") as rdb_f:
        rdb_f.seek(0, os.SEEK_END)
        for nm, idx, orig_hdr, new_body in patched:
            hdr_b = bytearray(orig_hdr)
            cur = rdb_f.tell()
            pad = (0x200 - (cur % 0x200)) % 0x200
            if pad:
                rdb_f.write(b"\x00" * pad)
                cur += pad
            local_sector = cur // 0x200
            global_sector = rdblib.RES10_SECTOR_BASE + local_sector
            comp = zlib.compress(new_body, 6)
            struct.pack_into("<I", hdr_b, 0x18, len(comp))
            struct.pack_into("<I", hdr_b, 0x1C, local_sector)
            slot = bytes(hdr_b) + comp
            if len(slot) % 4:
                slot += b"\x00" * (4 - len(slot) % 4)
            dec_size = (len(new_body) + 3) & ~3
            enc_slot = rdblib.crypt_bytes(slot, rdblib.RDI_KEY ^ rdblib.generate_key(nm))
            rdb_f.write(enc_slot)
            rem_pad = (0x200 - (len(enc_slot) % 0x200)) % 0x200
            if rem_pad:
                rdb_f.write(b"\x00" * rem_pad)
            struct.pack_into("<IIB", rdi_dec, entries_off + idx * 9, global_sector, dec_size, 0x20)

    tmp_rdi = MOD_RDI + ".tmp"
    with open(tmp_rdi, "wb") as f:
        f.write(rdblib.crypt_bytes(bytes(rdi_dec), rdblib.RDI_KEY))
    os.replace(tmp_rdi, MOD_RDI)

    print(f"\nDONE! Unified dirt & lightened grass across {len(patched)} stadium CHKs in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
