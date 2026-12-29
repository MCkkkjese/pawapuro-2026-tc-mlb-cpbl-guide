#!/usr/bin/env python3
"""
apply_tiers_roles_2026.py — 將 2026_cpbl_mlb_players_code1_code2_tier.csv 的
tier（強/中/弱）、starter_or_sub（先發/替補）與 role_detail（SP/RP/CL/先發打者/替補野手/二刀流）
套用到 live S2Arm_Stadium_Mod 的 SEN_SCS.CHK / SEN_OB.CHK / SEN_JPN.CHK。

安全保證：
- 嚴格禁止更動：
  * main.patched.bin、Music_Ouen.bnk、Music_Ouen.pck、球場 CHK
  * 外觀 (+0x11E 高 4 bit、+0x1C0..+0x1D3 face20)
  * 投打習慣 (+0x11E 低 4 bit)
  * 姓名 (+0x00..+0xFC)、背號 (+0x118)、隊伍 ID (+0x11A..+0x11B)
  * 主守位與副守位熟練度 (+0x12E..+0x136 bits 44..71)
  * 變化球種 ID (0x154, 0x156, 0x158, 0x15A, 0x15C, 0x160, 0x162) — 確保 0 NoKind
- 僅允許更動：
  * +0x12E..+0x135 bits 0..43（野手彈道與六圍）
  * +0x137..+0x13A bits 0..28（投手先發/中繼/救援適性 + 球速/控球/體力）
  * 既有合法變化球槽的等級 byte（0x155/0x157/0x159/0x15B/0x15D/0x163，且原 pid 必須 != 0 且 != 27）
- 修改前自動備份 RES00.RDI，寫回前進行逐位元組 diff 權限驗證與 round-trip readback。
"""
import argparse
import csv
import hashlib
import os
import re
import shutil
import struct
import sys
import time
import unicodedata
import zlib
from collections import Counter, defaultdict

WORK_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, WORK_DIR)

import build_cpbl_mod
import mlb_rosters
import rdblib

CSV_PATH = "/Users/wayne/Downloads/2026_cpbl_mlb_players_code1_code2_tier.csv"
MOD_DIR = "/Volumes/威中Mac/實況野球2026/模式測試/mods/S2Arm_Stadium_Mod/romfs/cdvdroot"
MOD_RDI = os.path.join(MOD_DIR, "RES00.RDI")
MOD_RDB = os.path.join(MOD_DIR, "RES10.RDB")

PROTECTED_FILES = [
    "/Volumes/威中Mac/本地switch/games/2026-2027/image/mac/main.patched.bin",
    os.path.join(MOD_DIR, "sound", "Music_Ouen.bnk"),
    os.path.join(MOD_DIR, "sound", "Music_Ouen.pck"),
]

TARGET_CHKS = ("SEN_SCS.CHK", "SEN_OB.CHK", "SEN_JPN.CHK")

REC_HDR = 0x20
REC_SZ = 524

PITCH_SLOTS = (0x154, 0x156, 0x158, 0x15A, 0x15C, 0x160, 0x162)
PITCH_LVL_ALLOWED = {0x155, 0x157, 0x159, 0x15B, 0x15D, 0x163}  # exclude 0x161 (straight variant stays 0)

CPBL_SLOTS = {
    "樂天桃猿":       (539, 568),
    "富邦悍將":       (568, 597),
    "統一7-ELEVEn獅": (597, 626),
    "中信兄弟":       (626, 655),
    "味全龍":         (655, 684),
    "台鋼雄鷹":       (684, 718),
}

