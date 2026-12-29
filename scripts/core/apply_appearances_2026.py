#!/usr/bin/env python3
"""
apply_appearances_2026.py — 將 2026_cpbl_mlb_players_code1_code2_tier.csv 的
球員外觀（代碼 1: +0x11E 高 4 位元膚色、代碼 2: +0x1C0..+0x1D3 face20）
寫入 live S2Arm_Stadium_Mod 的 SEN_SCS.CHK / SEN_OB.CHK / SEN_JPN.CHK。

安全保證：
- 僅修改 +0x11E 高 4 位元（保留低 4 位元投打習慣）與 +0x1C0..+0x1D3（face20）。
- 絕不觸碰 main.patched.bin、Music_Ouen.bnk/pck、球場 CHK、姓名、背號、守位、能力、應援曲。
- 修改前自動備份 RES00.RDI。
- 寫回前執行逐位元組 diff 驗證（確認僅允許區域有變更）。
"""
import argparse
import csv
import hashlib
import os
import shutil
import struct
import sys
import time
import unicodedata
import zlib
from collections import Counter

WORK_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, WORK_DIR)

import mlb_rosters
import rdblib

DEFAULT_CSV_PATH = "/Users/wayne/Downloads/2026_cpbl_mlb_players_code1_code2_tier.csv"
DEFAULT_DIFF_CSV = "/Volumes/威中Mac/實況野球2026/data_2026/appearance_diff_v2.csv"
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


def s6(v: int) -> int:
    """Clamp signed offset to 6-bit two's complement (-32..31)."""
    return max(-32, min(31, int(v))) & 0x3F


def unpack_s6(bits: int) -> int:
    bits &= 0x3F
    return bits - 64 if bits >= 32 else bits


def pack_face20(
    *,
    fixed_head_id: int = 0,
    face_cat: int = 0,       # w0[19..20]  0..2
    off_a: int = 0,          # w0[32..37]  signed -32..31
    off_b: int = 0,          # w0[38..43]  signed -32..31
    off_c: int = 0,          # w0[44..49]  signed -32..31
    off_d: int = 0,          # w0[50..55]  signed -32..31
    eye_shape: int = 16,     # w1[32..39]  1..64
    eye_color: int = 0,      # w1[0..5] & w2[14..19]  0..17 (0=黑瞳)
    hair_style: int = 21,    # w1[47..54]  1..127
    hair_color: int = 1,     # w1[12..17] & w2[20..25]  0..17 (1=深黑棕)
    brow_shape: int = 6,     # w1[55..61]  0..69 (58=特殊不可調色)
    brow_color: int = 0,     # w1[18..23]  0..17 (0=黑眉)
    beard_id: int = 0,       # w1[40..46]  0..40 (0=無鬍子)
    beard_color: int = 0,    # w1[6..11]   0..17 (beard_id==0 時自動清 0)
    glasses_id: int = 0,     # w2[4..9]    0..16 (0=無眼鏡)
    glasses_col1: int = 0,   # w1[24..29]  0..7  (glasses_id==0 時自動清 0)
    glasses_col2: int = 0,   # w2[26..31]  0..7  (glasses_id==0 時自動清 0)
) -> bytes:
    if fixed_head_id != 0:
        return struct.pack("<QQI", fixed_head_id & 0xFFFF, 0, 0)

    if eye_shape == 0:
        eye_color = 0
    if brow_shape == 58:
        brow_color = 0
    if beard_id == 0:
        beard_color = 0
    if glasses_id == 0:
        glasses_col1 = 0
        glasses_col2 = 0

    w0 = (
        ((face_cat & 0x3) << 19)
        | (s6(off_a) << 32)
        | (s6(off_b) << 38)
        | (s6(off_c) << 44)
        | (s6(off_d) << 50)
    )
    w1 = (
        (eye_color & 0x3F)
        | ((beard_color & 0x3F) << 6)
        | ((hair_color & 0x3F) << 12)
        | ((brow_color & 0x3F) << 18)
        | ((glasses_col1 & 0x3F) << 24)
        | ((eye_shape & 0xFF) << 32)
        | ((beard_id & 0x7F) << 40)
        | ((hair_style & 0xFF) << 47)
        | ((brow_shape & 0x7F) << 55)
    )
    w2 = (
        ((glasses_id & 0x3F) << 4)
        | ((eye_color & 0x3F) << 14)
        | ((hair_color & 0x3F) << 20)
        | ((glasses_col2 & 0x3F) << 26)
    )
    return struct.pack("<QQI", w0, w1, w2)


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


