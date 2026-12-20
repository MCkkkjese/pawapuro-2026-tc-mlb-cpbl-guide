#!/usr/bin/env python3
"""
sync_cheers_by_name.py — 依球員「真實姓名」將 main.patched.bin 的 TABLE_A_EXT
1:1 精準綁定到每個已驗證 (<94) 的 Wwise 個人應援曲事件！
  - 徹底解決匯入 2026 新名單後 pid 位移導致「甲球員播乙球員個人曲」的問題
  - 徹底移除所有壞掉的複製事件 (0x7100001B..0x71000237，原本會誤播藍寅倫)
  - 凡姓名有對應已驗證 (<94) 個人曲的球員（含 WBC 中華隊共用曲，如江坤宇/陳傑憲/宋晟睿/張育成/吳念庭/陳晨威等）
    一律 100% 播自己的真實個人應援曲！
  - 姓名不在已驗證 94 槽內的球員（如 2026 新人或原本在複製槽者）一律播「該隊自己的嗆司曲」，絕不亂播別人個人曲！
  - 維持 TABLE_B_EXT row 8（出局）與 row 13（局間）為原廠乾淨設定，不再誤播三振曲／開場曲。
"""
import glob
import os
import struct
import sys
import zlib

WORK_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, WORK_DIR)

import build_cheers_mod_ct
import build_cheers_v2
import expand_table_b
import rdblib

MAIN_PATH = "/Volumes/威中Mac/本地switch/games/2026-2027/image/mac/main.patched.bin"
MOD_RDI = "/Volumes/威中Mac/本地switch/games/2026-2027/mods/S2Arm_Stadium_Mod/romfs/cdvdroot/RES00.RDI"
MOD_RDB = "/Volumes/威中Mac/本地switch/games/2026-2027/mods/S2Arm_Stadium_Mod/romfs/cdvdroot/RES10.RDB"

TABLE_A_EXT_VA = 0x5313020
TABLE_A_EXT_CNT = 120
TABLE_B_EXT_VA = 0x5CAF410

CPBL_RANGES = [
    ("樂天桃猿",       539, 568),
    ("富邦悍將",       568, 597),
    ("統一7-ELEVEn獅", 597, 626),
    ("中信兄弟",       626, 655),
    ("味全龍",         655, 684),
    ("台鋼雄鷹",       684, 718),
]


def norm_name(s: str) -> str:
    return s.replace("・", "").replace("·", "").replace(" ", "").strip()