CSV_MLB_ABBR = {
    "AZ": "ari", "ATL": "atl", "HOU": "hou", "CLE": "cle", "PIT": "pit",
    "TB": "tb", "KC": "kc", "TOR": "tor", "MIL": "mil", "BAL": "bal",
    "DET": "det", "TEX": "tex", "MIN": "min", "BOS": "bos", "LAA": "laa",
    "LAD": "lad", "COL": "col", "NYM": "nym", "NYY": "nyy", "SD": "sd",
    "STL": "stl", "SF": "sf", "CHC": "chc", "CWS": "chw", "WSH": "wsh",
    "SEA": "sea", "PHI": "phi", "CIN": "cin", "ATH": "oak", "MIA": "mia",
}
INV_MLB_ABBR = {v: k for k, v in CSV_MLB_ABBR.items()}


def md5_file(path: str) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def norm_name(s: str) -> str:
    if not s:
        return ""
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii")
    return s.lower().replace(" jr.", "").replace(" sr.", "").replace(".", "").strip()


def parse_rdi_layout(rdi_dec: bytes):
    flag3 = struct.unpack_from("<I", rdi_dec, 12)[0]
    fcnt = struct.unpack_from("<I", rdi_dec, 16)[0]
    t2cnt = struct.unpack_from("<I", rdi_dec, 36)[0]
    off = 48 + (16 if flag3 == 2 else 8)
    name_offs = struct.unpack_from(f"<{fcnt}I", rdi_dec, off)
    entries_off = off + fcnt * 4
    names_base = entries_off + fcnt * 9 + t2cnt * 8
    n2i = {
        rdi_dec[names_base + no : rdi_dec.index(b"\x00", names_base + no)].decode("ascii", "ignore"): i
        for i, no in enumerate(name_offs)
    }
    return fcnt, entries_off, n2i


def read_chk_rdb(rdi_dec: bytes, n2i: dict, entries_off: int, chk_name: str):
    idx = n2i[chk_name]
    gsec, dec_sz, flg = struct.unpack_from("<IIB", rdi_dec, entries_off + idx * 9)
    assert flg == 0x20, f"{chk_name}: unexpected flag {hex(flg)}"
    lsec = gsec - rdblib.RES10_SECTOR_BASE
    with open(MOD_RDB, "rb") as f:
        f.seek(lsec * 0x200)
        enc = f.read(dec_sz + 0x800)
    raw = rdblib.crypt_bytes(enc, rdblib.RDI_KEY ^ rdblib.generate_key(chk_name))
    hdr = raw[:0x20]
    comp_sz = struct.unpack_from("<I", raw, 0x18)[0]
    body = zlib.decompress(raw[0x20 : 0x20 + comp_sz])
    return hdr, body


def write_chks_to_mod(rdi_dec: bytearray, n2i: dict, entries_off: int, patched: dict):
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


def check_overflow(rdi_dec: bytes, fcnt: int, entries_off: int) -> int:
    rdb_sz = os.path.getsize(MOD_RDB)
    overflow = 0
    for i in range(fcnt):
        gsec, dsz, flg = struct.unpack_from("<IIB", rdi_dec, entries_off + i * 9)
        if gsec >= rdblib.RES10_SECTOR_BASE:
            off = (gsec - rdblib.RES10_SECTOR_BASE) * 0x200
            if off >= rdb_sz:
                overflow += 1
    return overflow


def parse_pos_code(pos_str: str) -> str:
    m = re.search(r"\(([A-Z0-9]+)\)", pos_str or "")
    return m.group(1) if m else "OF"


def parse_pitcher_role(role_detail: str) -> str | None:
    rd = (role_detail or "").strip()
    if "二刀流" in rd:
        return "TWP"
    if "終結者" in rd or "(CL)" in rd or "(CP)" in rd:
        return "CL"
    if "先發輪值" in rd or "替補先發" in rd or "(SP)" in rd:
        return "SP"
    if "後援" in rd or "(RP)" in rd:
        return "RP"
    return None


def deterministic_jitter(name: str, slot: int, span: int = 2) -> int:
    """回傳 -span..+span 的穩定雜湊擾動。"""
    h = hashlib.md5(f"{name}:{slot}".encode("utf-8")).digest()
    return (h[0] % (2 * span + 1)) - span


