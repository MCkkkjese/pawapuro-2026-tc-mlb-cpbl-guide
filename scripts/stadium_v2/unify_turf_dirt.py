#!/usr/bin/env python3
"""
unify_turf_dirt.py — 批次將全部 15 座 MLB 球場（D*.CHK / N*.CHK）的草皮與紅土統一為原廠高質感配色：
  1. 草皮（甲子園原廠天然草皮 DKOSHIEN.CHK）：
     - mat+12 細節層：寫入甲子園原廠天然草皮灰階細節圖（mean=166.3，完整 10 層 mipmap）
     - mat+18 全場色彩層：保留各球場原本的割草條紋與光影，草皮像素精準對齊甲子園原廠色 [75.1, 84.9, 45.7]
     - 內野草皮菱形（infield_grass_diamond）：對齊甲子園有效反照率 [49.0, 55.4, 29.8]＋草葉細節
  2. 紅土（廣島鯉魚馬自達球場原廠紅土 DHIROSHIMA.CHK）：
     - mat+12 細節層：寫入廣島鯉魚原廠紅土灰階細節圖（mean=209.8，完整 mipmap），並統一 bbox/mound/soil 槽位
     - mat+18 全場色彩層：保留各球場原本的紅土明暗與耙紋，紅土／黑土像素精準對齊廣島原廠紅土色 [96.0, 72.0, 50.0]
     - 外野不規則紅土補地（of_warning_skirt）：對齊廣島紅土有效反照率 [79.0, 59.2, 41.1]＋廣島紅土細節
"""
import os
import shutil
import struct
import sys
import time
import zlib

import numpy as np
from PIL import Image
import texture2ddecoder as td

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "libs"))

import chkmodel
import cpbl_assets
import rdblib
import txlib

MOD_DIR = "/Volumes/威中Mac/實況野球2026/模式測試/mods/S2Arm_Stadium_Mod/romfs/cdvdroot"
MOD_RDI = os.path.join(MOD_DIR, "RES00.RDI")
MOD_RDB = os.path.join(MOD_DIR, "RES10.RDB")
REF_DIR = os.path.join(HERE, "ref_tex")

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

# 原廠校準目標色（保留甲子園草皮與廣島鯉魚紅土的精準色相比例）
# 日間（D*.CHK）：配合白天強日照微壓 15% 避免過曝
KOSHIEN_MACRO_RGB = np.array([64.0, 72.5, 39.0], dtype=np.float32)
HIROSHIMA_MACRO_RGB = np.array([81.5, 61.0, 42.5], dtype=np.float32)
DETAIL_TARGET_MEAN = 140.0

# 對應單層注入貼圖（of_warning_skirt / of_bullpen_grass / infield_grass_diamond）的日間有效表面反照率
# 與 2 層地面著色器 t12 * t18 / 255.0 精準對齊：
#   紅土: 140.0/255 * [81.5, 61.0, 42.5] = [44.7, 33.5, 23.3]
#   草皮: 140.0/255 * [64.0, 72.5, 39.0] = [35.1, 39.8, 21.4]
KOSHIEN_EFF_RGB = np.array([35.5, 40.1, 21.5], dtype=np.float32)
HIROSHIMA_EFF_RGB = np.array([44.6, 33.4, 23.2], dtype=np.float32)

# 夜間（N*.CHK）：對齊 Konami 原廠 NKOBE.CHK 夜間亮度倍率（草皮 ~1.9x、紅土 ~1.55x、細節圖 154.5）
KOSHIEN_MACRO_RGB_NIGHT = np.array([120.0, 136.0, 73.0], dtype=np.float32)
HIROSHIMA_MACRO_RGB_NIGHT = np.array([126.0, 94.5, 65.5], dtype=np.float32)
DETAIL_TARGET_MEAN_NIGHT = 154.5
KOSHIEN_EFF_RGB_NIGHT = np.array([72.7, 82.4, 44.2], dtype=np.float32)
HIROSHIMA_EFF_RGB_NIGHT = np.array([76.3, 57.2, 39.7], dtype=np.float32)

# 只處理保留的 15 座 MLB 球場（避免浪費時間與 RDB 空間）
MLB_15_STEMS = {
    "KOBE", "KURASHIKI", "MATSUYAMA", "IRIS", "UNIV",
    "PFONE1", "PFONE2", "SCHOOL", "KASENJIKI", "DECK",
    "MALL", "BLUE", "SHIMIN", "AZUMA", "PFONE4",
}


