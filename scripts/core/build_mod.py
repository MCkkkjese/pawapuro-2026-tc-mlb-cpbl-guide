#!/usr/bin/env python3
"""
Build the S2Arm-compatible Traditional Chinese Mod for Pawapuro 2026-2027 (01007E8023F36000 v1.1.0).
Outputs:
  <MOD_DIR>/romfs/cdvdroot/RES00.RDI
  <MOD_DIR>/romfs/cdvdroot/RES10.RDB
  <MOD_DIR>/exefs/pawapuro2026_zhtw.pchtxt
And validates the .pchtxt directly against S2Arm's own cpatch.py parser!
"""
import json
import os
import struct
import sys

WORK_DIR = "/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/pawapuro2026/work"
MAIN_PATH = "/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/pawapuro2026/exefs/main"
MOD_DIR = "/Volumes/威中Mac/Switch模擬器相關/漢化遊戲/實況野球2026-2027_繁中Mod"

sys.path.insert(0, WORK_DIR)
import font_patch
import rdblib

RODATA_JSON = os.path.join(WORK_DIR, "rodata_jp_all.json")
TRANS_JSON = os.path.join(WORK_DIR, "translations_zhtw.json")
REMAP_JSON = os.path.join(WORK_DIR, "tc_remap.json")

# S2Arm cpatch.c uses static char line[65536]; keep each section's cpatch.tsv data_writes < 54,000 bytes
MAX_CPATCH_LINE_BYTES = 54000
MAX_SECTIONS = 55


def load_native_cps() -> set[int]:
    rdi = rdblib.RdiIndex()
    _, body = rdi.read_chk("COMMON_FONT.CHK")
    pos = body.find(b"UNCDFONT")
    cnt = struct.unpack_from("<I", body, pos + 16)[0]
    return {struct.unpack_from("<I", body, pos + 32 + k * 12)[0] for k in range(cnt)}


