#!/usr/bin/env python3
"""
Build the CPBL 6-Team Super-Star Mod for Pawapuro 2026-2027 (01007E8023F36000 v1.1.0).
- Reads from the already-localized Traditional Chinese repack_romfs/cdvdroot (RES00.RDI + RES10.RDB)
  so all UI/font translations remain intact.
- Patches any missing CPBL player kanji into COMMON_FONT.CHK & G2D_FONT.CHK via rare donor slots.
- Replaces Pacific League 6 teams (SEN_MAIN.CHK slots 240..479, 240 players) with CPBL 6 teams,
  preserving slot/team IDs (0x134..0x137) and setting high-tier stats, pitches, jersey numbers, and handedness.
- Writes LayeredFS Mod to:
    /Users/wayne/Library/Application Support/Ryujinx/mods/contents/01007e8023f36000/CPBL_6Teams_Mod/
"""
import collections
import json
import os
import struct
import sys
import zlib
from array import array

from PIL import ImageFont

BASE_DIR = "/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/pawapuro2026"
WORK_DIR = os.path.join(BASE_DIR, "work")
REPACK_ROMFS = os.path.join(BASE_DIR, "repack_romfs", "cdvdroot")
REPACK_MAIN = os.path.join(BASE_DIR, "repack_exefs", "main")
MOD_OUT = "/Volumes/威中Mac/本地switch/games/2026-2027/mods/CPBL_6Teams_Mod"

sys.path.insert(0, WORK_DIR)
import cpbl_rosters
import font_patch
import rdblib


class RepackRdiIndex:
    """Reads/writes CHK files using repack_romfs/cdvdroot as base (falling back to romfs.std for RES00)."""

    def __init__(self):
        self.romfs_std = rdblib.ROMFS_STD
        self.repack_rdi = os.path.join(REPACK_ROMFS, "RES00.RDI")
        self.repack_rdb1 = os.path.join(REPACK_ROMFS, "RES10.RDB")
        with open(self.repack_rdi, "rb") as f:
            self.raw_enc = f.read()
        self.dec = bytearray(rdblib.crypt_bytes(self.raw_enc, rdblib.RDI_KEY))
        assert self.dec[:4] == b"RDI2"
        self.flag3 = struct.unpack_from("<I", self.dec, 12)[0]
        self.fcnt = struct.unpack_from("<I", self.dec, 16)[0]
        self.t2cnt = struct.unpack_from("<I", self.dec, 36)[0]
        off = 48 + (16 if self.flag3 == 2 else 8)
        self.name_offs = struct.unpack_from(f"<{self.fcnt}I", self.dec, off)
        off += self.fcnt * 4
        self.entries_off = off
        self.entries = []
        for i in range(self.fcnt):
            val, dsz, flg = struct.unpack_from("<IIB", self.dec, off + i * 9)
            self.entries.append([val, dsz, flg])
        off += self.fcnt * 9 + self.t2cnt * 8
        self.names_base = off
        self.names = []
        self.name_to_idx = {}
        for i, no in enumerate(self.name_offs):
            s = self.names_base + no
            e = self.dec.index(b"\x00", s)
            nm = self.dec[s:e].decode("ascii")
            self.names.append(nm)
            self.name_to_idx[nm] = i

    def read_chk(self, name: str) -> tuple[bytes, bytes]:
        idx = self.name_to_idx[name]
        val, dsz, flg = self.entries[idx]
        assert flg in (0x00, 0x20), f"{name}: unsupported flag {hex(flg)}"
        if val >= rdblib.RES10_SECTOR_BASE:
            rdb_path = self.repack_rdb1
            rdb_off = (val - rdblib.RES10_SECTOR_BASE) * 0x200
        else:
            rdb_path = self.romfs_std
            rdb_off = rdblib.RDB0_OFF + val * 0x200
        with open(rdb_path, "rb") as f:
            f.seek(rdb_off)
            raw = f.read(dsz)
        d = rdblib.crypt_bytes(raw, rdblib.RDI_KEY ^ rdblib.generate_key(name))
        hdr = d[:32]
        body = zlib.decompress(d[32:]) if (flg & 0x20) else d[32:]
        return hdr, body

    def write_mod_rdb1_and_rdi(self, patched_files: dict[str, bytes], out_dir: str):
        os.makedirs(out_dir, exist_ok=True)
        rdb1_out = os.path.join(out_dir, "RES10.RDB")
        rdi_out = os.path.join(out_dir, "RES00.RDI")

        # Copy base repack RES10.RDB
        with open(self.repack_rdb1, "rb") as fin, open(rdb1_out, "wb") as fout:
            while True:
                chunk = fin.read(4 * 1024 * 1024)
                if not chunk:
                    break
                fout.write(chunk)

        new_dec = bytearray(self.dec)
        with open(rdb1_out, "r+b") as frdb:
            frdb.seek(0, os.SEEK_END)
            for name, new_body in patched_files.items():
                idx = self.name_to_idx[name]
                old_val, old_dsz, flg = self.entries[idx]
                # If an entry was flg=0x60 (shared ID container, e.g. PU_D_03034.CHK), promote cleanly to standard flg=0x20 in RES10.RDB!
                out_flg = 0x20 if (flg & 0x40) else flg
                assert out_flg in (0x00, 0x20)
                cur = frdb.tell()
                pad = (0x200 - (cur % 0x200)) % 0x200
                if pad:
                    frdb.write(b"\x00" * pad)
                    cur += pad
                local_sector = cur // 0x200
                global_sector = rdblib.RES10_SECTOR_BASE + local_sector

                if flg & 0x40:
                    orig_hdr, _ = self.read_chk("PU_D_03012.CHK")
                else:
                    orig_hdr, _ = self.read_chk(name)
                hdr = bytearray(orig_hdr)
                if out_flg == 0x20:
                    comp = zlib.compress(new_body, 9)
                    struct.pack_into("<I", hdr, 0x18, len(comp))
                    struct.pack_into("<I", hdr, 0x1C, local_sector)
                    slot = bytes(hdr) + comp
                    if len(slot) % 4:
                        slot += b"\x00" * (4 - len(slot) % 4)
                    dec_size = (len(new_body) + 3) & ~3
                else:
                    struct.pack_into("<I", hdr, 0x18, len(new_body))
                    struct.pack_into("<I", hdr, 0x1C, local_sector)
                    slot = bytes(hdr) + new_body
                    if len(slot) % 4:
                        slot += b"\x00" * (4 - len(slot) % 4)
                    dec_size = (len(slot) + 3) & ~3

                enc_slot = rdblib.crypt_bytes(slot, rdblib.RDI_KEY ^ rdblib.generate_key(name))
                frdb.write(enc_slot)
                rem_pad = (0x200 - (len(enc_slot) % 0x200)) % 0x200
                if rem_pad:
                    frdb.write(b"\x00" * rem_pad)

                ent_off = self.entries_off + idx * 9
                struct.pack_into("<IIB", new_dec, ent_off, global_sector, dec_size, out_flg)
                print(f"  Patched {name:16s} -> sector={hex(local_sector)} dec_size={dec_size:,d} flg=0x{out_flg:02x}")

        enc_rdi = rdblib.crypt_bytes(bytes(new_dec), rdblib.RDI_KEY)
        with open(rdi_out, "wb") as f:
            f.write(enc_rdi)
        print(f"Wrote Mod RomFS: {rdi_out} & {rdb1_out}")