def normalize_asian_appearance(row: dict):
    """回傳正規化後的欄位 dict 與修改明細 list。"""
    skin = int(row["skin_code"])
    fh = int(row["fixed_head_id"])
    beard_id = int(row["beard_id"])
    beard_color = int(row["beard_color"])
    hair_style = int(row["hair_style"])
    hair_color = int(row["hair_color"])
    eye_shape = int(row["eye_shape"])
    eye_color = int(row["eye_color"])
    brow_shape = int(row["brow_shape"])
    brow_color = int(row["brow_color"])
    glasses_id = int(row["glasses_id"])
    glasses_col1 = int(row["glasses_col1"])
    glasses_col2 = int(row["glasses_col2"])

    fixes = []
    if fh == 0:
        is_asian_desc = "亞裔" in (row.get("appearance_desc") or "")
        is_asian = (skin == 0) or is_asian_desc
        if is_asian and hair_color in (0, 1):
            if beard_id != 0 and beard_color > 1:
                fixes.append(f"beard_color {beard_color}->{hair_color}")
                beard_color = hair_color
        if skin == 0:
            if eye_color != 0:
                fixes.append(f"eye_color {eye_color}->0")
                eye_color = 0
            if hair_color in (0, 1) and brow_shape != 58 and brow_color > 1:
                fixes.append(f"brow_color {brow_color}->{hair_color}")
                brow_color = hair_color

    return {
        "skin_code": skin,
        "fixed_head_id": fh,
        "beard_id": beard_id,
        "beard_color": beard_color,
        "hair_style": hair_style,
        "hair_color": hair_color,
        "eye_shape": eye_shape,
        "eye_color": eye_color,
        "brow_shape": brow_shape,
        "brow_color": brow_color,
        "glasses_id": glasses_id,
        "glasses_col1": glasses_col1,
        "glasses_col2": glasses_col2,
    }, fixes


def verify_chk_diff(chk_name: str, orig: bytes, mod: bytes):
    """確認除 +0x11E 高 4 位元與 +0x1C0..+0x1D3 外，0 byte 被更動。"""
    assert len(orig) == len(mod), f"{chk_name}: length mismatch {len(orig)} != {len(mod)}"
    bad_offsets = []
    low_nibble_changed = 0
    skin_changed = 0
    face_changed = 0
    n_rec = (len(orig) - REC_HDR) // REC_SZ

    # Header diff check
    for i in range(REC_HDR):
        if orig[i] != mod[i]:
            bad_offsets.append(i)

    for s in range(n_rec):
        base = REC_HDR + s * REC_SZ
        for rel in range(REC_SZ):
            a = orig[base + rel]
            b = mod[base + rel]
            if a == b:
                continue
            if rel == 0x11E:
                if (a & 0x0F) != (b & 0x0F):
                    low_nibble_changed += 1
                    bad_offsets.append(base + rel)
                else:
                    skin_changed += 1
            elif 0x1C0 <= rel < 0x1D4:
                pass
            else:
                bad_offsets.append(base + rel)
        if orig[base + 0x1C0 : base + 0x1D4] != mod[base + 0x1C0 : base + 0x1D4]:
            face_changed += 1

    # Trailing bytes diff check
    tail_start = REC_HDR + n_rec * REC_SZ
    for i in range(tail_start, len(orig)):
        if orig[i] != mod[i]:
            bad_offsets.append(i)

    assert low_nibble_changed == 0, f"{chk_name}: {low_nibble_changed} low-nibble throw/bat changes!"
    assert not bad_offsets, f"{chk_name}: {len(bad_offsets)} unauthorized byte changes! first={bad_offsets[:10]}"
    return skin_changed, face_changed


