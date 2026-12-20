#!/usr/bin/env python3
"""
apply_2026_csv_rosters.py — 將 /Users/wayne/Downloads/2026_cpbl_mlb_rosters.csv
（MLB 30 隊 1,355 人 + 中職 6 隊 179 人）寫入 S2Arm_Stadium_Mod 的：
  - SEN_SCS.CHK (中職 6 隊 + MLB 11 隊)
  - SEN_OB.CHK  (MLB 15 隊)
  - SEN_JPN.CHK (MLB 4 隊)

戰力分級原則（依使用者要求）：
  - MLB 30 隊：比日職強 1～2 級（世界最強），替補與先發戰力相近（無弱角填塞）
      * 投手：球速 158～167 km/h、控球 72～90、體力 SP 76～94 / RP 54～70、球種 Lv4～6
      * 野手：彈道 2～4、巧打 74～92、力量 72～95、跑力 68～88、肩力 72～90、守備 72～90、捕球 70～88
      * 二刀流（大谷翔平等）：維持 WBC 真實二刀流＋頂級加強
  - CPBL 6 隊：與日職同級（約球速 152 / 控球 57 / 體力 55 基準），大幅拉高替補地板：
      * 投手：球速 147～157 km/h、控球 54～72、體力 SP 64～82 / RP 46～60、球種 Lv3～5
      * 野手：彈道 2～3、巧打 56～76、力量 54～76、跑力 54～76、肩力 56～74、守備 56～74、捕球 54～72
"""
import csv
import os
import re
import shutil
import struct
import sys
import time
import zlib

WORK_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, WORK_DIR)

import build_cpbl_mod
import build_mlb_module
import mlb_rosters
import rdblib

CSV_PATH = "/Users/wayne/Downloads/2026_cpbl_mlb_rosters.csv"
MOD_DIR = "/Volumes/威中Mac/本地switch/games/2026-2027/mods/S2Arm_Stadium_Mod/romfs/cdvdroot"
MOD_RDI = os.path.join(MOD_DIR, "RES00.RDI")
MOD_RDB = os.path.join(MOD_DIR, "RES10.RDB")

REC_HDR = 0x20
REC_SZ = 524

CPBL_SLOTS = {
    "樂天桃猿":       (539, 568),
    "富邦悍將":       (568, 597),
    "統一7-ELEVEn獅": (597, 626),
    "中信兄弟":       (626, 655),
    "味全龍":         (655, 684),
    "台鋼雄鷹":       (684, 718),
}

# CSV 球隊欄 → 內部 MLB_TEAMS abbr 對應
CSV_MLB_ABBR = {
    "AZ": "ari", "ATL": "atl", "HOU": "hou", "CLE": "cle", "PIT": "pit",
    "TB": "tb", "KC": "kc", "TOR": "tor", "MIL": "mil", "BAL": "bal",
    "DET": "det", "TEX": "tex", "MIN": "min", "BOS": "bos", "LAA": "laa",
    "LAD": "lad", "COL": "col", "NYM": "nym", "NYY": "nyy", "SD": "sd",
    "STL": "stl", "SF": "sf", "CHC": "chc", "CWS": "chw", "WSH": "wsh",
    "SEA": "sea", "PHI": "phi", "CIN": "cin", "ATH": "oak", "MIA": "mia",
}

ASIAN_C = {"台灣", "日本", "南韓", "韓國", "中國", "香港"}
LATIN_C = {"多明尼加", "委內瑞拉", "古巴", "波多黎各", "哥倫比亞", "墨西哥", "巴拿馬", "古拉索", "尼加拉瓜", "宏都拉斯", "阿魯巴", "巴西"}
BLACK_C = {"巴哈馬", "牙買加"}

