#!/usr/bin/env python3
"""
build_mlb_uniforms.py — 批量繪製 MLB 30 隊真實 3D 球衣、球帽與官方隊徽貼圖（PU_D_XXXXX.CHK）
- 使用官方 MLB 隊徽 PNG（work/team_logos/mlb_*.png）印製胸前與球帽正面的透明底標誌
- 依各隊真實主場配色＋條紋（洋基、小熊、大都會、費城人、教士、白襪、洛磯、雙城皆有條紋）
- 完整 Tegra X1 全層級 Mipmap BC7 編碼（遠近鏡頭絕不黑圖）
- 直接寫入 CPBL_6Teams_Mod 的 RES00.RDI / RES10.RDB（保留中職6隊、MLB30隊球員、22座真實球場不動）
- 同步將所有隊名（中職6＋MLB30）與 21 座球場名寫入 CPBL_6Teams_Mod/exefs/main 供模擬器即時生效
"""
import json
import os
import struct
import sys
import time
import zlib

import numpy as np
from PIL import Image, ImageDraw

WORK_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, WORK_DIR)

import build_cpbl_mod
import cpbl_assets
import imgtext as T
import mlb_rosters
import rdblib
import txlib

LOGO_DIR = os.path.join(WORK_DIR, "team_logos")
MOD_OUT = build_cpbl_mod.MOD_OUT
ARTIFACT_DIR = "/Users/wayne/.gemini/antigravity/brain/a3050436-a99f-4d6f-b29d-0d23d9a116e2"

