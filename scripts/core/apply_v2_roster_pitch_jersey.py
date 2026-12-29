#!/usr/bin/env python3
"""
apply_v2_roster_pitch_jersey.py — 套用 rosters_pitches_jerseys_v2_2026.csv 的
背號 (+0x118)、投手定位 (+0x137 & 0x7F)、投手具體球種 (0x154..0x163)
至 live S2Arm_Stadium_Mod 的 SEN_SCS.CHK / SEN_OB.CHK / SEN_JPN.CHK。

嚴格安全保證：
- 嚴禁碰觸：
  * main.patched.bin、Music_Ouen.bnk、Music_Ouen.pck、球場 CHK
  * 外觀 (+0x11E 高 4 位、+0x1C0..+0x1D3 face20)
  * 投打習慣 (+0x11E 低 4 位)
  * 姓名 (+0x00..+0xFC)、隊伍 ID (+0x11A..+0x11B)
  * 守位與野手六圍 (+0x12E..+0x136)
  * 投手球速/控球/體力 (+0x137 bit7 .. +0x13A)
- 僅允許更動：
  * +0x118 (背號)
  * +0x137 低 7 bit (投手適性 SP=0x09 / RP=0x21 / CL=0x41 / TWP=0x49)
  * 0x154..0x163 (Konami 合法方向槽球種，空槽必為 (27, 0)，0x161 必為 0，嚴禁 pid==0 NoKind)
- 自動備份 RES00.RDI，輸出完整 diff CSV 到 data_2026/roster_pitch_jersey_diff_v2.csv。
"""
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
from collections import Counter

WORK_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, WORK_DIR)

import apply_2026_csv_rosters as a26
import mlb_rosters
import rdblib

CSV_PATH = "/Volumes/威中Mac/實況野球2026/data_2026/rosters_pitches_jerseys_v2_2026.csv"
DIFF_CSV_PATH = "/Volumes/威中Mac/實況野球2026/data_2026/roster_pitch_jersey_diff_v2.csv"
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

APT_LABEL = {0x01: "野手", 0x09: "SP", 0x21: "RP", 0x41: "CL", 0x49: "TWP"}
PID_LABEL = {
    2: "FC", 5: "SL", 6: "ST", 7: "SV", 8: "CU", 11: "KC",
    14: "FS", 18: "CH", 23: "SI", 27: "-", 28: "KN",
}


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


def format_pitches(rec: bytes) -> str:
    parts = []
    for soff in PITCH_SLOTS:
        pid = rec[soff]
        lv = rec[soff + 1]
        if pid not in (0, 27):
            lbl = PID_LABEL.get(pid, f"id{pid}")
            parts.append(f"{lbl}:{lv}" if soff != 0x160 else f"{lbl}")
    return "/".join(parts)


def infer_existing_pitch_hi(rec: bytes, is_mlb: bool) -> int:
    lvs = [rec[soff + 1] for soff in (0x154, 0x156, 0x158, 0x15A, 0x15C, 0x162) if rec[soff] not in (0, 27)]
    if lvs:
        return max(3, min(6, max(lvs)))
    return 4 if is_mlb else 3


def verify_chk_diff_strict(chk_name: str, orig: bytes, mod: bytes):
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
        for rel in range(REC_SZ):
            if o[rel] == m[rel]:
                continue
            if rel == 0x118:
                pass  # jersey
            elif rel == 0x137:
                if (o[rel] & 0x80) != (m[rel] & 0x80):
                    bad.append((s, "0x137_bit7", hex(o[rel]), hex(m[rel])))
            elif 0x154 <= rel < 0x164:
                if rel in PITCH_SLOTS and m[rel] == 0:
                    bad.append((s, "NoKind_pid_0", hex(rel)))
            else:
                bad.append((s, "unauth_byte", hex(rel), hex(o[rel]), hex(m[rel])))
    tail_start = REC_HDR + n_rec * REC_SZ
    for i in range(tail_start, len(orig)):
        if orig[i] != mod[i]:
            bad.append(("tail", i))
    assert not bad, f"{chk_name}: {len(bad)} unauthorized changes! first={bad[:10]}"
    return recs_changed