def patch_missing_cpbl_fonts(rdi: RepackRdiIndex) -> tuple[dict[str, str], bytes, bytes]:
    _, cf_body = rdi.read_chk("COMMON_FONT.CHK")
    _, gf_body = rdi.read_chk("G2D_FONT.CHK")

    pos0 = cf_body.find(b"UNCDFONT")
    gcnt = struct.unpack_from("<I", cf_body, pos0 + 16)[0]
    native_cps = {struct.unpack_from("<I", cf_body, pos0 + 32 + k * 12)[0] for k in range(gcnt)}

    needed = set()
    for t in cpbl_rosters.TEAMS:
        needed.update(t["team_name"])
        needed.update(t["short_name"])
        for reg, first, last, *_ in t["players"]:
            needed.update(reg + first + last)
    import mlb_rosters
    for tm in mlb_rosters.MLB_TEAMS:
        needed.update(tm["zh"] + tm["short"])
        for pl in tm["pitchers"] + tm["fielders"]:
            needed.update(pl[0])

    missing = sorted(c for c in needed if 0x4E00 <= ord(c) <= 0x9FFF and ord(c) not in native_cps)
    print(f"Missing CPBL kanji from COMMON_FONT.CHK: {len(missing)} ({''.join(missing)})")
    if not missing:
        return {}, cf_body, gf_body

    # Also protect any existing TC chars already in use by translations
    used_tc = set(font_patch.CORE_TC_CHARS) | needed
    if os.path.exists(font_patch.TRANS_JSON):
        tr = json.load(open(font_patch.TRANS_JSON, encoding="utf-8"))
        for v in tr.values():
            used_tc.update(v)

    big5_l1 = font_patch.get_big5_l1_set()
    donors = [
        chr(cp) for cp in sorted(native_cps)
        if 0x4E00 <= cp <= 0x9FFF
        and chr(cp) not in big5_l1
        and chr(cp) not in used_tc
        and chr(cp) not in font_patch.PROTECTED_JP_NAME_KANJI
    ]
    assert len(donors) >= len(missing), f"Not enough donor slots: {len(donors)} < {len(missing)}"
    remap = {tc: donors[i] for i, tc in enumerate(missing)}

    fonts_by_size = {
        56: ImageFont.truetype(font_patch.FONT_TTC, 46),
        50: ImageFont.truetype(font_patch.FONT_TTC, 41),
        44: ImageFont.truetype(font_patch.FONT_TTC, 36),
    }

    def apply_font(body: bytes, label: str) -> bytes:
        buf = bytearray(body)
        pos = 0
        while True:
            pos = buf.find(b"UNCDFONT", pos)
            if pos == -1:
                break
            cnt, w, h = struct.unpack_from("<III", buf, pos + 16)
            slot_sz = (w * h) // 2
            font = fonts_by_size[w]
            cp_to_off = {}
            for k in range(cnt):
                cp, o, m = struct.unpack_from("<III", buf, pos + 32 + k * 12)
                cp_to_off[cp] = (o, m, pos + 32 + k * 12)
            for tc, donor in remap.items():
                if ord(donor) not in cp_to_off:
                    continue
                o, m, rec_pos = cp_to_off[ord(donor)]
                bmp = font_patch.render_4bpp_glyph(tc, w, h, font)
                buf[pos + o : pos + o + slot_sz] = bmp
                struct.pack_into("<I", buf, rec_pos + 8, w << 8)
            print(f"  Font patched {label} ({w}x{h}): {len(remap)} chars")
            pos += 8
        return bytes(buf)

    return remap, apply_font(cf_body, "COMMON_FONT.CHK"), apply_font(gf_body, "G2D_FONT.CHK")


def set_batter_stats(rec: bytearray, traj: int, con: int, pwr: int, spd: int, arm: int, fld: int, cat: int):
    """Encode 2-bit trajectory (0..3 -> 1..4) + 6x 7-bit stats starting at +0x12E (relative to 0x20 record start)."""
    old = int.from_bytes(rec[0x12E:0x136], "little")
    mask44 = (1 << 44) - 1
    new_low = (traj & 0x3)
    for i, val in enumerate([con, pwr, spd, arm, fld, cat]):
        new_low |= (max(1, min(100, val)) & 0x7F) << (2 + i * 7)
    combined = (old & ~mask44) | new_low
    rec[0x12E:0x136] = combined.to_bytes(8, "little")


def set_pitcher_stats(rec: bytearray, vel_kmh: int, ctrl: int, stam: int):
    """Encode velocity (bits 7..14, stored as (kmh - 80) * 2 -> e.g. 170km=180, 175km=190 MAX!),
    control (bits 15..21), stamina (bits 22..28) in +0x137..+0x13A."""
    raw_vel = max(80, min(190, int(round((vel_kmh - 80) * 2))))
    old = int.from_bytes(rec[0x137:0x13B], "little")
    keep = old & ((0x7F) | (0x7 << 29))
    v = (
        keep
        | ((raw_vel & 0xFF) << 7)
        | ((max(1, min(100, ctrl)) & 0x7F) << 15)
        | ((max(1, min(100, stam)) & 0x7F) << 22)
    )
    rec[0x137:0x13B] = v.to_bytes(4, "little")


def set_handedness(rec: bytearray, tb: str, skin: int | None = None):
    """+0x11E: low nibble = throw/bat (bit0=L throw, bit2=L bat, bit3=Switch bat);
    high nibble (bits 4..7) = skin tone (0=Asian, 1=White, 2..3=Tan/Latin, 4..5=Black)."""
    high = (skin << 4) if skin is not None else (rec[0x11E] & 0xF0)
    low = 0
    if tb[0] == "L":
        low |= 0x01
    if len(tb) > 1:
        if tb[1] == "L":
            low |= 0x04
        elif tb[1] == "S":
            low |= 0x08
    rec[0x11E] = (high & 0xF0) | (low & 0x0F)


def encode_name(s: str, remap: dict[str, str]) -> bytes:
    mapped = "".join(remap.get(c, c) for c in s)
    enc = mapped.encode("utf-8")
    assert len(enc) < 84, f"Name too long ({len(enc)}B): {s}"
    return enc + b"\x00" * (84 - len(enc))


