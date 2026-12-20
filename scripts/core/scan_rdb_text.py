#!/usr/bin/env python3
"""Scan all 16,609 CHK files in RES00.RDB / RES10.RDB to inventory every pure-text CHK file."""
import json
import os
import struct
import sys
import zlib

WORK_DIR = "/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/pawapuro2026/work"
sys.path.insert(0, WORK_DIR)
import rdblib

OUT_JSON = os.path.join(WORK_DIR, "rdb_text_inventory.json")


def is_valid_jp(s: str) -> bool:
    if not (2 <= len(s) <= 400):
        return False
    has_kana = False
    for c in s:
        o = ord(c)
        if 0x3040 <= o <= 0x30FF:
            has_kana = True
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
    return has_kana


def scan_body(body: bytes):
    has_string_chunk = b"STRING\x00\x00" in body
    strings = []
    pos = 0
    n = len(body)
    while pos < n:
        end = body.find(b"\x00", pos)
        if end == -1:
            end = n
        seg = body[pos:end]
        if 3 <= len(seg) <= 512 and b"\xe3" in seg:
            try:
                s = seg.decode("utf-8")
                if is_valid_jp(s):
                    strings.append((pos, len(seg), s))
            except UnicodeDecodeError:
                pass
        pos = end + 1
    return has_string_chunk, strings


def main():
    rdi = rdblib.RdiIndex()
    results = []
    total_strs = 0
    total_bytes = 0
    checked = 0
    with open(rdi.romfs_path, "rb") as f:
        for i, name in enumerate(rdi.names):
            val, dsz, flg = rdi.entries[i]
            if flg not in (0x00, 0x20):
                continue
            # Skip huge texture/model/stage/motion files (> 8 MB) except known text/dict/font
            if dsz > 8 * 1024 * 1024 and not any(k in name for k in ("TEXT", "STR", "LIFE", "SEN_", "DIC", "OPT", "MENU")):
                continue
            checked += 1
            rdb_off = (rdblib.RDB1_OFF + (val - rdblib.RES10_SECTOR_BASE) * 0x200) if val >= rdblib.RES10_SECTOR_BASE else (rdblib.RDB0_OFF + val * 0x200)
            f.seek(rdb_off)
            raw = f.read(dsz)
            # For compressed files, dsz is decompressed size; read only what we need or decrypt full
            # Wait: in rdblib, crypt_bytes needs full compressed slot! Let's read min(dsz, file_rem) aligned to 4
            if len(raw) % 4:
                raw = raw[: len(raw) - (len(raw) % 4)]
            # Decrypt first 32 bytes to get exact compressed size for speed!
            key = rdblib.RDI_KEY ^ rdblib.generate_key(name)
            kt = rdblib.keygen(key)
            hdr_ints = struct.unpack("<8I", raw[:32])
            hdr_dec = []
            for j in range(8):
                kt[j & 63] ^= kt[(j + 3) & 63]
                hdr_dec.append(hdr_ints[j] ^ kt[(j + 1) & 63])
            csize = hdr_dec[6]
            if flg == 0x20:
                need = ((32 + csize + 3) & ~3)
                if need > len(raw):
                    f.seek(rdb_off)
                    raw = f.read(need)
                else:
                    raw = raw[:need]
            d = rdblib.crypt_bytes(raw, key)
            try:
                body = zlib.decompress(d[32:]) if flg == 0x20 else d[32:]
            except Exception:
                continue
            has_sc, strs = scan_body(body)
            if strs:
                results.append({
                    "name": name,
                    "size": len(body),
                    "has_string_chunk": has_sc,
                    "count": len(strs),
                    "bytes": sum(x[1] for x in strs),
                    "sample": [x[2] for x in strs[:5]],
                })
                total_strs += len(strs)
                total_bytes += sum(x[1] for x in strs)

    results.sort(key=lambda x: -x["count"])
    with open(OUT_JSON, "w", encoding="utf-8") as out:
        json.dump({
            "checked": checked,
            "files_with_text": len(results),
            "total_strings": total_strs,
            "total_bytes": total_bytes,
            "files": results,
        }, out, ensure_ascii=False, indent=1)
    print(f"Checked {checked} CHK files: {len(results)} files contain Japanese UTF-8 text!")
    print(f"Total RDB strings: {total_strs:,d} ({total_bytes/1024/1024:.2f} MB)")
    print("Top 25 RDB text files:")
    for r in results[:25]:
        print(f"  {r['name']:<32} {r['count']:6,d} strs ({r['bytes']/1024:6.1f} KB) STRING={r['has_string_chunk']} | {r['sample'][:2]}")


if __name__ == "__main__":
    main()