# 30 MLB Teams authentic uniform palettes:
# (logo_file, primary, secondary, accent, shirt, pants, cap, brim, pinstripe)
MLB_UNI_SPECS = {
    "洛杉磯道奇":   ("mlb_lad.png", (0, 90, 156),   (239, 62, 66),  (255, 255, 255), (248, 249, 252), (248, 249, 252), (0, 90, 156),   (0, 90, 156),   False),
    "紐約洋基":     ("mlb_nyy.png", (12, 35, 64),   (196, 206, 211),(12, 35, 64),    (248, 249, 252), (248, 249, 252), (12, 35, 64),   (12, 35, 64),   True),
    "波士頓紅襪":   ("mlb_bos.png", (189, 48, 57),  (12, 35, 64),   (255, 255, 255), (248, 248, 246), (248, 248, 246), (12, 35, 64),   (12, 35, 64),   False),
    "休士頓太空人": ("mlb_hou.png", (235, 110, 31), (0, 45, 98),    (244, 159, 28),  (248, 249, 252), (248, 249, 252), (0, 45, 98),    (235, 110, 31), False),
    "聖地牙哥教士": ("mlb_sd.png",  (47, 36, 29),   (255, 196, 37), (255, 196, 37),  (246, 243, 236), (246, 243, 236), (47, 36, 29),   (47, 36, 29),   True),
    "紐約大都會":   ("mlb_nym.png", (0, 45, 114),   (255, 89, 16),  (255, 89, 16),   (248, 249, 252), (248, 249, 252), (0, 45, 114),   (0, 45, 114),   True),
    "費城費城人":   ("mlb_phi.png", (232, 24, 40),  (0, 45, 114),   (232, 24, 40),   (248, 246, 244), (248, 246, 244), (232, 24, 40),  (232, 24, 40),  True),
    "亞特蘭大勇士": ("mlb_atl.png", (19, 39, 79),   (206, 17, 65),  (234, 170, 0),   (248, 249, 252), (248, 249, 252), (19, 39, 79),   (206, 17, 65),  False),
    "巴爾的摩金鶯": ("mlb_bal.png", (223, 70, 1),   (20, 20, 22),   (223, 70, 1),    (248, 248, 248), (248, 248, 248), (20, 20, 22),   (223, 70, 1),   False),
    "芝加哥小熊":   ("mlb_chc.png", (14, 51, 134),  (204, 52, 51),  (204, 52, 51),   (248, 249, 252), (248, 249, 252), (14, 51, 134),  (14, 51, 134),  True),
    "德州遊騎兵":   ("mlb_tex.png", (0, 50, 120),   (192, 17, 31),  (255, 255, 255), (248, 249, 252), (248, 249, 252), (0, 50, 120),   (0, 50, 120),   False),
    "西雅圖水手":   ("mlb_sea.png", (12, 44, 86),   (0, 92, 92),    (196, 206, 211), (248, 249, 252), (248, 249, 252), (12, 44, 86),   (0, 92, 92),    False),
    "多倫多藍鳥":   ("mlb_tor.png", (19, 74, 142),  (29, 45, 92),   (232, 41, 28),   (248, 250, 252), (248, 250, 252), (19, 74, 142),  (19, 74, 142),  False),
    "克里夫蘭守護者":("mlb_cle.png",(12, 35, 64),   (227, 25, 55),  (255, 255, 255), (248, 249, 252), (248, 249, 252), (12, 35, 64),   (227, 25, 55),  False),
    "密爾瓦基釀酒人":("mlb_mil.png",(18, 40, 75),   (255, 197, 47), (255, 197, 47),  (246, 244, 238), (246, 244, 238), (18, 40, 75),   (18, 40, 75),   False),
    "亞利桑那響尾蛇":("mlb_ari.png",(167, 25, 48),  (48, 206, 216), (20, 20, 22),    (248, 248, 248), (248, 248, 248), (167, 25, 48),  (20, 20, 22),   False),
    "明尼蘇達雙城": ("mlb_min.png", (0, 43, 92),    (211, 17, 69),  (185, 151, 91),  (248, 249, 252), (248, 249, 252), (0, 43, 92),    (0, 43, 92),    True),
    "堪薩斯市皇家": ("mlb_kc.png",  (0, 70, 135),   (189, 155, 96), (255, 255, 255), (248, 250, 252), (248, 250, 252), (0, 70, 135),   (0, 70, 135),   False),
    "底特律老虎":   ("mlb_det.png", (12, 35, 64),   (250, 70, 22),  (255, 255, 255), (248, 249, 252), (248, 249, 252), (12, 35, 64),   (12, 35, 64),   False),
    "舊金山巨人":   ("mlb_sf.png",  (253, 90, 30),  (28, 26, 24),   (239, 209, 159), (244, 239, 228), (244, 239, 228), (28, 26, 24),   (28, 26, 24),   False),
    "坦帕灣光芒":   ("mlb_tb.png",  (9, 44, 92),    (143, 188, 230),(245, 209, 48),  (248, 250, 252), (248, 250, 252), (9, 44, 92),    (9, 44, 92),    False),
    "辛辛那提紅人": ("mlb_cin.png", (198, 1, 31),   (20, 20, 22),   (255, 255, 255), (248, 248, 248), (248, 248, 248), (198, 1, 31),   (198, 1, 31),   False),
    "聖路易紅雀":   ("mlb_stl.png", (196, 30, 58),  (12, 35, 64),   (254, 219, 0),   (248, 248, 248), (248, 248, 248), (196, 30, 58),  (196, 30, 58),  False),
    "匹茲堡海盜":   ("mlb_pit.png", (39, 37, 31),   (253, 184, 39), (253, 184, 39),  (248, 248, 246), (248, 248, 246), (39, 37, 31),   (39, 37, 31),   False),
    "洛杉磯天使":   ("mlb_laa.png", (186, 0, 33),   (0, 50, 99),    (196, 206, 211), (248, 248, 248), (248, 248, 248), (186, 0, 33),   (186, 0, 33),   False),
    "邁阿密馬林魚": ("mlb_mia.png", (0, 163, 224),  (239, 51, 64),  (20, 20, 22),    (248, 250, 252), (248, 250, 252), (20, 20, 22),   (0, 163, 224),  False),
    "華盛頓國民":   ("mlb_wsh.png", (171, 0, 3),    (20, 34, 90),   (255, 255, 255), (248, 249, 252), (248, 249, 252), (171, 0, 3),    (20, 34, 90),   False),
    "奧克蘭運動家": ("mlb_oak.png", (0, 56, 49),    (239, 178, 30), (239, 178, 30),  (248, 249, 248), (248, 249, 248), (0, 56, 49),    (239, 178, 30), False),
    "科羅拉多洛磯": ("mlb_col.png", (51, 0, 111),   (20, 20, 22),   (196, 206, 211), (248, 248, 250), (248, 248, 250), (20, 20, 22),   (51, 0, 111),   True),
    "芝加哥白襪":   ("mlb_chw.png", (39, 37, 31),   (196, 206, 211),(39, 37, 31),    (248, 248, 248), (248, 248, 248), (39, 37, 31),   (39, 37, 31),   True),
}


