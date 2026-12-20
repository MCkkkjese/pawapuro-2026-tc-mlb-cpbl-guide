#!/usr/bin/env python3
"""v3 全量字串掃描：與 scan_rdb_text.py 的差別
 - 不再要求字串含假名（v1 會漏掉純漢字，如「対戦」「選手」「実況」）
 - 純漢字字串長度 >= 2 字即收
 - 保留 offset / 原始 byte 長度 / 實際 \\x00 填充長度（供安全覆寫）
 - 只讀 romfs.std，輸出 JSON 到 work/
"""
import json
import multiprocessing as mp
import os
import struct
import sys
import time
import zlib

WORK_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, WORK_DIR)
import rdblib

OUT = os.path.join(WORK_DIR, "rdb_text_scan_v3.json")
SIZE_LIMIT = 16 << 20


def classify(s: str):
    """回傳 (ok, has_kana)"""
    has_kana = has_han = False
    for c in s:
        o = ord(c)
        if 0x3040 <= o <= 0x30FF:
            has_kana = True
        elif 0x4E00 <= o <= 0x9FFF:
            has_han = True
        elif not (
            (0x09 <= o <= 0x0D) or (0x20 <= o <= 0x7E) or (0x00A0 <= o <= 0x024F)
            or (0x2000 <= o <= 0x27BF) or (0x3000 <= o <= 0x303F) or (0x31F0 <= o <= 0x33FF)
            or (0xFF00 <= o <= 0xFFEF)
        ):
            return False, False
    return (has_kana or has_han), has_kana


def scan_body(body: bytes):
    out = []
    pos = 0
    n = len(body)
    while pos < n:
        end = body.find(b"\x00", pos)
        if end == -1:
            end = n
        seg = body[pos:end]
        if 3 <= len(seg) <= 600 and any(b >= 0xE3 for b in seg):
            try:
                s = seg.decode("utf-8")
            except UnicodeDecodeError:
                s = None
            if s:
                ok, kana = classify(s)
                if ok and (kana or len(s) >= 2):
                    pad = end
                    while pad < n and body[pad] == 0:
                        pad += 1
                    out.append({"off": pos, "len": len(seg), "pad": pad - pos, "jp": s})
        pos = end + 1
    return out


def work(idx):
    rdi = _R
    name = rdi.names[idx]
    val, dsz, flg = rdi.entries[idx]
    try:
        _, body = rdi.read_chk(name)
    except Exception as e:  # noqa
        return name, None, str(e)
    return name, scan_body(body), None


_R = None


def init():
    global _R
    _R = rdblib.RdiIndex()


def main():
    r = rdblib.RdiIndex()
    todo = [i for i, (v, d, f) in enumerate(r.entries) if f in (0, 0x20) and d <= SIZE_LIMIT]
    print(f"scan {len(todo)} files", flush=True)
    res = {}
    t0 = time.time()
    with mp.Pool(10, initializer=init) as p:
        for k, (name, strs, err) in enumerate(p.imap_unordered(work, todo, chunksize=8)):
            if strs:
                res[name] = strs
            if k % 500 == 0:
                print(k, len(res), f"{time.time()-t0:.0f}s", flush=True)
    json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
    tot = sum(len(v) for v in res.values())
    print(f"done: {len(res)} files, {tot} strings, {time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