def build_pchtxt(out_dir: str):
    """Create S2Arm / Ryujinx .pchtxt renaming 6 Success/High-School teams in repack_exefs/main
    (leaving ALL 12 NPB teams and ALL 20 WBC teams 100% untouched!)."""
    with open(REPACK_MAIN, "rb") as f:
        main_b = f.read()

    ro = json.load(open(os.path.join(WORK_DIR, "rodata_jp_all.json"), encoding="utf-8"))
    bid = ro["info"]["bid"]
    first = ro["strings"][0]
    va_delta = first["va"] - first["fo"]
    dyn_hi_fo = ro["info"]["dyn_hi_fo"]

    # Exact VAs from 0x51bf79a struct table (team select reading) + 0x5aca562 (all team display names!) + 0x51bf79a+4 (NPB home stadiums!)
    import build_mlb_module
    display_str_patches, stadium_raw_patches = build_mlb_module.get_all_team_display_and_stadium_patches()
    exact_va_patches = [
        (0x3595518, 12, "樂天桃猿"),  # 3034 パワフル高校 (實況高中)
        (0x3551FF1, 12, "富邦悍將"),  # 3001 あかつき大附属高校 (曉大附屬)
        (0x2FC0C3A, 12, "統一獅"),    # 3003 帝王実業高校 (帝王實業)
        (0x319D5D2, 12, "中信兄弟"),  # 3026 ときめき青春高校 (心跳青春)
        (0x350D405, 15, "味全龍"),    # 3004 アンドロメダ学園 (仙女座學園)
        (0x3115600, 12, "台鋼雄鷹"),  # 3012 ドラフ島連合 (選秀聯合)
    ] + build_mlb_module.get_mlb_main_name_patches() + display_str_patches

    # Also patch the full display team names in rodata (both TC-translated & original JP forms)
    replacements = [
        ("實況高校", "樂天桃猿"),
        ("實況高中", "樂天桃猿"),
        ("パワフル高校", "樂天桃猿"),
        ("曉大附屬高校", "富邦悍將"),
        ("曉大附屬高中", "富邦悍將"),
        ("あかつき大附属高校", "富邦悍將"),
        ("帝王實業高校", "統一獅"),
        ("帝王實業高中", "統一獅"),
        ("帝王実業高校", "統一獅"),
        ("心動青春高校", "中信兄弟"),
        ("心跳青春高校", "中信兄弟"),
        ("心跳青春高中", "中信兄弟"),
        ("ときめき青春高校", "中信兄弟"),
        ("仙女座學園", "味全龍"),
        ("アンドロメダ学園", "味全龍"),
        ("選秀島聯合", "台鋼雄鷹"),
        ("選秀聯合", "台鋼雄鷹"),
        ("ドラフ島連合", "台鋼雄鷹"),
    ]

    lines = [
        f"@nsobid-{bid}",
        "",
        "@flag print_values",
        "@flag offset_shift 0x100",
        "",
        "@enabled",
    ]
    seen_va = set()
    patched_cnt = 0

    for va, max_b, new_s in exact_va_patches:
        if va in seen_va:
            continue
        new_b = new_s.encode("utf-8")
        assert len(new_b) <= max_b
        padded = new_b + b"\x00" * (max_b - len(new_b))
        lines.append(f"{va:08X} {padded.hex().upper()}")
        seen_va.add(va)
        patched_cnt += 1

    # 寫入 17 支中職＋MLB 隊伍預設日職真實主場 ID (0x51bf79a+4 .data)
    for va, raw_b in stadium_raw_patches:
        lines.append(f"{va:08X} {raw_b.hex().upper()}")
        seen_va.add(va)
        patched_cnt += 1

    for old_s, new_s in replacements:
        old_b = old_s.encode("utf-8")
        new_b = new_s.encode("utf-8")
        if len(new_b) > len(old_b):
            continue
        start = dyn_hi_fo
        while True:
            pos = main_b.find(old_b, start)
            if pos == -1:
                break
            start = pos + 1
            if main_b[pos - 1] != 0 or main_b[pos + len(old_b)] != 0:
                continue
            va = pos + va_delta
            if va in seen_va:
                continue
            padded = new_b + b"\x00" * (len(old_b) - len(new_b))
            lines.append(f"{va:08X} {padded.hex().upper()}")
            seen_va.add(va)
            patched_cnt += 1
    lines.append("@stop")

    exefs_dir = os.path.join(out_dir, "exefs")
    os.makedirs(exefs_dir, exist_ok=True)
    pchtxt_path = os.path.join(exefs_dir, "cpbl_teams.pchtxt")
    with open(pchtxt_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"Wrote {pchtxt_path} ({patched_cnt} High-School/Success team name strings -> CPBL 6 teams)")


# ---------------------------------------------------------------------------
# Realistic CPBL -> NPB calibrated rating profiles & archetypes
# ---------------------------------------------------------------------------
FOREIGN_NAMES = {
    "威能帝", "艾菩樂", "威克", "道威聖",
    "魔力藍", "瑪帝斯", "悍里歐",
    "布雷克", "喬登", "銳力獅", "獅帝芬",
    "德保拉", "勝騎士", "羅戈", "菲力士",
    "鋼龍", "魔神龍", "梅賽鍶", "伍鐸", "蔣銲",
    "後勁", "艾速特", "坎南", "威鳳山", "魔鷹",
}
BLACK_CPBL_NAMES = {"德保拉", "魔鷹", "道威聖", "威克", "威鳳山", "菲力士", "梅賽鍶"}
TIER_A_STARS = {
    "威能帝", "艾菩樂", "陳柏豪", "陳冠宇", "林立", "陳晨威", "威克", "道威聖", "林泓育",
    "魔力藍", "鈴木駿輔", "曾峻岳", "張奕", "張育成", "戴培峰", "林岱安",
    "布雷克", "喬登", "高塩將樹", "鍾允華", "陳傑憲", "邱智呈", "陳鏞基", "林子豪",
    "羅戈", "勝騎士", "德保拉", "鄭浩均", "吳俊偉", "江坤宇", "許基宏", "陳俊秀", "岳政華", "岳東華",
    "鋼龍", "魔神龍", "梅賽鍶", "蔣銲", "林凱威", "吉力吉撈・鞏冠", "朱育賢", "陳子豪", "劉基鴻", "郭天信", "李凱威",
    "黃子鵬", "後勁", "艾速特", "坎南", "林詩翔", "魔鷹", "吳念庭", "王柏融", "曾子祐", "王博玄",
}
TIER_B_REGULARS = {
    "曾仁和", "陳克羿", "王志煊", "莊昕諺", "梁家榮", "林子偉", "廖健富", "林承飛", "成晉", "張閔勛",
    "江少慶", "陳仕朋", "黃保羅", "魔力藍", "力亞士", "王尉永", "范國宸", "申皓瑋", "王正棠", "李宗賢", "孔念恩",
    "飛力獅", "胡智爲", "陳韻文", "裴瑞茲", "高塩將樹", "蘇智傑", "林靖凱", "潘傑楷", "林佳緯", "陳重羽", "林益全",
    "克迪", "艾士特", "鄭浩均", "呂彥青", "李振昌", "蔡齊哲", "詹子賢", "王威晨", "宋晟睿", "高宇杰", "曾頌恩", "陳子豪",
    "伍鐸", "艾璞樂", "銳歐", "王維中", "陳冠偉", "蔣少宏", "張政禹", "拿莫・伊漾", "張祐銘", "林孝程",
    "哈瑪星", "艾速特", "陳柏清", "江承諺", "黃群", "張肇元", "杜家明", "郭阜林", "藍寅倫", "葉保弟",
}
POWER_SLUGGERS = {"魔鷹", "吉力吉撈・鞏冠", "林安可", "張育成", "許基宏", "朱育賢", "廖健富", "林泓育", "陳子豪", "曾頌恩", "蘇智傑", "范國宸", "劉基鴻", "陳俊秀", "林益全", "郭阜林", "拿莫・伊漾"}
SPEEDSTERS = {"陳晨威", "郭天信", "林孝程", "岳政華", "宋晟睿", "陳傑憲", "邱智呈", "林佳緯", "王博玄", "申皓瑋", "成晉", "李宗賢", "張政禹", "曾子祐"}
GOLD_GLOVES = {"江坤宇", "岳東華", "李凱威", "林靖凱", "戴培峰", "蔣少宏", "高宇杰", "陳傑憲", "郭天信", "王威晨", "林承飛", "曾子祐"}
SUBMARINE_CONTROL = {"黃子鵬", "陳仕朋", "伍鐸", "江承諺", "高塩將樹"}