def clamp(v: int, lo: int, hi: int) -> int:
    return max(lo, min(hi, int(round(v))))


def apply_pitcher_ratings(rec: bytearray, is_mlb: bool, tier: str, is_starter: bool, p_role: str, j: int, seed_byte: int):
    # Base velocity, control, stamina
    if is_mlb:
        if tier == "強":
            vel, ctrl = 159, 80
            stam = {"SP": 85, "RP": 63, "CL": 58, "TWP": 86}.get(p_role, 64)
            p_lvl_hi, p_lvl_lo = 5, 4
        elif tier == "中":
            vel, ctrl = 156, 74
            stam = {"SP": 78, "RP": 58, "CL": 54, "TWP": 80}.get(p_role, 58)
            p_lvl_hi, p_lvl_lo = 4, 3
        else:  # 弱
            vel, ctrl = 154, 68
            stam = {"SP": 71, "RP": 53, "CL": 50, "TWP": 74}.get(p_role, 53)
            p_lvl_hi, p_lvl_lo = 3, 3

        if p_role in ("RP", "CL"):
            vel += 1
        if is_starter:
            vel += 1
            ctrl += 3
            stam += 3
        vel = clamp(vel + (j if abs(j) <= 1 else (1 if j > 0 else -1)), 152, 163)
        ctrl = clamp(ctrl + j, 62, 88)
        stam = clamp(stam + j, 48, 92)
        if p_role == "TWP":
            vel, ctrl, stam = 163, 79, 86
        lvl_cap = 6
    else:  # CPBL (comparable to NPB)
        if tier == "強":
            vel, ctrl = 154, 66
            stam = {"SP": 77, "RP": 56, "CL": 52}.get(p_role, 56)
            p_lvl_hi, p_lvl_lo = 4, 3
        elif tier == "中":
            vel, ctrl = 151, 60
            stam = {"SP": 71, "RP": 52, "CL": 48}.get(p_role, 52)
            p_lvl_hi, p_lvl_lo = 3, 3
        else:  # 弱
            vel, ctrl = 148, 55
            stam = {"SP": 65, "RP": 47, "CL": 44}.get(p_role, 47)
            p_lvl_hi, p_lvl_lo = 3, 2

        if p_role in ("RP", "CL"):
            vel += 1
        if is_starter:
            vel += 1
            ctrl += 3
            stam += 3
        vel = clamp(vel + (j if abs(j) <= 1 else (1 if j > 0 else -1)), 146, 158)
        ctrl = clamp(ctrl + j, 50, 74)
        stam = clamp(stam + j, 42, 84)
        lvl_cap = 5

    build_cpbl_mod.set_pitcher_stats(rec, vel_kmh=vel, ctrl=ctrl, stam=stam)

    # Set SP/RP/CL aptitude flags in rec[0x137] low 7 bits (preserve bit 7!)
    if p_role == "SP":
        rec[0x137] = (rec[0x137] & 0x80) | 0x09  # 先發◎
    elif p_role == "RP":
        rec[0x137] = (rec[0x137] & 0x80) | 0x21  # 中繼◎
    elif p_role == "CL":
        rec[0x137] = (rec[0x137] & 0x80) | 0x41  # 救援◎
    elif p_role == "TWP":
        rec[0x137] = (rec[0x137] & 0x80) | 0x49  # 二刀流

    # Update pitch LEVELS only (never touch pitch ID bytes or 0x161!)
    valid_idx = 0
    for soff in PITCH_SLOTS:
        pid = rec[soff]
        if pid in (0, 27):
            continue
        if (soff + 1) not in PITCH_LVL_ALLOWED:
            continue
        if valid_idx == 0:
            lv = p_lvl_hi + (1 if (is_starter and tier == "強") else 0)
        elif valid_idx == 1:
            lv = p_lvl_hi if tier == "強" else p_lvl_lo
        else:
            lv = p_lvl_lo
        rec[soff + 1] = clamp(lv, 1, lvl_cap)
        valid_idx += 1