# Exact Konami directional pitch mapping: (csv_key, slot_offset, pitch_id)
# 驗證自 SEN_MAIN.CHK 原版日職投手（空槽必須為 27, 0；寫入 0 會顯示 NoKind！）
DIR_PITCH_MAP = [
    ("SL", 0x154, 5), ("滑球", 0x154, 5),
    ("ST", 0x154, 6), ("SW", 0x154, 6), ("橫掃", 0x154, 6),
    ("SV", 0x154, 7), ("滑曲", 0x154, 7),
    ("CU", 0x156, 8), ("曲球", 0x156, 8),
    ("KC", 0x156, 11), ("彈指曲", 0x156, 11),
    ("KN", 0x156, 28), ("蝴蝶", 0x156, 28),
    ("CH", 0x158, 18), ("變速", 0x158, 18),
    ("FS", 0x158, 14), ("FO", 0x158, 14), ("指叉", 0x158, 14), ("叉指", 0x158, 14), ("快速指叉", 0x158, 14),
    ("SI", 0x15A, 23), ("伸卡", 0x15A, 23), ("二縫線", 0x15A, 23),
    ("FC", 0x160, 2), ("卡特", 0x160, 2),
]


def parse_pos(pos_str: str, role_str: str = "") -> str:
    m = re.search(r"\(([A-Z0-9]+)\)", pos_str)
    code = m.group(1) if m else "OF"
    if code == "P":
        rs = (role_str or "").strip()
        if "CP" in rs or "終結" in rs:
            return "CP"
        if "SP/RP" in rs:
            return "SP"
        if "SP" in rs or "先發" in rs:
            return "SP"
        if "RP" in rs or "後援" in rs:
            return "RP"
        return "RP"
    if code == "TWP":
        return "TWP"
    if code in ("C", "1B", "2B", "3B", "SS", "LF", "CF", "RF", "OF", "DH"):
        return code
    return "OF"


def row_role(r: dict) -> str:
    return parse_pos(r["守備位置"], r.get("投手定位(先發/後援)", ""))


def parse_tb(tb_str: str) -> str:
    th = "L" if tb_str.startswith("左") else "R"
    if "兩打" in tb_str:
        bt = "S"
    elif "左打" in tb_str:
        bt = "L"
    else:
        bt = "R"
    return th + bt


def parse_num(num_str: str) -> int:
    m = re.search(r"\d+", str(num_str))
    return int(m.group(0)) % 100 if m else 0


def parse_pitches(pstr: str, is_mlb: bool, lvl_hi: int, seed: int) -> list[tuple[int, int, int]]:
    """依 Konami 原版方向槽精準填入真實球種（每個方向槽只放該方向合法的球種 ID；空槽填 27, 0）"""
    # Default fallbacks guaranteed valid
    if not pstr:
        if is_mlb:
            return [(0x154, 5, lvl_hi), (0x156, 11, max(3, lvl_hi - 1)), (0x158, 18, max(3, lvl_hi - 1)), (0x160, 2, 0)]
        return [(0x154, 5, max(3, lvl_hi - 1)), (0x158, 18, max(2, lvl_hi - 1))]

    by_slot: dict[int, int] = {}
    second_pitch = None
    for part in re.split(r"[、,，]", pstr):
        for key, soff, pid in DIR_PITCH_MAP:
            if key in part:
                if soff not in by_slot:
                    by_slot[soff] = pid
                elif second_pitch is None and soff in (0x154, 0x156, 0x158, 0x15A) and pid != by_slot[soff]:
                    second_pitch = pid
                break

    if not by_slot:
        by_slot = {0x154: 5, 0x158: 18}
        if is_mlb:
            by_slot[0x156] = 11

    out: list[tuple[int, int, int]] = []
    idx = 0
    for soff in (0x154, 0x156, 0x158, 0x15A, 0x160):
        if soff in by_slot:
            pid = by_slot[soff]
            if soff == 0x160:
                lv = 0  # 原版第2直球(卡特/二縫)等級固定為 0
            else:
                lv = max(3, lvl_hi - (1 if idx >= 2 else 0)) if is_mlb else max(2, lvl_hi - (1 if idx >= 1 else 0))
                idx += 1
            out.append((soff, pid, min(7, lv)))
    if second_pitch is not None:
        out.append((0x162, second_pitch, max(2, lvl_hi - 1) if is_mlb else max(2, lvl_hi - 2)))
    return out