# Real-life pitch arsenals for CPBL pitchers: dict of name -> list of (offset, pitch_id, level)
# Offsets: 0x154=Slider/Cutter(5=Sl,6=Cut,7=HSl), 0x156=Curve(8=Cb,11=DropCb,12=SlowCb,13=Slurve),
#          0x158=Fork/Change(14=Fork,17=SFF,18=Chg,19=CirChg), 0x15A=Sinker/Shoot(23=Sinker,31=Palm)
CPBL_PITCH_ARSENALS = {
    "威能帝": [(0x154, 5, 4), (0x156, 8, 3), (0x158, 17, 4)],
    "艾菩樂": [(0x154, 5, 4), (0x156, 8, 3), (0x158, 18, 4)],
    "黃子鵬": [(0x154, 5, 4), (0x158, 18, 4), (0x15A, 23, 5)],
    "陳柏豪": [(0x154, 5, 4), (0x158, 14, 4)],
    "曾仁和": [(0x154, 6, 3), (0x156, 8, 4), (0x158, 18, 3)],
    "魔力藍": [(0x154, 5, 4), (0x156, 11, 3), (0x158, 14, 3)],
    "鈴木駿輔": [(0x154, 5, 4), (0x156, 8, 3), (0x158, 14, 4)],
    "瑪帝斯": [(0x154, 5, 3), (0x156, 8, 3), (0x158, 18, 4)],
    "悍里歐": [(0x154, 6, 3), (0x156, 8, 3), (0x158, 19, 4)],
    "江少慶": [(0x154, 5, 4), (0x156, 8, 3), (0x15A, 23, 4)],
    "陳仕朋": [(0x154, 5, 4), (0x156, 8, 3), (0x158, 18, 3)],
    "布雷克": [(0x154, 5, 3), (0x156, 11, 4), (0x158, 14, 5)],
    "喬登":   [(0x154, 5, 4), (0x156, 8, 3), (0x158, 18, 4)],
    "銳力獅": [(0x154, 6, 3), (0x156, 8, 3), (0x158, 18, 3)],
    "獅帝芬": [(0x154, 5, 4), (0x156, 8, 3), (0x158, 17, 3)],
    "高塩將樹": [(0x154, 5, 4), (0x158, 14, 4)],
    "鍾允華": [(0x154, 5, 4), (0x158, 14, 5)],
    "陳韻文": [(0x156, 8, 3), (0x158, 14, 5)],
    "林詔恩": [(0x154, 5, 3), (0x156, 8, 3), (0x158, 18, 3)],
    "德保拉": [(0x154, 5, 5), (0x156, 8, 4), (0x158, 18, 4)],
    "勝騎士": [(0x154, 5, 5), (0x156, 8, 3), (0x158, 18, 4)],
    "羅戈":   [(0x154, 5, 4), (0x156, 11, 5), (0x158, 14, 4)],
    "菲力士": [(0x154, 6, 4), (0x156, 8, 3), (0x158, 18, 3)],
    "吳俊偉": [(0x154, 5, 4), (0x158, 18, 4)],
    "呂彥青": [(0x154, 5, 4), (0x156, 8, 3), (0x158, 18, 3)],
    "李振昌": [(0x154, 7, 5), (0x15A, 23, 3)],
    "鋼龍":   [(0x154, 5, 4), (0x156, 8, 4), (0x158, 17, 4)],
    "魔力龍": [(0x154, 5, 4), (0x156, 8, 3), (0x158, 18, 4)],
    "梅賽鍶": [(0x154, 5, 4), (0x156, 8, 3), (0x158, 18, 3)],
    "伍鐸":   [(0x154, 6, 4), (0x156, 8, 3), (0x15A, 23, 4)],
    "王維中": [(0x154, 6, 4), (0x156, 8, 3), (0x158, 18, 3)],
    "陳冠偉": [(0x154, 5, 3), (0x158, 14, 5)],
    "艾速特": [(0x154, 7, 4), (0x156, 8, 3), (0x158, 18, 3)],
    "坎南":   [(0x154, 6, 4), (0x156, 8, 3), (0x15A, 23, 4)],
    "威鳳山": [(0x154, 5, 4), (0x156, 8, 3), (0x158, 17, 4)],
    "江承諺": [(0x154, 5, 3), (0x156, 8, 4), (0x158, 18, 3)],
    "陳柏清": [(0x154, 5, 4), (0x156, 8, 3), (0x158, 18, 3)],
}


def set_pitch_arsenal(rec: bytearray, arsenal: list[tuple[int, int, int]]):
    """Clear all breaking ball slots (+0x154..+0x163) to 0x1B/0x00 and write exact real-life pitches."""
    for o in (0x154, 0x156, 0x158, 0x15A, 0x15C, 0x160, 0x162):
        rec[o] = 0x1B if o != 0x160 else 0x00
        rec[o + 1] = 0x00
    for o, pid, lv in arsenal:
        rec[o] = pid & 0xFF
        # Note: +0x160 (second straight / two-seam) MUST have lv=0!
        rec[o + 1] = 0 if o == 0x160 else max(1, min(7, lv))