def paint_mlb_uni(primary, secondary, accent, shirt, pants, pinstripe, w, h):
    im = Image.new("RGBA", (w, h), shirt + (255,))
    d = ImageDraw.Draw(im)
    if pinstripe:
        sc = tuple(int(0.74 * a + 0.26 * b) for a, b in zip(shirt, primary))
        step = max(8, w // 44)
        for x in range(0, w, step):
            d.line([(x, 0), (x, int(h * 0.44))], fill=sc + (255,), width=max(1, w // 320))
            d.line([(x, int(h * 0.56)), (x, int(h * 0.75))], fill=sc + (255,), width=max(1, w // 320))
    # Sleeve / collar / belt trim band (y: 44%..56%)
    d.rectangle((0, int(h * 0.44), w, int(h * 0.56)), fill=primary + (255,))
    d.rectangle((0, int(h * 0.44), w, int(h * 0.46)), fill=accent + (255,))
    # Pants region (y: 56%..75%)
    if not pinstripe:
        d.rectangle((0, int(h * 0.56), w, int(h * 0.75)), fill=pants + (255,))
    # Undershirt sleeves + socks region (y: 75%..100%)
    d.rectangle((0, int(h * 0.75), w, h), fill=primary + (255,))
    d.rectangle((int(w * 0.50), int(h * 0.75), int(w * 0.63), h), fill=secondary + (255,))
    return np.array(im)


def paint_mlb_cap(cap, brim, orig_arr):
    h, w = orig_arr.shape[:2]
    im = Image.new("RGBA", (w, h), cap + (255,))
    d = ImageDraw.Draw(im)
    d.rectangle((0, int(h * 0.47), w, int(h * 0.70)), fill=brim + (255,))
    d.ellipse((int(w * 0.55), int(h * 0.52), int(w * 0.94), int(h * 0.72)), fill=(22, 108, 38, 255))
    out = np.array(im)
    dark = (T.lum(orig_arr[..., :3]) < 55) & (orig_arr[..., 3] > 200)
    out[dark] = orig_arr[dark]
    return out


def paint_mlb_logo(logo_im: Image.Image, w: int, h: int) -> np.ndarray:
    """Place official MLB transparent PNG logo into BOTH chest (top-left) and cap (bottom-mid) UV boxes."""
    ss = 4
    W, H = w * ss, h * ss
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # Crop tight bounding box of logo
    bbox = logo_im.getbbox()
    lg = logo_im.crop(bbox) if bbox else logo_im

    def paste_fit(dst, src, x0, y0, bw, bh):
        sc = min(bw / max(src.width, 1), bh / max(src.height, 1))
        nw, nh = max(1, int(src.width * sc)), max(1, int(src.height * sc))
        r = src.resize((nw, nh), Image.LANCZOS)
        dst.alpha_composite(r, (x0 + (bw - nw) // 2, y0 + (bh - nh) // 2))

    # Upper-left: chest emblem
    paste_fit(im, lg, int(W * 0.06), int(H * 0.04), int(W * 0.68), int(H * 0.42))
    # Lower-mid: cap emblem
    paste_fit(im, lg, int(W * 0.28), int(H * 0.52), int(W * 0.44), int(H * 0.42))
    return np.array(im.resize((w, h), Image.LANCZOS))


def write_patched_exefs_main():
    """Also write patched exefs/main directly into CPBL_6Teams_Mod/exefs/main so S2Arm shows all team names & NPB home stadiums immediately!"""
    ro = json.load(open(os.path.join(WORK_DIR, "rodata_jp_all.json"), encoding="utf-8"))
    va_delta = ro["strings"][0]["va"] - ro["strings"][0]["fo"]
    data_fo, data_va, _ = ro["info"]["data"]
    data_delta = data_va - data_fo
    with open(build_cpbl_mod.REPACK_MAIN, "rb") as f:
        mb = bytearray(f.read())

    pchtxt = os.path.join(MOD_OUT, "exefs", "cpbl_teams.pchtxt")
    applied = 0
    with open(pchtxt, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("@") or line.startswith("#") or line.startswith("//"):
                continue
            parts = line.split()
            if len(parts) != 2:
                continue
            va = int(parts[0], 16)
            patch_bytes = bytes.fromhex(parts[1])
            fo = (va - data_delta) if va >= data_va else (va - va_delta)
            mb[fo : fo + len(patch_bytes)] = patch_bytes
            applied += 1

    out_main = os.path.join(MOD_OUT, "exefs", "main")
    with open(out_main, "wb") as f:
        f.write(mb)
    print(f"Wrote patched exefs/main ({applied} team + stadium name patches) -> {out_main}")


def main():
    t0 = time.time()
    clean_rdi = build_cpbl_mod.RepackRdiIndex()
    mod_rdi_path = os.path.join(MOD_OUT, "romfs/cdvdroot/RES00.RDI")
    mod_rdb_path = os.path.join(MOD_OUT, "romfs/cdvdroot/RES10.RDB")

    with open(mod_rdi_path, "rb") as f:
        rdi_dec = bytearray(rdblib.crypt_bytes(f.read(), rdblib.RDI_KEY))
    flag3 = struct.unpack_from("<I", rdi_dec, 12)[0]
    fcnt = struct.unpack_from("<I", rdi_dec, 16)[0]
    t2cnt = struct.unpack_from("<I", rdi_dec, 36)[0]
    off = 48 + (16 if flag3 == 2 else 8)
    name_offs = struct.unpack_from(f"<{fcnt}I", rdi_dec, off)
    entries_off = off + fcnt * 4
    names_base = entries_off + fcnt * 9 + t2cnt * 8
    n2i = {rdi_dec[names_base+no:rdi_dec.index(b"\x00", names_base+no)].decode("ascii"): i for i, no in enumerate(name_offs)}

    import pro_uniforms
    patched_unis = {}
    for tm in mlb_rosters.MLB_TEAMS:
        zh = tm["zh"]
        tid = tm["tid"]
        fn = f"PU_D_{tid:05d}.CHK"
        _, ubody = clean_rdi.read_chk(fn)
        patched_body, changed = pro_uniforms.patch_single_uniform_chk(ubody, zh)
        patched_unis[fn] = patched_body
        print(f"  OK {zh:10s} -> {fn} ({changed} PRO 3D uniform/cap/logo/catcher textures)", flush=True)

    # Write all 30 PU_D_*.CHK into Mod RES10.RDB + RES00.RDI
    with open(mod_rdb_path, "r+b") as rdb_f:
        rdb_f.seek(0, os.SEEK_END)
        for chk_name, new_body in patched_unis.items():
            idx = n2i[chk_name]
            orig_hdr, _ = clean_rdi.read_chk(chk_name)
            hdr = bytearray(orig_hdr)
            cur = rdb_f.tell()
            pad = (0x200 - (cur % 0x200)) % 0x200
            if pad: rdb_f.write(b"\x00" * pad); cur += pad
            local_sector = cur // 0x200
            global_sector = rdblib.RES10_SECTOR_BASE + local_sector
            comp = zlib.compress(new_body, 6)
            struct.pack_into("<I", hdr, 0x18, len(comp))
            struct.pack_into("<I", hdr, 0x1C, local_sector)
            slot = bytes(hdr) + comp
            if len(slot) % 4: slot += b"\x00" * (4 - len(slot) % 4)
            dec_size = (len(new_body) + 3) & ~3
            enc_slot = rdblib.crypt_bytes(slot, rdblib.RDI_KEY ^ rdblib.generate_key(chk_name))
            rdb_f.write(enc_slot)
            rem_pad = (0x200 - (len(enc_slot) % 0x200)) % 0x200
            if rem_pad: rdb_f.write(b"\x00" * rem_pad)
            struct.pack_into("<IIB", rdi_dec, entries_off + idx * 9, global_sector, dec_size, 0x20)

    with open(mod_rdi_path, "wb") as f:
        f.write(rdblib.crypt_bytes(bytes(rdi_dec), rdblib.RDI_KEY))

    # Also write patched exefs/main into Mod folder so team/stadium names take effect immediately in S2Arm!
    write_patched_exefs_main()
    print(f"\nALL 30 MLB 3D UNIFORMS + exefs/main TEAM NAMES DONE in {time.time() - t0:.1f}s!")


if __name__ == "__main__":
    main()