def apply_batter_ratings(rec: bytearray, is_mlb: bool, tier: str, is_starter: bool, pos_code: str, is_twp: bool, j: int, seed_byte: int):
    if is_twp:
        build_cpbl_mod.set_batter_stats(rec, traj=3, con=90, pwr=96, spd=86, arm=84, fld=74, cat=72)
        return

    if is_mlb:
        if tier == "強":
            traj, con, pwr, spd, arm, fld, cat = 3, 83, 85, 77, 79, 79, 77
        elif tier == "中":
            traj = 3 if (is_starter and (seed_byte & 1) == 0) else 2
            con, pwr, spd, arm, fld, cat = 76, 77, 72, 74, 74, 72
        else:  # 弱
            traj, con, pwr, spd, arm, fld, cat = 2, 70, 70, 68, 70, 70, 68
        lo, hi = 64, 94
    else:  # CPBL
        if tier == "強":
            traj, con, pwr, spd, arm, fld, cat = 3, 73, 72, 68, 69, 69, 67
        elif tier == "中":
            traj, con, pwr, spd, arm, fld, cat = 2, 65, 63, 63, 64, 64, 62
        else:  # 弱
            traj, con, pwr, spd, arm, fld, cat = 2, 58, 56, 58, 59, 59, 57
        lo, hi = 52, 82

    # Starter bonus so AI auto-lineup fields real starters ahead of bench
    if is_starter:
        con += 3
        pwr += 3
        fld += 3
        cat += 3
        spd += 2
        arm += 2

    # Subtle positional profile
    if pos_code == "C":
        arm += 3; fld += 2; cat += 3; spd -= 3
    elif pos_code == "SS":
        spd += 3; fld += 4; arm += 3; pwr -= 2
    elif pos_code == "2B":
        spd += 3; fld += 3; pwr -= 3
    elif pos_code == "CF":
        spd += 4; fld += 3; arm += 2
    elif pos_code == "RF":
        arm += 4; pwr += 2
    elif pos_code == "3B":
        arm += 2; pwr += 3; spd -= 2
    elif pos_code in ("1B", "DH"):
        pwr += 4; spd -= 4; fld -= (2 if pos_code == "DH" else 0)

    build_cpbl_mod.set_batter_stats(
        rec,
        traj=traj,
        con=clamp(con + j, lo, hi),
        pwr=clamp(pwr + j, lo, hi),
        spd=clamp(spd + j, lo, hi),
        arm=clamp(arm + j, lo, hi),
        fld=clamp(fld + j, lo, hi),
        cat=clamp(cat + j, lo, hi),
    )