def buff_wbc_chinese_taipei(wbc_raw: bytes, scs_raw: bytes, remap: dict[str, str]) -> bytes:
    """Buff all 30 real WBC Chinese Taipei players (team_id=2082, slots 38..67) in SEN_WBC.CHK
    so both the built-in WBC Chinese Taipei team and players drafted into custom Arrange teams are strong!"""
    wbc = bytearray(wbc_raw)
    REC_HDR = 0x20
    REC_SZ = 524

    # SUPER-BUFFED WBC Chinese Taipei (all 30 real players -> S / A tier dream national team!)
    # (traj 0..3 -> 1..4, con, pwr, spd, arm, fld, cat)
    BATTER_BUFFS = {
        38: (2, 90, 84, 94, 94, 94, 90),  # 鄭宗哲
        39: (3, 94, 95, 96, 96, 94, 90),  # 費爾柴德
        40: (3, 99, 90, 95, 90, 94, 94),  # 陳傑憲 (台灣隊長 MVP)
        41: (3, 94, 99, 88, 88, 84, 84),  # 林安可
        42: (3, 90, 99, 82, 90, 86, 86),  # 吉力吉撈・鞏冠
        43: (2, 95, 86, 99, 96, 92, 90),  # 陳晨威
        47: (3, 94, 99, 86, 95, 90, 88),  # 張育成 (國防部長)
        54: (2, 88, 88, 84, 94, 94, 96),  # 林家正 (鐵捕)
        55: (3, 88, 90, 84, 92, 90, 92),  # 蔣少宏
        56: (2, 90, 88, 92, 92, 92, 90),  # 林子偉
        57: (2, 90, 84, 92, 92, 92, 90),  # 張政禹
        58: (3, 94, 90, 86, 90, 90, 92),  # 吳念庭
        66: (2, 92, 84, 88, 95, 99, 99),  # 江坤宇 (游擊神)
        67: (3, 90, 92, 96, 94, 94, 90),  # 宋晟睿
    }
    # (vel_kmh, ctrl, stam, min_pitch_lv)
    PITCHER_BUFFS = {
        44: (160, 95, 98, 6),  # 林昱珉
        45: (165, 96, 92, 7),  # 徐若熙
        46: (161, 92, 92, 6),  # 林維恩
        48: (158, 94, 86, 6),  # 林詩翔
        49: (163, 94, 94, 6),  # 莊陳仲敖
        50: (161, 92, 92, 6),  # 陳柏毓
        51: (165, 94, 86, 7),  # 曾峻岳
        52: (160, 92, 90, 6),  # 沙子宸
        53: (159, 96, 88, 6),  # 陳冠宇
        59: (164, 96, 96, 7),  # 古林睿煬
        60: (164, 92, 90, 6),  # 孫易磊
        61: (160, 94, 88, 6),  # 張奕
        62: (163, 90, 92, 6),  # 鄭浩均
        64: (161, 92, 86, 6),  # 林凱威
        65: (164, 88, 88, 6),  # 張峻瑋
    }

    for slot, (traj, con, pwr, spd, arm, fld, cat) in BATTER_BUFFS.items():
        off = REC_HDR + slot * REC_SZ
        rec = bytearray(wbc[off : off + REC_SZ])
        set_batter_stats(rec, traj=traj, con=con, pwr=pwr, spd=spd, arm=arm, fld=fld, cat=cat)
        # Ensure full name displays everywhere (not just 1-char surname) and fix 費爾柴德 duplication
        if slot == 39:
            full_nm = "費爾柴德"
        else:
            n1 = rec[0x00:0x54].split(b"\x00")[0].decode("utf-8", "replace").strip()
            n2 = rec[0x54:0xA8].split(b"\x00")[0].decode("utf-8", "replace").strip()
            n3 = rec[0xA8:0xFC].split(b"\x00")[0].decode("utf-8", "replace").strip()
            full_nm = n1 if (n1 and len(n1) >= len(n3 + n2)) else (n3 + n2 or n1)
        if full_nm:
            rec[0x00:0x54] = encode_name(full_nm, remap)
            rec[0x54:0xA8] = encode_name("", remap)
            rec[0xA8:0xFC] = encode_name(full_nm, remap)
        wbc[off : off + REC_SZ] = rec

    for slot, (vel, ctrl, stam, min_lv) in PITCHER_BUFFS.items():
        off = REC_HDR + slot * REC_SZ
        rec = bytearray(wbc[off : off + REC_SZ])
        set_pitcher_stats(rec, vel, ctrl, stam)
        for o in (0x154, 0x156, 0x158, 0x15A, 0x15C, 0x160, 0x162):
            if rec[o] not in (0x00, 0x1B) and rec[o + 1] > 0:
                rec[o + 1] = max(min_lv, min(7, rec[o + 1] + 3))
        # Ensure full name displays everywhere (e.g. 鄭浩均 instead of just 鄭)
        n1 = rec[0x00:0x54].split(b"\x00")[0].decode("utf-8", "replace").strip()
        n2 = rec[0x54:0xA8].split(b"\x00")[0].decode("utf-8", "replace").strip()
        n3 = rec[0xA8:0xFC].split(b"\x00")[0].decode("utf-8", "replace").strip()
        full_nm = n1 if (n1 and len(n1) >= len(n3 + n2)) else (n3 + n2 or n1)
        if full_nm:
            rec[0x00:0x54] = encode_name(full_nm, remap)
            rec[0x54:0xA8] = encode_name("", remap)
            rec[0xA8:0xFC] = encode_name(full_nm, remap)
        wbc[off : off + REC_SZ] = rec

    # 直接用阪神虎版「陳威中 #27」取代中華隊胡智為（slot 63），並對齊 +0x109=5702 與阪神虎共用同一應援曲！
    ohtani_rec = wbc_raw[REC_HDR + 957 * REC_SZ : REC_HDR + 958 * REC_SZ]
    omega_rf_rec = scs_raw[REC_HDR + 478 * REC_SZ : REC_HDR + 479 * REC_SZ]  # Ω鳴海 Ω轟鳴下墜球 (upgraded Rumble Fall!)
    chen_jx_face = bytes(wbc_raw[REC_HDR + 40 * REC_SZ + 0x1C0 : REC_HDR + 40 * REC_SZ + 0x1D4])
    off63 = REC_HDR + 63 * REC_SZ
    rec63 = bytearray(wbc[off63 : off63 + REC_SZ])
    apply_chen_weizhong(rec63, ohtani_rec, omega_rf_rec, chen_jx_face, remap)
    struct.pack_into("<H", rec63, 0x109, 5702)  # 與阪神虎 slot 213 共用真實應援編號 5702
    wbc[off63 : off63 + REC_SZ] = rec63

    print(f"Buffed WBC Chinese Taipei (SEN_WBC.CHK team 2082): {len(BATTER_BUFFS)} batters + {len(PITCHER_BUFFS)} pitchers + 陳威中 #27 取代胡智為 (slot 63, pid=5702)!")
    return bytes(wbc)


