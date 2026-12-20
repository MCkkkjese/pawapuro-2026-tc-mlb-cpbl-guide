#!/usr/bin/env python3
"""Scan Pawapuro 2026-2027 exefs/main .rodata for safe in-place translatable Japanese strings."""
import json
import os
import re
import struct

MAIN_PATH = "/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/pawapuro2026/exefs/main"
OUT_DIR = "/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/pawapuro2026/work"


def parse_nso_and_dyn_hi(data: bytes):
    assert data[:4] == b"NSO0"
    flags = struct.unpack_from("<I", data, 0x0C)[0]
    assert flags == 0, f"Expected uncompressed NSO0, got flags={hex(flags)}"
    text_fo, text_va, text_sz = struct.unpack_from("<III", data, 0x10)
    ro_fo, ro_va, ro_sz = struct.unpack_from("<III", data, 0x20)
    data_fo, data_va, data_sz = struct.unpack_from("<III", data, 0x30)
    bid = data[0x40:0x60].hex().upper().rstrip("0")
    if len(bid) % 2:
        bid += "0"

    def va2fo(va: int) -> int:
        if text_va <= va < text_va + text_sz:
            return text_fo + (va - text_va)
        if ro_va <= va < ro_va + ro_sz:
            return ro_fo + (va - ro_va)
        if data_va <= va < data_va + data_sz:
            return data_fo + (va - data_va)
        raise ValueError(f"VA {hex(va)} out of range")

    # Find MOD0 -> .dynamic -> DT_STRTAB & DT_STRSZ
    mod0_rel = struct.unpack_from("<I", data, text_fo + 4)[0]
    mod0_va = text_va + mod0_rel
    mod0_fo = va2fo(mod0_va)
    assert data[mod0_fo : mod0_fo + 4] == b"MOD0", f"MOD0 not found at {hex(mod0_fo)}"
    dyn_rel = struct.unpack_from("<i", data, mod0_fo + 4)[0]
    dyn_va = mod0_va + dyn_rel

    dyn_fo = va2fo(dyn_va)
    dt_strtab = dt_strsz = dt_rela = dt_relasz = 0
    pos = dyn_fo
    while True:
        tag, val = struct.unpack_from("<qQ", data, pos)
        pos += 16
        if tag == 0:
            break
        if tag == 5:
            dt_strtab = val
        elif tag == 10:
            dt_strsz = val
        elif tag == 7:
            dt_rela = val
        elif tag == 8:
            dt_relasz = val

    dyn_hi_va = dt_strtab + dt_strsz
    dyn_hi_fo = va2fo(dyn_hi_va)
    return {
        "bid": bid,
        "text": (text_fo, text_va, text_sz),
        "ro": (ro_fo, ro_va, ro_sz),
        "data": (data_fo, data_va, data_sz),
        "dt_rela_va": dt_rela,
        "dt_relasz": dt_relasz,
        "dt_strtab_va": dt_strtab,
        "dt_strsz": dt_strsz,
        "dyn_hi_va": dyn_hi_va,
        "dyn_hi_fo": dyn_hi_fo,
    }


def is_japanese_ui_string(s: str) -> bool:
    if not s or len(s) > 400:
        return False
    # Reject control characters other than \n \r \t
    for c in s:
        o = ord(c)
        if o < 0x20 and c not in "\n\r\t":
            return False
        if 0x7F <= o < 0xA0:
            return False
    # Must contain Hiragana, Katakana, or CJK
    has_jp = any(
        (0x3040 <= ord(c) <= 0x30FF) or (0x4E00 <= ord(c) <= 0x9FFF)
        for c in s
    )
    if not has_jp:
        return False
    # Reject obvious binary garbage: only allow standard printable ASCII + CJK/Kana/Fullwidth/Symbols
    for c in s:
        o = ord(c)
        ok = (
            (0x09 <= o <= 0x0D)
            or (0x20 <= o <= 0x7E)
            or (0x00A0 <= o <= 0x024F)
            or (0x2000 <= o <= 0x27BF)
            or (0x3000 <= o <= 0x30FF)
            or (0x31F0 <= o <= 0x33FF)
            or (0x4E00 <= o <= 0x9FFF)
            or (0xFF00 <= o <= 0xFFEF)
        )
        if not ok:
            return False
    return True


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(MAIN_PATH, "rb") as f:
        data = f.read()
    info = parse_nso_and_dyn_hi(data)
    print("NSO Info:")
    for k, v in info.items():
        print(f"  {k}: {hex(v) if isinstance(v, int) else v}")

    ro_fo, ro_va, ro_sz = info["ro"]
    ro_end = ro_fo + ro_sz
    start_fo = max(ro_fo, info["dyn_hi_fo"])
    ro_delta = ro_va - ro_fo

    strings = []
    pos = start_fo
    while pos < ro_end:
        # Skip NULs
        while pos < ro_end and data[pos] == 0:
            pos += 1
        if pos >= ro_end:
            break
        end = data.find(b"\x00", pos, ro_end)
        if end == -1:
            end = ro_end
        seg = data[pos:end]
        if 3 <= len(seg) <= 800:
            try:
                s = seg.decode("utf-8")
                if is_japanese_ui_string(s):
                    strings.append({
                        "fo": pos,
                        "va": pos + ro_delta,
                        "len": len(seg),
                        "jp": s,
                    })
            except UnicodeDecodeError:
                pass
        pos = end + 1

    print(f"Total safe .rodata Japanese strings (after DYN_HI): {len(strings):,d}")
    total_b = sum(x["len"] for x in strings)
    print(f"Total bytes: {total_b:,d} ({total_b/1024/1024:.2f} MB)")

    # Save full index to external drive
    out_json = os.path.join(OUT_DIR, "rodata_jp_all.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump({"info": info, "strings": strings}, f, ensure_ascii=False)
    print(f"Saved {out_json}")

    # Quick stats on short UI-like strings (no dialogue quotes 「」 and <= 30 chars)
    ui_like = [x for x in strings if "「" not in x["jp"] and "」" not in x["jp"] and len(x["jp"]) <= 24]
    print(f"Short UI-like strings (<=24 chars, no quotes): {len(ui_like):,d} ({sum(x['len'] for x in ui_like)/1024:.1f} KB)")

    # Find classic Pawapuro main menu strings to verify!
    keywords = ["対戦", "ペナント", "マイライフ", "栄冠ナイン", "サクセス", "パワフェス", "ホームランアタック", "オプション", "セーブデータ", "試合設定", "練習", "データあれこれ"]
    for kw in keywords:
        hits = [x for x in strings if x["jp"] == kw]
        print(f"  Exact match {kw!r}: {len(hits)} hits", [hex(h["va"]) for h in hits[:5]])


if __name__ == "__main__":
    main()