def main():
    ro_data = json.load(open(RODATA_JSON, encoding="utf-8"))
    info = ro_data["info"]
    bid = info["bid"]
    dyn_hi_fo = info["dyn_hi_fo"]
    trans = json.load(open(TRANS_JSON, encoding="utf-8"))

    # 1. Verify all needed Traditional Chinese characters are covered by native font or tc_remap.json
    native_cps = load_native_cps()
    remap = json.load(open(REMAP_JSON, encoding="utf-8")) if os.path.exists(REMAP_JSON) else {}
    all_tc_chars = {c for v in trans.values() for c in v if 0x4E00 <= ord(c) <= 0x9FFF}
    uncovered = sorted(c for c in all_tc_chars if ord(c) not in native_cps and c not in remap)
    romfs_cdvd = os.path.join(MOD_DIR, "romfs", "cdvdroot")
    if uncovered or not os.path.exists(os.path.join(romfs_cdvd, "RES00.RDI")) or not os.path.exists(os.path.join(romfs_cdvd, "RES10.RDB")):
        print(f"Rebuilding fonts (uncovered TC chars: {len(uncovered)}: {''.join(uncovered)})...")
        font_patch.build_fonts(romfs_cdvd, extra_tc_chars="".join(uncovered))
        remap = json.load(open(REMAP_JSON, encoding="utf-8"))

    # 2. Match strings in rodata_jp_all.json & verify against exefs/main
    with open(MAIN_PATH, "rb") as f:
        main_bytes = f.read()

    patches = []  # (va, orig_bytes, new_bytes, jp, zh)
    skipped_long = []
    skipped_same = 0
    matched_keys = set()

    for item in ro_data["strings"]:
        jp = item["jp"]
        if jp not in trans:
            continue
        zh = trans[jp]
        matched_keys.add(jp)
        fo = item["fo"]
        va = item["va"]
        orig_len = item["len"]
        assert fo >= dyn_hi_fo, f"Safety violation: {hex(fo)} < DYN_HI {hex(dyn_hi_fo)}"

        # Apply glyph remap for missing TC characters
        zh_encoded_str = "".join(remap.get(c, c) for c in zh)
        new_raw = zh_encoded_str.encode("utf-8")
        if len(new_raw) > orig_len:
            skipped_long.append((jp, zh, orig_len, len(new_raw)))
            continue

        orig_raw = main_bytes[fo : fo + orig_len]
        assert orig_raw.decode("utf-8") == jp, f"Byte mismatch at {hex(fo)}"

        # Pad with NULs up to orig_len (only need to write up to max(len(new_raw)+1, orig_len),
        # writing full orig_len ensures no trailing Japanese bytes ever remain)
        padded = new_raw + b"\x00" * (orig_len - len(new_raw))
        if padded == orig_raw:
            skipped_same += 1
            continue

        # Trim identical prefix/suffix bytes to save cpatch.tsv line budget!
        l = 0
        while l < orig_len and padded[l] == orig_raw[l]:
            l += 1
        r = orig_len
        while r > l and padded[r - 1] == orig_raw[r - 1]:
            r -= 1
        patches.append((va + l, orig_raw[l:r], padded[l:r], jp, zh))

    unmatched_keys = sorted(set(trans.keys()) - matched_keys)
    print(f"\nTranslation match summary:")
    print(f"  Dictionary entries: {len(trans)}")
    print(f"  Matched in .rodata: {len(matched_keys)} (unmatched: {len(unmatched_keys)})")
    print(f"  Skipped (identical after remap): {skipped_same}")
    print(f"  Skipped (UTF-8 longer than original): {len(skipped_long)}")
    for jp, zh, olen, nlen in skipped_long[:10]:
        print(f"    TOO LONG ({nlen}B > {olen}B): {jp!r} -> {zh!r}")
    if unmatched_keys:
        print(f"  Unmatched keys (first 10): {unmatched_keys[:10]}")

    # 3. Split patches into S2Arm-safe @enabled sections (each < MAX_CPATCH_LINE_BYTES in cpatch.tsv)
    patches.sort(key=lambda x: x[0])
    sections = []
    cur_sec = []
    cur_line_bytes = 256  # overhead for TSV columns
    for p in patches:
        va, ob, nb, jp, zh = p
        # In cpatch.tsv: "<hex_off>:<orig_hex>:<new_hex> "
        entry_cost = len(f"{va:x}") + 1 + len(ob) * 2 + 1 + len(nb) * 2 + 1
        if cur_sec and cur_line_bytes + entry_cost > MAX_CPATCH_LINE_BYTES:
            sections.append((cur_sec, cur_line_bytes))
            cur_sec = []
            cur_line_bytes = 256
        cur_sec.append(p)
        cur_line_bytes += entry_cost
    if cur_sec:
        sections.append((cur_sec, cur_line_bytes))

    assert len(sections) <= MAX_SECTIONS, f"Too many sections ({len(sections)} > {MAX_SECTIONS}) for S2Arm!"
    print(f"  Generated {len(patches)} byte-patches across {len(sections)} S2Arm-safe pchtxt section(s)")
    for idx, (sec, sz) in enumerate(sections, 1):
        print(f"    Section {idx:02d}: {len(sec)} strings, est. cpatch.tsv line = {sz:,d} / 65,536 bytes")

    # 4. Write separate exefs/pawapuro2026_zhtw_XX.pchtxt files!
    # CRITICAL: S2Arm cpatch.py merges all @enabled sections in the SAME .pchtxt file into ONE cpatch.tsv line!
    # Writing each section as its own .pchtxt guarantees every cpatch.tsv line stays < 54 KB (safe for both
    # caps_policy.py csv.field_size_limit=128KB and cpatch.c fgets buffer=64KB)!
    exefs_dir = os.path.join(MOD_DIR, "exefs")
    os.makedirs(exefs_dir, exist_ok=True)
    # Remove any old .pchtxt files first
    for old_f in os.listdir(exefs_dir):
        if old_f.endswith(".pchtxt"):
            os.remove(os.path.join(exefs_dir, old_f))

    sys.path.insert(0, "/Applications/S2Arm.app/Contents/Resources/Engine/pack")
    import cpatch

    total_writes = 0
    for idx, (sec, est_sz) in enumerate(sections, 1):
        pchtxt_path = os.path.join(exefs_dir, f"pawapuro2026_zhtw_{idx:02d}.pchtxt")
        lines = [
            f"@nsobid-{bid}",
            "@flag offset_shift 0x100",
            "",
            f"// 實況野球2026-2027 繁體中文介面 Part {idx:02d}",
            "@enabled",
        ]
        for va, ob, nb, jp, zh in sec:
            lines.append(f"{va:08X} {nb.hex().upper()}")
        lines.append("")
        lines.append("@stop")
        pchtxt_text = "\n".join(lines) + "\n"
        with open(pchtxt_path, "w", encoding="utf-8") as f:
            f.write(pchtxt_text)

        # Validate each file directly with S2Arm's own cpatch.parse_pchtxt!
        parsed_bid, parsed_secs = cpatch.parse_pchtxt(pchtxt_text)
        assert parsed_bid == bid, f"BID mismatch: {parsed_bid} != {bid}"
        assert len(parsed_secs) == 1
        assert not parsed_secs[0]["bad"], f"S2Arm cpatch rejected {pchtxt_path}: {parsed_secs[0]['bad']}"
        assert parsed_secs[0]["enabled"] is True
        total_writes += len(parsed_secs[0]["writes"])

    print(f"Wrote {len(sections)} separate .pchtxt files into {exefs_dir}")
    print(f"S2Arm cpatch.py validation PASSED! ({len(sections)} files, {total_writes} writes, max line < 54 KB, 0 errors)")


if __name__ == "__main__":
    main()