def apply_chen_weizhong(rec: bytearray, ohtani_rec: bytes, omega_rf_rec: bytes, handsome_face20: bytes, remap: dict[str, str]):
    """In-place transform a player slot into ultimate Two-Way Superstar 陳威中 #27:
    R/R, SP/RP/CP, TRUE 175km/h normal fastball + Moving Fastball,
    Ω轟鳴下墜球 (upgraded Omega Rumble Fall Lv7, works with 0 unlocks!) + Cutter/Power Curve/H-Sinker/H-Shoot/Changeup all Lv7, ALL 100 S."""
    # Full name everywhere (no single-char truncation, no duplication)
    rec[0x00:0x54] = encode_name("陳威中", remap)
    rec[0x54:0xA8] = encode_name("", remap)
    rec[0xA8:0xFC] = encode_name("陳威中", remap)
    # 3D Jersey back name (+0xFC..+0x107, 12B: A=1..Z=26, '.'=27): "W.C.CHEN"
    rec[0xFC:0x108] = bytes([23, 27, 3, 27, 3, 8, 5, 14, 0, 0, 0, 0])
    # Jersey #27, R throw / R bat, pro wooden bat
    rec[0x118] = 27
    set_handedness(rec, "RR")
    rec[0x11F] = 0x00
    # Set SP role header (+0x124..+0x125) and Ohtani's two-way flag (+0x136) + sub-position & special abilities (+0x13B..+0x153)
    rec[0x124:0x126] = ohtani_rec[0x124:0x126]  # 0x86, 0x00 (SP!)
    rec[0x136] = ohtani_rec[0x136]              # 0x14 (Two-Way!)
    rec[0x13B:0x154] = ohtani_rec[0x13B:0x154]  # Two-way OF/DH eligibility + Ohtani special abilities!
    # Maxed Batter Stats: Trajectory 4 + ALL 100 (S MAX)!
    set_batter_stats(rec, traj=3, con=100, pwr=100, spd=100, arm=100, fld=100, cat=100)
    # Maxed Pitcher Stats: TRUE 175 km/h (raw_vel=190 MAX!) + Control 100 (S MAX) + Stamina 100 (S MAX) + SP/RP/CP aptitude (0x69)!
    set_pitcher_stats(rec, vel_kmh=175, ctrl=100, stam=100)
    rec[0x137] = (rec[0x137] & 0x80) | 0x69     # Bit 3 (0x08) = 先發適性◎ + 中繼/抑え適性!
    # User's exact dream pitch arsenal with Ω轟鳴下墜球 (0x158=26, Lv7) + Changeup as 2nd pitch (0x162=18, Lv7), ZERO "no kind"!
    set_pitch_arsenal(rec, [
        (0x154, 6, 7),   # 卡特球 Cutter Lv7
        (0x156, 28, 7),  # 強力曲球 Power Curve Lv7
        (0x158, 26, 7),  # Ω轟鳴下墜球 (Original Fork/Drop Magic Pitch Lv7!)
        (0x15A, 32, 7),  # 高速伸卡球 H-Sinker Lv7
        (0x15C, 29, 7),  # 高速噴射球 H-Shoot Lv7
        (0x160, 3, 0),   # 第2直球: 移動直球 Moving Fastball (lv=0 required!)
        (0x162, 18, 7),  # 第2球種: 變速球 Changeup Lv7 (extreme speed diff with 175km + Ω轟鳴下墜球!)
    ])
    # Embed complete self-contained Original Pitch: Ω鳴海's upgraded Ω轟鳴下墜球 (+0x164..+0x1BF), renamed to crisp TC "Ω轟鳴下墜球"!
    rec[0x164:0x1C0] = omega_rf_rec[0x164:0x1C0]
    tc_pname = "Ω轟鳴下墜球".encode("utf-8")
    rec[0x164:0x1B0] = tc_pname + b"\x00" * (0x1B0 - 0x164 - len(tc_pname))
    # Handsomest official Konami Taiwanese superstar sculpted face (陳傑憲 face20)
    rec[0x1C0:0x1D4] = handsome_face20


def patch_sen_main_chen_weizhong(sm_raw: bytes, wbc_raw: bytes, scs_raw: bytes, remap: dict[str, str]) -> bytes:
    """Place 陳威中 #27 (Two-Way 100-ALL SP, 175km + Ω轟鳴下墜球) into NPB Hanshin Tigers (tid=600, slot 213, replaced original #27)."""
    sm = bytearray(sm_raw)
    REC_HDR = 0x20
    REC_SZ = 524
    ohtani_rec = wbc_raw[REC_HDR + 957 * REC_SZ : REC_HDR + 958 * REC_SZ]
    omega_rf_rec = scs_raw[REC_HDR + 478 * REC_SZ : REC_HDR + 479 * REC_SZ]
    chen_jx_face = bytes(wbc_raw[REC_HDR + 40 * REC_SZ + 0x1C0 : REC_HDR + 40 * REC_SZ + 0x1D4])
    off = REC_HDR + 213 * REC_SZ
    rec = bytearray(sm[off : off + REC_SZ])
    apply_chen_weizhong(rec, ohtani_rec, omega_rf_rec, chen_jx_face, remap)
    sm[off : off + REC_SZ] = rec
    print("Injected 陳威中 #27 (175km + Ω轟鳴下墜球 + Two-Way 100-ALL SP) into SEN_MAIN.CHK -> 阪神虎 (slot 213)!")
    return bytes(sm)


def patch_sen_ekn_chen_weizhong(ekn_raw: bytes, wbc_raw: bytes, scs_raw: bytes, remap: dict[str, str]) -> bytes:
    """Also inject 陳威中 #27 into Eikan Nine (榮冠九人 SEN_EKN.CHK slot 0) so he can reincarnate as a monster freshman!"""
    ekn = bytearray(ekn_raw)
    REC_HDR = 0x20
    REC_SZ = 524
    ohtani_rec = wbc_raw[REC_HDR + 957 * REC_SZ : REC_HDR + 958 * REC_SZ]
    omega_rf_rec = scs_raw[REC_HDR + 478 * REC_SZ : REC_HDR + 479 * REC_SZ]
    chen_jx_face = bytes(wbc_raw[REC_HDR + 40 * REC_SZ + 0x1C0 : REC_HDR + 40 * REC_SZ + 0x1D4])
    off = REC_HDR + 0 * REC_SZ
    rec = bytearray(ekn[off : off + REC_SZ])
    apply_chen_weizhong(rec, ohtani_rec, omega_rf_rec, chen_jx_face, remap)
    ekn[off : off + REC_SZ] = rec
    print("Injected 陳威中 #27 into SEN_EKN.CHK (榮冠九人轉生 OB 池 slot 0)!")
    return bytes(ekn)