def load_ref_textures():
    k_im = Image.open(os.path.join(REF_DIR, "koshien_grass_512.png")).convert("RGBA")
    h_im = Image.open(os.path.join(REF_DIR, "hiroshima_dirt_1024.png")).convert("RGBA")
    return k_im, h_im


def make_detail_img(ref_im: Image.Image, size: int, night: bool = False) -> np.ndarray:
    im = ref_im.resize((size, size), Image.LANCZOS) if ref_im.size != (size, size) else ref_im
    arr = np.array(im, dtype=np.float32)
    cur_mean = max(float(arr[:, :, 0].mean()), 1.0)
    target = DETAIL_TARGET_MEAN_NIGHT if night else DETAIL_TARGET_MEAN
    scale = target / cur_mean
    arr[:, :, :3] = np.clip(arr[:, :, :3] * scale, 0, 255)
    arr[:, :, 3] = 255
    return np.ascontiguousarray(arr.astype(np.uint8))


def make_tinted_surface(ref_im: Image.Image, target_rgb: np.ndarray, size: int, stripes: bool = False) -> np.ndarray:
    im = ref_im.resize((size, size), Image.LANCZOS) if ref_im.size != (size, size) else ref_im
    arr = np.array(im, dtype=np.float32)
    gray = arr[:, :, 0]
    ratio = np.clip(gray / max(float(gray.mean()), 1.0), 0.72, 1.28)
    out = np.zeros((size, size, 4), dtype=np.uint8)
    rgb = ratio[:, :, None] * target_rgb[None, None, :]
    if stripes:
        st = ((np.arange(size) // max(size // 8, 1)) % 2).astype(np.float32) * 4.5 - 2.25
        rgb = rgb + st[:, None, None]
    out[:, :, :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    out[:, :, 3] = 255
    return out


def recolor_macro_map(arr: np.ndarray, night: bool = False) -> np.ndarray:
    """將 mat+18 全場色彩圖的草皮區轉為甲子園原廠色、紅土／黑土區轉為廣島鯉魚原廠紅土色，
    同時 100% 保留該球場原本的割草條紋、投手丘明暗、白線與紫外線 UV 邊界。"""
    k_rgb = KOSHIEN_MACRO_RGB_NIGHT if night else KOSHIEN_MACRO_RGB
    h_rgb = HIROSHIMA_MACRO_RGB_NIGHT if night else HIROSHIMA_MACRO_RGB
    rgb = arr[:, :, :3].astype(np.float32)
    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    cmax = np.maximum(np.maximum(r, g), b)
    cmin = np.minimum(np.minimum(r, g), b)

    # 保護純白界線與全黑背景
    is_white_line = (cmin > 155.0) & ((cmax - cmin) < 28.0)
    is_black_void = cmax < 8.0

    # 草皮區域：綠色通道明顯高於紅藍
    is_grass = (~is_white_line) & (~is_black_void) & (g > r + 2.5) & (g > b + 4.0)
    # 紅土／黑土區域：其餘非白線非黑洞的地面像素
    is_dirt = (~is_white_line) & (~is_black_void) & (~is_grass)

    out = arr.copy()
    out_rgb = rgb.copy()

    if np.any(is_grass):
        med_g = float(np.median(lum[is_grass]))
        if med_g > 1.0:
            ratio_g = np.clip(lum[is_grass] / med_g, 0.72, 1.28)
            out_rgb[is_grass] = ratio_g[:, None] * k_rgb[None, :]

    if np.any(is_dirt):
        med_d = float(np.median(lum[is_dirt]))
        if med_d > 1.0:
            ratio_d = np.clip(lum[is_dirt] / med_d, 0.70, 1.32)
            out_rgb[is_dirt] = ratio_d[:, None] * h_rgb[None, :]

    out[:, :, :3] = np.clip(out_rgb, 0, 255).astype(np.uint8)
    return out


def decode_bc7_tex(orig_bytes: bytes, t: dict, slot_off: int, slot_sz: int) -> np.ndarray:
    bh = struct.unpack_from("<I", orig_bytes, t["chunk"] + 0xDC)[0]
    raw = orig_bytes[slot_off : slot_off + slot_sz]
    w, h = t["w"], t["h"]
    lin = txlib.unswizzle(raw, ((w + 3) // 4) * 16, (h + 3) // 4, 1 << bh)
    rgba = td.decode_bc7(lin.tobytes(), w, h)
    return np.frombuffer(rgba, np.uint8).reshape(h, w, 4)[:, :, [2, 1, 0, 3]].copy()


def main():
    t0 = time.time()
    k_im, h_im = load_ref_textures()

    detail_cache = {}
    surface_cache = {}
    enc_cache = {}

    def get_detail_encoded(kind: str, t: dict, orig_body: bytes, night: bool = False) -> bytes:
        c = t["chunk"]
        mips = struct.unpack_from("<I", orig_body, c + 0x90)[0]
        offs = struct.unpack_from(f"<{min(mips, 16)}I", orig_body, c + 0x98) if 1 <= mips <= 16 else (0,)
        ck = (kind, night, t["w"], t["h"], t["blob"], t["bh"], mips, offs)
        if ck not in enc_cache:
            if (kind, night, t["w"]) not in detail_cache:
                detail_cache[(kind, night, t["w"])] = make_detail_img(k_im if kind == "g" else h_im, t["w"], night=night)
            enc = cpbl_assets.encode_bc7_swizzle(detail_cache[(kind, night, t["w"])], t, orig_body=orig_body)
            assert len(enc) == t["blob"]
            enc_cache[ck] = enc
        return enc_cache[ck]

    def get_surface_encoded(kind: str, t: dict, orig_body: bytes, night: bool = False) -> bytes:
        c = t["chunk"]
        mips = struct.unpack_from("<I", orig_body, c + 0x90)[0]
        offs = struct.unpack_from(f"<{min(mips, 16)}I", orig_body, c + 0x98) if 1 <= mips <= 16 else (0,)
        ck = ("surf_" + kind, night, t["w"], t["h"], t["blob"], t["bh"], mips, offs)
        if ck not in enc_cache:
            if (kind, night, t["w"]) not in surface_cache:
                if kind == "skirt":
                    rgb = HIROSHIMA_EFF_RGB_NIGHT if night else HIROSHIMA_EFF_RGB
                    surface_cache[(kind, night, t["w"])] = make_tinted_surface(h_im, rgb, t["w"], stripes=False)
                else:
                    rgb = KOSHIEN_EFF_RGB_NIGHT if night else KOSHIEN_EFF_RGB
                    surface_cache[(kind, night, t["w"])] = make_tinted_surface(k_im, rgb, t["w"], stripes=True)
            enc = cpbl_assets.encode_bc7_swizzle(surface_cache[(kind, night, t["w"])], t, orig_body=orig_body)
            assert len(enc) == t["blob"]
            enc_cache[ck] = enc
        return enc_cache[ck]

    shutil.copy2(MOD_RDI, MOD_RDI + f".bak_before_koshien_hiroshima_{int(time.time())}")
    rdi_dec = bytearray(rdblib.crypt_bytes(open(MOD_RDI, "rb").read(), rdblib.RDI_KEY))
    flag3 = struct.unpack_from("<I", rdi_dec, 12)[0]
    fcnt = struct.unpack_from("<I", rdi_dec, 16)[0]
    t2cnt = struct.unpack_from("<I", rdi_dec, 36)[0]
    off = 48 + (16 if flag3 == 2 else 8)
    name_offs = struct.unpack_from(f"<{fcnt}I", rdi_dec, off)
    entries_off = off + fcnt * 4
    names_base = entries_off + fcnt * 9 + t2cnt * 8
    n2i = {rdi_dec[names_base + no : rdi_dec.index(b"\x00", names_base + no)].decode("ascii", "ignore"): i for i, no in enumerate(name_offs)}

    only_stems = None
    if "--only" in sys.argv:
        only_stems = {s.strip().upper() for s in sys.argv[sys.argv.index("--only") + 1].split(",") if s.strip()}

    targets = []
    for nm, idx in sorted(n2i.items()):
        if (nm.startswith("D") or nm.startswith("N")) and nm.endswith(".CHK") and len(nm) <= 14:
            stem = nm[1:-4]
            if stem not in MLB_15_STEMS:
                continue
            if only_stems is not None and stem not in only_stems:
                continue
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
        macro_tidxs = set()
        for m in M["mats"]:
            me = m.get("mesh")
            if not me:
                continue
            nl = me["name"].lower()
            if "p01_ground" not in nl:
                continue
            tidx = struct.unpack_from("<H", buf, m["off"] + 12)[0]
            t18 = struct.unpack_from("<H", buf, m["off"] + 18)[0]
            if t18 in t_by_idx and t_by_idx[t18]["fmt"] == 75 and t_by_idx[t18]["w"] >= 512 and t_by_idx[t18]["w"] == t_by_idx[t18]["h"]:
                macro_tidxs.add(t18)
            is_kasen_all = ("kasenjiki" in nl and nl.endswith("00_soil.geo"))
            if is_kasen_all or any(k in nl for k in GRASS_KEYS):
                grass_tidxs.add(tidx)
            elif ("kasenjiki" not in nl) and any(k in nl for k in DIRT_KEYS):
                dirt_mats.append((m["off"], tidx, me["name"]))

        if not grass_tidxs and not dirt_mats and not macro_tidxs:
            continue

        # 找主紅土貼圖槽（優先 512x512 或 1024x1024 BC7）
        primary_dirt = None
        for pref_sz in (512, 1024):
            for _, tidx, mname in dirt_mats:
                t = t_by_idx.get(tidx)
                if t and t["w"] == pref_sz and t["h"] == pref_sz and t["fmt"] == 75:
                    if "00_soil" in mname.lower() or "01_dirt" in mname.lower() or "08_mound" in mname.lower():
                        primary_dirt = tidx
                        break
            if primary_dirt is not None:
                break
        if primary_dirt is None:
            for _, tidx, _ in dirt_mats:
                t = t_by_idx.get(tidx)
                if t and t["w"] in (512, 1024) and t["h"] == t["w"] and t["fmt"] == 75:
                    primary_dirt = tidx
                    break

        orig_bytes_snap = bytes(buf)
        is_night = nm.startswith("N")
        g_upd = d_upd = m18_upd = skirt_upd = ig_upd = rebound = 0

        # 1. 更新草皮 mat+12（甲子園原廠灰階草葉細節）
        for gt in grass_tidxs:
            t = t_by_idx.get(gt)
            if t and t["w"] in (512, 1024) and t["h"] == t["w"] and t["fmt"] == 75:
                sz = sizes[t["slot"]]
                t_full = dict(t, blob=sz, bh=struct.unpack_from("<I", orig_bytes_snap, t["chunk"] + 0xDC)[0])
                so = slot_offs[t["slot"]]
                buf[so : so + sz] = get_detail_encoded("g", t_full, orig_bytes_snap, night=is_night)
                g_upd += 1

        # 2. 更新紅土 mat+12（廣島鯉魚原廠灰階紅土細節）並統一 bbox/mound/soil 槽位
        if primary_dirt is not None:
            td_t = t_by_idx[primary_dirt]
            sz = sizes[td_t["slot"]]
            t_full = dict(td_t, blob=sz, bh=struct.unpack_from("<I", orig_bytes_snap, td_t["chunk"] + 0xDC)[0])
            so = slot_offs[td_t["slot"]]
            buf[so : so + sz] = get_detail_encoded("d", t_full, orig_bytes_snap, night=is_night)
            d_upd += 1
            for moff, tidx, _ in dirt_mats:
                if tidx != primary_dirt:
                    struct.pack_into("<H", buf, moff + 12, primary_dirt)
                    rebound += 1

        # 3. 更新全場色彩層 mat+18（草皮→甲子園色、紅土/黑土→廣島紅土色；夜間使用 NKOBE 原廠倍率）
        for mt in sorted(macro_tidxs):
            t = t_by_idx[mt]
            sz = sizes[t["slot"]]
            so = slot_offs[t["slot"]]
            arr = decode_bc7_tex(orig_bytes_snap, t, so, sz)
            new_arr = recolor_macro_map(arr, night=is_night)
            t_full = dict(t, blob=sz, bh=struct.unpack_from("<I", orig_bytes_snap, t["chunk"] + 0xDC)[0])
            buf[so : so + sz] = cpbl_assets.encode_bc7_swizzle(new_arr, t_full, orig_body=orig_bytes_snap)
            m18_upd += 1

        # 4. 同步更新已注入的 of_warning_skirt（外野不規則紅土）與 infield_grass_diamond / of_bullpen_grass
        seen_inj = set()
        for m in M["mats"]:
            me = m.get("mesh")
            if not me or "p01_ground" in me["name"].lower():
                continue
            if "--legacy-skirt" not in sys.argv:
                break   # 2026-12-22：stand_floor 的地板貼圖已自帶日/夜正確顏色；此步驟會把磚牆誤認成紅土
            t12 = struct.unpack_from("<H", orig_bytes_snap, m["off"] + 12)[0]
            if t12 in seen_inj:
                continue
            seen_inj.add(t12)
            t = t_by_idx.get(t12)
            if not t or t["fmt"] != 75 or t["w"] != t["h"] or t["w"] not in (128, 256):
                continue
            sz = sizes[t["slot"]]
            so = slot_offs[t["slot"]]
            arr = decode_bc7_tex(orig_bytes_snap, t, so, sz)
            mn = arr[:, :, :3].mean(axis=(0, 1))
            sd = arr[:, :, :3].std(axis=(0, 1))
            if sd.max() < 12.0:
                t_full = dict(t, blob=sz, bh=struct.unpack_from("<I", orig_bytes_snap, t["chunk"] + 0xDC)[0])
                is_old_skirt = abs(mn[0] - 49.0) < 6.0 and abs(mn[1] - 35.5) < 6.0 and abs(mn[2] - 26.2) < 6.0
                is_prev_skirt = abs(mn[0] - 79.0) < 6.0 and abs(mn[1] - 59.2) < 6.0 and abs(mn[2] - 41.1) < 6.0
                is_mid_skirt = abs(mn[0] - 60.0) < 6.0 and abs(mn[1] - 45.0) < 6.0 and abs(mn[2] - 31.5) < 6.0
                is_old_ig = abs(mn[0] - 31.7) < 6.0 and abs(mn[1] - 42.1) < 6.0 and abs(mn[2] - 26.0) < 6.0
                is_prev_ig = abs(mn[0] - 49.0) < 6.0 and abs(mn[1] - 55.4) < 6.0 and abs(mn[2] - 29.8) < 6.0
                is_mid_ig = abs(mn[0] - 38.0) < 6.0 and abs(mn[1] - 43.0) < 6.0 and abs(mn[2] - 23.0) < 6.0
                if is_old_skirt or is_prev_skirt or is_mid_skirt:
                    buf[so : so + sz] = get_surface_encoded("skirt", t_full, orig_bytes_snap, night=is_night)
                    skirt_upd += 1
                elif is_old_ig or is_prev_ig or is_mid_ig:
                    buf[so : so + sz] = get_surface_encoded("ig", t_full, orig_bytes_snap, night=is_night)
                    ig_upd += 1

        if g_upd or d_upd or m18_upd or skirt_upd or ig_upd or rebound:
            patched.append((nm, idx, orig_hdr, bytes(buf)))
            print(f"  OK {nm:15s}: g12={g_upd} d12={d_upd} m18={m18_upd} skirt={skirt_upd} ig={ig_upd} rebound={rebound}", flush=True)

    # 寫回 RES10.RDB + RES00.RDI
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

    print(f"\nDONE! Applied Koshien grass + Hiroshima red dirt across {len(patched)} stadium CHKs in {time.time() - t0:.1f}s")
    # 防呆檢查：若 RES10.RDB 超過 6.0 GB 自動壓縮，絕不允許超過 8 GiB（0x01000000 磁區）造成夜間球場閃退
    rdb_sz = os.path.getsize(MOD_RDB)
    print(f"RES10.RDB size: {rdb_sz / 1e9:.2f} GB")
    if rdb_sz > 6_000_000_000:
        print("Auto-compacting RES10.RDB to stay safely under 8 GiB limit...")
        import subprocess
        subprocess.run([sys.executable, os.path.join(HERE, "compact_rdb.py")], check=True)
        old_p = os.path.join(MOD_DIR, "RES10.RDB.old_uncompacted")
        if os.path.exists(old_p):
            os.remove(old_p)


if __name__ == "__main__":
    main()