def main():
    baks = sorted(glob.glob(MAIN_PATH + ".bak_before_ouen_fix_*"))
    assert baks, "Missing main.patched.bin.bak_before_ouen_fix_*"
    bak = open(baks[-1], "rb").read()
    data = bytearray(bak)

    # 1. Reconstruct exact original (name -> verified <94 e1) + (team -> verified e2, e3)
    ct_entries = [
        {"team": "中華台北(WBC)", "name": nm, "role": role, "pid": pid, "mp3": build_cheers_v2.prefer_official_mp3(mp3)}
        for pid, nm, role, mp3 in build_cheers_mod_ct.WBC_CT_PLAYERS
        if os.path.exists(build_cheers_v2.prefer_official_mp3(mp3))
    ]
    cpbl_entries = build_cheers_v2.get_cpbl_batters_position_matched(expand_table_b.TABLE_A_EXT_CNT - len(ct_entries))
    selected = ct_entries + cpbl_entries

    ta_bak = [struct.unpack_from("<4I", bak, TABLE_A_EXT_VA + i * 16) for i in range(115)]
    bak_by_pid = {pid: (i, e1, e2, e3) for i, (pid, e1, e2, e3) in enumerate(ta_bak) if pid}

    name_to_e1 = {}      # normalized player name -> verified (<94) e1
    team_chants = {}     # team -> (e2, e3)
    wbc_rows = []        # preserve all 15 WBC CT rows untouched

    for pl in selected:
        b = bak_by_pid.get(pl["pid"])
        if not b:
            continue
        idx, e1, e2, e3 = b
        if pl["team"] == "中華台北(WBC)":
            wbc_rows.append((pl["pid"], e1, e2, e3))
        if idx < 94:
            # Verified original Wwise event (NOT cloned 0x71XXXXXX!)
            nn = norm_name(pl["name"])
            if nn not in name_to_e1:
                name_to_e1[nn] = e1
            # Also handle short forms like 吉力吉撈・鞏冠 -> 吉力吉撈
            if "・" in pl["name"]:
                name_to_e1.setdefault(norm_name(pl["name"].split("・")[0]), e1)
            if pl["team"] != "中華台北(WBC)" and pl["team"] not in team_chants:
                team_chants[pl["team"]] = (e2, e3)

    print(f"Verified personal E1 songs by name: {len(name_to_e1)}, teams with chants: {len(team_chants)}")

    # 2. Read current live SEN_SCS.CHK (all 6 CPBL teams' 2026 players & pids)
    dec = rdblib.crypt_bytes(open(MOD_RDI, "rb").read(), rdblib.RDI_KEY)
    flag3 = struct.unpack_from("<I", dec, 12)[0]
    fcnt = struct.unpack_from("<I", dec, 16)[0]
    t2cnt = struct.unpack_from("<I", dec, 36)[0]
    off = 48 + (16 if flag3 == 2 else 8)
    name_offs = struct.unpack_from(f"<{fcnt}I", dec, off)
    entries_off = off + fcnt * 4
    names_base = entries_off + fcnt * 9 + t2cnt * 8
    n2i = {dec[names_base + no : dec.index(b"\x00", names_base + no)].decode("ascii", "ignore"): i for i, no in enumerate(name_offs)}
    gsec, dec_sz, _ = struct.unpack_from("<IIB", dec, entries_off + n2i["SEN_SCS.CHK"] * 9)
    with open(MOD_RDB, "rb") as f:
        f.seek((gsec - rdblib.RES10_SECTOR_BASE) * 0x200)
        raw = rdblib.crypt_bytes(f.read(dec_sz + 0x800), rdblib.RDI_KEY ^ rdblib.generate_key("SEN_SCS.CHK"))
    scs = zlib.decompress(raw[0x20 : 0x20 + struct.unpack_from("<I", raw, 0x18)[0]])

    cpbl_rows = []
    exact_hits = 0
    chant_fallbacks = 0
    for tnm, s0, s1 in CPBL_RANGES:
        e2, e3 = team_chants[tnm]
        for s in range(s0, s1):
            r = scs[0x20 + s * 524 : 0x20 + (s + 1) * 524]
            pc = (int.from_bytes(r[0x12E:0x137], "little") >> 44) & 0xF
            if pc == 1:
                continue  # batters only
            nm = r[:0x54].split(b"\x00")[0].decode("utf-8", "replace").strip()
            pid = struct.unpack_from("<H", r, 0x10C)[0]
            nn = norm_name(nm)
            e1 = name_to_e1.get(nn)
            if e1 is None and len(nn) >= 4:
                # Match prefix like 吉力吉撈鞏冠 -> 吉力吉撈
                e1 = name_to_e1.get(nn[:4])
            if e1 is not None:
                exact_hits += 1
                cpbl_rows.append((pid, e1, e2, e3, tnm, nm, "EXACT"))
            else:
                chant_fallbacks += 1
                # Use team's own verified chant (e3) — NEVER another player's personal song!
                cpbl_rows.append((pid, e3, e2, e3, tnm, nm, "TEAM_CHANT"))

    # Combine WBC CT + CPBL (cap at 120 slots, prioritizing EXACT matches first!)
    all_rows = [(pid, e1, e2, e3) for (pid, e1, e2, e3) in wbc_rows]
    used_pids = {r[0] for r in all_rows}
    # Add EXACT matches first, then TEAM_CHANT fallbacks
    for kind in ("EXACT", "TEAM_CHANT"):
        for pid, e1, e2, e3, tnm, nm, k in cpbl_rows:
            if k == kind and pid not in used_pids and len(all_rows) < TABLE_A_EXT_CNT:
                all_rows.append((pid, e1, e2, e3))
                used_pids.add(pid)
                if tnm == "中信兄弟":
                    print(f"  Brothers {nm:6s} pid={pid} -> {k:10s} e1=0x{e1:08X}")

    # Sort ascending by pid (matching original TABLE_A_EXT order) and pad to 120
    all_rows.sort(key=lambda x: x[0])
    padded = all_rows + [(0, 0, 0, 0)] * (TABLE_A_EXT_CNT - len(all_rows))
    for i, (pid, e1, e2, e3) in enumerate(padded):
        struct.pack_into("<4I", data, TABLE_A_EXT_VA + i * 16, pid, e1, e2, e3)

    # Fix TABLE_B_EXT row 8 (out) and row 13 (inning) across cols 17..23 -> clean col 12 default
    for row in (8, 13):
        orig_col12 = struct.unpack_from("<I", data, TABLE_B_EXT_VA + row * 24 * 4 + 12 * 4)[0]
        for col in range(17, 24):
            struct.pack_into("<I", data, TABLE_B_EXT_VA + row * 24 * 4 + col * 4, orig_col12)

    tmp = MAIN_PATH + ".tmp"
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, MAIN_PATH)
    print(f"DONE! TABLE_A_EXT={len(all_rows)} rows (WBC={len(wbc_rows)}, CPBL exact personal={exact_hits}, team-chant fallback={chant_fallbacks})")


if __name__ == "__main__":
    main()