def apply_realistic_cpbl_stats(rec: bytearray, reg: str, role: str, orig_tier: str, seed: int, wbc_pitches: dict[str, bytes] | None = None):
    """Calibrate CPBL player abilities AND real-life pitch arsenals to realistic NPB Pawapuro scale."""
    # Determine realistic tier: 3=Star(A), 2=Regular(B), 1=Bench/Rotation(C), 0=Depth/Rookie(D)
    if reg in TIER_A_STARS:
        lvl = 3
    elif reg in TIER_B_REGULARS:
        lvl = 2
    elif orig_tier == "SS":
        lvl = 2
    else:
        lvl = 1 if (seed % 3 != 0) else 0
    jitter = (seed % 7) - 3  # -3..+3 natural variation

    if role in ("SP", "RP", "CP"):
        # Calibrated to match NPB 12 teams (1st-team parity)
        base_vel = [143, 146, 150, 153][lvl] + (2 if role in ("RP", "CP") else 0) + (jitter // 2)
        base_ctrl = [50, 58, 66, 76][lvl] + jitter
        base_stam = ([50, 60, 72, 82][lvl] if role == "SP" else [36, 42, 48, 56][lvl]) + jitter
        if reg in SUBMARINE_CONTROL:
            base_vel = min(base_vel, 142 + (seed % 4))
            base_ctrl = min(88, base_ctrl + 10)
        if reg in ("徐若熙", "曾峻岳", "富藍戈", "古林睿煬", "陳柏豪", "威能帝", "勝騎士", "羅戈", "鄭浩均"):
            base_vel = max(base_vel, 154 + (seed % 4))
        set_pitcher_stats(rec, max(136, min(160, base_vel)), max(36, min(88, base_ctrl)), max(32, min(90, base_stam)))

        # Assign matched real-life breaking ball arsenals (clearing any Success anime pitches!)
        if wbc_pitches and reg in wbc_pitches:
            rec[0x154:0x164] = wbc_pitches[reg]
        elif reg in CPBL_PITCH_ARSENALS:
            set_pitch_arsenal(rec, CPBL_PITCH_ARSENALS[reg])
        else:
            # Realistic default pro arsenal based on role & tier
            lv1 = [2, 3, 4, 4][lvl]
            lv2 = [2, 2, 3, 4][lvl]
            sl_id = (5, 6, 7)[seed % 3]
            cb_id = (8, 11, 13)[(seed >> 1) % 3]
            fk_id = (14, 18, 19, 23)[(seed >> 2) % 4]
            if role == "SP":
                set_pitch_arsenal(rec, [(0x154, sl_id, lv1), (0x156, cb_id, lv2), (0x158 if fk_id != 23 else 0x15A, fk_id, lv1)])
            else:
                set_pitch_arsenal(rec, [(0x154, sl_id, lv1), (0x158 if fk_id != 23 else 0x15A, fk_id, lv1)])
    else:
        traj = 2 if lvl >= 2 else 1
        con = [46, 55, 64, 75][lvl] + jitter
        pwr = [44, 53, 62, 72][lvl] + jitter
        spd = [50, 56, 62, 68][lvl] + jitter
        arm = [50, 56, 62, 68][lvl] + jitter
        fld = [50, 56, 62, 68][lvl] + jitter
        cat = [48, 54, 60, 66][lvl] + jitter
        if reg in POWER_SLUGGERS:
            traj = 3 if reg in ("魔鷹", "吉力吉撈・鞏冠", "林安可", "張育成", "許基宏") else 2
            pwr = min(90, pwr + 14)
        if reg in SPEEDSTERS:
            spd = min(90, spd + 14)
            con = min(86, con + 5)
        if reg in GOLD_GLOVES:
            fld = min(88, fld + 14)
            cat = min(86, cat + 12)
            arm = min(84, arm + 8)
        if role == "C":
            arm = min(84, arm + 6)
            cat = min(84, cat + 6)
        set_batter_stats(rec, traj=traj, con=con, pwr=pwr, spd=spd, arm=arm, fld=fld, cat=cat)


def main():
    import cpbl_assets

    rdi = RepackRdiIndex()
    remap, cf_new, gf_new = patch_missing_cpbl_fonts(rdi)

    _, sm_raw = rdi.read_chk("SEN_MAIN.CHK")
    _, wbc_raw = rdi.read_chk("SEN_WBC.CHK")
    _, scs_raw = rdi.read_chk("SEN_SCS.CHK")
    _, ekn_raw = rdi.read_chk("SEN_EKN.CHK")

    # Buff built-in WBC Chinese Taipei (team 2082, 30 real players + 陳威中 #27) cleanly in-place!
    wbc_new = buff_wbc_chinese_taipei(wbc_raw, scs_raw, remap)
    # Inject 陳威中 #27 into NPB Hanshin Tigers (SEN_MAIN.CHK slot 213) & Eikan Nine (SEN_EKN.CHK slot 0)!
    sm_new = patch_sen_main_chen_weizhong(sm_raw, wbc_raw, scs_raw, remap)
    ekn_new = patch_sen_ekn_chen_weizhong(ekn_raw, wbc_raw, scs_raw, remap)
    scs = bytearray(scs_raw)

    REC_HDR = 0x20
    REC_SZ = 524

    # Build 100% NATURAL HAIR COLOR 20-byte custom face sculpt pools (+0x1C0..+0x1D3):
    # - Exact WBC Taiwan (2082) faces & pitch arsenals for matched CPBL stars
    # - Natural dark-hair East Asian pool from WBC Japan (2064) + Korea (2066) + Taiwan (2082) -> ZERO dyed/weird hair!
    # - Natural western/Latin foreign pool from WBC USA (2102) + Canada (2090) + Cuba (2088) -> skips dyed-blonde teams!
    wbc_faces = {}
    wbc_pitches = {}
    east_asian_dark_faces = []
    wbc_frgn_faces = []
    for i in range((len(wbc_new) - REC_HDR) // REC_SZ):
        r = wbc_new[REC_HDR + i * REC_SZ : REC_HDR + (i + 1) * REC_SZ]
        tid = struct.unpack_from("<H", r, 0x11A)[0]
        n1 = r[0x00:0x54].split(b"\x00")[0].decode("utf-8", "replace").strip()
        n2 = r[0x54:0xA8].split(b"\x00")[0].decode("utf-8", "replace").strip()
        n3 = r[0xA8:0xFC].split(b"\x00")[0].decode("utf-8", "replace").strip()
        if tid == 2082:
            vel = (int.from_bytes(r[0x137:0x13B], "little") >> 7) & 0xFF
            if vel > 90:
                if n1: wbc_pitches[n1] = bytes(r[0x154:0x164])
                if n3 + n2: wbc_pitches[n3 + n2] = bytes(r[0x154:0x164])
        if r[0x1C0:0x1C2] != b"\x00\x00":
            continue
        face20 = bytes(r[0x1C0:0x1D4])
        if tid == 2082:
            if n1: wbc_faces[n1] = face20
            if n3 + n2: wbc_faces[n3 + n2] = face20
        if tid in (2064, 2066, 2082):
            # Exclude foreign-heritage players in Korea/Taiwan (e.g., Jones, 費爾柴德) from East Asian dark-hair pool
            if not (n1 and all(ord(c) < 128 for c in n1)) and "費爾柴德" not in (n1 + n3):
                east_asian_dark_faces.append(face20)
        elif tid in (2102, 2090, 2088):
            wbc_frgn_faces.append(face20)

    # Map CPBL 6 teams onto the first 6 selectable High-School / Success teams in SEN_SCS.CHK
    # (leaving ALL 12 NPB teams in SEN_MAIN.CHK 100% untouched!)
    SCS_TEAM_RANGES = [
        ("樂天桃猿",       539, 568),  # 3034 パワフル高校 (29 slots)
        ("富邦悍將",       568, 597),  # 3001 あかつき大附属高校 (29 slots)
        ("統一7-ELEVEn獅", 597, 626),  # 3003 帝王実業高校 (29 slots)
        ("中信兄弟",       626, 655),  # 3026 ときめき青春高校 (29 slots)
        ("味全龍",         655, 684),  # 3004 アンドロメダ学園 (29 slots)
        ("台鋼雄鷹",       684, 718),  # 3012 ドラフ島連合 (34 slots)
    ]
    team_by_name = {t["team_name"]: t for t in cpbl_rosters.TEAMS}

    total_players = 0
    wbc_face_cnt = frgn_face_cnt = asian_face_cnt = 0
    frgn_cur = asian_cur = 0

    import build_mlb_module
    for tname, s_start, s_end in SCS_TEAM_RANGES:
        team = team_by_name[tname]
        p_idx = f_idx = 0
        slot_list = list(range(s_start, s_end))
        for slot, player, orig_pc in build_mlb_module.assign_players_by_position(slot_list, scs, team["players"], lambda p: p[4], REC_HDR, REC_SZ):
            off = REC_HDR + slot * REC_SZ
            rec = bytearray(scs[off : off + REC_SZ])
            is_orig_pitcher = (orig_pc == 1)
            if is_orig_pitcher:
                p_idx += 1
            else:
                f_idx += 1

            reg, first, last, num, role, tb, tier = player
            effective_role = role if (is_orig_pitcher == (role in ("SP", "RP", "CP"))) else ("RP" if is_orig_pitcher else "OF")
            seed = sum(ord(c) for c in reg) + slot
            apply_realistic_cpbl_stats(rec, reg, effective_role, tier, seed, wbc_pitches=wbc_pitches)
            build_mlb_module.set_position(rec, effective_role, donor_pc=orig_pc)

            # Apply SAFE 20-byte NATURAL-HAIR custom face sculpt (+0x1C0..+0x1D3):
            if reg in wbc_faces:
                rec[0x1C0:0x1D4] = wbc_faces[reg]
                wbc_face_cnt += 1
            elif (reg in FOREIGN_NAMES or first == last) and wbc_frgn_faces:
                rec[0x1C0:0x1D4] = wbc_frgn_faces[frgn_cur % len(wbc_frgn_faces)]
                frgn_cur += 1
                frgn_face_cnt += 1
            elif east_asian_dark_faces:
                rec[0x1C0:0x1D4] = east_asian_dark_faces[asian_cur % len(east_asian_dark_faces)]
                asian_cur += 1
                asian_face_cnt += 1

            # Always display FULL NAME everywhere (scoreboard/lineup/bio): put full name in n1 (+0x00) and n3 (+0xA8), leave n2 (+0x54) empty!
            rec[0x00:0x54] = encode_name(reg, remap)
            rec[0x54:0xA8] = encode_name("", remap)
            rec[0xA8:0xFC] = encode_name(reg, remap)
            rec[0x118] = num & 0xFF
            # 中職膚色（100% 依原版 SEN_WBC.CHK 驗證色表）：
            #   0 = 台灣／亞裔自然膚色 (陳傑憲/張育成/大谷), 5 = 健康小麥色 (Machado),
            #   1 = 歐美白人 (Harper), 3 = 拉丁美洲裔偏深色 (Soto/Alvarez), 2 = 黑人 (Arozarena/R.Martinez)
            _CPBL_BLACK = {"魔鷹", "德保拉", "威能帝", "菲力士", "梅賽鍶"}
            _CPBL_LATIN = {"羅戈", "勝騎士", "魔神龍", "悍里歐", "瑪帝斯", "銳力獅", "道威聖", "威鳳山"}
            if reg in _CPBL_BLACK:
                cpbl_skin = 2   # 黑人
            elif reg in _CPBL_LATIN:
                cpbl_skin = 3   # 拉丁美洲裔偏深色
            elif reg == "鈴木駿輔":
                cpbl_skin = 0   # 日籍亞裔
            elif reg in FOREIGN_NAMES or first == last:
                cpbl_skin = 1   # 歐美白人洋將
            else:
                cpbl_skin = 5   # 台灣本土球員健康小麥色！
            set_handedness(rec, tb, skin=cpbl_skin)
            rec[0x11F] = 0x00  # Convert high-school aluminum bat (0x0A) -> pro wooden bat (0x00)

            scs[off : off + REC_SZ] = rec
            total_players += 1
        print(f"  {tname}: {s_end - s_start} players ({p_idx}P / {f_idx}F) -> SEN_SCS.CHK slots {s_start}..{s_end-1}")

    print(f"Patched {total_players} CPBL players safely in-place (WBC TW faces={wbc_face_cnt}, Natural Foreign faces={frgn_face_cnt}, Natural East-Asian dark-hair faces={asian_face_cnt})!")

    # Patch ALL 30 MLB teams (SEN_SCS remaining 11 + SEN_OB 15 + SEN_JPN 4) safely in-place!
    import build_mlb_module
    ob_new, jpn_new = build_mlb_module.patch_mlb_30_teams(
        rdi, scs, wbc_raw, remap,
        encode_name, set_handedness, set_batter_stats, set_pitcher_stats, set_pitch_arsenal,
    )

    # Build CPBL 6 3D uniforms (PU_D_030XX.CHK) + ALL official transparent logos (CPBL 6 safe-zone fixed + MLB 30!)
    visual_chks = cpbl_assets.build_cpbl_flags_and_uniforms(rdi)
    visual_chks.update(build_mlb_module.build_all_flags(rdi))

    patched_files = {
        "SEN_MAIN.CHK": sm_new,
        "SEN_SCS.CHK": bytes(scs),
        "SEN_OB.CHK": ob_new,
        "SEN_JPN.CHK": jpn_new,
        "SEN_WBC.CHK": wbc_new,
        "SEN_EKN.CHK": ekn_new,
        "COMMON_FONT.CHK": cf_new,
        "G2D_FONT.CHK": gf_new,
    }
    patched_files.update(visual_chks)
    rdi.write_mod_rdb1_and_rdi(patched_files, os.path.join(MOD_OUT, "romfs", "cdvdroot"))
    build_pchtxt(MOD_OUT)
    print("\nDONE! CPBL 6-Team Enhanced Mod (Real Ratings + Diverse Faces + Flags + 3D Uniforms) built successfully.")


if __name__ == "__main__":
    main()