def verify_chk_diff_strict(chk_name: str, orig: bytes, mod: bytes):
    """嚴格逐位元組 diff 權限驗證：除了能力/角色/合法球種等級外，0 byte 被更動。"""
    assert len(orig) == len(mod), f"{chk_name}: length mismatch"
    bad = []
    n_rec = (len(orig) - REC_HDR) // REC_SZ
    recs_changed = 0

    for i in range(REC_HDR):
        if orig[i] != mod[i]:
            bad.append(("hdr", i))

    for s in range(n_rec):
        base = REC_HDR + s * REC_SZ
        o = orig[base : base + REC_SZ]
        m = mod[base : base + REC_SZ]
        if o == m:
            continue
        recs_changed += 1

        # 1. Check strictly forbidden slices explicitly
        for a, b, label in (
            (0x00, 0xFC, "name"),
            (0x118, 0x119, "jersey"),
            (0x11A, 0x11C, "tid"),
            (0x11E, 0x11F, "skin_throw_bat"),
            (0x1C0, 0x1D4, "face20"),
        ):
            if o[a:b] != m[a:b]:
                bad.append((s, label, hex(a)))

        # 2. Check every changed byte
        for rel in range(REC_SZ):
            if o[rel] == m[rel]:
                continue
            if 0x12E <= rel <= 0x135:
                continue  # bit-level checked below
            elif 0x137 <= rel <= 0x13A:
                continue  # bit-level checked below
            elif rel in PITCH_LVL_ALLOWED:
                pid_o = o[rel - 1]
                pid_m = m[rel - 1]
                if pid_o != pid_m or pid_o in (0, 27):
                    bad.append((s, "bad_pitch_lvl", hex(rel), pid_o, pid_m))
            else:
                bad.append((s, "unauth_byte", hex(rel), o[rel], m[rel]))

        # 3. Bit-level check on 0x12E..0x136 (bits 44..71 MUST be identical)
        ov72 = int.from_bytes(o[0x12E:0x137], "little")
        mv72 = int.from_bytes(m[0x12E:0x137], "little")
        if (ov72 >> 44) != (mv72 >> 44):
            bad.append((s, "pos_bits_changed"))

        # 4. Bit-level check on 0x137..0x13A (bits 29..31 MUST be identical)
        ov32 = int.from_bytes(o[0x137:0x13B], "little")
        mv32 = int.from_bytes(m[0x137:0x13B], "little")
        if (ov32 >> 29) != (mv32 >> 29):
            bad.append((s, "p_high_bits_changed"))

        # 5. All pitch ID bytes MUST be identical
        for soff in PITCH_SLOTS:
            if o[soff] != m[soff]:
                bad.append((s, "pitch_id_changed", hex(soff), o[soff], m[soff]))

    tail_start = REC_HDR + n_rec * REC_SZ
    for i in range(tail_start, len(orig)):
        if orig[i] != mod[i]:
            bad.append(("tail", i))

    assert not bad, f"{chk_name}: {len(bad)} unauthorized changes! first={bad[:10]}"
    return recs_changed


def collect_metrics(buf: bytes, chk_name: str, tid_to_mlb: dict, csv_exact: dict, csv_norm: dict):
    n_rec = (len(buf) - REC_HDR) // REC_SZ
    p_vel = defaultdict(list)
    p_ctrl = defaultdict(list)
    p_stam = defaultdict(list)
    b_con = defaultdict(list)
    b_pwr = defaultdict(list)
    b_avg = defaultdict(list)
    role_counts = Counter()
    pitch_zero = 0

    for slot in range(n_rec):
        rec = buf[REC_HDR + slot * REC_SZ : REC_HDR + (slot + 1) * REC_SZ]
        team, is_cpbl = None, False
        if chk_name == "SEN_SCS.CHK":
            for zh, (s0, s1) in CPBL_SLOTS.items():
                if s0 <= slot < s1:
                    team, is_cpbl = zh, True
                    break
            if team is None and slot >= 718:
                tid = struct.unpack_from("<H", rec, 0x11A)[0]
                info = tid_to_mlb.get(tid)
                if info and info[0] == chk_name:
                    team = info[1]
        else:
            tid = struct.unpack_from("<H", rec, 0x11A)[0]
            info = tid_to_mlb.get(tid)
            if info and info[0] == chk_name:
                team = info[1]
        if team is None:
            continue
        nm = rec[0x00:0x54].split(b"\x00")[0].decode("utf-8", "replace").strip()
        row = csv_exact.get((team, nm)) or csv_norm.get((team, norm_name(nm)))
        if row is None:
            continue
        lg = "CPBL" if is_cpbl else "MLB"
        tier = row["tier"].strip()
        sos = row["starter_or_sub"].strip()
        v72 = int.from_bytes(rec[0x12E:0x137], "little")
        pc = (v72 >> 44) & 0xF

        if pc == 1:
            v32 = int.from_bytes(rec[0x137:0x13B], "little")
            vel = ((v32 >> 7) & 0xFF) / 2.0 + 80.0
            ctrl = (v32 >> 15) & 0x7F
            stam = (v32 >> 22) & 0x7F
            apt = rec[0x137] & 0x7F
            p_vel[(lg, "ALL")].append(vel)
            p_vel[(lg, tier)].append(vel)
            p_vel[(lg, sos)].append(vel)
            p_ctrl[(lg, tier)].append(ctrl)
            p_stam[(lg, tier)].append(stam)
            role_counts[(lg, hex(apt))] += 1
            for soff in PITCH_SLOTS:
                if rec[soff] == 0:
                    pitch_zero += 1
        else:
            v64 = int.from_bytes(rec[0x12E:0x136], "little")
            con = (v64 >> 2) & 0x7F
            pwr = (v64 >> 9) & 0x7F
            spd = (v64 >> 16) & 0x7F
            arm = (v64 >> 23) & 0x7F
            fld = (v64 >> 30) & 0x7F
            cat = (v64 >> 37) & 0x7F
            b_con[(lg, tier)].append(con)
            b_pwr[(lg, tier)].append(pwr)
            b_avg[(lg, sos)].append((con + pwr + spd + arm + fld + cat) / 6.0)
            if (rec[0x137] & 0x7F) == 0x49:
                role_counts[(lg, "0x49(TWP)")] += 1

    return p_vel, p_ctrl, p_stam, b_con, b_pwr, b_avg, role_counts, pitch_zero