def main():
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
        lg = r["聯盟"].strip()
        if lg == "CPBL":
            t = r["球隊"].strip()
        else:
            m = re.search(r"\(([A-Z]+)\)", r["球隊"])
            t = m.group(1) if m else r["球隊"].strip()
        p = r["球員姓名"].strip()
        en = r["英文名"].strip()
        if (t, p) not in csv_exact:
            csv_exact[(t, p)] = r
        csv_norm.setdefault((t, norm_name(p)), r)
        if en:
            csv_norm.setdefault((t, norm_name(en)), r)

    tid_to_mlb = {tm["tid"]: (tm["chk"], INV_MLB_ABBR[tm["abbr"]]) for tm in mlb_rosters.MLB_TEAMS}

    rdi_raw = open(MOD_RDI, "rb").read()
    rdi_dec = bytearray(rdblib.crypt_bytes(rdi_raw, rdblib.RDI_KEY))
    fcnt, entries_off, n2i = parse_rdi_layout(rdi_dec)

    patched = {}
    diff_rows = []
    counts = Counter()

    for chk_name in TARGET_CHKS:
        hdr, orig_body = read_chk_rdb(rdi_dec, n2i, entries_off, chk_name)
        buf = bytearray(orig_body)
        n_rec = (len(buf) - REC_HDR) // REC_SZ
        matched = unmatched = 0

        for slot in range(n_rec):
            rec_off = REC_HDR + slot * REC_SZ
            rec = buf[rec_off : rec_off + REC_SZ]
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
                unmatched += 1
                continue
            matched += 1
            lg = "CPBL" if is_cpbl else "MLB"
            is_mlb = not is_cpbl
            counts[f"{lg}_matched"] += 1

            en = (row.get("英文名") or "").strip()
            role_txt = (row.get("一軍角色(主力/替補)") or "").strip()
            old_jersey = rec[0x118]
            new_jersey = a26.parse_num(row["背號"])
            old_apt = rec[0x137] & 0x7F
            new_apt = old_apt
            old_pitches = format_pitches(rec)
            new_pitches = old_pitches
            changed_fields = []

            # 1. Jersey number (+0x118)
            if new_jersey != old_jersey:
                rec[0x118] = new_jersey & 0xFF
                changed_fields.append("jersey")
                counts[f"{lg}_jersey"] += 1

            v72 = int.from_bytes(rec[0x12E:0x137], "little")
            pc = (v72 >> 44) & 0xF
            is_twp = ("二刀流" in role_txt) or ("ohtani" in en.lower())

            # 2. Pitcher role (+0x137 & 0x7F) & pitch repertoire (0x154..0x163)
            if pc == 1 and not is_twp:
                rs = (row.get("投手定位(先發/後援)") or "").strip()
                if "CL" in rs or "CP" in rs or "終結" in rs:
                    new_apt = 0x41
                elif "SP" in rs or "先發" in rs:
                    new_apt = 0x09
                elif "RP" in rs or "後援" in rs:
                    new_apt = 0x21
                if new_apt != old_apt:
                    rec[0x137] = (rec[0x137] & 0x80) | new_apt
                    changed_fields.append("pitcher_role")
                    counts[f"{lg}_pitcher_role"] += 1

                pstr = (row.get("投手具體球種") or "").strip()
                if pstr:
                    lvl_hi = infer_existing_pitch_hi(rec, is_mlb)
                    pitches = a26.parse_pitches(pstr, is_mlb, lvl_hi, slot)
                    old_slice = bytes(rec[0x154:0x164])
                    a26.set_pitch_arsenal(rec, pitches)
                    new_pitches = format_pitches(rec)
                    if bytes(rec[0x154:0x164]) != old_slice:
                        changed_fields.append("pitches")
                        counts[f"{lg}_pitches"] += 1

            if changed_fields:
                buf[rec_off : rec_off + REC_SZ] = rec
                counts[f"{lg}_changed"] += 1
                diff_rows.append({
                    "league": lg,
                    "team": team,
                    "player_name": nm,
                    "en_name": en,
                    "changed_fields": ",".join(changed_fields),
                    "old_jersey": old_jersey,
                    "new_jersey": new_jersey,
                    "csv_role": role_txt,
                    "old_p_role": APT_LABEL.get(old_apt, hex(old_apt)),
                    "new_p_role": APT_LABEL.get(new_apt, hex(new_apt)),
                    "old_pitches": old_pitches,
                    "new_pitches": new_pitches,
                })

        recs_changed = verify_chk_diff_strict(chk_name, orig_body, bytes(buf))
        print(f"  {chk_name}: matched={matched}, unmatched={unmatched}, changed_recs={recs_changed}, unauthorized=0")
        patched[chk_name] = (hdr, bytes(buf))

    # Backup RES00.RDI
    bak_path = MOD_RDI + f".bak_before_v2rpj_{int(time.time())}"
    shutil.copy2(MOD_RDI, bak_path)
    print(f"\nBacked up RES00.RDI -> {bak_path}")

    write_chks_to_mod(rdi_dec, n2i, entries_off, patched)
    open(MOD_RDI, "wb").write(rdblib.crypt_bytes(bytes(rdi_dec), rdblib.RDI_KEY))

    rdb_sz = os.path.getsize(MOD_RDB)
    overflow = check_overflow(rdi_dec, fcnt, entries_off)
    print(f"RES10.RDB size: {rdb_sz:,} bytes ({rdb_sz / (1024**3):.3f} GiB), overflow={overflow}")
    assert overflow == 0, f"OVERFLOW: {overflow}"
    assert rdb_sz < 5 * (1024**3), f"RDB > 5GB: {rdb_sz}"

    # Round-trip readback & NoKind check
    rdi_check = rdblib.crypt_bytes(open(MOD_RDI, "rb").read(), rdblib.RDI_KEY)
    _, entries_off2, n2i2 = parse_rdi_layout(rdi_check)
    nokind_cnt = 0
    for chk_name in TARGET_CHKS:
        _, rb_body = read_chk_rdb(rdi_check, n2i2, entries_off2, chk_name)
        assert rb_body == patched[chk_name][1], f"{chk_name}: round-trip mismatch!"
        n_rec = (len(rb_body) - REC_HDR) // REC_SZ
        for s in range(n_rec):
            base = REC_HDR + s * REC_SZ
            for soff in PITCH_SLOTS:
                if rb_body[base + soff] == 0:
                    nokind_cnt += 1
        print(f"  {chk_name}: round-trip 100% identical")
    print(f"NoKind (pid==0) count across all 3 CHKs: {nokind_cnt}")
    assert nokind_cnt == 0, f"NoKind detected: {nokind_cnt}"

    # Write diff CSV
    with open(DIFF_CSV_PATH, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=[
            "league", "team", "player_name", "en_name", "changed_fields",
            "old_jersey", "new_jersey", "csv_role",
            "old_p_role", "new_p_role", "old_pitches", "new_pitches",
        ])
        w.writeheader()
        w.writerows(diff_rows)
    print(f"Wrote diff CSV ({len(diff_rows)} rows) -> {DIFF_CSV_PATH}")

    print("\n=== COUNTS ===")
    for k in sorted(counts):
        print(f"  {k}: {counts[k]}")

    print("\n=== CPBL CHANGES (ALL) ===")
    for r in diff_rows:
        if r["league"] == "CPBL" and ("jersey" in r["changed_fields"] or "pitcher_role" in r["changed_fields"]):
            print(f"  [{r['team']}] {r['player_name']}: {r['changed_fields']} | #{r['old_jersey']}->{r['new_jersey']} | {r['old_p_role']}->{r['new_p_role']} | {r['old_pitches']} -> {r['new_pitches']}")

    print("\n=== MLB KEY CHANGES (jersey / pitcher_role, sample 20) ===")
    mlb_key = [r for r in diff_rows if r["league"] == "MLB" and ("jersey" in r["changed_fields"] or "pitcher_role" in r["changed_fields"])]
    for r in mlb_key[:20]:
        print(f"  [{r['team']}] {r['player_name']}: {r['changed_fields']} | #{r['old_jersey']}->{r['new_jersey']} | {r['old_p_role']}->{r['new_p_role']} | {r['old_pitches']} -> {r['new_pitches']}")

    print("\n=== POST-RUN PROTECTED FILE MD5 ===")
    for p in PROTECTED_FILES:
        m = md5_file(p)
        ok = (m == pre_md5[p])
        print(f"  {os.path.basename(p)}: {m} ({'OK' if ok else 'CHANGED!'})")
        assert ok, f"PROTECTED FILE CHANGED: {p}"

    print(f"\nDONE in {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