def unpack_face20(rec: bytes) -> dict:
    w0, w1, w2 = struct.unpack_from("<QQI", rec, 0x1C0)
    fh = w0 & 0xFFFF
    if fh != 0:
        return {
            "fixed_head_id": fh,
            "beard_id": 0, "beard_color": 0,
            "hair_style": 0, "hair_color": 0,
            "eye_shape": 0, "eye_color": 0,
            "brow_shape": 0, "brow_color": 0,
            "glasses_id": 0, "glasses_col1": 0, "glasses_col2": 0,
        }
    return {
        "fixed_head_id": 0,
        "eye_color": w1 & 0x3F,
        "beard_color": (w1 >> 6) & 0x3F,
        "hair_color": (w1 >> 12) & 0x3F,
        "brow_color": (w1 >> 18) & 0x3F,
        "glasses_col1": (w1 >> 24) & 0x3F,
        "eye_shape": (w1 >> 32) & 0xFF,
        "beard_id": (w1 >> 40) & 0x7F,
        "hair_style": (w1 >> 47) & 0xFF,
        "brow_shape": (w1 >> 55) & 0x7F,
        "glasses_id": (w2 >> 4) & 0x3F,
        "glasses_col2": (w2 >> 26) & 0x3F,
    }


def fmt_app_summary(d: dict) -> str:
    if d["fixed_head_id"] != 0:
        return f"skin={d['skin_code']} fixed_head={d['fixed_head_id']}"
    return (
        f"skin={d['skin_code']} hair={d['hair_style']}/{d['hair_color']} "
        f"beard={d['beard_id']}/{d['beard_color']} eye={d['eye_shape']}/{d['eye_color']} "
        f"brow={d['brow_shape']}/{d['brow_color']} gls={d['glasses_id']}/{d['glasses_col1']}/{d['glasses_col2']}"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", default=DEFAULT_CSV_PATH, help="Input appearance CSV path")
    parser.add_argument("--diff-csv", default="", help="Optional output diff CSV path")
    parser.add_argument("--dry-run", action="store_true", help="Do not modify RES00.RDI / RES10.RDB")
    args = parser.parse_args()

    t0 = time.time()
    print("=== PRE-RUN PROTECTED FILE MD5 ===")
    pre_md5 = {}
    for p in PROTECTED_FILES:
        m = md5_file(p)
        pre_md5[p] = m
        print(f"  {os.path.basename(p)}: {m}")

    # Load CSV
    with open(args.csv, "r", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    print(f"\nLoaded {len(rows)} CSV rows from {args.csv}")

    csv_by_exact = {}
    csv_by_norm = {}
    dup_tn_diffs = []
    for r in rows:
        t = r["team_abbr"].strip()
        p = r["player_name"].strip()
        en = r["en_name"].strip()
        key = (t, p)
        if key in csv_by_exact:
            prev = csv_by_exact[key]
            app_cols = ["skin_code", "fixed_head_id", "beard_id", "beard_color", "hair_style", "hair_color",
                        "eye_shape", "eye_color", "brow_shape", "brow_color", "glasses_id", "glasses_col1", "glasses_col2"]
            diffs = [(c, prev[c], r[c]) for c in app_cols if prev[c] != r[c]]
            if diffs:
                dup_tn_diffs.append((key, diffs))
            continue  # keep first occurrence
        csv_by_exact[key] = r
        csv_by_norm.setdefault((t, norm_name(p)), r)
        if en:
            csv_by_norm.setdefault((t, norm_name(en)), r)

    if dup_tn_diffs:
        print(f"  Note: {len(dup_tn_diffs)} duplicate (team, name) rows differ in appearance: {dup_tn_diffs}")
    else:
        print("  Duplicate (team, name) rows in CSV have 0 appearance differences (keeping first).")

    tid_to_mlb = {tm["tid"]: (tm["chk"], INV_MLB_ABBR[tm["abbr"]]) for tm in mlb_rosters.MLB_TEAMS}

    # Read RDI
    rdi_raw = open(MOD_RDI, "rb").read()
    rdi_dec = bytearray(rdblib.crypt_bytes(rdi_raw, rdblib.RDI_KEY))
    fcnt, entries_off, n2i = parse_rdi_layout(rdi_dec)

    patched = {}
    total_asian_fixes = []
    preserved_existing_fh = []
    cpbl_foreign_skins = []
    cpbl_native_bad_skins = []
    diff_rows = []
    field_chg_counts = Counter()
    league_chg_counts = Counter()
    league_match_counts = Counter()
    total_matched = total_unmatched = 0
    track_fields = [
        "skin_code", "fixed_head_id",
        "beard_id", "beard_color",
        "hair_style", "hair_color",
        "eye_shape", "eye_color",
        "brow_shape", "brow_color",
        "glasses_id", "glasses_col1", "glasses_col2",
    ]

    print("\n=== APPLYING APPEARANCES ===")
    for chk_name in TARGET_CHKS:
        hdr, orig_body = read_chk_rdb(rdi_dec, n2i, entries_off, chk_name)
        buf = bytearray(orig_body)
        n_rec = (len(buf) - REC_HDR) // REC_SZ

        exact_m = norm_m = unmatched = skipped_fh = 0
        unmatched_list = []

        for slot in range(n_rec):
            rec_off = REC_HDR + slot * REC_SZ
            rec = buf[rec_off : rec_off + REC_SZ]

            # Determine managed team (exactly matching apply_2026_csv_rosters.py)
            team = None
            is_cpbl = False
            if chk_name == "SEN_SCS.CHK":
                for zh, (s0, s1) in CPBL_SLOTS.items():
                    if s0 <= slot < s1:
                        team = zh
                        is_cpbl = True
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
            row = csv_by_exact.get((team, nm))
            if row is not None:
                exact_m += 1
            else:
                row = csv_by_norm.get((team, norm_name(nm)))
                if row is not None:
                    norm_m += 1
                else:
                    unmatched += 1
                    unmatched_list.append((slot, team, nm))
                    continue

            app, fixes = normalize_asian_appearance(row)
            if fixes:
                total_asian_fixes.append((chk_name, slot, team, nm, fixes))

            # Check CPBL unexpected skin_code
            if is_cpbl and app["skin_code"] not in (0, 5):
                en = (row.get("en_name") or "").strip()
                if en and all(ord(c) < 128 for c in en):
                    cpbl_foreign_skins.append((team, nm, en, app["skin_code"]))
                else:
                    cpbl_native_bad_skins.append((team, nm, en, app["skin_code"]))

            # Preserve existing fixed_head_id if CSV doesn't set one
            existing_w0, existing_w1, existing_w2 = struct.unpack_from("<QQI", rec, 0x1C0)
            existing_fh = existing_w0 & 0xFFFF
            if existing_fh != 0 and app["fixed_head_id"] == 0:
                preserved_existing_fh.append((chk_name, slot, team, nm, existing_fh))
                skipped_fh += 1
                continue

            # Preserve existing face_cat & signed offsets A..D when free-form
            if app["fixed_head_id"] == 0 and existing_fh == 0:
                face_cat = (existing_w0 >> 19) & 0x3
                off_a = unpack_s6(existing_w0 >> 32)
                off_b = unpack_s6(existing_w0 >> 38)
                off_c = unpack_s6(existing_w0 >> 44)
                off_d = unpack_s6(existing_w0 >> 50)
            else:
                face_cat = off_a = off_b = off_c = off_d = 0

            new_face20 = pack_face20(
                fixed_head_id=app["fixed_head_id"],
                face_cat=face_cat,
                off_a=off_a,
                off_b=off_b,
                off_c=off_c,
                off_d=off_d,
                eye_shape=app["eye_shape"],
                eye_color=app["eye_color"],
                hair_style=app["hair_style"],
                hair_color=app["hair_color"],
                brow_shape=app["brow_shape"],
                brow_color=app["brow_color"],
                beard_id=app["beard_id"],
                beard_color=app["beard_color"],
                glasses_id=app["glasses_id"],
                glasses_col1=app["glasses_col1"],
                glasses_col2=app["glasses_col2"],
            )

            # Write ONLY +0x11E high nibble (preserve low nibble throw/bat!) & +0x1C0..+0x1D3
            old_skin = (rec[0x11E] >> 4) & 0x0F
            old_app = {"skin_code": old_skin, **unpack_face20(rec)}
            rec[0x11E] = ((app["skin_code"] & 0x0F) << 4) | (rec[0x11E] & 0x0F)
            rec[0x1C0:0x1D4] = new_face20
            new_app = {"skin_code": app["skin_code"], **unpack_face20(rec)}
            buf[rec_off : rec_off + REC_SZ] = rec

            lg = "CPBL" if is_cpbl else "MLB"
            league_match_counts[lg] += 1
            changed_fields = [k for k in track_fields if old_app[k] != new_app[k]]
            if changed_fields:
                league_chg_counts[lg] += 1
                for k in changed_fields:
                    field_chg_counts[k] += 1
                diff_rows.append({
                    "league": lg,
                    "team": team,
                    "player_name": nm,
                    "changed_fields": ",".join(changed_fields),
                    "old_summary": fmt_app_summary(old_app),
                    "new_summary": fmt_app_summary(new_app),
                })

        total_matched += exact_m + norm_m
        total_unmatched += unmatched
        skin_chg, face_chg = verify_chk_diff(chk_name, orig_body, bytes(buf))
        print(
            f"  {chk_name:11s}: matched={exact_m + norm_m} (exact={exact_m}, norm={norm_m}), "
            f"unmatched={unmatched}, preserved_fh={skipped_fh} | "
            f"diff: skin_hi_nibble={skin_chg}, face20={face_chg}, unauthorized=0, low_nibble_chg=0"
        )
        if unmatched_list:
            print(f"    UNMATCHED: {unmatched_list}")
        patched[chk_name] = (hdr, bytes(buf))

    print(f"\n=== APPEARANCE DIFF SUMMARY ===")
    print(f"  Total matched={total_matched}, changed={len(diff_rows)}, unmatched={total_unmatched}")
    print(f"  By league matched: MLB={league_match_counts['MLB']}, CPBL={league_match_counts['CPBL']}")
    print(f"  By league changed: MLB={league_chg_counts['MLB']}, CPBL={league_chg_counts['CPBL']}")
    print(f"  Field change counts: {dict(field_chg_counts.most_common())}")
    if args.diff_csv:
        os.makedirs(os.path.dirname(args.diff_csv), exist_ok=True)
        with open(args.diff_csv, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["league", "team", "player_name", "changed_fields", "old_summary", "new_summary"])
            w.writeheader()
            w.writerows(diff_rows)
        print(f"  Wrote diff CSV: {args.diff_csv} ({len(diff_rows)} rows)")

    print(f"\n=== ASIAN PLAYER NORMALIZATION ({len(total_asian_fixes)} matched players fixed) ===")
    for chk_name, slot, team, nm, fixes in total_asian_fixes:
        print(f"  [{chk_name}:{slot}] {team} {nm}: {', '.join(fixes)}")
    print(f"  CPBL native unexpected skin_code (not 0/5): {len(cpbl_native_bad_skins)} {cpbl_native_bad_skins}")
    print(f"  CPBL foreign players with skin_code not 0/5: {len(cpbl_foreign_skins)}")
    print(f"  Preserved existing fixed_head_id (CSV=0): {len(preserved_existing_fh)} {preserved_existing_fh}")

    if args.dry_run:
        print("\n[DRY-RUN] No files written.")
        return

    # Backup RES00.RDI before modifying
    bak_path = MOD_RDI + f".bak_before_appearances_{int(time.time())}"
    shutil.copy2(MOD_RDI, bak_path)
    print(f"\nBacked up RES00.RDI -> {os.path.basename(bak_path)}")

    # Write updated CHKs to RES10.RDB and update RES00.RDI atomically
    write_chks_to_mod(rdi_dec, n2i, entries_off, patched)
    tmp_rdi = MOD_RDI + ".tmp"
    with open(tmp_rdi, "wb") as f:
        f.write(rdblib.crypt_bytes(bytes(rdi_dec), rdblib.RDI_KEY))
    os.replace(tmp_rdi, MOD_RDI)

    # Verify RDB size & overflow
    rdb_bytes = os.path.getsize(MOD_RDB)
    rdb_gib = rdb_bytes / (1024 ** 3)
    overflow = check_overflow(rdi_dec, fcnt, entries_off)
    print(f"RES10.RDB size: {rdb_bytes:,} bytes ({rdb_gib:.3f} GiB), overflow={overflow}")
    assert overflow == 0, f"RDB overflow detected: {overflow}"

    # Verify round-trip readback from live RDB/RDI
    rdi_check = rdblib.crypt_bytes(open(MOD_RDI, "rb").read(), rdblib.RDI_KEY)
    fcnt2, entries_off2, n2i2 = parse_rdi_layout(rdi_check)
    for chk_name, (_, expected_body) in patched.items():
        _, actual_body = read_chk_rdb(rdi_check, n2i2, entries_off2, chk_name)
        assert actual_body == expected_body, f"{chk_name}: round-trip readback mismatch!"
    print("Round-trip readback check: 3/3 CHKs match 100%.")

    # Verify protected files untouched
    print("\n=== POST-RUN PROTECTED FILE MD5 ===")
    for p in PROTECTED_FILES:
        m = md5_file(p)
        assert m == pre_md5[p], f"PROTECTED FILE CHANGED: {p}!"
        print(f"  {os.path.basename(p)}: {m} (UNCHANGED)")

    print(f"\nDone in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