def merge_metrics(parts):
    p_vel, p_ctrl, p_stam = defaultdict(list), defaultdict(list), defaultdict(list)
    b_con, b_pwr, b_avg = defaultdict(list), defaultdict(list), defaultdict(list)
    role_counts = Counter()
    pitch_zero = 0
    for pv, pc, ps, bc, bp, ba, rc, pz in parts:
        for k, v in pv.items(): p_vel[k].extend(v)
        for k, v in pc.items(): p_ctrl[k].extend(v)
        for k, v in ps.items(): p_stam[k].extend(v)
        for k, v in bc.items(): b_con[k].extend(v)
        for k, v in bp.items(): b_pwr[k].extend(v)
        for k, v in ba.items(): b_avg[k].extend(v)
        role_counts.update(rc)
        pitch_zero += pz
    return p_vel, p_ctrl, p_stam, b_con, b_pwr, b_avg, role_counts, pitch_zero


def print_summary(label: str, metrics):
    p_vel, p_ctrl, p_stam, b_con, b_pwr, b_avg, role_counts, pitch_zero = metrics
    print(f"\n=== {label} ===")
    for lg in ("MLB", "CPBL"):
        all_v = p_vel[(lg, "ALL")]
        print(f"  {lg} Pitchers (pc==1, n={len(all_v)}): avg_vel={sum(all_v)/len(all_v):.2f} km/h (min={min(all_v):.1f}, max={max(all_v):.1f})")
        for t in ("強", "中", "弱"):
            vs, cs, ss = p_vel[(lg, t)], p_ctrl[(lg, t)], p_stam[(lg, t)]
            if vs:
                print(f"    tier={t} (n={len(vs):3d}): vel={sum(vs)/len(vs):.2f}  ctrl={sum(cs)/len(cs):.1f}  stam={sum(ss)/len(ss):.1f}")
        for sos in ("先發", "替補"):
            vs = p_vel[(lg, sos)]
            if vs:
                print(f"    {sos:2s} (n={len(vs):3d}): vel={sum(vs)/len(vs):.2f}")
        print(f"  {lg} Batters (pc!=1):")
        for t in ("強", "中", "弱"):
            cs, ps = b_con[(lg, t)], b_pwr[(lg, t)]
            if cs:
                print(f"    tier={t} (n={len(cs):3d}): con={sum(cs)/len(cs):.1f}  pwr={sum(ps)/len(ps):.1f}")
        for sos in ("先發", "替補"):
            av = b_avg[(lg, sos)]
            if av:
                print(f"    {sos:2s} (n={len(av):3d}): 6-stat avg={sum(av)/len(av):.1f}")
        rc_str = ", ".join(f"{k[1]}={v}" for k, v in sorted(role_counts.items()) if k[0] == lg)
        print(f"  {lg} Pitcher aptitude flags: {rc_str}")
    print(f"  NoKind pitch slots (pid==0): {pitch_zero}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="Do not modify RES00.RDI / RES10.RDB")
    args = parser.parse_args()

    t0 = time.time()
    print("=== PRE-RUN PROTECTED FILE MD5 ===")
    pre_md5 = {}
    for p in PROTECTED_FILES:
        m = md5_file(p)
        pre_md5[p] = m
        print(f"  {os.path.basename(p)}: {m}")

    with open(CSV_PATH, "r", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    print(f"\nLoaded {len(rows)} CSV rows from {CSV_PATH}")

    csv_exact, csv_norm = {}, {}
    for r in rows:
        t = r["team_abbr"].strip()
        p = r["player_name"].strip()
        en = r["en_name"].strip()
        key = (t, p)
        if key in csv_exact:
            continue
        csv_exact[key] = r
        csv_norm.setdefault((t, norm_name(p)), r)
        if en:
            csv_norm.setdefault((t, norm_name(en)), r)

    tid_to_mlb = {tm["tid"]: (tm["chk"], INV_MLB_ABBR[tm["abbr"]]) for tm in mlb_rosters.MLB_TEAMS}

    rdi_raw = open(MOD_RDI, "rb").read()
    rdi_dec = bytearray(rdblib.crypt_bytes(rdi_raw, rdblib.RDI_KEY))
    fcnt, entries_off, n2i = parse_rdi_layout(rdi_dec)

    patched = {}
    metric_parts = []
    match_summary = []

    print("\n=== APPLYING TIERS & ROLES ===")
    for chk_name in TARGET_CHKS:
        hdr, orig_body = read_chk_rdb(rdi_dec, n2i, entries_off, chk_name)
        buf = bytearray(orig_body)
        n_rec = (len(buf) - REC_HDR) // REC_SZ

        exact_m = norm_m = unmatched = 0
        for slot in range(n_rec):
            rec_off = REC_HDR + slot * REC_SZ
            rec = buf[rec_off : rec_off + REC_SZ]

            team = None
            is_cpbl = False
            if chk_name == "SEN_SCS.CHK":
                for zh, (s0, s1) in CPBL_SLOTS.items():
                    if s0 <= slot < s1:
                        team, is_cpbl = zh, True
                        break
                if team is None and slot >= 718:
                    tid = struct.unpack_from("<H", rec, 0x11A)[0]
                    info = tid_to_mlb.get(tid)
                    if info and info[0] == chk_name:
                        team = info[1]
            else:
                tid = struct.unpack_from("<H", rec, 0x11A)[0]
                info = tid_to_mlb.get(tid)
                if info and info[0] == chk_name:
                    team = info[1]
            if team is None:
                continue

            nm = rec[0x00:0x54].split(b"\x00")[0].decode("utf-8", "replace").strip()
            row = csv_exact.get((team, nm))
            if row is not None:
                exact_m += 1
            else:
                row = csv_norm.get((team, norm_name(nm)))
                if row is not None:
                    norm_m += 1
                else:
                    unmatched += 1
                    continue

            tier = row["tier"].strip()
            is_starter = (row["starter_or_sub"].strip() == "先發")
            role_detail = row["role_detail"].strip()
            pos_code = parse_pos_code(row["position"])
            p_role = parse_pitcher_role(role_detail)
            is_mlb = not is_cpbl
            j = deterministic_jitter(nm, slot, span=2)
            seed_byte = hashlib.md5(nm.encode("utf-8")).digest()[1]

            v72 = int.from_bytes(rec[0x12E:0x137], "little")
            pc = (v72 >> 44) & 0xF
            is_twp = (p_role == "TWP") or ("ohtani" in (row.get("en_name") or "").lower())

            if is_twp:
                apply_batter_ratings(rec, is_mlb, tier, True, "DH", True, j, seed_byte)
                apply_pitcher_ratings(rec, is_mlb, tier, True, "TWP", j, seed_byte)
            elif pc == 1:
                eff_p_role = p_role if p_role in ("SP", "RP", "CL") else None
                apply_pitcher_ratings(rec, is_mlb, tier, is_starter, eff_p_role or ("SP" if is_starter else "RP"), j, seed_byte)
                # If this was a rare CSV batter in a pitcher slot, keep existing aptitude flag
                if eff_p_role is None:
                    rec[0x137] = (rec[0x137] & 0x80) | (orig_body[rec_off + 0x137] & 0x7F)
            else:
                apply_batter_ratings(rec, is_mlb, tier, is_starter, pos_code, False, j, seed_byte)

            buf[rec_off : rec_off + REC_SZ] = rec

        recs_changed = verify_chk_diff_strict(chk_name, orig_body, bytes(buf))
        print(f"  {chk_name}: matched={exact_m + norm_m} (exact={exact_m}, norm={norm_m}, unmatched={unmatched}) | changed_recs={recs_changed} | unauthorized=0")
        match_summary.append((chk_name, exact_m, norm_m, unmatched, recs_changed))
        metric_parts.append(collect_metrics(bytes(buf), chk_name, tid_to_mlb, csv_exact, csv_norm))
        patched[chk_name] = (hdr, bytes(buf))

    print_summary("PROJECTED STATS (BEFORE WRITE)", merge_metrics(metric_parts))

    if args.dry_run:
        print("\n[DRY-RUN] No files written.")
        return

    # Backup RES00.RDI
    bak_path = MOD_RDI + f".bak_before_tiers_{int(time.time())}"
    shutil.copy2(MOD_RDI, bak_path)
    print(f"\nBacked up RES00.RDI -> {bak_path}")

    # Write RDB + RDI
    write_chks_to_mod(rdi_dec, n2i, entries_off, patched)
    open(MOD_RDI, "wb").write(rdblib.crypt_bytes(bytes(rdi_dec), rdblib.RDI_KEY))

    rdb_sz = os.path.getsize(MOD_RDB)
    overflow = check_overflow(rdi_dec, fcnt, entries_off)
    print(f"RES10.RDB size: {rdb_sz:,} bytes ({rdb_sz / (1024**3):.3f} GiB), overflow={overflow}")
    assert overflow == 0, f"OVERFLOW DETECTED: {overflow}"
    assert rdb_sz < 5 * (1024**3), f"RES10.RDB exceeds 5 GB: {rdb_sz}"

    # Round-trip readback verification
    print("\n=== ROUND-TRIP READBACK VERIFICATION ===")
    rdi_check = rdblib.crypt_bytes(open(MOD_RDI, "rb").read(), rdblib.RDI_KEY)
    fcnt2, entries_off2, n2i2 = parse_rdi_layout(rdi_check)
    rb_parts = []
    for chk_name in TARGET_CHKS:
        _, rb_body = read_chk_rdb(rdi_check, n2i2, entries_off2, chk_name)
        assert rb_body == patched[chk_name][1], f"{chk_name}: round-trip mismatch!"
        print(f"  {chk_name}: round-trip 100% identical")
        rb_parts.append(collect_metrics(rb_body, chk_name, tid_to_mlb, csv_exact, csv_norm))

    print_summary("POST-WRITE READBACK STATS", merge_metrics(rb_parts))

    print("\n=== POST-RUN PROTECTED FILE MD5 ===")
    for p in PROTECTED_FILES:
        m = md5_file(p)
        ok = (m == pre_md5[p])
        print(f"  {os.path.basename(p)}: {m} ({'OK' if ok else 'CHANGED!'})")
        assert ok, f"PROTECTED FILE CHANGED: {p}"

    print(f"\nDONE in {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