def set_pitch_arsenal(rec: bytearray, pitches: list[tuple[int, int, int]]):
    # Initialize ALL Konami pitch slots to empty sentinel (27, 0) — NEVER 0 (which shows "NoKind"!)
    for soff in (0x154, 0x156, 0x158, 0x15A, 0x15C, 0x160, 0x162):
        rec[soff] = 27
        rec[soff + 1] = 0
    for off, pid, lv in pitches:
        if off in (0x154, 0x156, 0x158, 0x15A, 0x15C, 0x160, 0x162):
            rec[off] = pid & 0xFF
            rec[off + 1] = max(0, min(7, lv)) & 0xFF


def apply_mlb_high_tier(rec: bytearray, row: dict, role: str, seed: int, is_starter: bool, ohtani_rec: bytes):
    """MLB 戰力：比日職略強一級（全聯盟均速約 156～157 km/h，遊戲更平衡），替補與先發相近"""
    nm = row["球員姓名"]
    pstr = row.get("投手具體球種") or row.get("投手球種") or ""
    is_twp = (role == "TWP") or ("ohtani" in row["英文名"].lower())
    if is_twp:
        rec[0x124:0x126] = ohtani_rec[0x124:0x126]
        rec[0x136] = ohtani_rec[0x136]
        rec[0x13B:0x154] = ohtani_rec[0x13B:0x154]
        build_cpbl_mod.set_batter_stats(rec, traj=3, con=88, pwr=96, spd=86, arm=84, fld=74, cat=72)
        build_cpbl_mod.set_pitcher_stats(rec, vel_kmh=163, ctrl=78, stam=86)
        rec[0x137] = (rec[0x137] & 0x80) | 0x49
        rec[0x154:0x1C0] = ohtani_rec[0x154:0x1C0]
        return

    j = (seed % 7) - 3  # -3..+3 微幅差異
    if role in ("SP", "RP", "CP"):
        # 全聯盟直球均速壓在 ~156-157 km/h（先發 154~160 / 後援 155~162）
        vel = (157 if is_starter else 155) + (j // 2) + (1 if role in ("RP", "CP") else 0)
        vel = max(152, min(162, vel))
        ctrl = max(66, min(84, (75 if is_starter else 71) + j))
        stam = max(50, min(88, ((80 if is_starter else 73) if role == "SP" else (58 if is_starter else 54)) + j))
        build_cpbl_mod.set_pitcher_stats(rec, vel, ctrl, stam)
        set_pitch_arsenal(rec, parse_pitches(pstr, True, 4 if is_starter else 4, seed))
    else:
        traj = 3 if (is_starter and (seed % 2 == 0)) else 2
        con = max(69, min(86, (78 if is_starter else 73) + j))
        pwr = max(68, min(89, (79 if is_starter else 73) + j))
        spd = max(64, min(84, (73 if is_starter else 70) + j))
        arm = max(68, min(86, (76 if is_starter else 72) + j))
        fld = max(68, min(86, (76 if is_starter else 72) + j))
        cat = max(66, min(84, (74 if is_starter else 70) + j))
        build_cpbl_mod.set_batter_stats(rec, traj=traj, con=con, pwr=pwr, spd=spd, arm=arm, fld=fld, cat=cat)


def apply_cpbl_npb_tier(rec: bytearray, row: dict, role: str, seed: int, is_starter: bool):
    """CPBL 戰力：與日職同級，替補地板大幅拉高（無弱角填塞），並套用 Rebas 2026 真實具體球種"""
    j = (seed % 7) - 3
    pstr = row.get("投手具體球種") or row.get("投手球種") or ""
    if role in ("SP", "RP", "CP"):
        vel = max(147, min(157, (153 if is_starter else 150) + (j // 2)))
        ctrl = max(54, min(72, (62 if is_starter else 58) + j))
        stam = max(46, min(82, ((73 if is_starter else 67) if role == "SP" else (53 if is_starter else 49)) + j))
        build_cpbl_mod.set_pitcher_stats(rec, vel, ctrl, stam)
        set_pitch_arsenal(rec, parse_pitches(pstr, False, 4 if is_starter else 3, seed))
    else:
        traj = 2 if (is_starter or (seed % 2 == 0)) else 1
        con = max(56, min(76, (66 if is_starter else 60) + j))
        pwr = max(54, min(76, (64 if is_starter else 58) + j))
        spd = max(54, min(76, (64 if is_starter else 59) + j))
        arm = max(56, min(74, (65 if is_starter else 60) + j))
        fld = max(56, min(74, (64 if is_starter else 60) + j))
        cat = max(54, min(72, (62 if is_starter else 58) + j))
        build_cpbl_mod.set_batter_stats(rec, traj=traj, con=con, pwr=pwr, spd=spd, arm=arm, fld=fld, cat=cat)


def infer_skin(row: dict, existing_skin: int | None = None) -> int:
    """完全依國籍／出生地與已知球員表推估 Konami 4 層膚色（不使用過深的大頭照取樣值）：
      0=亞裔（台灣／日本／南韓）, 1=歐美白人, 3=拉丁美洲偏棕, 2=黑人"""
    bc = (row.get("國籍/出生地") or "").strip()
    nm = row["球員姓名"]
    if bc in ASIAN_C or (any(ord(c) >= 0x4E00 for c in nm) and row["聯盟"] == "CPBL" and bc in ("", "台灣")):
        return 0
    if nm in build_mlb_module.ASIAN_MLB_NAMES:
        return 0
    if nm in build_mlb_module.BLACK_MLB_PLAYERS or bc in BLACK_C:
        return 2
    if bc in LATIN_C or nm in build_mlb_module.LATIN_MLB_PLAYERS:
        return 3
    if existing_skin is not None:
        return existing_skin
    return 1


def pick_best_mlb_players(csv_rows: list[dict], max_n: int, known_stars: set[str], wbc_names: set[str]) -> list[dict]:
    """CSV MLB 名單約 40~49 人，遊戲每隊槽位 24~34 人：優先保留已知球星與 WBC 名單"""
    def score(r):
        nm = r["球員姓名"].lower().replace(" jr.", "").strip()
        en = r["英文名"].lower().replace(" jr.", "").strip()
        s = 0
        if "ohtani" in en:
            s += 100
        if nm in wbc_names or en in wbc_names:
            s += 50
        if nm in known_stars or en in known_stars:
            s += 30
        if "投手" in r["守備位置"]:
            s += 2
        return -s
    ranked = sorted(csv_rows, key=score)
    return ranked[: max_n + 6]  # 多留幾人給守備位置精準配對


def read_chk_rdb(dec: bytes, n2i: dict, entries_off: int, chk_name: str):
    idx = n2i[chk_name]
    gsec, dec_sz, flg = struct.unpack_from("<IIB", dec, entries_off + idx * 9)
    lsec = gsec - rdblib.RES10_SECTOR_BASE
    with open(MOD_RDB, "rb") as f:
        f.seek(lsec * 0x200)
        enc = f.read(dec_sz + 0x800)
    raw = rdblib.crypt_bytes(enc, rdblib.RDI_KEY ^ rdblib.generate_key(chk_name))
    hdr = raw[:0x20]
    comp_sz = struct.unpack_from("<I", raw, 0x18)[0]
    body = zlib.decompress(raw[0x20 : 0x20 + comp_sz])
    return hdr, body


def write_chks_to_mod(rdi_dec: bytearray, n2i: dict, entries_off: int, patched: dict[str, tuple[bytes, bytes]]):
    with open(MOD_RDB, "r+b") as rdb_f:
        rdb_f.seek(0, os.SEEK_END)
        for chk_name, (orig_hdr, new_body) in patched.items():
            idx = n2i[chk_name]
            hdr = bytearray(orig_hdr)
            cur = rdb_f.tell()
            pad = (0x200 - (cur % 0x200)) % 0x200
            if pad:
                rdb_f.write(b"\x00" * pad)
                cur += pad
            local_sector = cur // 0x200
            global_sector = rdblib.RES10_SECTOR_BASE + local_sector
            comp = zlib.compress(new_body, 6)
            struct.pack_into("<I", hdr, 0x18, len(comp))
            struct.pack_into("<I", hdr, 0x1C, local_sector)
            slot = bytes(hdr) + comp
            if len(slot) % 4:
                slot += b"\x00" * (4 - len(slot) % 4)
            dec_size = (len(new_body) + 3) & ~3
            enc_slot = rdblib.crypt_bytes(slot, rdblib.RDI_KEY ^ rdblib.generate_key(chk_name))
            rdb_f.write(enc_slot)
            rem_pad = (0x200 - (len(enc_slot) % 0x200)) % 0x200
            if rem_pad:
                rdb_f.write(b"\x00" * rem_pad)
            struct.pack_into("<IIB", rdi_dec, entries_off + idx * 9, global_sector, dec_size, 0x20)


def main():
    t0 = time.time()
    with open(CSV_PATH, "r", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    print(f"Loaded {len(rows)} rows from {CSV_PATH}")

    by_cpbl = {}
    by_mlb = {}
    for r in rows:
        if r["聯盟"] == "CPBL":
            by_cpbl.setdefault(r["球隊"], []).append(r)
        else:
            m = re.search(r"\(([A-Z]+)\)", r["球隊"])
            abbr = CSV_MLB_ABBR[m.group(1)]
            by_mlb.setdefault(abbr, []).append(r)

    # Backup RES00.RDI
    shutil.copy2(MOD_RDI, MOD_RDI + f".bak_before_csvrosters_{int(time.time())}")
    rdi_dec = bytearray(rdblib.crypt_bytes(open(MOD_RDI, "rb").read(), rdblib.RDI_KEY))
    flag3 = struct.unpack_from("<I", rdi_dec, 12)[0]
    fcnt = struct.unpack_from("<I", rdi_dec, 16)[0]
    t2cnt = struct.unpack_from("<I", rdi_dec, 36)[0]
    off = 48 + (16 if flag3 == 2 else 8)
    name_offs = struct.unpack_from(f"<{fcnt}I", rdi_dec, off)
    entries_off = off + fcnt * 4
    names_base = entries_off + fcnt * 9 + t2cnt * 8
    n2i = {rdi_dec[names_base + no : rdi_dec.index(b"\x00", names_base + no)].decode("ascii", "ignore"): i for i, no in enumerate(name_offs)}

    hdrs = {}
    bufs = {}
    for fn in ("SEN_SCS.CHK", "SEN_OB.CHK", "SEN_JPN.CHK", "SEN_WBC.CHK"):
        h, b = read_chk_rdb(rdi_dec, n2i, entries_off, fn)
        hdrs[fn] = h
        bufs[fn] = bytearray(b)

    wbc_raw = bytes(bufs["SEN_WBC.CHK"])
    ohtani_rec = wbc_raw[REC_HDR + 957 * REC_SZ : REC_HDR + 958 * REC_SZ]

    # Build WBC lookup + skin-matched face pools
    wbc_exact = {}
    white_faces, black_faces, asian_faces = [], [], []
    for i in range((len(wbc_raw) - REC_HDR) // REC_SZ):
        r = wbc_raw[REC_HDR + i * REC_SZ : REC_HDR + (i + 1) * REC_SZ]
        tid = struct.unpack_from("<H", r, 0x11A)[0]
        skin = (r[0x11E] >> 4) & 0x0F
        n1 = r[0x00:0x54].split(b"\x00")[0].decode("utf-8", "replace").strip()
        n3 = r[0xA8:0xFC].split(b"\x00")[0].decode("utf-8", "replace").strip()
        for k in (n1, n3):
            if k:
                kl = k.lower().replace(" jr.", "").strip()
                if kl not in wbc_exact:
                    wbc_exact[kl] = bytes(r)
        if r[0x1C0:0x1C2] != b"\x00\x00":
            continue
        face20 = bytes(r[0x1C0:0x1D4])
        if tid in (2064, 2066, 2082) and skin == 0:
            asian_faces.append(face20)
        elif skin >= 2:
            black_faces.append(face20)
        elif skin == 1 and tid in (2102, 2090, 2094, 2096, 2084, 2098):
            white_faces.append(face20)
    wbc_names = set(wbc_exact.keys())

    # Known MLB star set from existing mlb_rosters.py
    known_stars_by_abbr = {
        tm["abbr"]: {p[0].lower().replace(" jr.", "").strip() for p in (tm["pitchers"] + tm["fielders"])}
        for tm in mlb_rosters.MLB_TEAMS
    }

    # --- 1. Patch CPBL 6 teams in SEN_SCS.CHK ---
    scs = bufs["SEN_SCS.CHK"]
    cpbl_count = 0
    cpbl_stats_p, cpbl_stats_b = [], []
    a_cur = w_cur = b_cur = 0
    for zh, (s0, s1) in CPBL_SLOTS.items():
        csv_pls = by_cpbl.get(zh, [])
        slots = list(range(s0, s1))
        assigned = build_mlb_module.assign_players_by_position(slots, scs, csv_pls, row_role, REC_HDR, REC_SZ)
        for rank, (slot, r, orig_pc) in enumerate(assigned):
            rec_off = REC_HDR + slot * REC_SZ
            rec = bytearray(scs[rec_off : rec_off + REC_SZ])
            is_orig_p = (orig_pc == 1)
            raw_role = row_role(r)
            if is_orig_p:
                eff_role = raw_role if raw_role in ("SP", "RP", "CP") else ("SP" if bool(rec[0x137] & 0x08) else "RP")
            else:
                eff_role = raw_role if raw_role not in ("SP", "RP", "CP", "TWP") else "OF"
            is_starter = (rank < 13)
            seed = sum(ord(c) for c in r["球員姓名"]) + slot
            apply_cpbl_npb_tier(rec, r, eff_role, seed, is_starter)
            build_mlb_module.set_position(rec, eff_role, donor_pc=orig_pc)
            skin = infer_skin(r)
            build_cpbl_mod.set_handedness(rec, parse_tb(r["投打習慣"]), skin=skin)
            if skin == 0 and asian_faces:
                rec[0x1C0:0x1D4] = asian_faces[a_cur % len(asian_faces)]; a_cur += 1
            elif skin >= 2 and black_faces:
                rec[0x1C0:0x1D4] = black_faces[b_cur % len(black_faces)]; b_cur += 1
            elif white_faces:
                rec[0x1C0:0x1D4] = white_faces[w_cur % len(white_faces)]; w_cur += 1
            nm = r["球員姓名"]
            rec[0x00:0x54] = build_cpbl_mod.encode_name(nm, {})
            rec[0x54:0xA8] = build_cpbl_mod.encode_name("", {})
            rec[0xA8:0xFC] = build_cpbl_mod.encode_name(nm, {})
            rec[0x118] = parse_num(r["背號"]) & 0xFF
            rec[0x11F] = 0x00
            scs[rec_off : rec_off + REC_SZ] = rec
            cpbl_count += 1
            if is_orig_p:
                v32 = int.from_bytes(rec[0x137:0x13B], "little")
                cpbl_stats_p.append((((v32 >> 7) & 0xFF) // 2 + 80, (v32 >> 15) & 0x7F, (v32 >> 22) & 0x7F))
            else:
                v64 = int.from_bytes(rec[0x12E:0x136], "little")
                cpbl_stats_b.append(((v64 >> 2) & 0x7F, (v64 >> 9) & 0x7F))
        print(f"  CPBL {zh:14s}: {len(assigned)} slots patched (CSV={len(csv_pls)})", flush=True)

    # --- 2. Patch MLB 30 teams ---
    mlb_count = 0
    mlb_wbc_hits = 0
    mlb_stats_p, mlb_stats_b = [], []
    for tm in mlb_rosters.MLB_TEAMS:
        buf = bufs[tm["chk"]]
        tid = tm["tid"]
        n_rec = (len(buf) - REC_HDR) // REC_SZ
        slots = [i for i in range(n_rec) if not (tm["chk"] == "SEN_SCS.CHK" and i < 718) and struct.unpack_from("<H", buf, REC_HDR + i * REC_SZ + 0x11A)[0] == tid]
        csv_pls = by_mlb.get(tm["abbr"], [])
        picked = pick_best_mlb_players(csv_pls, len(slots), known_stars_by_abbr.get(tm["abbr"], set()), wbc_names)
        assigned = build_mlb_module.assign_players_by_position(slots, buf, picked, row_role, REC_HDR, REC_SZ)

        for rank, (slot, r, orig_pc) in enumerate(assigned):
            rec_off = REC_HDR + slot * REC_SZ
            rec = bytearray(buf[rec_off : rec_off + REC_SZ])
            is_orig_p = (orig_pc == 1)
            raw_role = row_role(r)
            nm = r["球員姓名"]
            en = r["英文名"]
            is_twp = (raw_role == "TWP") or ("ohtani" in en.lower())
            if is_twp:
                eff_role = "TWP"
            elif is_orig_p:
                eff_role = raw_role if raw_role in ("SP", "RP", "CP") else ("SP" if bool(rec[0x137] & 0x08) else "RP")
            else:
                eff_role = raw_role if raw_role not in ("SP", "RP", "CP", "TWP") else "OF"
            is_starter = (rank < 14)
            seed = sum(ord(c) for c in nm) + slot
            kl = nm.lower().replace(" jr.", "").strip()
            wr = wbc_exact.get(kl) if not is_twp else None
            if wr is not None:
                wr_is_p = ((int.from_bytes(wr[0x137:0x13B], "little") >> 7) & 0xFF) > 90
                if wr_is_p != is_orig_p:
                    wr = None

            if wr is not None:
                # 保留官方 WBC 臉模、膚色與球種，但能力仍拉至 MLB 高階地板
                existing_skin = (wr[0x11E] >> 4) & 0x0F
                rec[0x11E] = wr[0x11E]
                if wr[0x1C0:0x1C2] == b"\x00\x00":
                    rec[0x1C0:0x1D4] = wr[0x1C0:0x1D4]
                if is_orig_p:
                    rec[0x154:0x164] = wr[0x154:0x164]
                mlb_wbc_hits += 1
            else:
                existing_skin = None

            apply_mlb_high_tier(rec, r, eff_role, seed, is_starter, ohtani_rec)
            if not is_twp:
                build_mlb_module.set_position(rec, eff_role, donor_pc=orig_pc)
            if wr is None:
                skin = infer_skin(r, existing_skin)
                build_cpbl_mod.set_handedness(rec, parse_tb(r["投打習慣"]), skin=skin)
                if skin == 0 and asian_faces:
                    rec[0x1C0:0x1D4] = asian_faces[a_cur % len(asian_faces)]; a_cur += 1
                elif skin >= 2 and black_faces:
                    rec[0x1C0:0x1D4] = black_faces[b_cur % len(black_faces)]; b_cur += 1
                elif white_faces:
                    rec[0x1C0:0x1D4] = white_faces[w_cur % len(white_faces)]; w_cur += 1

            rec[0x00:0x54] = build_cpbl_mod.encode_name(nm, {})
            rec[0x54:0xA8] = build_cpbl_mod.encode_name("", {})
            rec[0xA8:0xFC] = build_cpbl_mod.encode_name(nm, {})
            rec[0x118] = parse_num(r["背號"]) & 0xFF
            rec[0x11F] = 0x00
            buf[rec_off : rec_off + REC_SZ] = rec
            mlb_count += 1
            if is_orig_p:
                v32 = int.from_bytes(rec[0x137:0x13B], "little")
                mlb_stats_p.append((((v32 >> 7) & 0xFF) // 2 + 80, (v32 >> 15) & 0x7F, (v32 >> 22) & 0x7F))
            else:
                v64 = int.from_bytes(rec[0x12E:0x136], "little")
                mlb_stats_b.append(((v64 >> 2) & 0x7F, (v64 >> 9) & 0x7F))
        print(f"  MLB  {tm['zh']:10s} ({tm['abbr']:3s}): {len(assigned):2d} slots patched (CSV={len(csv_pls):2d})", flush=True)

    # Write modified CHKs back to S2Arm_Stadium_Mod
    patched = {
        "SEN_SCS.CHK": (hdrs["SEN_SCS.CHK"], bytes(bufs["SEN_SCS.CHK"])),
        "SEN_OB.CHK": (hdrs["SEN_OB.CHK"], bytes(bufs["SEN_OB.CHK"])),
        "SEN_JPN.CHK": (hdrs["SEN_JPN.CHK"], bytes(bufs["SEN_JPN.CHK"])),
    }
    write_chks_to_mod(rdi_dec, n2i, entries_off, patched)

    tmp_rdi = MOD_RDI + ".tmp"
    with open(tmp_rdi, "wb") as f:
        f.write(rdblib.crypt_bytes(bytes(rdi_dec), rdblib.RDI_KEY))
    os.replace(tmp_rdi, MOD_RDI)

    def avg(xs): return sum(xs) / max(len(xs), 1)
    print("\n=== SUMMARY ===")
    print(f"CPBL patched: {cpbl_count} players")
    print(f"  Pitchers (n={len(cpbl_stats_p)}): vel avg={avg([x[0] for x in cpbl_stats_p]):.1f} (min={min(x[0] for x in cpbl_stats_p)}), ctrl avg={avg([x[1] for x in cpbl_stats_p]):.1f} (min={min(x[1] for x in cpbl_stats_p)}), stam avg={avg([x[2] for x in cpbl_stats_p]):.1f}")
    print(f"  Batters  (n={len(cpbl_stats_b)}): con avg={avg([x[0] for x in cpbl_stats_b]):.1f} (min={min(x[0] for x in cpbl_stats_b)}), pwr avg={avg([x[1] for x in cpbl_stats_b]):.1f} (min={min(x[1] for x in cpbl_stats_b)})")
    print(f"MLB  patched: {mlb_count} players ({mlb_wbc_hits} WBC face/arsenal matches)")
    print(f"  Pitchers (n={len(mlb_stats_p)}): vel avg={avg([x[0] for x in mlb_stats_p]):.1f} (min={min(x[0] for x in mlb_stats_p)}), ctrl avg={avg([x[1] for x in mlb_stats_p]):.1f} (min={min(x[1] for x in mlb_stats_p)}), stam avg={avg([x[2] for x in mlb_stats_p]):.1f}")
    print(f"  Batters  (n={len(mlb_stats_b)}): con avg={avg([x[0] for x in mlb_stats_b]):.1f} (min={min(x[0] for x in mlb_stats_b)}), pwr avg={avg([x[1] for x in mlb_stats_b]):.1f} (min={min(x[1] for x in mlb_stats_b)})")
    print(f"Done in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
